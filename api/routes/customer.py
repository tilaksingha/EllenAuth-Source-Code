"""
RAFF AUTH - Customer API Routes
Used by end-users via SDKs (C#, C++, Python, Java, Web)
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from api.database import get_db
from api.models import Application, License, User, Session, AppVariable, Blacklist
from api.auth import get_client_ip, generate_session_token_value, is_blacklisted
from api.schemas import InitRequest, LicenseLoginRequest, RegisterRequest, LoginRequest, SessionResponse, MessageResponse
from common.crypto import verify_password, hash_password
from jose import jwt
from config import settings
import secrets

router = APIRouter(prefix="/api/v1", tags=["customer"])


def _is_expired(dt: datetime | None) -> bool:
    if dt is None:
        return False
    # SQLite stores naive datetimes; make aware for comparison
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt < datetime.now(timezone.utc)


async def resolve_app(app_name: str, db: AsyncSession, secret: str | None = None) -> Application:
    # App name may be globally unique, but we also support secret verification
    # If secret provided, verify it matches
    # If not, return first match
    q = select(Application).where(Application.name == app_name)
    res = await db.execute(q)
    apps = res.scalars().all()
    if not apps:
        raise HTTPException(status_code=404, detail="Application not found")
    if len(apps) == 1:
        app = apps[0]
        if secret and app.secret != secret:
            raise HTTPException(status_code=401, detail="Invalid application secret")
        if not app.enabled:
            raise HTTPException(status_code=403, detail="Application disabled")
        return app
    # Multiple apps with same name (different owners): require secret to disambiguate
    if not secret:
        raise HTTPException(status_code=400, detail="Multiple apps with same name, secret required")
    for app in apps:
        if app.secret == secret:
            if not app.enabled:
                raise HTTPException(status_code=403, detail="Application disabled")
            return app
    raise HTTPException(status_code=401, detail="Invalid application secret")


@router.post("/{app_name}/init", response_model=MessageResponse)
async def init_app(
    app_name: str,
    payload: InitRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    app = await resolve_app(app_name, db, payload.secret)
    # Version check: if client version != server version, warn but allow? For now enforce exact or allow newer? We'll enforce exact if not empty
    if payload.version != app.version:
        return MessageResponse(
            success=False,
            message=f"Version mismatch. Server: {app.version}, Client: {payload.version}. Please update.",
            data={"server_version": app.version, "client_version": payload.version},
        )
    # Check IP blacklist?
    ip = get_client_ip(request)
    # Return success + optional session init token
    # Generate init token (not yet bound to user) for handshake
    init_token = secrets.token_urlsafe(32)
    return MessageResponse(
        success=True,
        message="Application initialized",
        data={
            "app": app.name,
            "version": app.version,
            "hwid_lock": app.hwid_lock,
            "init_token": init_token,
        },
    )


@router.post("/{app_name}/license", response_model=SessionResponse)
async def license_auth(
    app_name: str,
    payload: LicenseLoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    app = await resolve_app(app_name, db, x_app_secret)
    if payload.version and payload.version != app.version:
        raise HTTPException(status_code=400, detail=f"Version mismatch. Expected {app.version}")

    ip = get_client_ip(request)
    # Blacklist check
    if await is_blacklisted(app.id, payload.hwid, ip, db):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")

    # Find license
    res = await db.execute(select(License).where(License.key == payload.key, License.app_id == app.id))
    lic = res.scalar_one_or_none()
    if not lic:
        raise HTTPException(status_code=404, detail="License not found")
    if lic.status == "banned":
        raise HTTPException(status_code=403, detail="License banned")
    # Expiry check
    if _is_expired(lic.expires_at):
        lic.status = "expired"
        await db.flush()
        raise HTTPException(status_code=403, detail="License expired")
    # HWID lock
    if app.hwid_lock:
        if lic.hwid is None:
            # First use: bind HWID
            lic.hwid = payload.hwid
        elif lic.hwid != payload.hwid:
            raise HTTPException(status_code=403, detail=f"HWID mismatch. Expected {lic.hwid[:8]}...")
    # Create session
    token = generate_session_token_value()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    # Also set license expiry if duration: if first login and expires_at was set from creation, keep it; else if None then lifetime
    # Increment uses
    lic.uses += 1
    lic.last_login = datetime.now(timezone.utc)

    session = Session(
        token=token,
        app_id=app.id,
        license_id=lic.id,
        hwid=payload.hwid,
        ip=ip,
        expires_at=expires,
    )
    db.add(session)
    await db.flush()

    return SessionResponse(
        success=True,
        message="License validated",
        session_token=token,
        expires_at=expires,
        info={"key": lic.key, "level": lic.level, "expires_at": lic.expires_at, "hwid": lic.hwid},
    )


@router.post("/{app_name}/register", response_model=SessionResponse)
async def register(
    app_name: str,
    payload: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    app = await resolve_app(app_name, db, x_app_secret)
    ip = get_client_ip(request)
    if await is_blacklisted(app.id, payload.hwid, ip, db):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")

    # Validate license
    res = await db.execute(select(License).where(License.key == payload.key, License.app_id == app.id))
    lic = res.scalar_one_or_none()
    if not lic:
        raise HTTPException(status_code=404, detail="License not found")
    if lic.status == "banned":
        raise HTTPException(status_code=403, detail="License banned")
    if _is_expired(lic.expires_at):
        raise HTTPException(status_code=403, detail="License expired")
    # Check if license already linked to a user?
    # Allow one user per license? We'll enforce: if license already has a user, reject
    existing_user_for_license = await db.execute(select(User).where(User.license_id == lic.id))
    if existing_user_for_license.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="License already used")

    # Check username taken
    existing = await db.execute(select(User).where(User.username == payload.username, User.app_id == app.id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Username already exists")

    # HWID bind
    if app.hwid_lock and lic.hwid and lic.hwid != payload.hwid:
        raise HTTPException(status_code=403, detail="HWID mismatch for license")
    if app.hwid_lock and lic.hwid is None:
        lic.hwid = payload.hwid

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        app_id=app.id,
        hwid=payload.hwid,
        license_id=lic.id,
        ip=ip,
    )
    db.add(user)
    await db.flush()

    token = generate_session_token_value()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    lic.last_login = datetime.now(timezone.utc)
    lic.uses += 1
    sess = Session(token=token, app_id=app.id, license_id=lic.id, user_id=user.id, hwid=payload.hwid, ip=ip, expires_at=expires)
    db.add(sess)
    await db.flush()

    return SessionResponse(success=True, message="Registered successfully", session_token=token, expires_at=expires)


@router.post("/{app_name}/login", response_model=SessionResponse)
async def login(
    app_name: str,
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    app = await resolve_app(app_name, db, x_app_secret)
    ip = get_client_ip(request)
    if await is_blacklisted(app.id, payload.hwid, ip, db):
        raise HTTPException(status_code=403, detail="HWID or IP blacklisted")

    res = await db.execute(select(User).where(User.username == payload.username, User.app_id == app.id))
    user = res.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    if user.banned:
        raise HTTPException(status_code=403, detail=f"User banned: {user.banned_reason or 'no reason'}")

    # Check license expiry if linked
    if user.license_id:
        lres = await db.execute(select(License).where(License.id == user.license_id))
        lic = lres.scalar_one_or_none()
        if lic:
            if lic.status == "banned":
                raise HTTPException(status_code=403, detail="License banned")
            if _is_expired(lic.expires_at):
                raise HTTPException(status_code=403, detail="License expired")

    if app.hwid_lock:
        if user.hwid is None:
            user.hwid = payload.hwid
        elif user.hwid != payload.hwid:
            raise HTTPException(status_code=403, detail="HWID mismatch")

    user.last_login = datetime.now(timezone.utc)
    user.ip = ip

    token = generate_session_token_value()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    sess = Session(token=token, app_id=app.id, user_id=user.id, hwid=payload.hwid, ip=ip, expires_at=expires, license_id=user.license_id)
    db.add(sess)
    await db.flush()

    return SessionResponse(success=True, message="Login successful", session_token=token, expires_at=expires)


@router.post("/{app_name}/var", response_model=MessageResponse)
async def get_var(
    app_name: str,
    payload: dict,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    var_id = payload.get("var_id")
    session_token = payload.get("session_token")
    if not var_id:
        raise HTTPException(status_code=400, detail="var_id required")
    app = await resolve_app(app_name, db, x_app_secret)
    res = await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == var_id))
    var = res.scalar_one_or_none()
    if not var:
        raise HTTPException(status_code=404, detail="Variable not found")
    if var.authed:
        if not session_token:
            raise HTTPException(status_code=401, detail="Variable requires authentication")
        sres = await db.execute(select(Session).where(Session.token == session_token, Session.app_id == app.id))
        sess = sres.scalar_one_or_none()
        if not sess or not sess.validated or _is_expired(sess.expires_at):
            raise HTTPException(status_code=401, detail="Invalid or expired session")
    return MessageResponse(success=True, message="Var fetched", data={"var_id": var.var_id, "value": var.value})


@router.post("/{app_name}/session/validate", response_model=MessageResponse)
async def validate_session(
    app_name: str,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    token = payload.get("session_token")
    if not token:
        raise HTTPException(status_code=400, detail="session_token required")
    app = await resolve_app(app_name, db, x_app_secret)
    res = await db.execute(select(Session).where(Session.token == token, Session.app_id == app.id))
    sess = res.scalar_one_or_none()
    if not sess:
        return MessageResponse(success=False, message="Invalid session")
    if _is_expired(sess.expires_at):
        return MessageResponse(success=False, message="Session expired")
    if not sess.validated:
        return MessageResponse(success=False, message="Session not validated")
    return MessageResponse(success=True, message="Session valid", data={"hwid": sess.hwid, "ip": sess.ip, "created_at": str(sess.created_at)})


@router.post("/{app_name}/check-blacklist", response_model=MessageResponse)
async def check_blacklist(
    app_name: str,
    payload: dict,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_app_secret: str | None = Header(None, alias="X-App-Secret"),
):
    hwid = payload.get("hwid")
    ip = get_client_ip(request)
    app = await resolve_app(app_name, db, x_app_secret)
    blacklisted = await is_blacklisted(app.id, hwid, ip, db)
    return MessageResponse(success=not blacklisted, message="Blacklisted" if blacklisted else "Not blacklisted", data={"blacklisted": blacklisted})
