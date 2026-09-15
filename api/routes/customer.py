"""
RAFF AUTH — Customer routes (Mongo 7 primary, SQLite fallback, EllenAuth-style)
Spec: api(name, ownerid, secret, version) -> init() checks ownerid/secret/version, then license(key, hwid via WindowsIdentity SID)
HWID note: C# EllenAuth.cs uses WindowsIdentity.GetCurrent().User.Value — licenses store that string; other SDKs send hash fallback but stored as-is.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from config import settings
from api.helpers import (
    get_app, get_app_by_name_global, get_license_for_app, update_license,
    create_session, get_session, get_variable, is_blacklisted_mongo, is_expired, is_owner_discord,
    register_user_via_key, get_subscription, ensure_default_subscription
)
from api.mongo import init_mongo
import secrets
from common.webhook import log_auth, log_admin
from common.console import info as clog_info, success as clog_success, warn as clog_warn

router = APIRouter(prefix="/api/v1", tags=["customer"])

async def resolve_app(app_name: str, ownerid: str | None = None, secret: str | None = None) -> dict:
    if ownerid:
        app = await get_app(app_name, ownerid)
        if not app:
            raise HTTPException(status_code=404, detail="Application not found for ownerid")
        if secret and app.get("secret") != secret:
            raise HTTPException(status_code=401, detail="Invalid secret")
        if not app.get("enabled", True):
            raise HTTPException(status_code=403, detail="Application disabled")
        return app
    # no ownerid: try global unique; if multiple, need ownerid
    candidates = await get_app_by_name_global(app_name)
    if not candidates:
        raise HTTPException(status_code=404, detail="Application not found")
    if len(candidates) == 1:
        app = candidates[0]
        if secret and app.get("secret") != secret:
            raise HTTPException(status_code=401, detail="Invalid secret")
        if not app.get("enabled", True):
            raise HTTPException(status_code=403, detail="Application disabled")
        return app
    if not secret:
        raise HTTPException(status_code=400, detail="Multiple apps with same name, ownerid+secret required")
    for app in candidates:
        if app.get("secret") == secret and (not ownerid or app.get("ownerid") == ownerid):
            if not app.get("enabled", True): raise HTTPException(status_code=403, detail="Application disabled")
            return app
    raise HTTPException(status_code=401, detail="Invalid secret/ownerid")

@router.post("/{app_name}/init")
async def init_app(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    secret = payload.get("secret") or payload.get("enckey") or x_app_secret
    # enckey in KeyAuth is "iv - secret" where secret is last 64 chars: secret.split('-')[-1] if '-' in secret
    if secret and "-" in secret and len(secret) > 65:
        secret = secret.split("-")[-1]
    ownerid = payload.get("ownerid") or payload.get("owner_id") or x_owner_id
    version = payload.get("version") or payload.get("ver") or payload.get("Version")
    if not version: raise HTTPException(status_code=400, detail="version required")
    client_hash = payload.get("hash")
    client_enckey = payload.get("enckey")
    client_hwid = payload.get("hwid")
    try:
        app = await resolve_app(app_name, ownerid, secret)
    except HTTPException as e:
        await log_auth("Init Failed", ownerid or "unknown", app_name, f"version {version} hash {bool(client_hash)} err {e.detail}", success_flag=False)
        raise
    # Phase 1: Maintenance / pause mode (additive, preserves enabled check in resolve_app)
    if app.get("paused"):
        return {"success": False, "message": app.get("pause_message") or "Application is paused by developer.", "paused": True}
    if version != app.get("version"):
        await log_auth("Init Version Mismatch", ownerid or app.get("ownerid",""), app_name, f"server {app.get('version')} client {version} hash {client_hash[:8] if client_hash else 'none'}", success_flag=False)
        return {"success": False, "message": f"Version mismatch. Server {app.get('version')} Client {version}", "data": {"server_version": app.get("version"), "downloadLink": app.get("download_link", "")}}
    # Phase 1: Optional strict hash check if app_hash is configured
    if app.get("app_hash") and client_hash:
        if client_hash.lower() != app.get("app_hash", "").lower():
            clog_warn(f"Init hash mismatch {app_name} client {client_hash[:8]} vs server {app.get('app_hash')[:8]}")
            # Log only; do not block unless you want strict mode (additive)
            # To enforce strictly, uncomment next line:
            # return {"success": False, "message": "Hash mismatch. Binary integrity check failed.", "hash_mismatch": True}
    sessionid = secrets.token_urlsafe(32)
    clog_success(f"Init {app_name} ownerid {ownerid} version {version} ip {request.client.host if request.client else ''} hash {client_hash[:8] if client_hash else 'none'}")
    await log_auth("Init", ownerid or app.get("ownerid",""), app_name, f"version {version} hash {client_hash[:8] if client_hash else 'none'} enckey {bool(client_enckey)}", success_flag=True)
    # Additive signing: if client supplied enckey, include X-Signature helper value in data (plain clients ignore)
    resp_data = {"app": app["name"], "ownerid": app["ownerid"], "version": app["version"], "hwid_lock": app.get("hwid_lock"), "init_token": sessionid, "downloadLink": app.get("download_link", "")}
    # Include both 'sessionid' (KeyAuth compat) and 'sessionToken' / 'data'
    resp = {"success": True, "message": "Application initialized", "sessionid": sessionid, "sessionToken": sessionid, "data": resp_data}
    # Optional additive HMAC if enckey present (client can verify via generate_response_signature)
    if client_enckey and secret:
        try:
            from common.crypto import generate_response_signature
            sig = generate_response_signature(secret, resp_data)
            resp["signature"] = sig
        except: pass
    return resp

@router.post("/{app_name}/license")
async def license_auth(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    key = payload.get("key") or payload.get("license")
    hwid = payload.get("hwid")
    version = payload.get("version")
    if not key or not hwid: raise HTTPException(status_code=400, detail="key and hwid (WindowsIdentity SID) required")
    ownerid = payload.get("ownerid") or x_owner_id
    secret = x_app_secret
    app = await resolve_app(app_name, ownerid, secret)
    if version and version != app.get("version"):
        raise HTTPException(status_code=400, detail=f"Version mismatch. Expected {app.get('version')}")
    # HWID is WindowsIdentity.GetCurrent().User.Value string — treat as opaque
    ip = request.client.host if request.client else "unknown"
    if request.headers.get("X-Forwarded-For"):
        ip = request.headers.get("X-Forwarded-For").split(",")[0].strip()
    if await is_blacklisted_mongo(app_name, app["ownerid"], hwid, ip):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")
    lic = await get_license_for_app(key, app_name, app["ownerid"])
    if not lic:
        await log_auth("License Failed", ownerid or app["ownerid"], app_name, "not found", success_flag=False)
        raise HTTPException(status_code=404, detail="License not found for this app/ownerid")
    if lic.get("status") in ("banned", "paused"):
        await log_auth("License Blocked", ownerid or app["ownerid"], app_name, f"status {lic.get('status')}", success_flag=False)
        raise HTTPException(status_code=403, detail=f"License {lic.get('status')}")
    if is_expired(lic.get("expires_at")):
        await update_license(key, ownerid=app["ownerid"], app_name=app_name, status="expired")
        await log_auth("License Expired", ownerid or app["ownerid"], app_name, "", success_flag=False)
        raise HTTPException(status_code=403, detail="License expired")
    # HWID lock: per-key (lic hwid_lock, default true) — first use binds, else must match (exact SID string)
    hwid_lock = lic.get("hwid_lock", True)
    if hwid_lock:
        if not lic.get("hwid"):
            await update_license(key, ownerid=app["ownerid"], app_name=app_name, hwid=hwid)
            lic["hwid"] = hwid
            clog_info(f"HWID bound {key[:10]}... -> {hwid[:14]}...")
        elif lic.get("hwid") != hwid:
            await log_auth("HWID Mismatch", ownerid or app["ownerid"], app_name, f"expected {lic.get('hwid')[:12]}...", success_flag=False)
            raise HTTPException(status_code=403, detail=f"HWID mismatch. Expected SID {lic.get('hwid')[:12]}...")
    # uses + session
    await update_license(key, ownerid=app["ownerid"], app_name=app_name, uses=(lic.get("uses",0)+1), last_login=datetime.now(timezone.utc))
    token = secrets.token_urlsafe(48)
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    await create_session(app_name, app["ownerid"], app.get("id") or app.get("_id"), license_key=key, license_id=lic.get("id") or lic.get("_id"), hwid=hwid, ip=ip, token=token)
    clog_success(f"License ok {app_name} key {key[:10]}... hwid {hwid[:14]}...")
    await log_auth("License Success", ownerid or app["ownerid"], app_name, f"key {key[:10]}... level {lic.get('level')} sub {lic.get('subscription','default')}")
    return {"success": True, "message": "License validated", "session_token": token, "expires_at": expires.isoformat(), "info": {"key": lic["key"], "level": lic.get("level"), "subscription": lic.get("subscription","default"), "expires_at": lic.get("expires_at").isoformat() if lic.get("expires_at") else None, "hwid": hwid}}

@router.post("/{app_name}/var")
async def get_var(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    var_id = payload.get("var_id") or payload.get("varid")
    session_token = payload.get("session_token") or payload.get("sessionid")
    if not var_id: raise HTTPException(status_code=400, detail="var_id required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    var = await get_variable(app_name, app["ownerid"], var_id)
    if not var: raise HTTPException(status_code=404, detail="Variable not found")
    if var.get("authed"):
        if not session_token: raise HTTPException(status_code=401, detail="Variable requires authentication")
        sess = await get_session(session_token, app_name, app["ownerid"])
        if not sess or not sess.get("validated") or is_expired(sess.get("expires_at")):
            raise HTTPException(status_code=401, detail="Invalid or expired session")
    return {"success": True, "message": "Var fetched", "data": {"var_id": var["var_id"], "value": var["value"]}}

# Parity with EllenAuth: setvar/getvar (per-user, requires session) and fetchStats
@router.post("/{app_name}/setvar")
async def set_user_var(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    var = payload.get("var")
    data = payload.get("data")
    session_token = payload.get("session_token") or payload.get("sessionid")
    if not var or data is None: raise HTTPException(status_code=400, detail="var and data required")
    if not session_token: raise HTTPException(status_code=401, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(session_token, app_name, app["ownerid"])
    if not sess or not sess.get("validated") or is_expired(sess.get("expires_at")):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    # store per-user var keyed by hwid (WindowsIdentity SID) from session
    hwid = sess.get("hwid") or "unknown"
    if settings.is_mongo:
        from api.mongo import get_mongo
        await get_mongo()["user_vars"].update_one(
            {"app_name": app_name, "ownerid": app["ownerid"], "hwid": hwid, "var": var},
            {"$set": {"data": data, "updated_at": datetime.now(timezone.utc)}, "$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
            upsert=True
        )
        return {"success": True, "message": "Var set"}
    else:
        raise HTTPException(status_code=501, detail="Mongo required for setvar")

@router.post("/{app_name}/getvar")
async def get_user_var(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    var = payload.get("var")
    session_token = payload.get("session_token") or payload.get("sessionid")
    if not var: raise HTTPException(status_code=400, detail="var required")
    if not session_token: raise HTTPException(status_code=401, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(session_token, app_name, app["ownerid"])
    if not sess or not sess.get("validated") or is_expired(sess.get("expires_at")):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    hwid = sess.get("hwid") or "unknown"
    if settings.is_mongo:
        from api.mongo import get_mongo
        doc = await get_mongo()["user_vars"].find_one({"app_name": app_name, "ownerid": app["ownerid"], "hwid": hwid, "var": var})
        if not doc: raise HTTPException(status_code=404, detail="Var not found")
        return {"success": True, "response": doc["data"], "message": doc["data"]}
    else:
        raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/fetchStats")
async def fetch_stats(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    ownerid = payload.get("ownerid") or x_owner_id
    secret = payload.get("secret") or x_app_secret
    app = await resolve_app(app_name, ownerid, secret)
    dl = app.get("download_link", "") or ""
    panel = f"https://yourdomain.com/panel/{app.get('ownerid')}" if app.get("ownerid") else ""
    if settings.is_mongo:
        from api.mongo import get_mongo
        m = get_mongo()
        numUsers = await m.users.count_documents({"app_name": app_name, "ownerid": app["ownerid"]})
        numKeys = await m.licenses.count_documents({"app_name": app_name, "ownerid": app["ownerid"]})
        online = await m.sessions.count_documents({"app_name": app_name, "ownerid": app["ownerid"], "validated": True})
        return {"success": True, "message": "Stats fetched", "appinfo": {"numUsers": str(numUsers), "numOnlineUsers": str(online), "numKeys": str(numKeys), "version": app["version"], "customerPanelLink": panel, "downloadLink": dl}}
    else:
        return {"success": True, "message": "Stats fetched", "appinfo": {"numUsers": "0", "numOnlineUsers": "0", "numKeys": "0", "version": app["version"], "customerPanelLink": panel, "downloadLink": dl}}

@router.post("/{app_name}/session/validate")
async def validate_session(app_name: str, payload: dict, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    token = payload.get("session_token") or payload.get("sessionid")
    if not token: raise HTTPException(status_code=400, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess: return {"success": False, "message": "Invalid session"}
    if is_expired(sess.get("expires_at")): return {"success": False, "message": "Session expired"}
    if not sess.get("validated"): return {"success": False, "message": "Session not validated"}
    return {"success": True, "message": "Session valid", "data": {"hwid": sess.get("hwid"), "ip": sess.get("ip"), "created_at": str(sess.get("created_at"))}}

@router.post("/{app_name}/check-blacklist")
async def check_blacklist(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    hwid = payload.get("hwid")
    ip = request.client.host if request.client else "unknown"
    if request.headers.get("X-Forwarded-For"): ip = request.headers.get("X-Forwarded-For").split(",")[0].strip()
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    bl = await is_blacklisted_mongo(app_name, app["ownerid"], hwid, ip)
    return {"success": not bl, "message": "Blacklisted" if bl else "Not blacklisted", "data": {"blacklisted": bl}}

# Optional: register/login/forgot via API also (mirrors EllenAuth.cs) — now with subscriptions + per-key hwid_lock
@router.post("/{app_name}/register")
async def register(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    # Requires username, pass, key, hwid, ownerid, secret — key's subscription determines user's subscription, hwid_lock true by default (per-key)
    # Task 1: also require expires_at (422 if missing, null/"0" = lifetime, ISO-8601 otherwise)
    username = payload.get("username"); password = payload.get("pass") or payload.get("password"); key = payload.get("key"); hwid = payload.get("hwid"); ownerid = payload.get("ownerid") or x_owner_id
    if not all([username, password, key, hwid]): raise HTTPException(status_code=400, detail="username, pass, key, hwid required")
    if "expires_at" not in payload:
        raise HTTPException(status_code=422, detail="expires_at required (null or '0' for lifetime, or ISO-8601 datetime)")
    expires_at_raw = payload.get("expires_at")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    ip = request.client.host if request.client else "unknown"
    if request.headers.get("X-Forwarded-For"):
        ip = request.headers.get("X-Forwarded-For").split(",")[0].strip()
    # Check blacklist quickly (non-blocking)
    if await is_blacklisted_mongo(app_name, app["ownerid"], hwid, ip):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")
    try:
        # Use helper that handles subscription inheritance from license + hwid_lock true
        doc = await register_user_via_key(app_name, app["ownerid"], username, password, key, hwid, ip, expires_at=expires_at_raw)
    except ValueError as ve:
        # Log failure without blocking response (fire-and-forget)
        try:
            import asyncio
            asyncio.create_task(log_auth("Register Failed (API)", ownerid or app["ownerid"], app_name, f"user {username} key {key[:10]}... err {str(ve)[:80]}", success_flag=False))
        except: pass
        raise HTTPException(status_code=400, detail=str(ve))
    token = secrets.token_urlsafe(48)
    await create_session(app_name, app["ownerid"], app.get("id"), license_key=key, license_id=doc.get("license_id"), hwid=hwid, ip=ip, token=token)
    # Fire-and-forget log for success — don't await webhook 6s timeout, keep response fast (<500ms)
    try:
        import asyncio
        asyncio.create_task(log_auth("Register (API)", ownerid or app["ownerid"], app_name, f"user {username} key {key[:10]}... sub {doc.get('subscription','default')} hwid {hwid[:12]}...", success_flag=True))
        # Also log to console immediately (sync)
        clog_success(f"Register API {app_name} user {username} key {key[:10]}...")
    except: pass
    exp_iso = doc.get("expires_at").isoformat() if doc.get("expires_at") else None
    return {"success": True, "message": "Registered", "session_token": token, "info": {"username": username, "subscription": doc.get("subscription","default"), "level": doc.get("level",1), "hwid": hwid, "expires_at": exp_iso}}

@router.post("/{app_name}/login")
async def login(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    username = payload.get("username"); password = payload.get("pass") or payload.get("password"); hwid = payload.get("hwid"); ownerid = payload.get("ownerid") or x_owner_id
    if not all([username, password, hwid]): raise HTTPException(status_code=400, detail="username, pass, hwid required")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    ip = request.client.host if request.client else "unknown"
    if request.headers.get("X-Forwarded-For"):
        ip = request.headers.get("X-Forwarded-For").split(",")[0].strip()
    if await is_blacklisted_mongo(app_name, app["ownerid"], hwid, ip):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")
    if settings.is_mongo:
        from api.mongo import get_mongo
        from common.crypto import verify_password
        user = await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": app["ownerid"]})
        if not user or not verify_password(password, user["password_hash"]):
            try:
                import asyncio
                asyncio.create_task(log_auth("Login Failed (API)", ownerid or app["ownerid"], app_name, f"user {username} invalid pass", success_flag=False))
            except: pass
            raise HTTPException(status_code=401, detail="Invalid username or password")
        if user.get("banned"):
            try:
                import asyncio
                asyncio.create_task(log_auth("Login Blocked (API)", ownerid or app["ownerid"], app_name, f"user {username} banned", success_flag=False))
            except: pass
            raise HTTPException(status_code=403, detail="User banned")
        # Task 1: expiry check — mirror license pattern (customer.py:105-108)
        if is_expired(user.get("expires_at")):
            try:
                await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"status": "expired"}})
            except: pass
            try:
                import asyncio
                asyncio.create_task(log_auth("Login Expired (API)", ownerid or app["ownerid"], app_name, f"user {username} expired", success_flag=False))
            except: pass
            raise HTTPException(status_code=403, detail="User expired")
        # per-user hwid_lock true by default (via register) — respect user field else app fallback
        hwid_lock = user.get("hwid_lock", True)
        if hwid_lock:
            if not user.get("hwid"): await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"hwid": hwid}})
            elif user.get("hwid") != hwid:
                try:
                    import asyncio
                    asyncio.create_task(log_auth("Login HWID Mismatch (API)", ownerid or app["ownerid"], app_name, f"user {username} expected {user.get('hwid')[:12]}...", success_flag=False))
                except: pass
                raise HTTPException(status_code=403, detail="HWID mismatch")
        token = secrets.token_urlsafe(48)
        await create_session(app_name, app["ownerid"], app.get("id"), hwid=hwid, ip=ip, token=token)
        # update last_login + expiry info (24h)
        expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
        await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"last_login": datetime.now(timezone.utc), "ip": ip}})
        # Fire-and-forget log for success
        try:
            import asyncio
            asyncio.create_task(log_auth("Login (API)", ownerid or app["ownerid"], app_name, f"user {username} hwid {hwid[:12]}... ip {ip}", success_flag=True))
            clog_success(f"Login API {app_name} user {username}")
        except: pass
        user_exp_iso = user.get("expires_at").isoformat() if user.get("expires_at") else None
        return {"success": True, "message": "Login successful", "session_token": token, "expires_at": expires.isoformat(), "info": {"username": username, "subscription": user.get("subscription","default"), "level": user.get("level",1), "hwid": hwid, "ip": ip, "expires_at": expires.isoformat(), "user_expires_at": user_exp_iso, "status": user.get("status","active")}}
    else:
        raise HTTPException(status_code=501, detail="Login requires Mongo")

# ---------- DLL / KeyAuth parity — extra endpoints so EllenAuth works inside DLL, EXE, Web, APK ----------
# All stateless HTTP, no file DB, no HttpListener, no EntryAssembly — mirrors KeyAuth flexibility

@router.post("/{app_name}/check")
async def check_session(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: check() — validates session. Alias of /session/validate, DLL-safe (no file)."""
    token = payload.get("session_token") or payload.get("sessionid") or payload.get("sessionToken")
    if not token: raise HTTPException(status_code=400, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess: return {"success": False, "message": "Invalid session"}
    if is_expired(sess.get("expires_at")): return {"success": False, "message": "Session expired"}
    if not sess.get("validated"): return {"success": False, "message": "Session not validated"}
    return {"success": True, "message": "Session valid", "data": {"hwid": sess.get("hwid"), "ip": sess.get("ip"), "created_at": str(sess.get("created_at"))}}

@router.post("/{app_name}/logout")
async def logout_session(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: logout() — invalidate session. No Environment.Exit, just delete token (DLL keeps host alive)."""
    token = payload.get("session_token") or payload.get("sessionid")
    if not token: raise HTTPException(status_code=400, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if settings.is_mongo:
        from api.mongo import get_mongo
        res = await get_mongo()["sessions"].delete_one({"token": token, "app_name": app_name, "ownerid": app["ownerid"]})
        if res.deleted_count: return {"success": True, "message": "Logged out"}
        return {"success": False, "message": "Session not found"}
    else:
        raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/ban")
async def ban_self(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: ban() — self-ban current session HWID/IP, no file, stateless."""
    token = payload.get("session_token") or payload.get("sessionid")
    reason = payload.get("reason")
    if not token: raise HTTPException(status_code=400, detail="session_token required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess: raise HTTPException(status_code=401, detail="Invalid session")
    if settings.is_mongo:
        from api.mongo import get_mongo
        # ban the HWID+IP from this session
        hwid = sess.get("hwid"); ip = sess.get("ip")
        await get_mongo()["blacklists"].insert_one({"app_name": app_name, "ownerid": app["ownerid"], "hwid": hwid, "ip": ip, "reason": reason or "self-ban via ban()", "created_at": datetime.now(timezone.utc)})
        await get_mongo()["sessions"].delete_many({"hwid": hwid, "app_name": app_name, "ownerid": app["ownerid"]})
        return {"success": True, "message": "Banned"}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/upgrade")
async def upgrade_user(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: upgrade(username, key) — give user a subscription level from key."""
    username = payload.get("username"); key = payload.get("key") or payload.get("license")
    ownerid = payload.get("ownerid") or x_owner_id
    if not username or not key: raise HTTPException(status_code=400, detail="username and key required")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if settings.is_mongo:
        from api.mongo import get_mongo
        user = await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": app["ownerid"]})
        if not user: raise HTTPException(status_code=404, detail="User not found")
        lic = await get_license_for_app(key, app_name, app["ownerid"])
        if not lic: raise HTTPException(status_code=404, detail="License not found for this app")
        if lic.get("status") != "active": raise HTTPException(status_code=400, detail=f"License {lic.get('status')}")
        # apply subscription from license
        sub_name = lic.get("subscription") or "default"; sub_id = lic.get("subscription_id"); level = lic.get("level",1)
        # check if key already used by another user
        exists = await get_mongo()["users"].find_one({"license_key": key, "app_name": app_name, "ownerid": app["ownerid"]})
        if exists and str(exists["_id"]) != str(user["_id"]): raise HTTPException(status_code=400, detail="License already used by another user")
        await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"subscription": sub_name, "subscription_id": sub_id, "level": level, "license_key": key, "license_id": lic.get("id")}})
        # bind hwid if needed
        if lic.get("hwid_lock", True) and not lic.get("hwid") and user.get("hwid"):
            await update_license(key, ownerid=app["ownerid"], app_name=app_name, hwid=user.get("hwid"))
        return {"success": True, "message": f"User {username} upgraded to {sub_name} level {level}"}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/changeUsername")
async def change_username(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    token = payload.get("session_token") or payload.get("sessionid"); new_username = payload.get("newUsername") or payload.get("new_username") or payload.get("username")
    if not token or not new_username: raise HTTPException(status_code=400, detail="session_token and newUsername required")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess or is_expired(sess.get("expires_at")): raise HTTPException(status_code=401, detail="Invalid session")
    if settings.is_mongo:
        from api.mongo import get_mongo
        # Find user by hwid from session (more reliable than username, since token ties to hwid)
        hwid = sess.get("hwid")
        # Try find user by token's license_key or by hwid
        user = await get_mongo()["users"].find_one({"app_name": app_name, "ownerid": app["ownerid"], "hwid": hwid}) if hwid else None
        if not user:
            # fallback: try via session token mapping to user? Check users with that hwid last
            raise HTTPException(status_code=404, detail="User not found for session")
        if await get_mongo()["users"].find_one({"username": new_username, "app_name": app_name, "ownerid": app["ownerid"]}):
            raise HTTPException(status_code=409, detail="Username already taken")
        await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"username": new_username}})
        return {"success": True, "message": f"Username changed to {new_username}"}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/fetchOnline")
async def fetch_online(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: fetchOnline — list usernames with valid non-expired sessions. No file, just DB."""
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    token = payload.get("session_token") or payload.get("sessionid")
    if token:
        sess = await get_session(token, app_name, app["ownerid"])
        if not sess or is_expired(sess.get("expires_at")) or not sess.get("validated"):
            raise HTTPException(status_code=401, detail="Invalid session for fetchOnline")
    if settings.is_mongo:
        from api.mongo import get_mongo
        cur = get_mongo()["sessions"].find({"app_name": app_name, "ownerid": app["ownerid"], "validated": True})
        docs = await cur.to_list(length=100)
        users = []
        for s in docs:
            if is_expired(s.get("expires_at")): continue
            # try resolve username via hwid
            hwid = s.get("hwid")
            uname = None
            if hwid:
                u = await get_mongo()["users"].find_one({"hwid": hwid, "app_name": app_name, "ownerid": app["ownerid"]})
                if u: uname = u.get("username")
            users.append({"hwid": hwid, "credential": uname or s.get("license_key") or s.get("ip"), "ip": s.get("ip")})
        return {"success": True, "users": users, "count": len(users)}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/{app_name}/checkblacklist")
async def check_blacklist_alias(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """Alias for /check-blacklist (KeyAuth naming: checkblack) — works in DLL/Web/APK stateless."""
    return await check_blacklist(app_name, payload, request, x_owner_id, x_app_secret)

# ---------- In-App Chat (Phase 1) ----------
import re as _re
_chat_rate: dict[str, list[datetime]] = {}
_chat_channel_re = _re.compile(r"^[A-Za-z0-9_]{1,32}$")

@router.post("/{app_name}/chatsend")
async def chat_send(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """Phase 1: In-App Chat send — requires valid session, rate limited 5 per 10s."""
    token = payload.get("session_token") or payload.get("sessionid") or payload.get("sessionToken")
    channel = (payload.get("channel") or "general").strip()
    message = payload.get("message") or payload.get("msg") or ""
    ownerid = payload.get("ownerid") or x_owner_id
    if not token: raise HTTPException(status_code=401, detail="session_token required")
    if not _chat_channel_re.match(channel): raise HTTPException(status_code=400, detail="channel 1-32 chars alphanumeric + _")
    if not isinstance(message, str) or not 1 <= len(message) <= 500: raise HTTPException(status_code=400, detail="message 1-500 chars")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess or not sess.get("validated") or is_expired(sess.get("expires_at")):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    # Rate limit 5 per 10s per token
    now = datetime.now(timezone.utc)
    lst = _chat_rate.get(token, [])
    lst = [t for t in lst if (now - t).total_seconds() < 10]
    if len(lst) >= 5:
        raise HTTPException(status_code=429, detail="Rate limited: 5 messages per 10 seconds")
    lst.append(now); _chat_rate[token] = lst
    sender = sess.get("username") or sess.get("hwid") or sess.get("ip") or "unknown"
    # Try to resolve better sender (username from users by hwid)
    if not sess.get("username") and sess.get("hwid") and settings.is_mongo:
        try:
            from api.mongo import get_mongo
            u = await get_mongo()["users"].find_one({"hwid": sess.get("hwid"), "app_name": app_name, "ownerid": app["ownerid"]})
            if u: sender = u.get("username") or sender
        except: pass
    sender = str(sender)[:64]
    if settings.is_mongo:
        from api.mongo import get_mongo
        await get_mongo()["chats"].insert_one({"app_name": app_name, "ownerid": app["ownerid"], "channel": channel, "sender": sender, "message": message, "created_at": now})
    else:
        from api.database import AsyncSessionLocal
        from api.models import Chat, Application
        from sqlalchemy import select
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == app["ownerid"]))
            app_obj = res.scalar_one_or_none()
            if not app_obj: raise HTTPException(status_code=404, detail="App not found")
            chat = Chat(app_id=app_obj.id, ownerid=app["ownerid"], channel=channel, sender=sender, message=message, created_at=now)
            db.add(chat); await db.commit()
    return {"success": True, "message": "Message sent"}

@router.post("/{app_name}/chatget")
async def chat_get(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """Phase 1: In-App Chat fetch — requires valid session."""
    token = payload.get("session_token") or payload.get("sessionid") or payload.get("sessionToken")
    channel = (payload.get("channel") or "general").strip()
    limit = payload.get("limit") or payload.get("count") or 50
    try: limit = int(limit)
    except: limit = 50
    limit = max(1, min(limit, 100))
    ownerid = payload.get("ownerid") or x_owner_id
    if not token: raise HTTPException(status_code=401, detail="session_token required")
    if not _chat_channel_re.match(channel): raise HTTPException(status_code=400, detail="channel 1-32 alphanumeric")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    sess = await get_session(token, app_name, app["ownerid"])
    if not sess or not sess.get("validated") or is_expired(sess.get("expires_at")):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    if settings.is_mongo:
        from api.mongo import get_mongo
        cur = get_mongo()["chats"].find({"app_name": app_name, "ownerid": app["ownerid"], "channel": channel}).sort("created_at", -1).limit(limit)
        docs = await cur.to_list(length=limit)
        msgs = [{"sender": d.get("sender"), "message": d.get("message"), "timestamp": d.get("created_at").isoformat() if d.get("created_at") else None} for d in reversed(docs)]
        return {"success": True, "messages": msgs, "count": len(msgs), "channel": channel}
    else:
        from api.database import AsyncSessionLocal
        from api.models import Chat, Application
        from sqlalchemy import select
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == app["ownerid"]))
            app_obj = res.scalar_one_or_none()
            if not app_obj: return {"success": True, "messages": [], "count": 0}
            q = select(Chat).where(Chat.app_id == app_obj.id, Chat.channel == channel).order_by(Chat.created_at.desc()).limit(limit)
            res2 = await db.execute(q)
            docs = list(reversed(res2.scalars().all()))
            msgs = [{"sender": d.sender, "message": d.message, "timestamp": d.created_at.isoformat() if d.created_at else None} for d in docs]
            return {"success": True, "messages": msgs, "count": len(msgs), "channel": channel}

@router.post("/{app_name}/log")
async def add_log(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: log(pcuser, message) — store + webhook, optional session."""
    message = payload.get("message"); pcuser = payload.get("pcuser") or payload.get("username") or "unknown"
    session_token = payload.get("session_token") or payload.get("sessionid")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if not message: raise HTTPException(status_code=400, detail="message required")
    ip = request.client.host if request.client else "unknown"
    if request.headers.get("X-Forwarded-For"): ip = request.headers.get("X-Forwarded-For").split(",")[0].strip()
    hwid = None
    if session_token:
        sess = await get_session(session_token, app_name, app["ownerid"])
        if sess: hwid = sess.get("hwid")
    try:
        from common.webhook import log_auth
        await log_auth("Log", ownerid or app["ownerid"], app_name, f"{pcuser}@{ip} hwid {hwid}: {message[:200]}")
    except: pass
    # optional: store in mongo logs collection for audit (no failure if missing)
    if settings.is_mongo:
        try:
            from api.mongo import get_mongo
            await get_mongo()["logs"].insert_one({"app_name": app_name, "ownerid": app["ownerid"], "pcuser": pcuser, "message": message, "hwid": hwid, "ip": ip, "created_at": datetime.now(timezone.utc)})
        except: pass
    return {"success": True, "message": "Logged"}

@router.post("/{app_name}/webhook")
async def proxy_webhook(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: webhook(webid, params, body, conttype) — server-side proxy so secret never leaks to client. DLL safe."""
    webid = payload.get("webid"); param = payload.get("param") or payload.get("params") or ""
    body = payload.get("body") or ""; conttype = payload.get("conttype") or "application/json"
    session_token = payload.get("session_token") or payload.get("sessionid")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if not webid: raise HTTPException(status_code=400, detail="webid required")
    if session_token:
        sess = await get_session(session_token, app_name, app["ownerid"])
        if not sess or is_expired(sess.get("expires_at")): raise HTTPException(status_code=401, detail="Invalid session for webhook")
    # In hosted EllenAuth, webhooks are typically seller-configured URLs stored per-app. For now we support per-variable lookup:
    # Try to find webhook url from variables or builtins; if not found, return placeholder.
    # Seller can use seller vars to store webhook URLs as variables with authed=False.
    url = None
    var = await get_variable(app_name, app["ownerid"], f"webhook_{webid}")
    if not var: var = await get_variable(app_name, app["ownerid"], webid)
    if var: url = var.get("value") or var.get("data")
    if not url:
        return {"success": False, "message": f"Webhook {webid} not found. Create variable 'webhook_{webid}' with URL via seller /vars/set."}
    # proxy
    try:
        import httpx
        headers = {"Content-Type": conttype} if conttype else {}
        # append params as query string if provided
        if param:
            sep = "&" if "?" in url else "?"
            url = url + sep + param.lstrip("?&")
        async with httpx.AsyncClient(timeout=10) as client:
            if body:
                resp = await client.post(url, content=body, headers=headers)
            else:
                resp = await client.post(url, headers=headers)
            return {"success": True, "response": resp.text[:2000], "status": resp.status_code}
    except Exception as e:
        return {"success": False, "message": f"Webhook proxy failed: {e}"}

@router.post("/{app_name}/file")
async def download_file(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: download(fileid) — keyauth proxy file. DLL safe, no storage path assumptions."""
    fileid = payload.get("fileid"); session_token = payload.get("session_token") or payload.get("sessionid")
    ownerid = payload.get("ownerid") or x_owner_id
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if not fileid: raise HTTPException(status_code=400, detail="fileid required")
    if not session_token: raise HTTPException(status_code=401, detail="session_token required for file download")
    sess = await get_session(session_token, app_name, app["ownerid"])
    if not sess or is_expired(sess.get("expires_at")) or not sess.get("validated"):
        raise HTTPException(status_code=401, detail="Invalid session")
    # Files are stored as app variables with id file_{fileid} or via seller file upload (future). For now use variables:
    var = await get_variable(app_name, app["ownerid"], f"file_{fileid}")
    if not var: var = await get_variable(app_name, app["ownerid"], fileid)
    if not var: raise HTTPException(status_code=404, detail="File not found")
    import base64
    content = var.get("value") or var.get("data") or ""
    # content may be base64 or raw
    try:
        # if variable value is base64, return as contents
        decoded = base64.b64decode(content)
        return {"success": True, "contents": content, "size": len(decoded)}
    except:
        return {"success": True, "contents": base64.b64encode(content.encode()).decode(), "size": len(content)}

@router.post("/{app_name}/forgot")
async def forgot_password(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    """KeyAuth parity: forgot(username, email) — triggers reset flow (webhook / email). Stateless."""
    username = payload.get("username"); email = payload.get("email")
    ownerid = payload.get("ownerid") or x_owner_id
    if not username or not email: raise HTTPException(status_code=400, detail="username and email required")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if settings.is_mongo:
        from api.mongo import get_mongo
        user = await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": app["ownerid"]})
        if not user: raise HTTPException(status_code=404, detail="User not found")
        # In this simplified flow, we just log and return success (real email would be sent via webhook)
        return {"success": True, "message": "If account exists, reset email sent (check seller dashboard)."}
    raise HTTPException(status_code=501, detail="Mongo required")
