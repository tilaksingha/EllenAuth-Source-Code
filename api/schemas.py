"""
RAFF AUTH — Schemas (Application + Key only per spec, extended with vars/seller)
"""
from datetime import datetime
from pydantic import BaseModel, Field

class AppCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=64)  # app name
    version: str = Field(default="1.0")  # app version
    hwid_lock: bool = True

class AppResponse(BaseModel):
    id: str
    name: str
    owner_id: str  # ownerid
    secret: str  # secret
    seller_key: str
    version: str
    hwid_lock: bool
    enabled: bool
    created_at: datetime
    class Config:
        from_attributes = True

class LicenseCreate(BaseModel):
    amount: int = Field(default=1, ge=1, le=99990)
    level: int = Field(default=0, ge=0, le=9999)
    duration_days: int | None = Field(default=30)
    note: str | None = None
    prefix: str | None = None

class LicenseResponse(BaseModel):
    id: str; key: str; app_id: str; level: int
    duration_days: int | None; expires_at: datetime | None
    hwid: str | None; status: str; note: str | None; created_at: datetime; uses: int
    class Config:
        from_attributes = True

class InitRequest(BaseModel):
    secret: str | None = None
    version: str

class LicenseLoginRequest(BaseModel):
    key: str; hwid: str; version: str | None = None

class RegisterRequest(BaseModel):
    username: str; password: str; key: str; hwid: str

class LoginRequest(BaseModel):
    username: str; password: str; hwid: str

class MessageResponse(BaseModel):
    success: bool; message: str; data: dict | None = None

class SessionResponse(BaseModel):
    success: bool; message: str; session_token: str | None = None; expires_at: datetime | None = None; info: dict | None = None
