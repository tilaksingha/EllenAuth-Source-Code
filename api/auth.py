"""
RAFF AUTH — Auth dependencies (rewritten, EllenAuth-style verification)
"""
import secrets
from datetime import datetime, timezone, timedelta
from fastapi import Header, HTTPException, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from config import settings
from api.database import get_db
from api.models import Application, Blacklist

def generate_session_token_value() -> str:
    return secrets.token_urlsafe(48)

def get_client_ip(request: Request) -> str:
    fwd = request.headers.get("X-Forwarded-For")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

async def is_blacklisted(app_id: str, hwid: str | None, ip: str | None, db: AsyncSession) -> bool:
    res = await db.execute(select(Blacklist).where(Blacklist.app_id == app_id))
    for e in res.scalars().all():
        if e.hwid and hwid and e.hwid == hwid:
            return True
        if e.ip and ip and e.ip == ip:
            return True
    return False

async def require_seller_app(
    x_seller_key: str = Header(..., alias="X-Seller-Key"),
    x_app_name: str | None = Header(None, alias="X-App-Name"),
    db: AsyncSession = Depends(get_db),
) -> Application:
    q = select(Application).where(Application.seller_key == x_seller_key)
    app = (await db.execute(q)).scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=401, detail="Invalid seller key")
    if x_app_name and app.name != x_app_name:
        raise HTTPException(status_code=401, detail="App name / seller key mismatch")
    if not app.enabled:
        raise HTTPException(status_code=403, detail="Application disabled")
    return app
