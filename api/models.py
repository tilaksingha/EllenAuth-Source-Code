"""
RAFF AUTH — Models (from scratch, EllenAuth-inspired, Discord-owned)
Spec: Exactly two core entities required — Application & Login Credential (Key).
Application params per spec: app name, ownerid, secret, app version (plus internal id/created_at).
EllenAuth addition: seller_key (internal, for seller API) and hwid_lock/enabled for flexibility.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.database import Base

def utcnow():
    return datetime.now(timezone.utc)

class Application(Base):
    __tablename__ = "applications"
    # Internal
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # Spec-required: name, ownerid, secret — version is per-app (Task 6), client version deprecated but kept for compat
    name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # app name
    owner_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # Discord ownerid (client id)
    secret: Mapped[str] = mapped_column(String(128), nullable=False)  # app secret (mirrors client secret)
    version: Mapped[str] = mapped_column(String(32), nullable=False, default="1.0")  # per-app version
    seller_key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)  # seller API token
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    hwid_lock: Mapped[bool] = mapped_column(Boolean, default=True)
    # Phase 1: Maintenance / pause + auto-update storage (additive, defaults preserve existing behavior)
    paused: Mapped[bool] = mapped_column(Boolean, default=False)
    pause_message: Mapped[str] = mapped_column(String(255), default="Application is currently under maintenance.")
    download_link: Mapped[str] = mapped_column(String(512), default="")
    app_hash: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    licenses: Mapped[list["License"]] = relationship(back_populates="app", cascade="all, delete-orphan")
    users: Mapped[list["User"]] = relationship(back_populates="app", cascade="all, delete-orphan")
    variables: Mapped[list["AppVariable"]] = relationship(back_populates="app", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_app_name_owner", "name", "owner_id", unique=True),)

class Subscription(Base):
    """Subscription — shared across all apps per ownerid (same hierarchy as Application). Default 'default' level 0 (Task5)."""
    __tablename__ = "subscriptions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    owner_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # client ownerid
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (Index("idx_sub_owner_name", "owner_id", "name", unique=True),)

class License(Base):
    """Login Credential (Key) — per-key hwid_lock (replaces per-app). Now with subscription. Task5 default 0."""
    __tablename__ = "licenses"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)  # RAFF-XXXX-...
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    level: Mapped[int] = mapped_column(Integer, default=0)
    subscription: Mapped[str | None] = mapped_column(String(64), nullable=True, default="default")  # subscription name
    subscription_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)  # None = lifetime
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    hwid: Mapped[str | None] = mapped_column(String(128), nullable=True)  # bound on first use
    hwid_lock: Mapped[bool] = mapped_column(Boolean, default=True)  # per-key HWID lock
    status: Mapped[str] = mapped_column(String(16), default="active")
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    uses: Mapped[int] = mapped_column(Integer, default=0)
    app: Mapped["Application"] = relationship(back_populates="licenses")

class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username: Mapped[str] = mapped_column(String(64), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    hwid: Mapped[str | None] = mapped_column(String(128), nullable=True)
    license_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("licenses.id", ondelete="SET NULL"), nullable=True)
    subscription: Mapped[str | None] = mapped_column(String(64), nullable=True, default="default")
    subscription_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    level: Mapped[int] = mapped_column(Integer, default=0)
    banned: Mapped[bool] = mapped_column(Boolean, default=False)
    banned_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    app: Mapped["Application"] = relationship(back_populates="users")
    __table_args__ = (Index("idx_user_app_username", "app_id", "username", unique=True),)

class Session(Base):
    __tablename__ = "sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    token: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False)
    license_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("licenses.id", ondelete="CASCADE"), nullable=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    hwid: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    validated: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

class AppVariable(Base):
    __tablename__ = "app_variables"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    var_id: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    authed: Mapped[bool] = mapped_column(Boolean, default=False)
    app: Mapped["Application"] = relationship(back_populates="variables")
    __table_args__ = (Index("idx_var_app_varid", "app_id", "var_id", unique=True),)

class Blacklist(Base):
    __tablename__ = "blacklists"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    hwid: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Chat(Base):
    """In-App Chat — per-app, per-channel messages (Phase 1)."""
    __tablename__ = "chats"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    app_id: Mapped[str] = mapped_column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    ownerid: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    sender: Mapped[str] = mapped_column(String(64), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    __table_args__ = (Index("idx_chat_app_channel", "app_id", "channel"),)
