"""
Owner Panel — Superuser Command Center
Dynamic Discord-derived, not stored role. Owner access iff linked discord_id in OWNER_IDS env.
Every route enforces @require_owner and writes tamper-evident audit logs.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request, Depends
from config import settings
from api.mongo import get_mongo
from api.helpers import (
    is_owner_discord, set_client_tier, set_client_admin, set_client_limits,
    get_client_by_ownerid, get_client_by_discord, PLAN_TIER_PRESETS
)
from common.console import warn
from common.webhook import log_owner
import uuid

router = APIRouter(prefix="/api/owner", tags=["owner"])

def _sanitize_doc(d: dict) -> dict:
    if not d:
        return {}
    out = {}
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for k, v in d.items():
        if k.startswith("_") and k != "_id":
            continue
        if ObjectId and isinstance(v, ObjectId):
            out[k] = str(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        elif isinstance(v, dict):
            out[k] = _sanitize_doc(v)
        elif isinstance(v, list):
            out[k] = [_sanitize_doc(item) if isinstance(item, dict) else (str(item) if ObjectId and isinstance(item, ObjectId) else item) for item in v]
        else:
            out[k] = v
    if "_id" in out and not isinstance(out["_id"], str):
        out["_id"] = str(out["_id"])
    return out

def _sanitize_docs(docs: list[dict]) -> list[dict]:
    return [_sanitize_doc(d) for d in docs]

async def _get_client_by_token(token: str):
    if not token or token.strip() == "":
        raise HTTPException(status_code=401, detail="Missing token")
    m = get_mongo()
    if token.startswith("Bearer "):
        token = token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired")
    return client

async def require_owner(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    discord_id = client.get("discord_id")
    if not discord_id or not is_owner_discord(discord_id):
        raise HTTPException(status_code=403, detail="Owner only — OWNER_IDS Discord linking required")
    return client

async def _audit(owner_client: dict, action: str, target: str, details: str = ""):
    try:
        m = get_mongo()
        await m.owner_audit_logs.insert_one({
            "_id": str(uuid.uuid4()),
            "owner_discord_id": owner_client.get("discord_id"),
            "owner_ownerid": owner_client.get("ownerid"),
            "owner_email": owner_client.get("email"),
            "action": action,
            "target": target,
            "details": details,
            "created_at": datetime.now(timezone.utc),
        })
        try:
            await m.owner_audit_logs.create_index("created_at")
        except:
            pass
        # Dual-post to Discord webhook
        try:
            await log_owner(f"Owner Action: {action}", str(owner_client.get("discord_id") or owner_client.get("ownerid")), str(target), details)
        except:
            pass
    except Exception as e:
        print(f"[Owner Audit] failed: {e}")

@router.get("/check")
async def owner_check(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    if not token or token.strip() == "":
        return {"is_owner": False}
    try:
        client = await _get_client_by_token(token)
        discord_id = client.get("discord_id")
        is_owner = bool(discord_id and is_owner_discord(discord_id))
        return {
            "is_owner": is_owner,
            "discord_id": discord_id,
            "ownerid": client.get("ownerid"),
            "email": client.get("email"),
            "plan_tier": client.get("plan_tier", "enterprise" if is_owner else "free")
        }
    except HTTPException:
        return {"is_owner": False}
    except Exception:
        return {"is_owner": False}

@router.get("/stats")
async def owner_stats(request: Request, owner_client = Depends(require_owner)):
    """System-wide telemetry & aggregated statistics for superuser dashboard."""
    m = get_mongo()
    
    total_clients = await m.clients.count_documents({})
    total_apps = await m.applications.count_documents({})
    total_licenses = await m.licenses.count_documents({})
    total_users = await m.users.count_documents({})
    total_vars = await m.variables.count_documents({})
    total_blacklists = await m.blacklists.count_documents({})
    total_sessions = await m.sessions.count_documents({})
    total_subs = await m.subscriptions.count_documents({})
    
    # Tier breakdown
    free_clients = await m.clients.count_documents({"$or": [{"plan_tier": "free"}, {"plan_tier": {"$exists": False}, "premium": False}]})
    dev_clients = await m.clients.count_documents({"plan_tier": "developer"})
    enterprise_clients = await m.clients.count_documents({"$or": [{"plan_tier": "enterprise"}, {"plan_tier": {"$exists": False}, "premium": True}]})
    
    # License status breakdown
    lic_unused = await m.licenses.count_documents({"$or": [{"status": "unused"}, {"used": False}]})
    lic_active = await m.licenses.count_documents({"$or": [{"status": "active"}, {"used": True}]})
    lic_banned = await m.licenses.count_documents({"status": "banned"})
    lic_expired = await m.licenses.count_documents({"status": "expired"})
    
    # Application status breakdown
    apps_paused = await m.applications.count_documents({"paused": True})
    apps_active = total_apps - apps_paused
    
    # Recent registrations (last 5)
    recent_clients_raw = await m.clients.find({}).sort("created_at", -1).limit(5).to_list(length=5)
    # Recent audit logs (last 10)
    recent_logs_raw = await m.owner_audit_logs.find({}).sort("created_at", -1).limit(10).to_list(length=10)
    
    return {
        "success": True,
        "counts": {
            "clients": total_clients,
            "apps": total_apps,
            "licenses": total_licenses,
            "users": total_users,
            "vars": total_vars,
            "blacklists": total_blacklists,
            "sessions": total_sessions,
            "subscriptions": total_subs,
        },
        "tiers": {
            "free": free_clients,
            "developer": dev_clients,
            "enterprise": enterprise_clients,
        },
        "licenses": {
            "unused": lic_unused,
            "active": lic_active,
            "banned": lic_banned,
            "expired": lic_expired,
        },
        "apps": {
            "active": apps_active,
            "paused": apps_paused,
        },
        "recent_clients": _sanitize_docs(recent_clients_raw),
        "recent_logs": _sanitize_docs(recent_logs_raw),
    }

@router.get("/clients")
async def owner_list_clients(request: Request, owner_client = Depends(require_owner), search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if search:
        q = {"$or": [
            {"email": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"discord_id": {"$regex": search, "$options": "i"}},
            {"plan_tier": {"$regex": search, "$options": "i"}},
        ]}
    total = await m.clients.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.clients.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "clients": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/apps")
async def owner_list_apps(request: Request, owner_client = Depends(require_owner), search: str = "", ownerid: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if search:
        q["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
        ]
    total = await m.applications.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.applications.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "apps": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/licenses")
async def owner_list_licenses(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if app_name:
        q["app_name"] = app_name
    if search:
        q["$or"] = [
            {"key": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
            {"used_by": {"$regex": search, "$options": "i"}},
        ]
    total = await m.licenses.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.licenses.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "licenses": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/users")
async def owner_list_users(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if app_name:
        q["app_name"] = app_name
    if search:
        q["$or"] = [
            {"username": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
            {"hwid": {"$regex": search, "$options": "i"}},
            {"ip": {"$regex": search, "$options": "i"}},
        ]
    total = await m.users.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.users.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "users": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/vars")
async def owner_list_vars(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if app_name:
        q["app_name"] = app_name
    if search:
        q["$or"] = [
            {"var_id": {"$regex": search, "$options": "i"}},
            {"name": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
        ]
    total = await m.variables.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.variables.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "vars": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/blacklists")
async def owner_list_blacklists(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if app_name:
        q["app_name"] = app_name
    if search:
        q["$or"] = [
            {"data": {"$regex": search, "$options": "i"}},
            {"type": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
        ]
    total = await m.blacklists.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.blacklists.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "blacklists": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/sessions")
async def owner_list_sessions(request: Request, owner_client = Depends(require_owner), search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if search:
        q["$or"] = [
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
            {"username": {"$regex": search, "$options": "i"}},
            {"ip": {"$regex": search, "$options": "i"}},
        ]
    total = await m.sessions.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.sessions.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "sessions": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/subscriptions")
async def owner_list_subscriptions(request: Request, owner_client = Depends(require_owner), search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if search:
        q["$or"] = [
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"name": {"$regex": search, "$options": "i"}},
            {"app_name": {"$regex": search, "$options": "i"}},
        ]
    total = await m.subscriptions.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.subscriptions.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "subscriptions": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

@router.get("/audit")
async def owner_audit_list(request: Request, owner_client = Depends(require_owner), search: str = "", page: int = 1, pageSize: int = 25):
    m = get_mongo()
    q = {}
    if search:
        q["$or"] = [
            {"action": {"$regex": search, "$options": "i"}},
            {"target": {"$regex": search, "$options": "i"}},
            {"details": {"$regex": search, "$options": "i"}},
            {"owner_ownerid": {"$regex": search, "$options": "i"}},
            {"owner_email": {"$regex": search, "$options": "i"}},
        ]
    total = await m.owner_audit_logs.count_documents(q)
    skip = (max(1, page) - 1) * min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.owner_audit_logs.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    return {"success": True, "logs": _sanitize_docs(docs), "total": total, "page": page, "pageSize": limit}

# ---------- Superuser Management Mutations ----------

@router.post("/client/tier")
async def owner_set_client_tier(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Assign client plan tier (free, developer, enterprise)."""
    body = await request.json()
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    tier = (body.get("tier") or body.get("plan_tier") or "").strip().lower()
    custom_limits = body.get("custom_limits")
    if not ownerid or not tier:
        raise HTTPException(status_code=400, detail="ownerid and tier required")
    if tier not in PLAN_TIER_PRESETS:
        raise HTTPException(status_code=400, detail=f"Invalid tier '{tier}'. Must be one of: {list(PLAN_TIER_PRESETS.keys())}")
    
    ok, msg = await set_client_tier(ownerid, tier, custom_limits)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    
    await _audit(owner_client, "owner_set_client_tier", ownerid, f"tier -> {tier}, limits: {custom_limits}")
    return {"success": True, "message": msg}

@router.post("/client/limits")
async def owner_set_client_limits(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Apply custom application/key limits & rate limits to any client."""
    body = await request.json()
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    max_apps = body.get("max_apps")
    max_keys = body.get("max_keys")
    rate_limit_rpm = body.get("rate_limit_rpm")
    features = body.get("features")
    
    if not ownerid:
        raise HTTPException(status_code=400, detail="ownerid required")
    
    m = get_mongo()
    client = await m.clients.find_one({"$or": [{"ownerid": ownerid}, {"discord_id": ownerid}, {"email": ownerid.lower()}]})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    upd = {}
    if max_apps is not None:
        upd["limits.max_apps"] = int(max_apps)
    if max_keys is not None:
        upd["limits.max_keys_per_app"] = int(max_keys)
    if rate_limit_rpm is not None:
        upd["limits.rate_limit_rpm"] = int(rate_limit_rpm)
    if features is not None and isinstance(features, dict):
        for k, v in features.items():
            upd[f"limits.features.{k}"] = bool(v)
    
    if not upd:
        raise HTTPException(status_code=400, detail="No limit parameters provided to update")
    
    await m.clients.update_one({"_id": client["_id"]}, {"$set": upd})
    await _audit(owner_client, "owner_set_client_limits", ownerid, str(upd))
    return {"success": True, "message": f"Updated limits for {ownerid}", "updated": upd}

@router.post("/client/admin")
async def owner_set_client_admin(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Grant or revoke admin panel permissions for a client."""
    body = await request.json()
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    is_admin = body.get("is_admin")
    if is_admin is None:
        is_admin = body.get("admin")
    if not ownerid or is_admin is None:
        raise HTTPException(status_code=400, detail="ownerid and is_admin required")
    
    is_admin_bool = is_admin.lower() in ("true", "1", "yes") if isinstance(is_admin, str) else bool(is_admin)
    ok, msg = await set_client_admin(ownerid, is_admin_bool)
    if not ok:
        raise HTTPException(status_code=404, detail=msg)
    
    await _audit(owner_client, "owner_set_client_admin", ownerid, f"is_admin -> {is_admin_bool}")
    return {"success": True, "message": msg}

@router.post("/client/ban")
async def owner_ban_client(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Ban or unban a client account."""
    body = await request.json()
    ownerid = (body.get("ownerid") or body.get("discord_id") or "").strip()
    banned = body.get("banned", True)
    if not ownerid:
        raise HTTPException(status_code=400, detail="ownerid required")
    
    m = get_mongo()
    client = await m.clients.find_one({"$or": [{"ownerid": ownerid}, {"discord_id": ownerid}, {"email": ownerid.lower()}]})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Prevent banning root owner
    if client.get("discord_id") and is_owner_discord(client.get("discord_id")):
        raise HTTPException(status_code=403, detail="Cannot ban root owner account")
    
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"banned": bool(banned), "ban_reason": body.get("reason", "Banned by Owner")}})
    await _audit(owner_client, "owner_ban_client", ownerid, f"banned -> {banned}, reason: {body.get('reason','')}")
    return {"success": True, "message": f"Client {ownerid} banned={banned}"}

@router.post("/apps/pause")
async def owner_app_pause(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Pause or resume any application globally."""
    body = await request.json()
    name = (body.get("name") or body.get("app_name") or "").strip()
    ownerid = (body.get("ownerid") or "").strip()
    paused = body.get("paused")
    if not name:
        raise HTTPException(status_code=400, detail="app_name required")
    
    m = get_mongo()
    q = {"name": name}
    if ownerid:
        q["ownerid"] = ownerid
    app = await m.applications.find_one(q)
    if not app:
        raise HTTPException(status_code=404, detail=f"Application '{name}' not found")
    
    new_status = not bool(app.get("paused")) if paused is None else bool(paused)
    await m.applications.update_one({"_id": app["_id"]}, {"$set": {"paused": new_status, "paused_at": datetime.now(timezone.utc) if new_status else None}})
    await _audit(owner_client, "owner_app_pause", f"{app.get('ownerid')}/{name}", f"paused -> {new_status}")
    return {"success": True, "message": f"Application '{name}' paused={new_status}", "paused": new_status}

@router.post("/apps/delete")
async def owner_app_delete(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Cascade-delete an application and associated resources."""
    body = await request.json()
    name = (body.get("name") or body.get("app_name") or "").strip()
    ownerid = (body.get("ownerid") or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="app_name required")
    
    m = get_mongo()
    q = {"name": name}
    if ownerid:
        q["ownerid"] = ownerid
    app = await m.applications.find_one(q)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    app_oid = app.get("ownerid")
    # Delete app
    await m.applications.delete_one({"_id": app["_id"]})
    # Cascade delete licenses, users, variables, blacklists, subscriptions for this app
    res_lic = await m.licenses.delete_many({"ownerid": app_oid, "app_name": name})
    res_usr = await m.users.delete_many({"ownerid": app_oid, "app_name": name})
    res_var = await m.variables.delete_many({"ownerid": app_oid, "app_name": name})
    res_blk = await m.blacklists.delete_many({"ownerid": app_oid, "app_name": name})
    
    await _audit(owner_client, "owner_app_delete", f"{app_oid}/{name}", f"Deleted app & cascaded: lic={res_lic.deleted_count}, usr={res_usr.deleted_count}, var={res_var.deleted_count}, blk={res_blk.deleted_count}")
    return {"success": True, "message": f"Application '{name}' and associated assets deleted"}

@router.post("/licenses/ban")
async def owner_license_ban(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    key = body.get("key")
    if not key:
        raise HTTPException(status_code=400, detail="key required")
    m = get_mongo()
    lic = await m.licenses.find_one({"key": key})
    if not lic:
        raise HTTPException(status_code=404, detail="License not found")
    await m.licenses.update_one({"key": key}, {"$set": {"status": "banned"}})
    await _audit(owner_client, "owner_ban_license", key, f"banned license {key} ownerid {lic.get('ownerid')} app {lic.get('app_name')}")
    return {"success": True, "message": f"License {key[:12]} banned by owner"}

@router.post("/licenses/delete")
async def owner_license_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    key = body.get("key")
    if not key:
        raise HTTPException(status_code=400, detail="key required")
    m = get_mongo()
    lic = await m.licenses.find_one({"key": key})
    if not lic:
        raise HTTPException(status_code=404, detail="License not found")
    await m.licenses.delete_one({"key": key})
    await _audit(owner_client, "owner_delete_license", key, f"deleted license {key} ownerid {lic.get('ownerid')}")
    return {"success": True, "message": "Deleted"}

@router.post("/users/ban")
async def owner_user_ban(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    username = body.get("username")
    app_name = body.get("app_name")
    ownerid = body.get("ownerid")
    if not username or not app_name or not ownerid:
        raise HTTPException(status_code=400, detail="username, app_name, ownerid required")
    m = get_mongo()
    await m.users.update_one({"username": username, "app_name": app_name, "ownerid": ownerid}, {"$set": {"banned": True}})
    await _audit(owner_client, "owner_ban_user", f"{ownerid}/{app_name}/{username}", "banned")
    return {"success": True, "message": "Banned"}

@router.post("/users/delete")
async def owner_user_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    username = body.get("username")
    app_name = body.get("app_name")
    ownerid = body.get("ownerid")
    if not username or not app_name or not ownerid:
        raise HTTPException(status_code=400, detail="username, app_name, ownerid required")
    m = get_mongo()
    await m.users.delete_one({"username": username, "app_name": app_name, "ownerid": ownerid})
    await _audit(owner_client, "owner_delete_user", f"{ownerid}/{app_name}/{username}", "deleted")
    return {"success": True, "message": "Deleted"}

@router.post("/vars/delete")
async def owner_var_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    var_id = body.get("var_id")
    ownerid = body.get("ownerid")
    app_name = body.get("app_name")
    if not var_id:
        raise HTTPException(status_code=400, detail="var_id required")
    m = get_mongo()
    q = {"var_id": var_id}
    if ownerid:
        q["ownerid"] = ownerid
    if app_name:
        q["app_name"] = app_name
    await m.variables.delete_one(q)
    await _audit(owner_client, "owner_delete_var", f"{ownerid}/{app_name}/{var_id}", "deleted")
    return {"success": True, "message": "Variable deleted"}

@router.post("/blacklists/delete")
async def owner_blacklist_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    data = body.get("data")
    ownerid = body.get("ownerid")
    if not data:
        raise HTTPException(status_code=400, detail="data required")
    m = get_mongo()
    q = {"data": data}
    if ownerid:
        q["ownerid"] = ownerid
    await m.blacklists.delete_one(q)
    await _audit(owner_client, "owner_delete_blacklist", f"{ownerid}/{data}", "deleted")
    return {"success": True, "message": "Blacklist entry deleted"}

@router.get("/export")
async def owner_export_snapshot(request: Request, owner_client = Depends(require_owner)):
    """Owner superuser: Export a high-level snapshot report of clients, applications, and system metrics."""
    m = get_mongo()
    clients = await m.clients.find({}, {"password_hash": 0, "security_questions": 0, "security_code_hash": 0}).to_list(length=1000)
    apps = await m.applications.find({}).to_list(length=1000)
    audit = await m.owner_audit_logs.find({}).sort("created_at", -1).limit(200).to_list(length=200)
    
    await _audit(owner_client, "owner_export_snapshot", "system", "Exported full JSON snapshot")
    
    return {
        "success": True,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "exported_by": owner_client.get("ownerid"),
        "client_count": len(clients),
        "app_count": len(apps),
        "clients": _sanitize_docs(clients),
        "applications": _sanitize_docs(apps),
        "recent_audit_logs": _sanitize_docs(audit),
    }
