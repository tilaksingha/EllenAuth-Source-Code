"""
RAFF AUTH - Auth helpers & dependencies
"""
import secrets
from datetime import datetime, timezone, timedelta
from fastapi import Header, HTTPException, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt
from config import settings
from api.database import get_db
from api.models import Application, Session, License, Blacklist


def create_session_token(payload: dict, expires_minutes: int = 60) -> str:
    to_encode = payload.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_session_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    except Exception:
        return None


async def get_app_by_name_owner(name: str, owner_id: str, db: AsyncSession) -> Application | None:
    res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == owner_id))
    return res.scalar_one_or_none()


async def get_app_by_name(name: str, db: AsyncSession) -> Application | None:
    # For customer init we don't know owner; need to disambiguate
    # Simplification: app names are globally unique for demo, OR require owner_id in header
    res = await db.execute(select(Application).where(Application.name == name))
    return res.scalar_one_or_none()


async def verify_seller_key(
    x_seller_key: str = Header(..., alias="X-Seller-Key"),
    db: AsyncSession = Depends(get_db),
) -> Application:
    """Seller auth: seller_key maps to an Application. Some seller routes require owner scoping."""
    res = await db.execute(select(Application).where(Application.seller_key == x_seller_key))
    app = res.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=401, detail="Invalid seller key")
    if not app.enabled:
        raise HTTPException(status_code=403, detail="Application disabled")
    return app


async def verify_seller_key_optional(
    x_seller_key: str | None = Header(None, alias="X-Seller-Key"),
    db: AsyncSession = Depends(get_db),
) -> Application | None:
    if not x_seller_key:
        return None
    res = await db.execute(select(Application).where(Application.seller_key == x_seller_key))
    return res.scalar_one_or_none()


async def require_seller_app(
    app_name: str | None = Header(None, alias="X-App-Name"),
    x_seller_key: str = Header(..., alias="X-Seller-Key"),
    db: AsyncSession = Depends(get_db),
) -> Application:
    """
    For multi-app owners: require both app name + seller key.
    If only seller_key provided and owner has one app, return that.
    """
    if app_name:
        # Find app by seller_key + name? seller_key is per-app, so just validate name matches
        res = await db.execute(select(Application).where(Application.seller_key == x_seller_key))
        app = res.scalar_one_or_none()
        if not app or app.name != app_name:
            raise HTTPException(status_code=401, detail="App name / seller key mismatch")
        return app
    # fallback
    res = await db.execute(select(Application).where(Application.seller_key == x_seller_key))
    app = res.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=401, detail="Invalid seller key")
    return app


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def is_blacklisted(app_id: str, hwid: str | None, ip: str | None, db: AsyncSession) -> bool:
    q = select(Blacklist).where(Blacklist.app_id == app_id)
    res = await db.execute(q)
    entries = res.scalars().all()
    for e in entries:
        if e.hwid and hwid and e.hwid == hwid:
            return True
        if e.ip and ip and e.ip == ip:
            return True
    return False


def generate_session_token_value() -> str:
    return secrets.token_urlsafe(48)
