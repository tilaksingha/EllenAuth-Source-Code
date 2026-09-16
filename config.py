"""
Project Raff — ELLEN AUTH — Central Configuration
All confidential/changeable via .env (per spec: every AI, mongo, token, app id, invite, support, webhooks)
Branding: Project Raff (project) | ELLEN AUTH (auth system, public)
Hosting-aware: unified .env (no .env_hosting), SERVER_PORT / PORT fallback, public-IP bind fix
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator

# Unified .env — single file for local+hosting (legacy .env_hosting still supported if present)
# Load order: .env_hosting (legacy) -> .env, hosting takes precedence if it exists.
try:
    from dotenv import load_dotenv
    _hosting_file = Path(".env_hosting")
    _env_file = Path(".env")
    if _hosting_file.exists():
        load_dotenv(_hosting_file, override=True)
        if _env_file.exists():
            load_dotenv(_env_file, override=False)
    elif _env_file.exists():
        load_dotenv(_env_file, override=False)
except Exception:
    pass

_ENV_FILE = ".env_hosting" if Path(".env_hosting").exists() else ".env"

class Settings(BaseSettings):
    # Branding (can be overridden via env if needed)
    project_name: str = Field(default="Project Raff", alias="PROJECT_NAME")
    auth_name: str = Field(default="ELLEN AUTH", alias="AUTH_NAME")

    # API
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    # Hosting ports — Pterodactyl allocates primary as SERVER_PORT (WispByte 10210, old fi16 26139)
    # Also supports generic PORT (Heroku/Render) for portability
    server_port: int | None = Field(default=None, alias="SERVER_PORT")
    port: int | None = Field(default=None, alias="PORT")
    # External / public info for display (never for binding) — CHANGE IN .env WHEN YOU MOVE
    hosting_node_raw: str = Field(default="", alias="HOSTING_NODE")  # e.g. FREE-EU-RO-43, fi16 (raw env value)
    public_host: str = Field(default="", alias="PUBLIC_HOST")  # e.g. 78.154.103.48
    public_url: str = Field(default="", alias="PUBLIC_URL")    # e.g. http://78.154.103.48:10210
    public_ip: str = Field(default="", alias="PUBLIC_IP")      # e.g. 78.154.103.48
    secret_key: str = Field(default="TilakBhai-2003-@AUTH-TEST", alias="SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=1440, alias="JWT_EXPIRE_MINUTES")
    mongodb_uri: str = Field(default="mongodb+srv://e4ln:orQQ8mcYrQlkxpy1@raff-auth.dulopav.mongodb.net/?appName=RAFF-AUTH", alias="MONGODB_URI")
    database_url: str = Field(default="sqlite+aiosqlite:///./raff_auth.db", alias="DATABASE_URL")
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")
    environment: str = Field(default="production", alias="ENVIRONMENT")
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    # Discord — all confidential via env (defaults ensure hosting works even if panel vars/.env missing)
    discord_token: str = Field(default="MTU0NTQxMDQyNjU4ODg5NzQwMQ.GwZsZE.rwS262CL1qP07BxMpsEb4AghXR80M4mUS4yRP0", alias="DISCORD_TOKEN")
    discord_app_id: str = Field(default="1545410426588897401", alias="DISCORD_APP_ID")
    discord_bot_id: str = Field(default="1545410426588897401", alias="DISCORD_BOT_ID")
    discord_guild_id: int | None = Field(default=None, alias="DISCORD_GUILD_ID")
    bot_prefix: str = Field(default="!", alias="BOT_PREFIX")
    owner_ids: str = Field(default="1528906280725516348,761459615408979989", alias="OWNER_IDS")
    bot_invite_link: str = Field(default="https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8", alias="BOT_INVITE_LINK")
    support_server_link: str = Field(default="https://dsc.gg/rafff", alias="SUPPORT_SERVER_LINK")
    shard_count: int = Field(default=0, alias="SHARD_COUNT")
    # Bot appearance - global vs per-guild isolation
    # — Global presence only: BOT_STATUS / BOT_STREAM_URL / BOT_STATUSES control Activity/Status (online/idle/dnd...).
    #   Global avatar/banner/bio/username are NEVER changed by code — no bot.user.edit anywhere.
    # — Per-guild appearance: /botappearance (premium+owner) uses guild.me.edit (edit_my_member) per-server only:
    #   avatar=bytes, banner=bytes, bio=str(190), nick=str — each per-guild, global untouched. Isolation verified.
    bot_status: str = Field(default="streaming", alias="BOT_STATUS")  # online / idle / dnd / invisible / streaming — default streaming for ELLEN AUTH RPC
    bot_stream_url: str | None = Field(default="https://www.twitch.tv/raff", alias="BOT_STREAM_URL")  # required if BOT_STATUS=streaming
    bot_status_text: str = Field(default="EllenAuth : Best Auth Ever", alias="BOT_STATUS_TEXT")  # single status fallback
    bot_statuses: str = Field(default='["EllenAuth : Best Auth Ever"]', alias="BOT_STATUSES")  # JSON array or comma separated: e.g. '["Listening to /help","Watching {usercount} users"]'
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
        env_file = _ENV_FILE
        env_file_encoding = "utf-8"
        extra = "ignore"

    @field_validator("discord_guild_id", mode="before")
    @classmethod
    def empty_to_none(cls, v):
        if v == "" or v == " ": return None
        if isinstance(v, str) and v.strip().isdigit():
            return int(v.strip())
        return v

    # ── Hosting-aware effective host/port (FIX for Errno 99) ───────────────
    @property
    def effective_api_host(self) -> str:
        """Always 0.0.0.0 inside containers — auto-corrects if user set public IP/host."""
        raw = (self.api_host or "0.0.0.0").strip() or "0.0.0.0"
        bad = set()
        for v in [self.public_host, self.public_ip, os.getenv("PUBLIC_HOST",""), os.getenv("PUBLIC_IP",""),
                  os.getenv("HOSTING_NODE",""), self.hosting_node_raw, self.hosting_node,
                  "37.27.141.177", "fi16.bot-hosting.cloud",
                  "78.154.103.48", "FREE-EU-RO-43"]:
            if v and v.strip():
                bad.add(v.strip())
        # Direct match or suffix (covers any future *.*.hosting.cloud / wispbyte etc)
        if raw in bad or raw.endswith(".bot-hosting.cloud") or "bot-hosting" in raw or raw.endswith(".wispbyte.com") or "wispbyte" in raw.lower():
            return "0.0.0.0"
        # If raw looks like IPv4 (contains dots) and not loopback/private, force 0.0.0.0 on hosting
        # Keeps only safe binds
        if raw in ("0.0.0.0", "127.0.0.1", "localhost"):
            return raw
        # If on hosting (SERVER_PORT set) and raw != 0.0.0.0, warn-correct to 0.0.0.0
        if (self.server_port or os.getenv("SERVER_PORT") or os.getenv("PORT")) and raw not in ("0.0.0.0",):
            # Non-zero host on hosting -> probably misconfigured public IP. Force safe bind.
            # We don't print here to avoid import cycles; caller should log.
            return "0.0.0.0"
        return raw

    @property
    def effective_api_port(self) -> int:
        """Priority: SERVER_PORT (bot-hosting.net) > PORT (generic) > API_PORT."""
        # Check env first (most authoritative, handles dynamic panel allocation)
        for key in ("SERVER_PORT", "PORT"):
            val = os.getenv(key, "")
            if val and str(val).strip().isdigit():
                try:
                    return int(str(val).strip())
                except: pass
        if self.server_port and isinstance(self.server_port, int) and 1 <= self.server_port <= 65535:
            return self.server_port
        if self.port and isinstance(self.port, int) and 1 <= self.port <= 65535:
            return self.port
        return self.api_port

    @property
    def external_host(self) -> str:
        """Human-facing host (for docs links, not binding). — reads .env so host change needs only .env edit"""
        if self.public_host and self.public_host.strip():
            return self.public_host.strip()
        ext = os.getenv("PUBLIC_HOST","").strip() or os.getenv("PUBLIC_URL","").strip()
        if ext:
            # Strip protocol
            ext = ext.replace("http://","").replace("https://","").split("/")[0].split(":")[0]
            if ext:
                return ext
        # Heuristic: if hosting, return panel host from .env / .env_hosting if known
        if self.is_hosting:
            for cand in [Path(".env_hosting"), Path(".env")]:
                if cand.exists():
                    try:
                        for line in cand.read_text().splitlines():
                            s = line.strip()
                            if s.startswith("#"):
                                continue
                            if s.startswith("PUBLIC_HOST="):
                                val = s.split("=",1)[1].strip().strip('"').strip("'")
                                if val:
                                    return val
                    except: pass
            # Fallback to HOSTING_NODE if set (WispByte FREE-EU-RO-43) — node is not host, so try public_ip
            raw_node = self.hosting_node_raw or os.getenv("HOSTING_NODE","")
            if raw_node and raw_node.strip():
                if self.public_ip and self.public_ip.strip():
                    return self.public_ip.strip()
        return "78.154.103.48" if self.is_hosting else f"127.0.0.1"

    @property
    def external_port(self) -> int:
        return self.effective_api_port

    @property
    def external_url(self) -> str:
        h = self.external_host
        p = self.external_port
        proto = "https" if str(p) in ("443","8443") else "http"
        return f"{proto}://{h}:{p}"

    @property
    def is_hosting(self) -> bool:
        """True when running on Pterodactyl / WispByte / bot-hosting.net (SERVER_PORT or .env_hosting exists)."""
        if Path(".env_hosting").exists():
            return True
        if os.getenv("SERVER_PORT"):
            return True
        if (self.hosting_node_raw and self.hosting_node_raw.strip()) or os.getenv("HOSTING_NODE","").strip():
            return True
        if self.environment.lower() == "production" and (self.server_port or self.public_host):
            return True
        return False

    @property
    def hosting_node(self) -> str:
        """e.g. FREE-EU-RO-43, fi16 for display — reads HOSTING_NODE env first."""
        raw = (self.hosting_node_raw or os.getenv("HOSTING_NODE","") or "").strip()
        if raw:
            return raw
        h = self.external_host
        if "." in h:
            return h.split(".")[0]
        return h or "local"

    @property
    def bind_display(self) -> str:
        return f"{self.effective_api_host}:{self.effective_api_port}"

    @property
    def external_display(self) -> str:
        return f"{self.external_host}:{self.external_port}"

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
DEFAULT_MAX_KEYS_PER_APP = 30
