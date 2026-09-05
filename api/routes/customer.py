"""
RAFF AUTH — Customer routes (Mongo 7 primary, SQLite fallback, KeyAuth-style)
Spec: api(name, ownerid, secret, version) -> init() checks ownerid/secret/version, then license(key, hwid via WindowsIdentity SID)
HWID note: C# KeyAuth.cs uses WindowsIdentity.GetCurrent().User.Value — licenses store that string; other SDKs send hash fallback but stored as-is.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from config import settings
from api.helpers import (
    get_app, get_app_by_name_global, get_license_for_app, update_license,
    create_session, get_session, get_variable, is_blacklisted_mongo, is_expired, is_owner_discord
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
    secret = payload.get("secret") or x_app_secret
    ownerid = payload.get("ownerid") or x_owner_id
    version = payload.get("version") or payload.get("ver")
    if not version: raise HTTPException(status_code=400, detail="version required")
    try:
        app = await resolve_app(app_name, ownerid, secret)
    except HTTPException as e:
        await log_auth("Init Failed", ownerid or "unknown", app_name, f"version {version} err {e.detail}", success_flag=False)
        raise
    if version != app.get("version"):
        await log_auth("Init Version Mismatch", ownerid or app.get("ownerid",""), app_name, f"server {app.get('version')} client {version}", success_flag=False)
        return {"success": False, "message": f"Version mismatch. Server {app.get('version')} Client {version}", "data": {"server_version": app.get("version")}}
    clog_success(f"Init {app_name} ownerid {ownerid} version {version} ip {request.client.host if request.client else ''}")
    await log_auth("Init", ownerid or app.get("ownerid",""), app_name, f"version {version}", success_flag=True)
    return {"success": True, "message": "Application initialized", "data": {"app": app["name"], "ownerid": app["ownerid"], "version": app["version"], "hwid_lock": app.get("hwid_lock"), "init_token": secrets.token_urlsafe(32)}}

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
    # HWID lock: first use binds, else must match (exact SID string)
    if app.get("hwid_lock"):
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
    await log_auth("License Success", ownerid or app["ownerid"], app_name, f"key {key[:10]}... level {lic.get('level')}")
    return {"success": True, "message": "License validated", "session_token": token, "expires_at": expires.isoformat(), "info": {"key": lic["key"], "level": lic.get("level"), "expires_at": lic.get("expires_at").isoformat() if lic.get("expires_at") else None, "hwid": hwid}}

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

# Optional: register/login/forgot via API also (mirrors KeyAuth.cs)
@router.post("/{app_name}/register")
async def register(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    # Requires username, pass, key, hwid, ownerid, secret
    username = payload.get("username"); password = payload.get("pass") or payload.get("password"); key = payload.get("key"); hwid = payload.get("hwid"); ownerid = payload.get("ownerid") or x_owner_id
    if not all([username, password, key, hwid]): raise HTTPException(status_code=400, detail="username, pass, key, hwid required")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    lic = await get_license_for_app(key, app_name, app["ownerid"])
    if not lic: raise HTTPException(status_code=404, detail="License not found")
    if lic.get("status") == "banned": raise HTTPException(status_code=403, detail="License banned")
    if is_expired(lic.get("expires_at")): raise HTTPException(status_code=403, detail="License expired")
    # check license already used? Check users collection
    if settings.is_mongo:
        from api.mongo import get_mongo
        if await get_mongo()["users"].find_one({"license_key": key, "app_name": app_name, "ownerid": app["ownerid"]}):
            raise HTTPException(status_code=409, detail="License already used")
        if await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": app["ownerid"]}):
            raise HTTPException(status_code=409, detail="Username exists")
        if app.get("hwid_lock") and lic.get("hwid") and lic.get("hwid") != hwid:
            raise HTTPException(status_code=403, detail="HWID mismatch for license")
        if app.get("hwid_lock") and not lic.get("hwid"):
            await update_license(key, ownerid=app["ownerid"], app_name=app_name, hwid=hwid)
        # create user with bcrypt
        from common.crypto import hash_password
        await get_mongo()["users"].insert_one({"username": username, "password_hash": hash_password(password), "app_name": app_name, "ownerid": app["ownerid"], "hwid": hwid, "license_key": key, "created_at": datetime.now(timezone.utc)})
        await update_license(key, ownerid=app["ownerid"], app_name=app_name, uses=lic.get("uses",0)+1)
        token = secrets.token_urlsafe(48)
        await create_session(app_name, app["ownerid"], app.get("id"), license_key=key, hwid=hwid, ip=request.client.host if request.client else "unknown", token=token)
        return {"success": True, "message": "Registered", "session_token": token}
    else:
        raise HTTPException(status_code=501, detail="Register requires Mongo")

@router.post("/{app_name}/login")
async def login(app_name: str, payload: dict, request: Request, x_owner_id: str | None = Header(None, alias="X-Owner-Id"), x_app_secret: str | None = Header(None, alias="X-App-Secret")):
    username = payload.get("username"); password = payload.get("pass") or payload.get("password"); hwid = payload.get("hwid"); ownerid = payload.get("ownerid") or x_owner_id
    if not all([username, password, hwid]): raise HTTPException(status_code=400, detail="username, pass, hwid required")
    app = await resolve_app(app_name, ownerid, x_app_secret)
    if settings.is_mongo:
        from api.mongo import get_mongo
        from common.crypto import verify_password
        user = await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": app["ownerid"]})
        if not user or not verify_password(password, user["password_hash"]): raise HTTPException(status_code=401, detail="Invalid username or password")
        if user.get("banned"): raise HTTPException(status_code=403, detail="User banned")
        if app.get("hwid_lock"):
            if not user.get("hwid"): await get_mongo()["users"].update_one({"_id": user["_id"]}, {"$set": {"hwid": hwid}})
            elif user.get("hwid") != hwid: raise HTTPException(status_code=403, detail="HWID mismatch")
        token = secrets.token_urlsafe(48)
        await create_session(app_name, app["ownerid"], app.get("id"), hwid=hwid, ip=request.client.host if request.client else "unknown", token=token)
        return {"success": True, "message": "Login successful", "session_token": token}
    else:
        raise HTTPException(status_code=501, detail="Login requires Mongo")
