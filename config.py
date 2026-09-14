"""
Project Raff — ELLEN AUTH — Central Configuration
All confidential/changeable via .env (per spec: every AI, mongo, token, app id, invite, support, webhooks)
Branding: Project Raff (project) | ELLEN AUTH (auth system, public)
"""
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator

class Settings(BaseSettings):
    # Branding (can be overridden via env if needed)
    project_name: str = Field(default="Project Raff", alias="PROJECT_NAME")
    auth_name: str = Field(default="ELLEN AUTH", alias="AUTH_NAME")

    # API
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    secret_key: str = Field(default="change-me-64-chars-random", alias="SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=1440, alias="JWT_EXPIRE_MINUTES")
    mongodb_uri: str = Field(default="", alias="MONGODB_URI")
    database_url: str = Field(default="sqlite+aiosqlite:///./raff_auth.db", alias="DATABASE_URL")
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    # Discord — all confidential via env
    discord_token: str = Field(default="", alias="DISCORD_TOKEN")
    discord_app_id: str = Field(default="1545410426588897401", alias="DISCORD_APP_ID")
    discord_bot_id: str = Field(default="1545410426588897401", alias="DISCORD_BOT_ID")
    discord_guild_id: int | None = Field(default=None, alias="DISCORD_GUILD_ID")
    bot_prefix: str = Field(default="!", alias="BOT_PREFIX")
    owner_ids: str = Field(default="", alias="OWNER_IDS")
    bot_invite_link: str = Field(default="https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8", alias="BOT_INVITE_LINK")
    support_server_link: str = Field(default="https://discord.gg/raff", alias="SUPPORT_SERVER_LINK")
    shard_count: int = Field(default=0, alias="SHARD_COUNT")
    # Bot appearance - global vs per-guild isolation
    # — Global presence only: BOT_STATUS / BOT_STREAM_URL / BOT_STATUSES control Activity/Status (online/idle/dnd...).
    #   Global avatar/banner/bio/username are NEVER changed by code — no bot.user.edit anywhere.
    # — Per-guild appearance: /botappearance (premium+owner) uses guild.me.edit (edit_my_member) per-server only:
    #   avatar=bytes, banner=bytes, bio=str(190), nick=str — each per-guild, global untouched. Isolation verified.
    bot_status: str = Field(default="online", alias="BOT_STATUS")  # online / idle / dnd / invisible / streaming
    bot_stream_url: str | None = Field(default=None, alias="BOT_STREAM_URL")  # required if BOT_STATUS=streaming
    bot_status_text: str = Field(default="", alias="BOT_STATUS_TEXT")  # single status fallback
    bot_statuses: str = Field(default="", alias="BOT_STATUSES")  # JSON array or comma separated: e.g. '["Listening to /help","Watching {usercount} users"]'
    # Per-guild bot appearance (avatar/banner/bio/nick) is via /botappearance command (premium+owner) — guild.me.edit only, global untouched

    # AI — all confidential via env (per spec: every AI we use)
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    google_api_key: str = Field(default="", alias="GOOGLE_API_KEY")
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    mistral_api_key: str = Field(default="", alias="MISTRAL_API_KEY")

    # Webhooks — 7 separate per type, 7th is shard
    webhook_auth: str = Field(default="", alias="WEBHOOK_AUTH")               # 1 auth events
    webhook_client: str = Field(default="", alias="WEBHOOK_CLIENT")           # 2 client
    webhook_application: str = Field(default="", alias="WEBHOOK_APPLICATION") # 3 application
    webhook_license: str = Field(default="", alias="WEBHOOK_LICENSE")         # 4 license
    webhook_admin: str = Field(default="", alias="WEBHOOK_ADMIN")             # 5 admin/var
    webhook_owner: str = Field(default="", alias="WEBHOOK_OWNER")             # 6 owner/premium/limits
    webhook_shard: str = Field(default="", alias="WEBHOOK_SHARD")             # 7 shard

    # Legacy single webhook compat (if user sets WEBHOOK_1 etc)
    webhook_1: str = Field(default="", alias="WEBHOOK_1")
    webhook_2: str = Field(default="", alias="WEBHOOK_2")
    webhook_3: str = Field(default="", alias="WEBHOOK_3")
    webhook_4: str = Field(default="", alias="WEBHOOK_4")
    webhook_5: str = Field(default="", alias="WEBHOOK_5")
    webhook_6: str = Field(default="", alias="WEBHOOK_6")
    webhook_7: str = Field(default="", alias="WEBHOOK_7")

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
        if not self.owner_ids: return []
        return [x.strip() for x in self.owner_ids.split(",") if x.strip()]

    @property
    def is_mongo(self) -> bool:
        return bool(self.mongodb_uri and "mongodb" in self.mongodb_uri.lower())

    def webhook_for(self, kind: str) -> str:
        # Map kind to webhook url, fallback to legacy WEBHOOK_1..7 if named not set
        mapping = {
            "auth": self.webhook_auth or self.webhook_1,
            "client": self.webhook_client or self.webhook_2,
            "application": self.webhook_application or self.webhook_3,
            "license": self.webhook_license or self.webhook_4,
            "admin": self.webhook_admin or self.webhook_5,
            "owner": self.webhook_owner or self.webhook_6,
            "shard": self.webhook_shard or self.webhook_7,
        }
        return mapping.get(kind, "")

    @property
    def bot_statuses_list(self) -> list[str]:
        # Parse BOT_STATUSES as JSON array or comma separated, fallback to BOT_STATUS_TEXT, then defaults
        raw = (self.bot_statuses or "").strip()
        if raw:
            # Try JSON
            try:
                import json as _j
                v = _j.loads(raw)
                if isinstance(v, list):
                    return [str(x).strip() for x in v if str(x).strip()]
            except: pass
            # Fallback comma / semicolon / newline
            for sep in [";", "\n"]:
                if sep in raw:
                    return [p.strip() for p in raw.split(sep) if p.strip()]
            if "," in raw:
                return [p.strip() for p in raw.split(",") if p.strip()]
            return [raw]
        if self.bot_status_text and self.bot_status_text.strip():
            return [self.bot_status_text.strip()]
        # Defaults — rotated every 10s, supports placeholders {usercount} {servercount} {uptime}
        return [
            "Listening to /help",
            "Watching {usercount} users",
            "Playing with ELLEN AUTH",
            "Watching {servercount} servers",
        ]

    @property
    def bot_status_resolved(self) -> str:
        s = (self.bot_status or "online").lower().strip()
        if s in ("online","idle","dnd","invisible","offline","streaming"):
            return s
        return "online"

settings = Settings()
BOT_ID = settings.discord_bot_id or "1545410426588897401"
APP_ID = settings.discord_app_id or BOT_ID
DEFAULT_MAX_APPS = 1
DEFAULT_MAX_KEYS_PER_APP = 50
