"""
Project Raff — ELLEN AUTH — Custom Emojis
All emojis used by bot (branding, status, actions). Changeable via file or env EMOJI_*.
Supports both Unicode and custom Discord emojis (<:name:id> / <a:name:id>).
For Pterodactyl/hosting, set EMOJI_* in .env to override.
"""
import os

# --- Brand ---
BRAND = os.getenv("EMOJI_BRAND", "🔐")
ELLEN = os.getenv("EMOJI_ELLEN", "✨")
RAFF = os.getenv("EMOJI_RAFF", "💜")

# --- Status ---
SUCCESS = os.getenv("EMOJI_SUCCESS", "✅")
ERROR = os.getenv("EMOJI_ERROR", "❌")
WARN = os.getenv("EMOJI_WARN", "⚠️")
INFO = os.getenv("EMOJI_INFO", "ℹ️")
LOADING = os.getenv("EMOJI_LOADING", "⏳")
ONLINE = os.getenv("EMOJI_ONLINE", "🟢")
OFFLINE = os.getenv("EMOJI_OFFLINE", "🔴")
IDLE = os.getenv("EMOJI_IDLE", "🟡")

# --- Hierarchy ---
OWNER = os.getenv("EMOJI_OWNER", "👑")
CLIENT = os.getenv("EMOJI_CLIENT", "👤")
APPLICATION = os.getenv("EMOJI_APPLICATION", "📦")
KEY = os.getenv("EMOJI_KEY", "🔑")
SESSION = os.getenv("EMOJI_SESSION", "📡")
VARIABLE = os.getenv("EMOJI_VARIABLE", "🔧")

# --- Actions ---
CREATE = os.getenv("EMOJI_CREATE", "🆕")
DELETE = os.getenv("EMOJI_DELETE", "🗑️")
BAN = os.getenv("EMOJI_BAN", "🔨")
UNBAN = os.getenv("EMOJI_UNBAN", "🔓")
PAUSE = os.getenv("EMOJI_PAUSE", "⏸️")
RESET = os.getenv("EMOJI_RESET", "🔄")
EDIT = os.getenv("EMOJI_EDIT", "✏️")
LIST = os.getenv("EMOJI_LIST", "📋")
STATS = os.getenv("EMOJI_STATS", "📊")
SHARD = os.getenv("EMOJI_SHARD", "🔷")

# --- HWID / Auth ---
HWID = os.getenv("EMOJI_HWID", "🖥️")
AUTH = os.getenv("EMOJI_AUTH", "🔒")
PREMIUM = os.getenv("EMOJI_PREMIUM", "💎")
CROWN = os.getenv("EMOJI_CROWN", "👑")

# --- Webhook / Logs ---
WEBHOOK = os.getenv("EMOJI_WEBHOOK", "📡")
SHARD_READY = os.getenv("EMOJI_SHARD_READY", "🟩")
SHARD_RECONNECT = os.getenv("EMOJI_SHARD_RECONNECT", "🟨")
SHARD_RESUME = os.getenv("EMOJI_SHARD_RESUME", "🟦")
SHARD_DISCONNECT = os.getenv("EMOJI_SHARD_DISCONNECT", "🟥")

# --- Misc ---
LINK = os.getenv("EMOJI_LINK", "🔗")
SUPPORT = os.getenv("EMOJI_SUPPORT", "💬")
INVITE = os.getenv("EMOJI_INVITE", "📨")
HELP = os.getenv("EMOJI_HELP", "📖")

# Example custom Discord emojis (uncomment and set IDs):
# SUCCESS = "<:success:1234567890123456789>"
# ERROR = "<:error:1234567890123456790>"
# BRAND = "<:ellen:1234567890123456791>"

EMOJIS = {
    "brand": BRAND, "ellen": ELLEN, "raff": RAFF,
    "success": SUCCESS, "error": ERROR, "warn": WARN, "info": INFO, "loading": LOADING,
    "owner": OWNER, "client": CLIENT, "application": APPLICATION, "key": KEY,
    "premium": PREMIUM, "hwid": HWID, "auth": AUTH,
    "create": CREATE, "delete": DELETE, "ban": BAN, "unban": UNBAN, "pause": PAUSE, "reset": RESET, "edit": EDIT,
    "shard": SHARD, "shard_ready": SHARD_READY, "shard_reconnect": SHARD_RECONNECT, "shard_resume": SHARD_RESUME,
}
