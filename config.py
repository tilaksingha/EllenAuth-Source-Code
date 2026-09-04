"""
RAFF AUTH — Central Configuration
Hierarchy: owner (OWNER_IDS) -> clients (discord_id + static ownerid 10char) -> apps (name+ownerid+secret+version) -> keys
HWID via WindowsIdentity.GetCurrent().User.Value (KeyAuth.cs) for C#; other langs hash fallback.
MongoDB 7 primary; SQLite fallback if MONGODB_URI empty (for local dev).
"""
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator

class Settings(BaseSettings):
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    secret_key: str = Field(default="change-me-64-chars-random", alias="SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=1440, alias="JWT_EXPIRE_MINUTES")
    # DB: Mongo preferred, SQLite fallback for dev without internet
    mongodb_uri: str = Field(default="", alias="MONGODB_URI")
    # Backwards compat: DATABASE_URL still read but mongodb_uri preferred
    database_url: str = Field(default="sqlite+aiosqlite:///./raff_auth.db", alias="DATABASE_URL")
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    discord_token: str = Field(default="", alias="DISCORD_TOKEN")
    discord_guild_id: int | None = Field(default=None, alias="DISCORD_GUILD_ID")
    bot_prefix: str = Field(default="!", alias="BOT_PREFIX")
    owner_ids: str = Field(default="", alias="OWNER_IDS")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @field_validator("discord_guild_id", mode="before")
    @classmethod
    def empty_to_none(cls, v):
        if v == "" or v == " ": return None
        if isinstance(v, str) and v.strip().isdigit():
            return int(v.strip())
        return v

    @property
    def owner_id_list(self) -> list[str]:
        if not self.owner_ids:
            return []
        return [x.strip() for x in self.owner_ids.split(",") if x.strip()]

    @property
    def is_mongo(self) -> bool:
        return bool(self.mongodb_uri and "mongodb" in self.mongodb_uri.lower())

settings = Settings()
BOT_ID = "1545410426588897401"
# Default limits per spec
DEFAULT_MAX_APPS = 1
DEFAULT_MAX_KEYS_PER_APP = 50
