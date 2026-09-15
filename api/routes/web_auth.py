"""
RAFF AUTH — Web Auth routes (Phase 2)
Handles website signup/signin with 4 security Qs + security_code, and Discord /connect linking.
Web is frontend only — this is backend that stores in Mongo clients collection.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional
from config import settings
from api.helpers import generate_ownerid, generate_secret
from api.mongo import get_mongo
from common.crypto import hash_password, verify_password
from common.webhook import log_auth, log_client, log_application, log_license, log_admin, _redact
import secrets, re
from datetime import datetime

try:
    from bson import ObjectId
except ImportError:
    ObjectId = None

def _sanitize(docs):
    """Convert ObjectId/datetime for JSON (shallow + handles list)"""
    import datetime as dt
    def _conv(v):
        if ObjectId and isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, dt.datetime):
            return v.isoformat()
        return v
    def _one(d):
        if d is None: return None
        nd = {}
        for k,v in d.items():
            if isinstance(v, dict):
                nd[k] = _one(v)
            elif isinstance(v, list):
                nd[k] = [_one(x) if isinstance(x, dict) else _conv(x) for x in v]
            else:
                nd[k] = _conv(v)
        return nd
    if isinstance(docs, list):
        return [_one(d) for d in docs]
    elif isinstance(docs, dict):
        return _one(docs)
    return docs

router = APIRouter(prefix="/api/web", tags=["web"])

# Security questions list (same as website)
SECURITY_QUESTIONS = [
  "What was your first pet's name?",
  "What city were you born in?",
  "What is your mother's maiden name?",
  "What was your childhood nickname?",
  "What is your favorite book?",
  "What street did you grow up on?",
  "What is your favorite movie?",
  "What was your first car?",
  "What elementary school did you attend?",
  "What is your favorite food?",
  "Who was your childhood hero?",
  "What is your favorite team?",
]

class SignupReq(BaseModel):
    email: str
    password: str
    questions: List[str]  # 4 questions
    answers: List[str]    # 4 answers
    security_code: str    # 6-char code for /connect

class SigninReq(BaseModel):
    email: str
    password: str

class ConnectReq(BaseModel):
    username: str  # email or username
    password: str
    security_code: str
    discord_id: str  # filled by bot

def _hash_answer(a: str) -> str:
    # simple hash for answers (lowercase trim)
    import hashlib
    return hashlib.sha256(a.strip().lower().encode()).hexdigest()

@router.post("/signup")
async def web_signup(payload: SignupReq):
    email = payload.email.strip().lower()
    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        raise HTTPException(status_code=400, detail="Invalid email")
    if len(payload.password) < 4 or len(payload.password) > 64:
        raise HTTPException(status_code=400, detail="Password 4-64 chars")
    if len(payload.questions) != 4 or len(payload.answers) != 4:
        raise HTTPException(status_code=400, detail="4 security questions/answers required")
    for q in payload.questions:
        if q not in SECURITY_QUESTIONS:
            raise HTTPException(status_code=400, detail=f"Invalid question: {q}")
    if len(set(payload.questions)) != 4:
        raise HTTPException(status_code=400, detail="Questions must be unique")
    if len(payload.security_code) < 4 or len(payload.security_code) > 16:
        raise HTTPException(status_code=400, detail="Security code 4-16 chars")
    if not re.match(r"^[A-Za-z0-9_-]+$", payload.security_code):
        raise HTTPException(status_code=400, detail="Security code alphanum _- only")

    m = get_mongo()
    if await m.clients.find_one({"email": email}):
        raise HTTPException(status_code=409, detail="Email already registered")

    ownerid = generate_ownerid()
    for _ in range(5):
        if not await m.clients.find_one({"ownerid": ownerid}):
            break
        ownerid = generate_ownerid()
    else:
        raise HTTPException(status_code=500, detail="Failed to generate ownerid")

    secret = generate_secret(64)
    # hash security code and answers
    sec_hash = hash_password(payload.security_code)
    qas = []
    for q, a in zip(payload.questions, payload.answers):
        if len(a.strip()) < 1:
            raise HTTPException(status_code=400, detail="Answer cannot be empty")
        qas.append({"q": q, "a_hash": _hash_answer(a)})

    doc = {
        # do not set discord_id for web users — sparse index will skip, and /connect will set it
        # explicitly omit discord_id field (not None) to respect sparse unique index
        "email": email,
        "ownerid": ownerid,
        "secret": secret,
        "version": "1.0",
        "plan_tier": "free",
        "premium": False,
        "limits": {"max_apps": 1, "max_keys_per_app": 30, "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": False, "audit": False}},
        "password_hash": hash_password(payload.password),
        "security_questions": qas,
        "security_code_hash": sec_hash,
        "created_at": datetime.now(timezone.utc),
        "via": "web",
    }
    # also generate web token for immediate login
    web_token = secrets.token_urlsafe(32)
    doc["web_token"] = web_token
    doc["web_token_exp"] = datetime.now(timezone.utc) + timedelta(days=7)
    try:
        await m.clients.insert_one(doc)
    except Exception as e:
        # Handle duplicate key errors gracefully (email, ownerid, discord_id null fix)
        err = str(e).lower()
        if "duplicate" in err or "e11000" in err:
            if "email" in err:
                raise HTTPException(status_code=409, detail="Email already registered")
            if "ownerid" in err:
                raise HTTPException(status_code=409, detail="OwnerID collision, please retry signup")
            if "discord_id" in err:
                # Should not happen with sparse index; try to repair by cleaning nulls and retry once
                try:
                    await m.clients.update_many({"discord_id": {"$type": "null"}}, {"$unset": {"discord_id": ""}})
                    # retry once without discord_id
                    doc.pop("discord_id", None)
                    await m.clients.insert_one(doc)
                except Exception as e2:
                    raise HTTPException(status_code=500, detail=f"Signup failed (discord_id index). Please contact support. {str(e2)[:80]}")
            else:
                raise HTTPException(status_code=409, detail="Duplicate entry, please try different email")
        # For any other DB error, show sanitized message
        print(f"[RAFF AUTH] Signup insert error: {e}")
        raise HTTPException(status_code=500, detail="Signup failed due to server error, please retry")
    # ensure default subscription
    from api.helpers import ensure_default_subscription
    try:
        await ensure_default_subscription(ownerid)
    except: pass

    try:
        await log_client("SignUp (Web)", ownerid, f"email {email} ownerid {ownerid} via web signup")
    except:
        pass
    return {"success": True, "message": "Signed up", "ownerid": ownerid, "email": email, "security_code": payload.security_code, "token": web_token}

@router.post("/signin")
async def web_signin(payload: SigninReq):
    email = payload.email.strip().lower()
    m = get_mongo()
    client = await m.clients.find_one({"email": email})
    if not client or not verify_password(payload.password, client.get("password_hash","")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    # generate simple JWT-like token (use secrets for now, frontend stores)
    token = secrets.token_urlsafe(32)
    # store token in clients for validation (or just return)
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"web_token": token, "web_token_exp": datetime.now(timezone.utc) + timedelta(days=7)}})
    try:
        await log_client("SignIn (Web)", client.get("discord_id") or client["ownerid"], f"email {email} via web signin discord_linked {bool(client.get('discord_id'))}")
    except:
        pass
    return {"success": True, "message": "Signed in", "token": token, "ownerid": client["ownerid"], "email": email, "discord_linked": bool(client.get("discord_id"))}

@router.post("/connect")
async def web_connect(payload: ConnectReq):
    # Called by Discord bot /connect username password security_code with discord_id
    username = payload.username.strip()
    # username can be email
    email = username.lower() if "@" in username else None
    m = get_mongo()
    query = {"email": email} if email else {"email": {"$regex": f"^{re.escape(username)}$", "$options": "i"}}
    # also try username field if we store it? For now only email
    client = await m.clients.find_one(query)
    if not client:
        # try by ownerid? No
        raise HTTPException(status_code=404, detail="Web account not found. Sign up on website first.")
    if not verify_password(payload.password, client.get("password_hash","")):
        raise HTTPException(status_code=401, detail="Invalid password")
    if not verify_password(payload.security_code, client.get("security_code_hash","")):
        raise HTTPException(status_code=401, detail="Invalid security code")
    if client.get("discord_id") and client["discord_id"] != payload.discord_id:
        raise HTTPException(status_code=409, detail=f"Already linked to <@{client['discord_id']}>")
    # Check if this discord_id is already taken by another client (unique sparse index protection)
    existing_discord = await m.clients.find_one({"discord_id": payload.discord_id})
    if existing_discord and existing_discord["_id"] != client["_id"]:
        raise HTTPException(status_code=409, detail=f"This Discord account is already linked to {existing_discord.get('email','another account')} (ownerid {existing_discord.get('ownerid')}). Use a different Discord or contact support.")
    # link
    try:
        await m.clients.update_one({"_id": client["_id"]}, {"$set": {"discord_id": payload.discord_id, "linked_at": datetime.now(timezone.utc)}})
        try:
            await log_client("Connect (Web)", payload.discord_id, f"linked {client['email']} ownerid {client['ownerid']} via web connect")
        except:
            pass
    except Exception as e:
        err = str(e).lower()
        if "duplicate" in err or "e11000" in err:
            raise HTTPException(status_code=409, detail="Discord already linked to another account (duplicate discord_id). If you previously used /register via bot, please use that account or contact support to merge.")
        raise HTTPException(status_code=500, detail="Linking failed due to server error")
    # also ensure the Discord client entry is consistent: if there was a prior discord-only client with same discord_id, merge?
    # For now just link
    return {"success": True, "message": f"Linked Discord <@{payload.discord_id}> to {client['email']} ownerid {client['ownerid']}"}

@router.get("/security-questions")
async def get_questions():
    return {"questions": SECURITY_QUESTIONS}

async def _get_client_by_token(token: str):
    if not token or token.strip() == "":
        raise HTTPException(status_code=401, detail="Missing token")
    m = get_mongo()
    # token can be "Bearer xxx"
    if token.startswith("Bearer "):
        token = token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired, sign in again")
    return client

async def _require_premium(client: dict):
    """Premium gate for Variables (reusable pattern) — tier-aware, owners bypass"""
    # Tier-aware: developer & enterprise are premium, free is not
    try:
        from api.helpers import get_tier_preset, is_owner_discord
        tier = (client.get("plan_tier") or ("developer" if client.get("premium") else "free")).lower()
        preset = get_tier_preset(tier)
        if preset.get("premium") or client.get("premium"):
            return
        # Check feature flag as well
        if client.get("limits", {}).get("features", {}).get("vars"):
            # free tier also has vars True per preset, but we gate webhooks/audit, not vars — keep vars open for free per current preset
            # For strict premium gating, require premium tier
            if preset["tier"] != "free":
                return
        # Owner bypass
        did = client.get("discord_id")
        if did and is_owner_discord(did):
            return
    except Exception:
        # Fallback to legacy premium check
        if client.get("premium"):
            return
        try:
            from api.helpers import is_owner_discord as _is_owner
            if client.get("discord_id") and _is_owner(client.get("discord_id")):
                return
        except:
            pass
    raise HTTPException(status_code=402, detail="Premium required — Variables is premium-only. Upgrade to Developer or Enterprise.")

def _parse_pagination(request: Request, default_size: int = 15):
    """Parse page/pageSize query params, default 15. Returns page, pageSize, skip."""
    try:
        page = int(request.query_params.get("page", "1"))
    except:
        page = 1
    # support pageSize, page_size, page_size alias, limit alias
    raw_size = request.query_params.get("pageSize") or request.query_params.get("page_size") or request.query_params.get("pageSize".lower()) or request.query_params.get("limit") or str(default_size)
    try:
        pageSize = int(raw_size)
    except:
        pageSize = default_size
    page = max(1, page)
    pageSize = max(1, min(100, pageSize))
    skip = (page - 1) * pageSize
    return page, pageSize, skip

@router.get("/me")
async def web_me(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    return {"success": True, "email": client.get("email"), "ownerid": client.get("ownerid"), "secret": client.get("secret"), "version": client.get("version","1.0"), "discord_id": client.get("discord_id"), "discord_linked": bool(client.get("discord_id")), "premium": client.get("premium", False)}

@router.get("/apps")
async def web_apps(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.helpers import list_apps_by_ownerid
    from api.mongo import get_mongo as _gm
    from config import settings as _settings
    if _settings.is_mongo:
        m = _gm()
        total = await m.applications.count_documents({"ownerid": client["ownerid"]})
        apps = await list_apps_by_ownerid(client["ownerid"], skip=skip, limit=pageSize)
        totalPages = (total + pageSize - 1) // pageSize if total else 1
    else:
        all_apps = await list_apps_by_ownerid(client["ownerid"])
        total = len(all_apps)
        totalPages = (total + pageSize - 1) // pageSize if total else 1
        apps = all_apps[skip: skip + pageSize]
    apps_out = [{"name": a["name"], "ownerid": a["ownerid"], "secret": a["secret"], "version": a["version"], "id": a["id"], "seller_key": a.get("seller_key",""), "hwid_lock": a.get("hwid_lock"), "enabled": a.get("enabled")} for a in apps]
    return {"success": True, "apps": apps_out, "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(apps_out)}

@router.post("/apps/create")
async def web_app_create(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    name = body.get("name")
    version = body.get("version","1.0")
    if not name or len(name)<2:
        raise HTTPException(status_code=400, detail="App name 2+ chars")
    if not re.match(r"^[A-Za-z0-9 _-]{2,64}$", name):
        raise HTTPException(status_code=400, detail="App name: 2-64 chars, letters, numbers, space, _ - only")
    from api.helpers import create_app, get_app
    from api.mongo import get_mongo as _gm2
    from config import settings as _settings2
    if _settings2.is_mongo:
        cnt = await _gm2().applications.count_documents({"ownerid": client["ownerid"]})
    else:
        from api.helpers import list_apps_by_ownerid as _la
        cnt = len(await _la(client["ownerid"]))
    if not client.get("premium") and cnt >= 1:
        raise HTTPException(status_code=403, detail="Free tier: 1 app limit. Upgrade to premium for unlimited apps.")
    if await get_app(name, client["ownerid"]):
        raise HTTPException(status_code=409, detail="App already exists")
    if await get_app(name, client["ownerid"]):
        raise HTTPException(status_code=409, detail="App already exists")
    app = await create_app(name, client["ownerid"], client.get("discord_id") or client["ownerid"], version)
    try:
        await log_application("App Create (Web)", client.get("discord_id") or client["ownerid"], name, f"ownerid `{client['ownerid']}` version `{version}` via web")
    except:
        pass
    return {"success": True, "app": app}

@router.post("/apps/version")
async def web_app_version_update(request: Request):
    """Task 6: Per-app version update — PATCH /apps/{app_id}/version equivalent (POST for convenience)"""
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name = body.get("app_name") or body.get("name") or body.get("app_id")
    version = body.get("version") or body.get("new_version")
    if not app_name or not version:
        raise HTTPException(status_code=400, detail="app_name and version required")
    version = str(version).strip()
    if not version or len(version) > 32:
        raise HTTPException(status_code=400, detail="version 1-32 chars")
    from api.helpers import update_app_version, get_app
    # Try resolve by name first, then by id
    app = await get_app(app_name, client["ownerid"])
    if not app and len(app_name) == 36:
        # try id lookup via mongo
        from api.mongo import get_mongo
        m = get_mongo()
        doc = await m.applications.find_one({"_id": app_name, "ownerid": client["ownerid"]})
        if doc:
            app_name = doc["name"]
            app = doc
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    ok, msg = await update_app_version(app_name if isinstance(app, dict) and "name" in app else app_name, client["ownerid"], version)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    try:
        from common.webhook import log_application
        await log_application("App Version Update (Web)", client.get("discord_id") or client["ownerid"], app_name, f"version -> {version} via per-app web")
    except:
        pass
    return {"success": True, "message": f"App {app_name} version updated to {version}", "version": version}

@router.patch("/apps/{app_id}/version")
async def web_app_version_patch(app_id: str, request: Request):
    """Task 6: PATCH /apps/{app_id}/version — per-app version update (spec)"""
    body = await request.json() if request.headers.get("content-type","").count("application/json") else {}
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    version = body.get("version") or body.get("new_version") or request.query_params.get("version")
    if not version:
        raise HTTPException(status_code=400, detail="version required")
    version = str(version).strip()
    if not version or len(version) > 32:
        raise HTTPException(status_code=400, detail="version 1-32 chars")
    from api.helpers import update_app_version, get_app
    # app_id may be name or uuid
    app = await get_app(app_id, client["ownerid"])
    if not app:
        from api.mongo import get_mongo
        m = get_mongo()
        doc = await m.applications.find_one({"_id": app_id, "ownerid": client["ownerid"]})
        if doc:
            app = doc
            app_id = doc["name"]
        else:
            # also try find by _id without owner filter for owner fallback?
            doc2 = await m.applications.find_one({"_id": app_id})
            if doc2 and doc2.get("ownerid") == client["ownerid"]:
                app = doc2
                app_id = doc2["name"]
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    # Determine app_name for helper
    app_name = app.get("name") if isinstance(app, dict) else app_id
    ok, msg = await update_app_version(app_name, client["ownerid"], version)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    try:
        from common.webhook import log_application
        await log_application("App Version PATCH (Web)", client.get("discord_id") or client["ownerid"], app_name, f"version -> {version} via PATCH")
    except:
        pass
    return {"success": True, "message": f"App {app_name} version updated to {version}", "version": version}

@router.get("/subs")
async def web_subs(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.helpers import list_subscriptions, ensure_default_subscription
    from api.mongo import get_mongo as _gm
    from config import settings as _settings
    await ensure_default_subscription(client["ownerid"])
    if _settings.is_mongo:
        m = _gm()
        total = await m.subscriptions.count_documents({"ownerid": client["ownerid"]})
        subs = await list_subscriptions(client["ownerid"], skip=skip, limit=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
    else:
        all_subs = await list_subscriptions(client["ownerid"])
        total = len(all_subs)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        subs = all_subs[skip: skip+pageSize]
    return {"success": True, "subs": subs, "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(subs)}

@router.post("/subs/create")
async def web_sub_create(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    name = body.get("name"); level = body.get("level",0)
    if not name: raise HTTPException(status_code=400, detail="name required")
    try:
        level=int(level)
    except: raise HTTPException(status_code=400, detail="level 0-9999")
    from api.helpers import create_subscription
    try:
        sub = await create_subscription(client["ownerid"], name, level, created_by=client.get("discord_id"))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    try:
        await log_admin("Sub Create (Web)", client.get("discord_id") or client["ownerid"], name, f"level {level} ownerid {client['ownerid']} via web")
    except:
        pass
    return {"success": True, "sub": sub}

@router.post("/keys/create")
async def web_keys_create(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name = body.get("app_name")
    amount = int(body.get("amount",1))
    subscription = body.get("subscription","default")
    # Task 2 — raw suffix mode: accept custom_suffix (raw), construct RAFF-{suffix}
    raw_suffix = body.get("custom_suffix")
    if raw_suffix is None:
        raw_suffix = body.get("custom_key") if body.get("custom_key") is not None else body.get("customKey")
    # Normalize to string; empty => no custom (generate random)
    custom_suffix = str(raw_suffix).strip() if raw_suffix is not None else ""
    # If legacy full key was sent (RAFF-XXXX...), strip prefix to get suffix for backward compat
    if custom_suffix and custom_suffix.upper().startswith("RAFF-"):
        custom_suffix = custom_suffix[5:].strip()
    custom_key = None  # will hold final full key RAFF-{suffix} if custom
    if custom_suffix:
        import re
        # Permissive raw-suffix validation: 1-32 chars A-Za-z0-9_-
        if not re.match(r"^[A-Za-z0-9_-]{1,32}$", custom_suffix):
            raise HTTPException(status_code=400, detail="Custom suffix must match ^[A-Za-z0-9_-]{1,32}$ (1-32 chars, letters, digits, '_' or '-', no spaces). Got: '{}'".format(custom_suffix[:32]))
        custom_key = f"RAFF-{custom_suffix}"
        # Check duplicate on full key
        from api.helpers import get_license
        existing_key = await get_license(custom_key)
        if existing_key:
            raise HTTPException(status_code=409, detail="Custom key already exists")
        amount = 1
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    from api.helpers import create_licenses, get_app, can_create_keys
    from api.mongo import get_mongo as _getm
    app = await get_app(app_name, client["ownerid"])
    if not app: raise HTTPException(status_code=404, detail="App not found")
    # Check limits: for web-only users without discord_id, use ownerid limits directly
    if client.get("discord_id"):
        ok, msg = await can_create_keys(client.get("discord_id"), app_name, amount)
        if not ok: raise HTTPException(status_code=403, detail=msg)
    else:
        # Web-only: check premium/limits via ownerid
        if not client.get("premium"):
            max_keys = client.get("limits", {}).get("max_keys_per_app", 50)
            if max_keys != 99999:
                m = _getm()
                existing = await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
                if existing + amount > max_keys:
                    raise HTTPException(status_code=403, detail=f"Limit: {max_keys} keys per app (currently {existing}). Upgrade to premium.")
    if custom_key:
        # Create single custom key via helper (inject custom key)
        from api.helpers import create_licenses
        # Temporarily create one, then replace key value
        keys = await create_licenses(app_name, client["ownerid"], 1, subscription=subscription, created_by_discord=client.get("discord_id"))
        # Update the generated key to custom_key
        from api.mongo import get_mongo
        from api.helpers import get_license as _get_lic
        gen_key = keys[0]["key"]
        # Update license doc to custom key
        m = get_mongo()
        await m.licenses.update_one({"key": gen_key, "ownerid": client["ownerid"], "app_name": app_name}, {"$set": {"key": custom_key}})
        keys[0]["key"] = custom_key
        try:
            # also update id? keep same
            pass
        except:
            pass
    else:
        keys = await create_licenses(app_name, client["ownerid"], amount, subscription=subscription, created_by_discord=client.get("discord_id"))
    # Task 1: handle expires_at override if provided (null/“0” => lifetime, ISO => specific date)
    if "expires_at" in body:
        from api.helpers import parse_expires_at, utcnow
        raw_exp = body.get("expires_at")
        try:
            exp_dt = parse_expires_at(raw_exp)
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))
        # Update all created keys to requested expiry
        try:
            from api.mongo import get_mongo as _gm2
            m2 = _gm2()
            for k in keys:
                # compute duration_days for convenience (days until expiry)
                dur = None
                if exp_dt is not None:
                    try:
                        delta = exp_dt - utcnow()
                        dur = max(0, int(delta.total_seconds() // 86400))
                    except: dur = None
                await m2.licenses.update_one({"key": k["key"]}, {"$set": {"expires_at": exp_dt, "duration_days": dur}})
                k["expires_at"] = exp_dt
                k["duration_days"] = dur
        except Exception:
            pass
    try:
        first_key = keys[0]["key"] if keys else None
        await log_license("Key Create (Web)", client.get("discord_id") or client["ownerid"], app_name, first_key, f"amount {amount} subscription {subscription} expires {body.get('expires_at')} via web")
    except:
        pass
    return {"success": True, "keys": _sanitize(keys)}

@router.get("/keys")
async def web_keys_list(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or request.headers.get("authorization") or ""
    # also try query param token
    if not token:
        token = request.query_params.get("token","")
    client = await _get_client_by_token(token)
    if not app_name:
        app_name = request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.helpers import list_licenses
    from api.mongo import get_mongo as _gm
    from config import settings as _settings
    if _settings.is_mongo:
        m = _gm()
        total = await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
        keys = await list_licenses(app_name, client["ownerid"], skip=skip, limit=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
    else:
        all_keys = await list_licenses(app_name, client["ownerid"], limit=0)
        total = len(all_keys)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        keys = all_keys[skip: skip+pageSize]
    # Use skip/limit with find().skip().limit() pattern and count_documents for total
    return {"success": True, "keys": keys, "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(keys)}

@router.post("/users/create")
async def web_users_create(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name = body.get("app_name")
    username = body.get("username")
    password = body.get("password")
    subscription = body.get("subscription","default")
    if not app_name or not username or not password: raise HTTPException(status_code=400, detail="app_name, username, password required")
    if "expires_at" not in body:
        raise HTTPException(status_code=422, detail="expires_at required (null or '0' for lifetime, or ISO-8601 datetime)")
    expires_at_raw = body.get("expires_at")
    from api.helpers import create_user
    try:
        user = await create_user(app_name, client["ownerid"], username, password, subscription=subscription, expires_at=expires_at_raw)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    try:
        await log_admin("User Create (Web)", client.get("discord_id") or client["ownerid"], app_name, f"user {username} sub {user.get('subscription')} level {user.get('level')} expires {user.get('expires_at')} via web")
    except:
        pass
    return {"success": True, "user": _sanitize(user)}

@router.get("/users")
async def web_users_list(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    if not token:
        token = request.query_params.get("token","")
    client = await _get_client_by_token(token)
    if not app_name:
        app_name = request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.helpers import list_users
    from api.mongo import get_mongo as _gm
    from config import settings as _settings
    if _settings.is_mongo:
        m = _gm()
        total = await m.users.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
        users = await list_users(app_name, client["ownerid"], skip=skip, limit=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
    else:
        all_users = await list_users(app_name, client["ownerid"], limit=0)
        total = len(all_users)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        users = all_users[skip: skip+pageSize]
    return {"success": True, "users": _sanitize(users), "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(users)}

@router.post("/vars/set")
async def web_vars_set(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    await _require_premium(client)
    app_name = body.get("app_name")
    var_id = body.get("var_id")
    value = body.get("value")
    authed = body.get("authed", False)
    if not app_name or not var_id or value is None: raise HTTPException(status_code=400, detail="app_name, var_id, value required")
    from api.helpers import set_variable
    await set_variable(app_name, client["ownerid"], var_id, value, authed)
    try:
        await log_admin("Var Set (Web)", client.get("discord_id") or client["ownerid"], app_name, f"var `{var_id}` authed {authed} via web")
    except:
        pass
    return {"success": True}

@router.post("/oauth-ensure")
async def web_oauth_ensure(request: Request):
    body = await request.json()
    email = body.get("email","").strip().lower()
    provider = body.get("provider","")
    provider_id = str(body.get("provider_id",""))
    name = body.get("name","")
    sec_code = body.get("security_code") or f"OAUTH-{provider}-{provider_id[:4]}".upper()[:12]
    if not email or not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        raise HTTPException(status_code=400, detail="Invalid email")
    m = get_mongo()
    existing = await m.clients.find_one({"email": email})
    if existing:
        return {"success": True, "message": "Already exists", "ownerid": existing["ownerid"]}
    # create new client for OAuth user with dummy security Qs
    ownerid = generate_ownerid()
    for _ in range(5):
        if not await m.clients.find_one({"ownerid": ownerid}):
            break
        ownerid = generate_ownerid()
    secret = generate_secret(64)
    # create default Qs for OAuth (user can change later in dashboard)
    qas = [{"q": SECURITY_QUESTIONS[0], "a_hash": _hash_answer("oauth")}] * 4
    doc = {
        "email": email,
        "ownerid": ownerid,
        "secret": secret,
        "version": "1.0",
        "premium": False,
        "limits": {"max_apps": 1, "max_keys_per_app": 50, "features": {"vars": True}},
        "password_hash": hash_password(secrets.token_urlsafe(16)),  # random, OAuth will use provider
        "security_questions": qas,
        "security_code_hash": hash_password(sec_code),
        "oauth_provider": provider,
        "oauth_id": provider_id,
        "oauth_name": name,
        "created_at": datetime.now(timezone.utc),
        "via": f"oauth_{provider}",
    }
    try:
        await m.clients.insert_one(doc)
    except Exception as e:
        err = str(e).lower()
        if "duplicate" in err or "e11000" in err:
            if "email" in err:
                return {"success": True, "message": "Already exists", "ownerid": (await m.clients.find_one({"email": email}))["ownerid"]}
            raise HTTPException(status_code=409, detail="Account already exists or duplicate ownerid, retry")
        raise HTTPException(status_code=500, detail="OAuth creation failed")
    from api.helpers import ensure_default_subscription
    try: await ensure_default_subscription(ownerid)
    except: pass
    try:
        await log_client("OAuth SignUp (Web)", ownerid, f"email {email} provider {provider} via oauth_{provider} ownerid {ownerid}")
    except:
        pass
    return {"success": True, "message": "OAuth user created", "ownerid": ownerid, "security_code": sec_code}

@router.post("/disconnect")
async def web_disconnect(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not client.get("discord_id"):
        raise HTTPException(status_code=400, detail="Not linked to Discord")
    # Thin wrapper -> shared function (Bug 3)
    from api.helpers import unlink_discord_account
    ok, msg = await unlink_discord_account(client.get("discord_id"), initiated_by="web")
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"success": True, "message": msg}

@router.post("/apps/delete")
async def web_app_delete(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    name = body.get("name") or body.get("app_name")
    if not name: raise HTTPException(status_code=400, detail="name required")
    from api.helpers import delete_app
    ok = await delete_app(name, client["ownerid"])
    if not ok: raise HTTPException(status_code=404, detail="App not found")
    try:
        await log_application("App Delete (Web)", client.get("discord_id") or client["ownerid"], name, f"deleted via web ownerid {client['ownerid']}")
    except:
        pass
    return {"success": True, "message": f"App {name} deleted"}

@router.post("/apps/regen")
async def web_app_regen(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    name = body.get("name") or body.get("app_name")
    what = body.get("what", "secret")
    if not name: raise HTTPException(status_code=400, detail="name required")
    from api.helpers import get_app, generate_secret, generate_seller_key
    from api.mongo import get_mongo
    app = await get_app(name, client["ownerid"])
    if not app: raise HTTPException(status_code=404, detail="App not found")
    upd = {}
    if what in ("secret","both"): upd["secret"] = generate_secret(64)
    if what in ("seller_key","both"): upd["seller_key"] = generate_seller_key()
    if not upd: raise HTTPException(status_code=400, detail="what must be secret|seller_key|both")
    await get_mongo()["applications"].update_one({"name": name, "ownerid": client["ownerid"]}, {"$set": upd})
    app2 = await get_app(name, client["ownerid"])
    try:
        await log_application("App Regen Secret (Web)", client.get("discord_id") or client["ownerid"], name, f"{what} regenerated via web ownerid {client['ownerid']}")
    except:
        pass
    return {"success": True, "app": app2}

@router.get("/apps/info")
async def web_app_info(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not app_name: app_name = request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    from api.helpers import get_app
    app = await get_app(app_name, client["ownerid"])
    if not app: raise HTTPException(status_code=404, detail="App not found")
    return {"success": True, "app": app}

@router.post("/subs/delete")
async def web_sub_delete(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    name = body.get("name")
    if not name: raise HTTPException(status_code=400, detail="name required")
    if name.strip().lower()=="default": raise HTTPException(status_code=400, detail="Cannot delete default")
    from api.helpers import delete_subscription
    try:
        ok = await delete_subscription(client["ownerid"], name.strip())
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    if not ok: raise HTTPException(status_code=404, detail="Subscription not found")
    try:
        await log_admin("Sub Delete (Web)", client.get("discord_id") or client["ownerid"], name, f"deleted via web ownerid {client['ownerid']}")
    except:
        pass
    return {"success": True, "message": f"Subscription {name} deleted"}

@router.post("/keys/ban")
async def web_key_ban(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    app_name = body.get("app_name")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, update_license
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    # optionally verify app_name matches
    await update_license(key, status="banned")
    try:
        await log_license("Key Ban (Web)", client.get("discord_id") or client["ownerid"], app_name or lic.get("app_name",""), key, "banned via web")
    except:
        pass
    return {"success": True, "message": f"Key {key[:12]}... banned"}

@router.post("/keys/unban")
async def web_key_unban(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, update_license
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    await update_license(key, status="active")
    try:
        await log_license("Key Unban (Web)", client.get("discord_id") or client["ownerid"], lic.get("app_name",""), key, "unbanned via web")
    except:
        pass
    return {"success": True, "message": f"Key unbanned"}

@router.post("/keys/pause")
async def web_key_pause(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, update_license
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    await update_license(key, status="paused")
    try:
        await log_license("Key Pause (Web)", client.get("discord_id") or client["ownerid"], lic.get("app_name",""), key, "paused via web")
    except:
        pass
    return {"success": True, "message": f"Key paused"}

@router.post("/keys/delete")
async def web_key_delete(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, delete_license
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    await delete_license(key, ownerid=client["ownerid"], app_name=lic.get("app_name"))
    try:
        await log_license("Key Delete (Web)", client.get("discord_id") or client["ownerid"], lic.get("app_name",""), key, "deleted via web")
    except:
        pass
    return {"success": True, "message": f"Key deleted"}

@router.post("/keys/reset-hwid")
async def web_key_reset(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, update_license
    from api.mongo import get_mongo
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    await update_license(key, hwid=None)
    await get_mongo()["users"].update_many({"license_key": key}, {"$set": {"hwid": None}})
    try:
        await log_license("Key Reset HWID (Web)", client.get("discord_id") or client["ownerid"], lic.get("app_name",""), key, "HWID reset via web")
    except:
        pass
    return {"success": True, "message": f"HWID reset for {key[:12]}..."}

@router.post("/keys/edit")
async def web_key_edit(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, update_license, get_subscription
    lic = await get_license(key)
    if not lic or lic.get("ownerid")!=client["ownerid"]: raise HTTPException(status_code=404, detail="Key not found")
    upd={}
    if body.get("note") is not None: upd["note"]=body.get("note")
    if body.get("subscription"):
        sub=await get_subscription(client["ownerid"], body.get("subscription").strip())
        if not sub: raise HTTPException(status_code=404, detail="Subscription not found")
        upd["subscription"]=sub["name"]; upd["subscription_id"]=sub["id"]; upd["level"]=sub["level"]
    elif body.get("level") is not None:
        lvl=int(body.get("level")); 
        if not 0 <= lvl <= 9999: raise HTTPException(status_code=400, detail="level 0-9999")
        upd["level"]=lvl
    if body.get("extend_days") is not None:
        from datetime import datetime, timezone, timedelta
        ext=int(body.get("extend_days"))
        if ext==0: upd["expires_at"]=None; upd["duration_days"]=None
        else:
            base=lic.get("expires_at")
            if base and base.tzinfo is None: base=base.replace(tzinfo=timezone.utc)
            base=base or datetime.now(timezone.utc)
            upd["expires_at"]=base+timedelta(days=ext); upd["duration_days"]=ext
    if not upd: raise HTTPException(status_code=400, detail="Nothing to update")
    await update_license(key, **upd)
    try:
        await log_license("Key Edit (Web)", client.get("discord_id") or client["ownerid"], lic.get("app_name",""), key, f"updated {list(upd.keys())} via web")
    except:
        pass
    return {"success": True, "message": f"Key updated {list(upd.keys())}"}

@router.post("/users/delete")
async def web_user_delete(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); username=body.get("username")
    if not app_name or not username: raise HTTPException(status_code=400, detail="app_name and username required")
    from api.helpers import delete_user
    ok=await delete_user(app_name, client["ownerid"], username)
    if not ok: raise HTTPException(status_code=404, detail="User not found")
    try:
        await log_admin("User Delete (Web)", client.get("discord_id") or client["ownerid"], app_name, f"user {username} deleted via web")
    except:
        pass
    return {"success": True, "message": f"User {username} deleted"}

@router.post("/users/ban")
async def web_user_ban(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); username=body.get("username")
    if not app_name or not username: raise HTTPException(status_code=400, detail="app_name and username required")
    from api.helpers import get_user, update_user
    u=await get_user(app_name, client["ownerid"], username)
    if not u: raise HTTPException(status_code=404, detail="User not found")
    await update_user(app_name, client["ownerid"], username, banned=True)
    try:
        await log_admin("User Ban (Web)", client.get("discord_id") or client["ownerid"], app_name, f"user {username} banned via web")
    except:
        pass
    return {"success": True, "message": f"User {username} banned"}

@router.post("/users/unban")
async def web_user_unban(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); username=body.get("username")
    if not app_name or not username: raise HTTPException(status_code=400, detail="app_name and username required")
    from api.helpers import get_user, update_user
    u=await get_user(app_name, client["ownerid"], username)
    if not u: raise HTTPException(status_code=404, detail="User not found")
    await update_user(app_name, client["ownerid"], username, banned=False)
    try:
        await log_admin("User Unban (Web)", client.get("discord_id") or client["ownerid"], app_name, f"user {username} unbanned via web")
    except:
        pass
    return {"success": True, "message": f"User {username} unbanned"}

@router.post("/users/reset-hwid")
async def web_user_reset(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); username=body.get("username")
    if not app_name or not username: raise HTTPException(status_code=400, detail="app_name and username required")
    from api.helpers import get_user, update_user
    u=await get_user(app_name, client["ownerid"], username)
    if not u: raise HTTPException(status_code=404, detail="User not found")
    await update_user(app_name, client["ownerid"], username, hwid=None)
    try:
        await log_admin("User Reset HWID (Web)", client.get("discord_id") or client["ownerid"], app_name, f"HWID reset for user {username} via web")
    except:
        pass
    return {"success": True, "message": f"HWID reset for {username}"}

@router.post("/users/edit")
async def web_user_edit(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); username=body.get("username")
    if not app_name or not username: raise HTTPException(status_code=400, detail="app_name and username required")
    from api.helpers import get_user, update_user, get_subscription
    from common.crypto import hash_password
    u=await get_user(app_name, client["ownerid"], username)
    if not u: raise HTTPException(status_code=404, detail="User not found")
    upd={}
    if body.get("new_password"):
        pwd=body.get("new_password")
        if len(pwd)<1 or len(pwd)>64: raise HTTPException(status_code=400, detail="password 1-64")
        upd["password_hash"]=hash_password(pwd)
    if body.get("subscription"):
        sub=await get_subscription(client["ownerid"], body.get("subscription").strip())
        if not sub: raise HTTPException(status_code=404, detail="Subscription not found")
        upd["subscription"]=sub["name"]; upd["subscription_id"]=sub["id"]; upd["level"]=sub["level"]
    if not upd: raise HTTPException(status_code=400, detail="Nothing to update")
    await update_user(app_name, client["ownerid"], username, **upd)
    try:
        await log_admin("User Edit (Web)", client.get("discord_id") or client["ownerid"], app_name, f"user {username} updated {list(upd.keys())} via web")
    except:
        pass
    return {"success": True, "message": f"User {username} updated {list(upd.keys())}"}

@router.get("/vars")
async def web_vars_list(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    await _require_premium(client)
    if not app_name: app_name=request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.helpers import list_variables
    from api.mongo import get_mongo as _gm
    from config import settings as _settings
    if _settings.is_mongo:
        m = _gm()
        total = await m.variables.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
        vars_ = await list_variables(app_name, client["ownerid"], skip=skip, limit=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
    else:
        all_vars = await list_variables(app_name, client["ownerid"])
        total = len(all_vars)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        vars_ = all_vars[skip: skip+pageSize]
    return {"success": True, "vars": _sanitize(vars_), "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(vars_)}

@router.post("/vars/delete")
async def web_vars_delete(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    await _require_premium(client)
    app_name=body.get("app_name"); var_id=body.get("var_id")
    if not app_name or not var_id: raise HTTPException(status_code=400, detail="app_name and var_id required")
    from api.mongo import get_mongo
    res=await get_mongo()["variables"].delete_one({"app_name": app_name, "ownerid": client["ownerid"], "var_id": var_id})
    if not res.deleted_count: raise HTTPException(status_code=404, detail="Var not found")
    try:
        await log_admin("Var Delete (Web)", client.get("discord_id") or client["ownerid"], app_name, f"var `{var_id}` deleted via web")
    except:
        pass
    return {"success": True, "message": f"Var {var_id} deleted"}

@router.get("/blacklists")
async def web_blacklist_list(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not app_name: app_name=request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.mongo import get_mongo
    from config import settings as _settings
    if _settings.is_mongo:
        m = get_mongo()
        total = await m.blacklists.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
        cur=m.blacklists.find({"app_name": app_name, "ownerid": client["ownerid"]}).sort("created_at", -1).skip(skip).limit(pageSize)
        docs=await cur.to_list(length=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
    else:
        from api.helpers import list_blacklists
        all_docs = await list_blacklists(app_name, client["ownerid"])
        total = len(all_docs)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        docs = all_docs[skip: skip+pageSize]
    return {"success": True, "blacklists": _sanitize(docs), "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(docs)}

@router.post("/blacklist/add")
async def web_blacklist_add(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); hwid=body.get("hwid"); ip=body.get("ip")
    if not app_name or (not hwid and not ip): raise HTTPException(status_code=400, detail="app_name and hwid or ip required")
    from api.helpers import get_app
    app=await get_app(app_name, client["ownerid"])
    if not app: raise HTTPException(status_code=404, detail="App not found")
    from api.mongo import get_mongo
    await get_mongo()["blacklists"].insert_one({"app_name": app_name, "ownerid": client["ownerid"], "hwid": hwid, "ip": ip, "reason": body.get("reason"), "created_at": datetime.now(timezone.utc)})
    try:
        await log_admin("Blacklist Add (Web)", client.get("discord_id") or client["ownerid"], app_name, f"hwid {_redact(hwid)} ip {_redact(ip)} via web")
    except:
        pass
    return {"success": True, "message": "Blacklisted"}

@router.post("/blacklist/remove")
async def web_blacklist_remove(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    app_name=body.get("app_name"); hwid=body.get("hwid"); ip=body.get("ip")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    from api.mongo import get_mongo
    filt={"app_name": app_name, "ownerid": client["ownerid"]}
    if hwid: filt["hwid"]=hwid
    if ip: filt["ip"]=ip
    if not hwid and not ip: raise HTTPException(status_code=400, detail="hwid or ip required")
    res=await get_mongo()["blacklists"].delete_one(filt)
    if not res.deleted_count: raise HTTPException(status_code=404, detail="Entry not found")
    try:
        await log_admin("Blacklist Remove (Web)", client.get("discord_id") or client["ownerid"], app_name, f"hwid {_redact(hwid)} ip {_redact(ip)} removed via web")
    except:
        pass
    return {"success": True, "message": "Removed"}

@router.get("/sessions")
async def web_sessions(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not app_name: app_name=request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    page, pageSize, skip = _parse_pagination(request, 15)
    from api.mongo import get_mongo
    from config import settings as _settings
    if _settings.is_mongo:
        m = get_mongo()
        total = await m.sessions.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
        cur=m.sessions.find({"app_name": app_name, "ownerid": client["ownerid"]}).sort("created_at", -1).skip(skip).limit(pageSize)
        docs=await cur.to_list(length=pageSize)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        for d in docs: d["token"]=d.get("token","")[:16]+"..." if d.get("token") else ""
        return {"success": True, "sessions": _sanitize(docs), "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(docs)}
    else:
        from api.helpers import list_sessions_paginated
        all_docs = await list_sessions_paginated(app_name, client["ownerid"], limit=0)
        total = len(all_docs)
        totalPages = (total + pageSize - 1)//pageSize if total else 1
        docs = all_docs[skip: skip+pageSize]
        return {"success": True, "sessions": _sanitize(docs), "total": total, "totalPages": totalPages, "page": page, "pageSize": pageSize, "count": len(docs)}

@router.get("/app-stats")
async def web_app_stats(request: Request, app_name: str = ""):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not app_name: app_name=request.query_params.get("app_name","")
    if not app_name: raise HTTPException(status_code=400, detail="app_name required")
    from api.helpers import get_app
    app=await get_app(app_name, client["ownerid"])
    if not app: raise HTTPException(status_code=404, detail="App not found")
    m=get_mongo()
    total=await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
    active=await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"], "status": "active"})
    banned=await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"], "status": "banned"})
    paused=await m.licenses.count_documents({"app_name": app_name, "ownerid": client["ownerid"], "status": "paused"})
    sessions=await m.sessions.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
    vars_c=await m.variables.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
    users=await m.users.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
    black=await m.blacklists.count_documents({"app_name": app_name, "ownerid": client["ownerid"]})
    return {"success": True, "stats": {"total": total, "active": active, "banned": banned, "paused": paused, "sessions": sessions, "vars": vars_c, "users": users, "blacklists": black, "app": app}}

@router.post("/client/update")
async def web_client_update(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    what = body.get("what") # id | secret | version
    value = body.get("value")
    # For web users without discord_id, handle directly via ownerid/_id to avoid discord lookup failure
    is_web_only = not client.get("discord_id")
    if what=="id":
        new_id = value.strip().upper() if value else ""
        if is_web_only:
            # Direct handling for web-only: validate and update via ownerid
            import re
            from api.mongo import get_mongo
            if len(new_id) != 10 or not re.match(r"^[A-Za-z0-9]{10}$", new_id):
                raise HTTPException(status_code=400, detail="client id must be exactly 10 alphanumeric chars")
            m = get_mongo()
            if await m.clients.find_one({"ownerid": new_id}):
                raise HTTPException(status_code=400, detail="client id already taken")
            old_owner = client["ownerid"]
            await m.clients.update_one({"_id": client["_id"]}, {"$set": {"ownerid": new_id}})
            # Cascade
            await m.applications.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            await m.licenses.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            await m.sessions.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            await m.variables.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            await m.blacklists.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            await m.subscriptions.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            try: await m.users.update_many({"ownerid": old_owner}, {"$set": {"ownerid": new_id}})
            except: pass
            try:
                await log_client("Update ID (Web)", client.get("discord_id") or old_owner, f"changed {old_owner} -> {new_id} via web")
            except:
                pass
            return {"success": True, "message": f"Updated to {new_id}", "ownerid": new_id}
        else:
            from api.helpers import update_client_id
            ok,msg=await update_client_id(client["discord_id"], new_id)
            if not ok: raise HTTPException(status_code=400, detail=msg)
            try:
                await log_client("Update ID (Web)", client["discord_id"], f"changed to {msg} via web")
            except:
                pass
            return {"success": True, "message": f"Updated to {msg}", "ownerid": msg}
    elif what=="secret":
        new_secret = value.strip() if value and value.strip() else None
        if is_web_only:
            from api.helpers import generate_secret
            from api.mongo import get_mongo
            import re
            if new_secret is None:
                new_secret = generate_secret(64)
            if len(new_secret) != 64 or not re.match(r"^[a-fA-F0-9]{64}$", new_secret):
                raise HTTPException(status_code=400, detail="secret must be 64 hex chars")
            m = get_mongo()
            await m.clients.update_one({"_id": client["_id"]}, {"$set": {"secret": new_secret}})
            await m.applications.update_many({"ownerid": client["ownerid"]}, {"$set": {"secret": new_secret}})
            try:
                await log_client("Update Secret (Web)", client["ownerid"], f"secret updated via web secret {_redact(new_secret)}")
            except:
                pass
            return {"success": True, "message": "Secret updated", "secret": new_secret}
        else:
            from api.helpers import update_client_secret
            ok,msg=await update_client_secret(client["discord_id"], new_secret)
            if not ok: raise HTTPException(status_code=400, detail=msg)
            try:
                await log_client("Update Secret (Web)", client["discord_id"], f"secret updated via web secret {_redact(msg)}")
            except:
                pass
            return {"success": True, "message": "Secret updated", "secret": msg}
    elif what=="version":
        new_ver = value.strip() if value else ""
        if is_web_only:
            from api.mongo import get_mongo
            if not new_ver or len(new_ver) > 32:
                raise HTTPException(status_code=400, detail="version 1-32 chars")
            m = get_mongo()
            await m.clients.update_one({"_id": client["_id"]}, {"$set": {"version": new_ver}})
            # Task 6: don't cascade to applications — per-app version independent, deprecated account-level version kept for compat only
            try:
                await log_client("Update Version (Web) (deprecated account-only)", client["ownerid"], f"version {new_ver} via web (account only, no cascade)")
            except:
                pass
            return {"success": True, "message": f"Version {new_ver} (account only, per-app independent)"}
        else:
            from api.helpers import update_client_version
            ok,msg=await update_client_version(client["discord_id"], new_ver)
            if not ok: raise HTTPException(status_code=400, detail=msg)
            try:
                await log_client("Update Version (Web)", client["discord_id"], f"version {msg} via web")
            except:
                pass
            return {"success": True, "message": f"Version {msg}"}
    else:
        raise HTTPException(status_code=400, detail="what must be id|secret|version")

@router.delete("/account")
@router.post("/account/delete")
async def web_account_delete(request: Request):
    """Task 7: Account deletion — requires password + security_code, hard-delete cascade"""
    # Support both DELETE and POST for frontend convenience
    try:
        body = await request.json()
    except:
        body = {}
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    password = body.get("password") or body.get("password_hash")
    security_code = body.get("security_code") or body.get("securityCode") or body.get("security_code_plain")
    # Also check query params? No, require body
    if not password or not security_code:
        raise HTTPException(status_code=400, detail="password and security_code required")
    from common.crypto import verify_password
    # Generic error — don't indicate which field was wrong
    pw_ok = False
    sec_ok = False
    try:
        pw_ok = verify_password(password, client.get("password_hash","") or client.get("passwordHash","") or "")
    except: pw_ok = False
    try:
        sec_ok = verify_password(security_code, client.get("security_code_hash","") or client.get("securityCodeHash","") or "")
        # Fallback: check plain if hash missing (legacy)
        if not sec_ok and client.get("security_code_plain"):
            sec_ok = (security_code == client.get("security_code_plain"))
    except: sec_ok = False
    if not (pw_ok and sec_ok):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    ownerid = client["ownerid"]
    # Hard-delete cascade — reuse helpers, best-effort transaction
    from api.helpers import list_apps_by_ownerid, delete_app
    from api.mongo import get_mongo
    from datetime import datetime, timezone
    m = get_mongo()
    # Log intent before deletion (audit)
    try:
        from common.webhook import log_admin, log_client, log_owner
        await log_owner("Account Delete Initiated", str(client.get("discord_id") or ownerid), ownerid, f"email {client.get('email')} ownerid {ownerid} requested hard-delete (password+security_code verified)")
    except: pass
    # Capture email for log after deletion
    email = client.get("email","unknown")
    discord_id = client.get("discord_id")
    # Delete apps via helper (which cascades licenses, sessions, variables, blacklists)
    try:
        apps = await list_apps_by_ownerid(ownerid)
        for a in apps:
            try:
                await delete_app(a["name"], ownerid)
            except: pass
            # Ensure users for app also removed (delete_app may miss users)
            try: await m.users.delete_many({"app_name": a["name"], "ownerid": ownerid})
            except: pass
    except Exception as e:
        print(f"[Account Delete] app cascade error: {e}")
    # Delete remaining owner-scoped collections
    for col in ["licenses", "users", "sessions", "variables", "blacklists", "subscriptions"]:
        try: await m[col].delete_many({"ownerid": ownerid})
        except: pass
    # Also clean auxiliary collections if they exist
    for col in ["user_vars", "logs"]:
        try: await m[col].delete_many({"ownerid": ownerid})
        except: pass
    # Delete client itself (hard-delete)
    try:
        await m.clients.delete_one({"_id": client["_id"]})
        # Also try by ownerid as fallback
        await m.clients.delete_many({"ownerid": ownerid})
    except: pass
    # Log completion (after deletion, use ownerid string)
    try:
        from common.webhook import log_owner
        await log_owner("Account Deleted", str(discord_id or ownerid), ownerid, f"email {email} ownerid {ownerid} hard-deleted at {datetime.now(timezone.utc).isoformat()} — cascade: apps, licenses, users, subs, sessions, blacklists")
        print(f"[RAFF AUTH] Account hard-deleted ownerid {ownerid} email {email}")
    except: pass
    return {"success": True, "message": "Account deleted — all apps, keys, users, subscriptions, sessions, and blacklist entries have been hard-deleted."}

@router.get("/stats")
async def web_stats(request: Request):
    # Overview: per-user stats (their apps/keys/users/subs) — not global totals
    # If Authorization token present, scope to that ownerid; otherwise fallback to global (for admin)
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    # Try per-user when token valid
    if token:
        try:
            client = await _get_client_by_token(token)
            ownerid = client.get("ownerid")
            if ownerid:
                m = get_mongo()
                apps = await m.applications.count_documents({"ownerid": ownerid})
                keys = await m.licenses.count_documents({"ownerid": ownerid})
                users = await m.users.count_documents({"ownerid": ownerid})
                subs = await m.subscriptions.count_documents({"ownerid": ownerid})
                # Also include sessions/vars/blacklists for richer overview
                sessions = await m.sessions.count_documents({"ownerid": ownerid})
                vars_c = await m.variables.count_documents({"ownerid": ownerid})
                black = await m.blacklists.count_documents({"ownerid": ownerid})
                return {"apps": apps, "keys": keys, "users": users, "subs": subs, "sessions": sessions, "vars": vars_c, "blacklists": black, "ownerid": ownerid, "scoped": True}
        except Exception:
            pass
    # Fallback global (for unauthenticated or admin view) — kept for backward compat
    m = get_mongo()
    apps = await m.applications.count_documents({})
    keys = await m.licenses.count_documents({})
    users = await m.users.count_documents({})
    subs = await m.subscriptions.count_documents({})
    clients = await m.clients.count_documents({})
    return {"apps": apps, "keys": keys, "users": users, "subs": subs, "clients": clients, "scoped": False}

# ---------- Admin panel ----------
class AdminToggleReq(BaseModel):
    ownerid: str
    is_admin: bool | None = None
    enabled: bool | None = None
    admin: bool | None = None

    def resolve_admin(self) -> bool:
        # prefer is_admin, fallback to enabled/admin
        if self.is_admin is not None:
            return bool(self.is_admin)
        if self.enabled is not None:
            return bool(self.enabled)
        if self.admin is not None:
            return bool(self.admin)
        raise ValueError("is_admin/enabled required")

async def _require_admin_by_token(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    # check admin flag or owner
    from api.helpers import is_client_admin_doc
    from config import settings as _s
    is_owner = False
    try:
        from api.helpers import is_owner_discord
        if client.get("discord_id") and is_owner_discord(client.get("discord_id")):
            is_owner = True
    except: pass
    is_admin = is_owner or await is_client_admin_doc(client)
    # fallback check both fields
    if not is_admin:
        is_admin = bool(client.get("is_admin") or client.get("admin"))
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    return client

async def _require_owner_by_token(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    from api.helpers import is_owner_discord
    did = client.get("discord_id") or ""
    if not did or not is_owner_discord(did):
        raise HTTPException(status_code=403, detail="Owner only — link Discord and use owner account")
    return client

@router.get("/admin/check")
async def admin_check(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    if not token or token.strip()=="":
        return {"is_admin": False, "is_owner": False}
    try:
        client = await _get_client_by_token(token)
    except HTTPException:
        return {"is_admin": False, "is_owner": False}
    from api.helpers import is_owner_discord, is_client_admin_doc
    is_owner = bool(client.get("discord_id") and is_owner_discord(client.get("discord_id")))
    is_admin = is_owner or await is_client_admin_doc(client) or bool(client.get("is_admin") or client.get("admin"))
    return {"is_admin": bool(is_admin), "is_owner": bool(is_owner), "ownerid": client.get("ownerid"), "email": client.get("email"), "discord_id": client.get("discord_id")}

@router.post("/admin/toggle")
async def admin_toggle(payload: AdminToggleReq, request: Request):
    actor = await _require_owner_by_token(request)
    try:
        want = payload.resolve_admin()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    from api.helpers import set_client_admin
    ok, msg = await set_client_admin(payload.ownerid.strip(), want)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    try:
        from common.webhook import log_owner
        await log_owner("Admin Toggle (Web)", str(actor.get("discord_id") or actor.get("ownerid")), payload.ownerid.strip(), f"is_admin -> {want} (via /admin/toggle)")
    except: pass
    return {"success": True, "message": msg, "ownerid": payload.ownerid.strip(), "is_admin": want}

@router.post("/admin-access")
async def admin_access(payload: AdminToggleReq, request: Request):
    # alias owner-only, supports both ownerid and is_admin fields, also accepts is_admin bool or enabled
    await _require_owner_by_token(request)
    try:
        want = payload.resolve_admin()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    from api.helpers import set_client_admin
    ok, msg = await set_client_admin(payload.ownerid.strip(), want)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    # log via webhook owner
    try:
        from common.webhook import log_owner
        import asyncio
        # get requester for log
        token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
        if token.startswith("Bearer "): token=token[7:]
        from api.mongo import get_mongo
        m=get_mongo()
        req_client=await m.clients.find_one({"web_token": token})
        owner_did = req_client.get("discord_id") if req_client else "web"
        await log_owner("Admin Access Toggle", str(owner_did), payload.ownerid.strip(), f"is_admin -> {want}")
    except: pass
    return {"success": True, "message": msg, "ownerid": payload.ownerid.strip(), "is_admin": want}

@router.get("/admin/clients")
async def admin_clients(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.clients.find({}).sort("created_at", -1).to_list(length=200)
    # sanitize but keep needed fields
    out=[]
    for c in docs:
        out.append({
            "email": c.get("email"),
            "ownerid": c.get("ownerid"),
            "discord_id": c.get("discord_id"),
            "premium": c.get("premium", False),
            "is_admin": bool(c.get("is_admin") or c.get("admin")),
            "version": c.get("version","1.0"),
            "created_at": c.get("created_at").isoformat() if c.get("created_at") else None,
            "linked_at": c.get("linked_at").isoformat() if c.get("linked_at") else None,
            "limits": c.get("limits"),
            "admin": bool(c.get("is_admin") or c.get("admin")),
        })
    return {"success": True, "clients": _sanitize(out)}

@router.get("/admin/stats")
async def admin_stats(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    clients = await m.clients.count_documents({})
    apps = await m.applications.count_documents({})
    keys = await m.licenses.count_documents({})
    users = await m.users.count_documents({})
    subs = await m.subscriptions.count_documents({})
    sessions = await m.sessions.count_documents({})
    variables = await m.variables.count_documents({})
    blacklists = await m.blacklists.count_documents({})
    premium_clients = await m.clients.count_documents({"premium": True})
    admin_clients = await m.clients.count_documents({"$or": [{"is_admin": True}, {"admin": True}]})
    return {"success": True, "stats": {"clients": clients, "apps": apps, "keys": keys, "users": users, "subs": subs, "sessions": sessions, "variables": variables, "blacklists": blacklists, "premium_clients": premium_clients, "admin_clients": admin_clients}}

@router.get("/admin/apps")
async def admin_apps(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.applications.find({}).sort("created_at", -1).to_list(length=200)
    return {"success": True, "apps": _sanitize(docs)}

@router.get("/admin/licenses")
async def admin_licenses(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.licenses.find({}).sort("created_at", -1).to_list(length=200)
    # sanitize tokens? show full for admin
    return {"success": True, "licenses": _sanitize(docs)}

@router.get("/admin/users")
async def admin_users(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.users.find({}).sort("created_at", -1).to_list(length=200)
    return {"success": True, "users": _sanitize(docs)}

@router.post("/admin/client/premium")
async def admin_client_premium(request: Request):
    body = await request.json()
    actor = await _require_admin_by_token(request)
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    premium = body.get("premium")
    if ownerid == "" or premium is None:
        raise HTTPException(status_code=400, detail="ownerid and premium required")
    if isinstance(premium, str):
        premium = premium.lower() in ("true","1","yes")
    else:
        premium = bool(premium)
    from api.helpers import set_client_premium
    ok = await set_client_premium(ownerid, premium)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Client not found for {ownerid}")
    try:
        from common.webhook import log_owner
        await log_owner("Premium Toggle (Web)", str(actor.get("discord_id") or actor.get("ownerid")), ownerid, f"premium -> {premium} (via web admin panel)")
    except: pass
    return {"success": True, "message": f"premium -> {premium} for {ownerid}"}

@router.post("/admin/client/tier")
async def admin_client_tier(request: Request):
    body = await request.json()
    actor = await _require_admin_by_token(request)
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    tier = (body.get("tier") or body.get("plan_tier") or "").strip().lower()
    custom_limits = body.get("custom_limits")
    if not ownerid or not tier:
        raise HTTPException(status_code=400, detail="ownerid and tier required")
    from api.helpers import set_client_tier, PLAN_TIER_PRESETS
    if tier not in PLAN_TIER_PRESETS:
        raise HTTPException(status_code=400, detail=f"Invalid tier '{tier}'. Must be one of: {list(PLAN_TIER_PRESETS.keys())}")
    ok, msg = await set_client_tier(ownerid, tier, custom_limits)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    try:
        from common.webhook import log_owner
        await log_owner("Tier Change (Web)", str(actor.get("discord_id") or actor.get("ownerid")), ownerid, f"tier -> {tier}")
    except: pass
    return {"success": True, "message": msg}

@router.post("/admin/client/admin-toggle")
async def admin_client_admin_toggle(request: Request):
    body = await request.json()
    actor = await _require_owner_by_token(request)
    ownerid = (body.get("ownerid") or "").strip()
    is_admin = body.get("is_admin")
    if is_admin is None: is_admin = body.get("admin")
    if is_admin is None: is_admin = body.get("enabled")
    if not ownerid or is_admin is None:
        raise HTTPException(status_code=400, detail="ownerid and is_admin required")
    if isinstance(is_admin, str):
        is_admin = is_admin.lower() in ("true","1","yes")
    else:
        is_admin = bool(is_admin)
    from api.helpers import set_client_admin
    ok, msg = await set_client_admin(ownerid, is_admin)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    try:
        from common.webhook import log_owner
        await log_owner("Admin Toggle (Web)", str(actor.get("discord_id") or actor.get("ownerid")), ownerid, f"is_admin -> {is_admin} (via web admin panel)")
    except: pass
    return {"success": True, "message": msg}

@router.get("/admin/subs")
async def admin_subs(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.subscriptions.find({}).sort("created_at", -1).to_list(length=300)
    return {"success": True, "subs": _sanitize(docs), "total": len(docs)}

@router.get("/admin/vars")
async def admin_vars(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.variables.find({}).sort("created_at", -1).to_list(length=300)
    return {"success": True, "vars": _sanitize(docs), "total": len(docs)}

@router.get("/admin/blacklists")
async def admin_blacklists(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.blacklists.find({}).sort("created_at", -1).to_list(length=300)
    return {"success": True, "blacklists": _sanitize(docs), "total": len(docs)}

@router.get("/admin/sessions")
async def admin_sessions(request: Request):
    await _require_admin_by_token(request)
    m = get_mongo()
    docs = await m.sessions.find({}).sort("created_at", -1).to_list(length=300)
    for d in docs:
        if d.get("token"): d["token"] = str(d["token"])[:16]+"..."
    return {"success": True, "sessions": _sanitize(docs), "total": len(docs)}

@router.post("/admin/app/delete")
async def admin_app_delete(request: Request):
    body = await request.json()
    actor = await _require_admin_by_token(request)
    name = (body.get("name") or body.get("app_name") or "").strip()
    ownerid = (body.get("ownerid") or "").strip()
    if not name or not ownerid:
        raise HTTPException(status_code=400, detail="name and ownerid required")
    from api.helpers import get_app, delete_app
    app = await get_app(name, ownerid)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    ok = await delete_app(name, ownerid)
    if not ok:
        raise HTTPException(status_code=500, detail="Delete failed")
    try:
        from common.webhook import log_owner
        await log_owner("Admin App Delete", str(actor.get("discord_id") or actor.get("ownerid")), name, f"app {name} ownerid {ownerid} deleted via admin panel")
    except: pass
    return {"success": True, "message": f"App {name} deleted"}

@router.post("/admin/license/delete")
async def admin_license_delete(request: Request):
    body = await request.json()
    actor = await _require_admin_by_token(request)
    key = (body.get("key") or "").strip()
    if not key:
        raise HTTPException(status_code=400, detail="key required")
    from api.helpers import get_license, delete_license
    lic = await get_license(key)
    if not lic:
        raise HTTPException(status_code=404, detail="License not found")
    await delete_license(key, ownerid=lic.get("ownerid"), app_name=lic.get("app_name"))
    try:
        from common.webhook import log_owner
        await log_owner("Admin License Delete", str(actor.get("discord_id") or actor.get("ownerid")), key, f"license {key[:12]}... deleted via admin")
    except: pass
    return {"success": True, "message": f"License {key[:12]}... deleted"}

@router.post("/admin/client/ban")
async def admin_client_ban(request: Request):
    body = await request.json()
    actor = await _require_admin_by_token(request)
    ownerid = (body.get("ownerid") or "").strip()
    ban = body.get("ban", True)
    if isinstance(ban, str): ban = ban.lower() in ("true","1","yes")
    else: ban = bool(ban)
    if not ownerid:
        raise HTTPException(status_code=400, detail="ownerid required")
    m = get_mongo()
    c = await m.clients.find_one({"ownerid": ownerid})
    if not c:
        c = await m.clients.find_one({"discord_id": ownerid})
    if not c:
        raise HTTPException(status_code=404, detail="Client not found")
    await m.clients.update_one({"_id": c["_id"]}, {"$set": {"banned": ban}})
    try:
        from common.webhook import log_owner
        await log_owner("Admin Client Ban", str(actor.get("discord_id") or actor.get("ownerid")), ownerid, f"banned -> {ban}")
    except: pass
    return {"success": True, "message": f"Client {ownerid} banned -> {ban}"}
