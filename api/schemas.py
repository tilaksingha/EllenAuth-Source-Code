"""
RAFF AUTH - Pydantic Schemas
"""
from datetime import datetime
from pydantic import BaseModel, Field


# --- Application ---
class AppCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=64, description="Unique app name per owner")
    version: str = Field(default="1.0", max_length=32)
    hwid_lock: bool = True


class AppResponse(BaseModel):
    id: str
    name: str
    owner_id: str
    secret: str
    seller_key: str
    version: str
    hwid_lock: bool
    enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AppPublic(BaseModel):
    id: str
    name: str
    version: str
    hwid_lock: bool
    enabled: bool


# --- Licenses ---
class LicenseCreate(BaseModel):
    amount: int = Field(default=1, ge=1, le=100)
    level: int = Field(default=1, ge=1, le=10)
    duration_days: int | None = Field(default=30, description="None = lifetime, 0 = lifetime")
    note: str | None = None
    # optional custom key prefix
    prefix: str | None = None


class LicenseResponse(BaseModel):
    id: str
    key: str
    app_id: str
    level: int
    duration_days: int | None
    expires_at: datetime | None
    hwid: str | None
    status: str
    note: str | None
    created_at: datetime
    uses: int

    class Config:
        from_attributes = True


class LicenseAction(BaseModel):
    key: str


class HWIDReset(BaseModel):
    key: str


# --- Customer ---
class InitRequest(BaseModel):
    # client sends secret for verification?
    secret: str | None = None
    version: str


class LicenseLoginRequest(BaseModel):
    key: str = Field(..., description="License key RAFF-XXXX-...")
    hwid: str = Field(..., min_length=2, max_length=128)
    version: str | None = None


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)
    key: str = Field(..., description="License key to consume")
    hwid: str = Field(..., min_length=2, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str
    hwid: str


class VarRequest(BaseModel):
    var_id: str
    session_token: str | None = None  # optional proof of auth


# --- Generic ---
class MessageResponse(BaseModel):
    success: bool
    message: str
    data: dict | None = None


class SessionResponse(BaseModel):
    success: bool
    message: str
    session_token: str | None = None
    expires_at: datetime | None = None
    info: dict | None = None
