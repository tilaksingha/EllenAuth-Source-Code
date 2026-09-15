"""
Owner Panel — Spec 3 (Most sensitive)
Dynamic Discord-derived, not stored role. Owner access iff linked discord_id in OWNER_IDS env.
Every route enforces @require_owner, audit logs.
"""
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request, Depends
from config import settings
from api.mongo import get_mongo
from api.helpers import is_owner_discord
from common.console import warn
import uuid

router = APIRouter(prefix="/api/owner", tags=["owner"])

async def _get_client_by_token(token: str):
    if not token or token.strip()=="":
        raise HTTPException(status_code=401, detail="Missing token")
    from api.mongo import get_mongo
    m = get_mongo()
    if token.startswith("Bearer "): token=token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None: exp=exp.replace(tzinfo=timezone.utc)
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
        # also create TTL? keep forever for accountability
        try:
            await m.owner_audit_logs.create_index("created_at")
        except: pass
    except Exception as e:
        print(f"[Owner Audit] failed {e}")

@router.get("/check")
async def owner_check(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    if not token or token.strip()=="":
        return {"is_owner": False}
    try:
        client = await _get_client_by_token(token)
        discord_id = client.get("discord_id")
        is_owner = bool(discord_id and is_owner_discord(discord_id))
        return {"is_owner": is_owner, "discord_id": discord_id, "ownerid": client.get("ownerid"), "email": client.get("email")}
    except HTTPException:
        return {"is_owner": False}
    except Exception:
        return {"is_owner": False}

@router.get("/clients")
async def owner_list_clients(request: Request, owner_client = Depends(require_owner), search: str = "", page: int = 1, pageSize: int = 15):
    m = get_mongo()
    q = {}
    if search:
        q = {"$or": [
            {"email": {"$regex": search, "$options": "i"}},
            {"ownerid": {"$regex": search, "$options": "i"}},
            {"discord_id": {"$regex": search, "$options": "i"}},
        ]}
    total = await m.clients.count_documents(q)
    skip = (max(1, page)-1)* min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    cur = m.clients.find(q).sort("created_at", -1).skip(skip).limit(limit)
    docs = await cur.to_list(length=limit)
    # sanitize  ObjectId/datetime
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for d in docs:
        for k in list(d.keys()):
            if k.startswith("_") and k!="_id":
                continue
            v=d[k]
            import datetime as dt
            if ObjectId and isinstance(v, ObjectId):
                d[k]=str(v)
            elif isinstance(v, dt.datetime):
                d[k]=v.isoformat()
    await _audit(owner_client, "owner_list_clients", search, f"page {page} size {limit} total {total}")
    return {"success": True, "clients": docs, "total": total, "page": page, "pageSize": limit}

@router.get("/apps")
async def owner_list_apps(request: Request, owner_client = Depends(require_owner), search: str = "", ownerid: str = "", page: int = 1, pageSize: int = 15):
    m = get_mongo()
    q = {}
    if ownerid:
        q["ownerid"] = ownerid
    if search:
        q["name"] = {"$regex": search, "$options": "i"}
    total = await m.applications.count_documents(q)
    skip = (max(1, page)-1)* min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.applications.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for d in docs:
        for k,v in list(d.items()):
            import datetime as dt
            if ObjectId and isinstance(v, ObjectId):
                d[k]=str(v)
            elif isinstance(v, dt.datetime):
                d[k]=v.isoformat()
    await _audit(owner_client, "owner_list_apps", f"ownerid={ownerid} search={search}", f"total {total}")
    return {"success": True, "apps": docs, "total": total, "page": page, "pageSize": limit}

@router.get("/licenses")
async def owner_list_licenses(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", page: int = 1, pageSize: int = 15):
    m = get_mongo()
    q = {}
    if ownerid: q["ownerid"] = ownerid
    if app_name: q["app_name"] = app_name
    total = await m.licenses.count_documents(q)
    skip = (max(1, page)-1)* min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.licenses.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for d in docs:
        for k,v in list(d.items()):
            import datetime as dt
            if ObjectId and isinstance(v, ObjectId):
                d[k]=str(v)
            elif isinstance(v, dt.datetime):
                d[k]=v.isoformat()
    await _audit(owner_client, "owner_list_licenses", f"ownerid={ownerid} app={app_name}", f"total {total}")
    return {"success": True, "licenses": docs, "total": total, "page": page, "pageSize": limit}

@router.get("/users")
async def owner_list_users(request: Request, owner_client = Depends(require_owner), ownerid: str = "", app_name: str = "", page: int = 1, pageSize: int = 15):
    m = get_mongo()
    q = {}
    if ownerid: q["ownerid"] = ownerid
    if app_name: q["app_name"] = app_name
    total = await m.users.count_documents(q)
    skip = (max(1, page)-1)* min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.users.find(q).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for d in docs:
        for k,v in list(d.items()):
            import datetime as dt
            if ObjectId and isinstance(v, ObjectId):
                d[k]=str(v)
            elif isinstance(v, dt.datetime):
                d[k]=v.isoformat()
    await _audit(owner_client, "owner_list_users", f"ownerid={ownerid} app={app_name}", f"total {total}")
    return {"success": True, "users": docs, "total": total, "page": page, "pageSize": limit}

@router.get("/audit")
async def owner_audit_list(request: Request, owner_client = Depends(require_owner), page: int = 1, pageSize: int = 20):
    m = get_mongo()
    total = await m.owner_audit_logs.count_documents({})
    skip = (max(1, page)-1)* min(100, max(1, pageSize))
    limit = min(100, max(1, pageSize))
    docs = await m.owner_audit_logs.find({}).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    for d in docs:
        for k,v in list(d.items()):
            import datetime as dt
            if ObjectId and isinstance(v, ObjectId):
                d[k]=str(v)
            elif isinstance(v, dt.datetime):
                d[k]=v.isoformat()
    return {"success": True, "logs": docs, "total": total, "page": page, "pageSize": limit}

# Owner actions — view/manage but NOT client account-level edits
# Example: ban/pause/delete license as owner (operational)
@router.post("/licenses/ban")
async def owner_license_ban(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    m = get_mongo()
    lic = await m.licenses.find_one({"key": key})
    if not lic: raise HTTPException(status_code=404, detail="License not found")
    await m.licenses.update_one({"key": key}, {"$set": {"status": "banned"}})
    await _audit(owner_client, "owner_ban_license", key, f"owner {owner_client.get('ownerid')} banned license {key} ownerid {lic.get('ownerid')} app {lic.get('app_name')}")
    return {"success": True, "message": f"License {key[:12]} banned by owner"}

@router.post("/licenses/delete")
async def owner_license_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    key = body.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    m = get_mongo()
    lic = await m.licenses.find_one({"key": key})
    if not lic: raise HTTPException(status_code=404, detail="License not found")
    await m.licenses.delete_one({"key": key})
    await _audit(owner_client, "owner_delete_license", key, f"deleted license {key} ownerid {lic.get('ownerid')}")
    return {"success": True, "message": "Deleted"}

@router.post("/users/ban")
async def owner_user_ban(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    username = body.get("username"); app_name=body.get("app_name"); ownerid=body.get("ownerid")
    if not username or not app_name or not ownerid:
        raise HTTPException(status_code=400, detail="username, app_name, ownerid required")
    m = get_mongo()
    await m.users.update_one({"username": username, "app_name": app_name, "ownerid": ownerid}, {"$set": {"banned": True}})
    await _audit(owner_client, "owner_ban_user", f"{ownerid}/{app_name}/{username}", "banned")
    return {"success": True, "message": "Banned"}

@router.post("/users/delete")
async def owner_user_delete(request: Request, owner_client = Depends(require_owner)):
    body = await request.json()
    username = body.get("username"); app_name=body.get("app_name"); ownerid=body.get("ownerid")
    if not username or not app_name or not ownerid:
        raise HTTPException(status_code=400, detail="username, app_name, ownerid required")
    m = get_mongo()
    await m.users.delete_one({"username": username, "app_name": app_name, "ownerid": ownerid})
    await _audit(owner_client, "owner_delete_user", f"{ownerid}/{app_name}/{username}", "deleted")
    return {"success": True, "message": "Deleted"}

# Explicit deny for client account-level edits via owner panel
@router.post("/clients/update")
async def owner_clients_update_blocked(request: Request, owner_client = Depends(require_owner)):
    raise HTTPException(status_code=403, detail="Owner Panel cannot edit client account-level details (client ID, secret, app version) — operational oversight only")
