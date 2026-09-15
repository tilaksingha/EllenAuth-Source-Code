"""
RAFF AUTH — Seller routes (owner->client->app->keys) via Mongo 7
Owner (OWNER_IDS) can manage any; clients via X-Seller-Key + X-App-Name or via bot DB directly.
For bot, direct helper calls are used (not HTTP); these HTTP routes are for external seller tools.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Header
from config import settings
from api.helpers import get_client_by_discord, get_client_by_ownerid, get_app, list_apps_by_ownerid, create_app as helper_create_app, delete_app, create_licenses, list_licenses, get_license, update_license, delete_license, is_owner_discord
from api.mongo import init_mongo, get_mongo
from typing import Optional
from common.webhook import log_application, log_license, log_admin, log_owner
from common.console import info as clog_info, success as clog_success

router = APIRouter(prefix="/api/v1/seller", tags=["seller"])

async def require_seller( x_seller_key: Optional[str] = Header(None, alias="X-Seller-Key"), x_app_name: Optional[str] = Header(None, alias="X-App-Name"), x_owner_id: Optional[str] = Header(None, alias="X-Owner-Id")):
    # Seller auth: try seller_key -> app; else try ownerid+secret? For simplicity, if no seller_key but X-Owner-Id+app, allow if that app exists and secret matches? But seller routes should be private.
    # For now require X-Seller-Key
    if not x_seller_key:
        raise HTTPException(status_code=401, detail="X-Seller-Key required")
    # Find app by seller_key
    if settings.is_mongo:
        app = await get_mongo()["applications"].find_one({"seller_key": x_seller_key})
        if not app: raise HTTPException(status_code=401, detail="Invalid seller key")
        if x_app_name and app["name"] != x_app_name: raise HTTPException(status_code=401, detail="App name / seller key mismatch")
        if x_owner_id and app["ownerid"] != x_owner_id: raise HTTPException(status_code=401, detail="Ownerid mismatch")
        return app
    else:
        # SQLite fallback
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.seller_key == x_seller_key))
            app = res.scalar_one_or_none()
            if not app: raise HTTPException(status_code=401, detail="Invalid seller key")
            # map to dict
            return {"name": app.name, "ownerid": app.owner_id, "seller_key": app.seller_key, "id": app.id, "version": app.version}

@router.get("/apps")
async def list_apps(seller_app: dict = Depends(require_seller)):
    # List all apps for this seller's ownerid (or for owner, all?)
    ownerid = seller_app["ownerid"]
    # If owner is project owner, could list all apps across clients? But spec: clients manage their own apps fully.
    # For seller key, list apps sharing same ownerid
    apps = await list_apps_by_ownerid(ownerid)
    # Also include mapping to match AppResponse shape
    return [{"id": a.get("id") or str(a.get("_id")), "name": a["name"], "owner_id": a["ownerid"], "ownerid": a["ownerid"], "secret": a["secret"], "seller_key": a.get("seller_key",""), "version": a["version"], "hwid_lock": a.get("hwid_lock", True), "enabled": a.get("enabled", True), "created_at": a.get("created_at")} for a in apps]

@router.post("/apps/create-with-owner")
async def create_with_owner(payload: dict, owner_id: str = Query(..., description="Discord ownerid's static ownerid OR discord id? Use ?owner_id=DISCORD_ID for auto-mapping"), version: str | None = None):
    # This is used by bot: owner_id query is DISCORD_ID, we map to client's static ownerid via clients collection
    await init_mongo()
    # payload: {name, version, hwid_lock}
    name = payload.get("name"); ver = payload.get("version") or version or "1.0"; hwid_lock = payload.get("hwid_lock", True)
    if not name: raise HTTPException(status_code=400, detail="name required")
    # Resolve discord -> client ownerid
    # owner_id param is DISCORD_ID (from bot's interaction.user.id)
    client = await get_client_by_discord(owner_id)
    if not client:
        # Try if owner_id is already static ownerid (for direct API)
        client = await get_client_by_ownerid(owner_id)
        if not client:
            # Auto-create client if not exists and not owner? For bot, we already ensure register, but handle
            if is_owner_discord(owner_id):
                from api.helpers import ensure_client
                client = await ensure_client(owner_id)
            else:
                raise HTTPException(status_code=404, detail="Client not registered. Use /register")
    ownerid = client["ownerid"]
    # Check limits via helper
    from api.helpers import can_create_app
    ok, msg = await can_create_app(client["discord_id"])
    if not ok: raise HTTPException(status_code=403, detail=msg)
    if await get_app(name, ownerid): raise HTTPException(status_code=409, detail="App name already exists for this ownerid")
    app = await helper_create_app(name, ownerid, client["discord_id"], ver, hwid_lock)
    return {"id": app["id"], "name": app["name"], "owner_id": app["ownerid"], "ownerid": app["ownerid"], "secret": app["secret"], "seller_key": app["seller_key"], "version": app["version"], "hwid_lock": app["hwid_lock"], "enabled": app["enabled"], "created_at": app["created_at"]}

@router.post("/keys/create")
async def create_keys(payload: dict, seller_app: dict = Depends(require_seller)):
    # payload: amount, level, duration_days, note, prefix, subscription (optional)
    amount = payload.get("amount", 1); level = payload.get("level", 0); duration_days = payload.get("duration_days", 30); note = payload.get("note"); prefix = payload.get("prefix"); subscription = payload.get("subscription")
    if not 1 <= amount <= 100: raise HTTPException(status_code=400, detail="1-99990")
    ownerid = seller_app["ownerid"]; app_name = seller_app["name"]
    # Check limits for this seller's client
    # Find discord_id for this ownerid
    client = await get_client_by_ownerid(ownerid)
    discord_id = client["discord_id"] if client else seller_app.get("discord_owner_id", "")
    from api.helpers import can_create_keys
    ok, msg = await can_create_keys(discord_id, app_name, amount)
    if not ok: raise HTTPException(status_code=403, detail=msg)
    keys = await create_licenses(app_name, ownerid, amount, level, duration_days, note, created_by_discord=discord_id, prefix=prefix, subscription=subscription)
    return [{"id": k["id"], "key": k["key"], "app_id": k["app_id"], "level": k["level"], "subscription": k.get("subscription","default"), "duration_days": k["duration_days"], "expires_at": k["expires_at"], "hwid": k.get("hwid"), "status": k["status"], "note": k.get("note"), "created_at": k["created_at"], "uses": k["uses"]} for k in keys]

@router.get("/keys")
async def list_keys(seller_app: dict = Depends(require_seller), status: str | None = None, limit: int = 50):
    keys = await list_licenses(seller_app["name"], seller_app["ownerid"], status=status, limit=limit)
    return [{"id": k.get("id") or str(k.get("_id")), "key": k["key"], "app_id": k.get("app_id"), "level": k.get("level"), "subscription": k.get("subscription","default"), "duration_days": k.get("duration_days"), "expires_at": k.get("expires_at"), "hwid": k.get("hwid"), "status": k.get("status"), "note": k.get("note"), "created_at": k.get("created_at"), "uses": k.get("uses",0)} for k in keys]

@router.post("/keys/ban")
async def ban_key(payload: dict, seller_app: dict = Depends(require_seller)):
    key = payload.get("key") or payload.get("license")
    if not key: raise HTTPException(status_code=400, detail="key required")
    ok = await update_license(key, ownerid=seller_app["ownerid"], app_name=seller_app["name"], status="banned")
    if not ok: raise HTTPException(status_code=404, detail="Key not found for this app")
    return {"success": True, "message": f"Key {key} banned"}

@router.post("/keys/unban")
async def unban(payload: dict, seller_app: dict = Depends(require_seller)):
    key = payload.get("key") or payload.get("license")
    if not key: raise HTTPException(status_code=400, detail="key required")
    ok = await update_license(key, ownerid=seller_app["ownerid"], app_name=seller_app["name"], status="active")
    if not ok: raise HTTPException(status_code=404, detail="Key not found")
    return {"success": True, "message": f"Key {key} unbanned"}

@router.post("/keys/pause")
async def pause(payload: dict, seller_app: dict = Depends(require_seller)):
    key = payload.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    ok = await update_license(key, ownerid=seller_app["ownerid"], app_name=seller_app["name"], status="paused")
    if not ok: raise HTTPException(status_code=404, detail="Key not found")
    return {"success": True, "message": f"Key {key} paused"}

@router.post("/keys/delete")
async def delete_key(payload: dict, seller_app: dict = Depends(require_seller)):
    key = payload.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    ok = await delete_license(key, ownerid=seller_app["ownerid"], app_name=seller_app["name"])
    if not ok: raise HTTPException(status_code=404, detail="Key not found")
    return {"success": True, "message": f"Key {key} deleted"}

@router.post("/keys/reset-hwid")
async def reset(payload: dict, seller_app: dict = Depends(require_seller)):
    key = payload.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    ok = await update_license(key, ownerid=seller_app["ownerid"], app_name=seller_app["name"], hwid=None)
    if not ok: raise HTTPException(status_code=404, detail="Key not found")
    if settings.is_mongo:
        await get_mongo()["users"].update_many({"license_key": key, "app_name": seller_app["name"], "ownerid": seller_app["ownerid"]}, {"$set": {"hwid": None}})
    return {"success": True, "message": f"HWID reset for {key} (next license binds new WindowsIdentity SID)"}

@router.post("/subscriptions/create")
async def sub_create(payload: dict, seller_app: dict = Depends(require_seller)):
    name = payload.get("name"); level = payload.get("level", 0)
    if not name: raise HTTPException(status_code=400, detail="name required")
    try:
        level = int(level)
    except: raise HTTPException(status_code=400, detail="level 0-9999")
    from api.helpers import create_subscription
    try:
        sub = await create_subscription(seller_app["ownerid"], name, level, created_by=seller_app.get("discord_owner_id"))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    return {"id": sub["id"], "name": sub["name"], "level": sub["level"], "ownerid": sub["ownerid"], "created_at": sub["created_at"]}

@router.get("/subscriptions")
async def sub_list(seller_app: dict = Depends(require_seller)):
    from api.helpers import list_subscriptions
    subs = await list_subscriptions(seller_app["ownerid"])
    return [{"id": s["id"], "name": s["name"], "level": s["level"], "ownerid": s["ownerid"], "created_at": s.get("created_at")} for s in subs]

@router.post("/subscriptions/delete")
async def sub_delete(payload: dict, seller_app: dict = Depends(require_seller)):
    name = payload.get("name")
    if not name: raise HTTPException(status_code=400, detail="name required")
    from api.helpers import delete_subscription
    try:
        ok = await delete_subscription(seller_app["ownerid"], name)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    if not ok: raise HTTPException(status_code=404, detail="Subscription not found")
    return {"success": True, "message": f"Subscription {name} deleted"}

@router.get("/stats")
async def stats(seller_app: dict = Depends(require_seller)):
    ownerid = seller_app["ownerid"]; app_name = seller_app["name"]
    if settings.is_mongo:
        m = get_mongo()
        total = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid})
        active = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "active"})
        banned = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "banned"})
        paused = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "paused"})
        sessions = await m.sessions.count_documents({"app_name": app_name, "ownerid": ownerid})
        users = await m.users.count_documents({"app_name": app_name, "ownerid": ownerid})
        subs = await m.subscriptions.count_documents({"ownerid": ownerid})
        return {"app": {"name": app_name, "ownerid": ownerid, "version": seller_app["version"]}, "keys": {"total": total, "active": active, "banned": banned, "paused": paused}, "sessions": sessions, "users": users, "subscriptions": subs}
    else:
        keys = await list_licenses(app_name, ownerid, limit=1000)
        return {"app": {"name": app_name, "ownerid": ownerid, "version": seller_app["version"]}, "keys": {"total": len(keys)}}

@router.post("/vars/set")
async def set_var(payload: dict, seller_app: dict = Depends(require_seller)):
    var_id = payload.get("var_id"); value = payload.get("value"); authed = payload.get("authed", False)
    if not var_id or value is None: raise HTTPException(status_code=400, detail="var_id value required")
    from api.helpers import set_variable
    await set_variable(seller_app["name"], seller_app["ownerid"], var_id, value, authed)
    return {"success": True, "message": f"Var {var_id} set"}

@router.get("/vars")
async def list_vars(seller_app: dict = Depends(require_seller)):
    from api.helpers import list_variables
    vars_ = await list_variables(seller_app["name"], seller_app["ownerid"])
    return [{"var_id": v["var_id"], "value": v["value"], "authed": v.get("authed", False)} for v in vars_]

@router.post("/vars/delete")
async def del_var(payload: dict, seller_app: dict = Depends(require_seller)):
    var_id = payload.get("var_id")
    if not var_id: raise HTTPException(status_code=400, detail="var_id required")
    if settings.is_mongo:
        res = await get_mongo()["variables"].delete_one({"app_name": seller_app["name"], "ownerid": seller_app["ownerid"], "var_id": var_id})
        if not res.deleted_count: raise HTTPException(status_code=404, detail="Var not found")
        return {"success": True, "message": f"Var {var_id} deleted"}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.post("/blacklist/add")
async def add_black(payload: dict, seller_app: dict = Depends(require_seller)):
    hwid = payload.get("hwid"); ip = payload.get("ip")
    if not hwid and not ip: raise HTTPException(status_code=400, detail="hwid or ip required")
    if settings.is_mongo:
        await get_mongo()["blacklists"].insert_one({"app_name": seller_app["name"], "ownerid": seller_app["ownerid"], "hwid": hwid, "ip": ip, "reason": payload.get("reason"), "created_at": datetime.now(timezone.utc)})
        return {"success": True, "message": "Blacklisted"}
    raise HTTPException(status_code=501, detail="Mongo required")

@router.get("/sessions")
async def list_sess(seller_app: dict = Depends(require_seller), limit: int = 50):
    if settings.is_mongo:
        cur = get_mongo()["sessions"].find({"app_name": seller_app["name"], "ownerid": seller_app["ownerid"]}).sort("created_at", -1).limit(limit)
        sess = await cur.to_list(length=limit)
        return [{"token": s["token"][:16]+"...", "hwid": s.get("hwid"), "ip": s.get("ip"), "created_at": s.get("created_at"), "validated": s.get("validated")} for s in sess]
    return []
