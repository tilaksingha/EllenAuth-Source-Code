"""
RAFF AUTH — Seller routes (Discord uses these via DB or HTTP)
Header: X-Seller-Key (per app) + optional X-App-Name if owner has multiple.
"""
import uuid
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from api.database import get_db
from api.auth import require_seller_app
from api.models import Application, License, User, AppVariable, Blacklist, Session
from api.schemas import AppCreate, AppResponse, LicenseCreate, LicenseResponse
from common.crypto import generate_license_key, generate_secret, generate_seller_key

router = APIRouter(prefix="/api/v1/seller", tags=["seller"])

@router.get("/apps", response_model=list[AppResponse])
async def list_apps(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Application).where(Application.owner_id == app.owner_id))
    return res.scalars().all()

@router.post("/apps/create-with-owner", response_model=AppResponse)
async def create_app_with_owner(payload: AppCreate, owner_id: str = Query(..., description="Discord ownerid"), db: AsyncSession = Depends(get_db)):
    # Spec: app name + ownerid + secret + version
    exists = await db.execute(select(Application).where(Application.name == payload.name, Application.owner_id == owner_id))
    if exists.scalar_one_or_none(): raise HTTPException(status_code=409, detail="Application name already exists for this owner")
    app = Application(name=payload.name, owner_id=str(owner_id), secret=generate_secret(64), seller_key=generate_seller_key(), version=payload.version, hwid_lock=payload.hwid_lock)
    db.add(app); await db.flush(); return app

@router.post("/apps/create", response_model=AppResponse)
async def create_app_alias(payload: AppCreate, db: AsyncSession = Depends(get_db)):
    raise HTTPException(status_code=404, detail="Use POST /api/v1/seller/apps/create-with-owner?owner_id=")

@router.post("/keys/create", response_model=list[LicenseResponse])
async def create_keys(payload: LicenseCreate, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    keys = []
    for _ in range(payload.amount):
        raw = f"{payload.prefix}-{generate_license_key()}" if payload.prefix else generate_license_key()
        for _ in range(5):
            if not (await db.execute(select(License).where(License.key == raw))).scalar_one_or_none(): break
            raw = f"{payload.prefix}-{generate_license_key()}" if payload.prefix else generate_license_key()
        duration = None if payload.duration_days == 0 else payload.duration_days
        expires = datetime.now(timezone.utc) + timedelta(days=duration) if duration is not None else None
        lic = License(key=raw, app_id=app.id, level=payload.level, duration_days=duration, expires_at=expires, note=payload.note, created_by=app.owner_id)
        db.add(lic); keys.append(lic)
    await db.flush(); return keys

@router.get("/keys", response_model=list[LicenseResponse])
async def list_keys(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db), status: str | None = None, limit: int = Query(default=50, le=200), offset: int = 0):
    q = select(License).where(License.app_id == app.id)
    if status: q = q.where(License.status == status)
    q = q.order_by(License.created_at.desc()).limit(limit).offset(offset)
    return (await db.execute(q)).scalars().all()

@router.post("/keys/ban")
async def ban_key(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    key = payload.get("key") or payload.get("license")
    if not key: raise HTTPException(status_code=400, detail="key required")
    lic = (await db.execute(select(License).where(License.key == key, License.app_id == app.id))).scalar_one_or_none()
    if not lic: raise HTTPException(status_code=404, detail="Key not found")
    lic.status = "banned"; await db.flush()
    return {"success": True, "message": f"Key {key} banned"}

@router.post("/keys/unban")
async def unban_key(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    key = payload.get("key") or payload.get("license")
    if not key: raise HTTPException(status_code=400, detail="key required")
    lic = (await db.execute(select(License).where(License.key == key, License.app_id == app.id))).scalar_one_or_none()
    if not lic: raise HTTPException(status_code=404, detail="Key not found")
    lic.status = "active"; await db.flush()
    return {"success": True, "message": f"Key {key} unbanned"}

@router.post("/keys/delete")
async def delete_key(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    key = payload.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    lic = (await db.execute(select(License).where(License.key == key, License.app_id == app.id))).scalar_one_or_none()
    if not lic: raise HTTPException(status_code=404, detail="Key not found")
    await db.delete(lic); await db.flush()
    return {"success": True, "message": f"Key {key} deleted"}

@router.post("/keys/reset-hwid")
async def reset_hwid(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    key = payload.get("key")
    if not key: raise HTTPException(status_code=400, detail="key required")
    lic = (await db.execute(select(License).where(License.key == key, License.app_id == app.id))).scalar_one_or_none()
    if not lic: raise HTTPException(status_code=404, detail="Key not found")
    lic.hwid = None
    for u in (await db.execute(select(User).where(User.license_id == lic.id))).scalars().all():
        u.hwid = None
    await db.flush()
    return {"success": True, "message": f"HWID reset for {key}"}

@router.get("/users")
async def list_users(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db), limit: int = Query(default=50, le=200), offset: int = 0):
    users = (await db.execute(select(User).where(User.app_id == app.id).order_by(User.created_at.desc()).limit(limit).offset(offset))).scalars().all()
    return [{"id": u.id, "username": u.username, "hwid": u.hwid, "banned": u.banned, "license_id": u.license_id, "created_at": u.created_at, "last_login": u.last_login, "ip": u.ip} for u in users]

@router.post("/users/ban")
async def ban_user(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    username = payload.get("username")
    if not username: raise HTTPException(status_code=400, detail="username required")
    u = (await db.execute(select(User).where(User.username == username, User.app_id == app.id))).scalar_one_or_none()
    if not u: raise HTTPException(status_code=404, detail="User not found")
    u.banned = True; u.banned_reason = payload.get("reason", "Banned by seller"); await db.flush()
    return {"success": True, "message": f"User {username} banned"}

@router.post("/users/unban")
async def unban_user(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    username = payload.get("username")
    if not username: raise HTTPException(status_code=400, detail="username required")
    u = (await db.execute(select(User).where(User.username == username, User.app_id == app.id))).scalar_one_or_none()
    if not u: raise HTTPException(status_code=404, detail="User not found")
    u.banned = False; u.banned_reason = None; await db.flush()
    return {"success": True, "message": f"User {username} unbanned"}

@router.get("/stats")
async def stats(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    total_keys = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id))).scalar() or 0
    active = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id, License.status == "active"))).scalar() or 0
    banned = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id, License.status == "banned"))).scalar() or 0
    users = (await db.execute(select(func.count(User.id)).where(User.app_id == app.id))).scalar() or 0
    return {"app": {"name": app.name, "ownerid": app.owner_id, "version": app.version}, "keys": {"total": total_keys, "active": active, "banned": banned}, "users": {"total": users}}

@router.post("/vars/set")
async def set_var(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    var_id = payload.get("var_id"); value = payload.get("value"); authed = payload.get("authed", False)
    if not var_id or value is None: raise HTTPException(status_code=400, detail="var_id and value required")
    var = (await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == var_id))).scalar_one_or_none()
    if var: var.value = str(value); var.authed = bool(authed)
    else: db.add(AppVariable(app_id=app.id, var_id=var_id, value=str(value), authed=bool(authed)))
    await db.flush(); return {"success": True, "message": f"Var {var_id} set"}

@router.get("/vars")
async def list_vars(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    return [{"var_id": v.var_id, "value": v.value, "authed": v.authed} for v in (await db.execute(select(AppVariable).where(AppVariable.app_id == app.id))).scalars().all()]

@router.post("/vars/delete")
async def delete_var(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    var = (await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == payload.get("var_id")))).scalar_one_or_none()
    if not var: raise HTTPException(status_code=404, detail="Var not found")
    await db.delete(var); await db.flush(); return {"success": True, "message": f"Var {payload.get('var_id')} deleted"}

@router.post("/blacklist/add")
async def add_blacklist(payload: dict, app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db)):
    hwid = payload.get("hwid"); ip = payload.get("ip")
    if not hwid and not ip: raise HTTPException(status_code=400, detail="hwid or ip required")
    db.add(Blacklist(app_id=app.id, hwid=hwid, ip=ip, reason=payload.get("reason"))); await db.flush()
    return {"success": True, "message": "Blacklisted"}

@router.get("/sessions")
async def list_sessions(app: Application = Depends(require_seller_app), db: AsyncSession = Depends(get_db), limit: int = Query(default=50, le=200)):
    return [{"token": s.token[:16]+"...", "hwid": s.hwid, "ip": s.ip, "created_at": s.created_at, "validated": s.validated} for s in (await db.execute(select(Session).where(Session.app_id == app.id).order_by(Session.created_at.desc()).limit(limit))).scalars().all()]
