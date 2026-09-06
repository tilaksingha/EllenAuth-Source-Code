"""
Project Raff — ELLEN AUTH — Custom Emojis (from emoji servers)
Bot is added to emoji servers, these are usable everywhere.
Animated: <a:name:id> , Static: <:name:id>
"""
import os

# --- Core brand / status (custom where supplied) ---
BRAND = os.getenv("EMOJI_BRAND", "<a:Tick:1464029649620307970>")  # blue tick animated as brand
ELLEN = os.getenv("EMOJI_ELLEN", "<a:Tick:1464029649620307970>")
RAFF = os.getenv("EMOJI_RAFF", "<:weed:1542141541722628179>")

# Status - using provided check/cross
SUCCESS = os.getenv("EMOJI_SUCCESS", "<:check:1466333427304497153>")  # green static check
SUCCESS_ANIM = os.getenv("EMOJI_SUCCESS_ANIM", "<a:Tick:1464029649620307970>")  # blue tick animated
ERROR = os.getenv("EMOJI_ERROR", "<:x_cross:1499466025492545556>")  # cross wrong red
ERROR_RED = os.getenv("EMOJI_ERROR_RED", "<:x_tick:1499465998179373236>")  # x_tick red static
WARN = os.getenv("EMOJI_WARN", "⚠️")
INFO = os.getenv("EMOJI_INFO", "<:info:1489151388830142524>")
LOADING = os.getenv("EMOJI_LOADING", "<a:loading:1489152375531769887>")
ONLINE = os.getenv("EMOJI_ONLINE", "<:check:1466333427304497153>")
OFFLINE = os.getenv("EMOJI_OFFLINE", "<:x_cross:1499466025492545556>")
IDLE = os.getenv("EMOJI_IDLE", "<a:1min:1543046641534111744>")

# --- Hierarchy ---
OWNER = os.getenv("EMOJI_OWNER", "<:owner:1489151600680370206>")
CLIENT = os.getenv("EMOJI_CLIENT", "<:user:1466123380209221890>")
USER = os.getenv("EMOJI_USER", "<:user:1466123380209221890>")
APPLICATION = os.getenv("EMOJI_APPLICATION", "<:server:1489151955992576092>")
KEY = os.getenv("EMOJI_KEY", "<:premium:1489151775872122911>")
SESSION = os.getenv("EMOJI_SESSION", "<a:Pingg:1500695882922852493>")
VARIABLE = os.getenv("EMOJI_VARIABLE", "<a:settings:1544754613591212134>")
SERVER = os.getenv("EMOJI_SERVER", "<:server:1489151955992576092>")

# --- Actions ---
CREATE = os.getenv("EMOJI_CREATE", "<:new1:1499904554953605351><:new2:1499904594904350902>")  # new full
NEW = os.getenv("EMOJI_NEW", "<:new1:1499904554953605351><:new2:1499904594904350902>")
UPDATE = os.getenv("EMOJI_UPDATE", "<:update_1:1499904247200747590><:update_2:1499904288229560451>")
DELETE = os.getenv("EMOJI_DELETE", "<:x_cross:1499466025492545556>")
BAN = os.getenv("EMOJI_BAN", "<:x_cross:1499466025492545556>")
UNBAN = os.getenv("EMOJI_UNBAN", "<:check:1466333427304497153>")
PAUSE = os.getenv("EMOJI_PAUSE", "<a:1min:1543046641534111744>")
RESET = os.getenv("EMOJI_RESET", "<a:loading:1489152375531769887>")
EDIT = os.getenv("EMOJI_EDIT", "<a:settings:1544754613591212134>")
LIST = os.getenv("EMOJI_LIST", "<:filters:1499439571648381041>")
STATS = os.getenv("EMOJI_STATS", "<:server:1489151955992576092>")
SHARD = os.getenv("EMOJI_SHARD", "<:server:1489151955992576092>")
DOT = os.getenv("EMOJI_DOT", "<:dot:1489151103051239567>")

# --- HWID / Auth ---
HWID = os.getenv("EMOJI_HWID", "<a:settings:1544754613591212134>")
AUTH = os.getenv("EMOJI_AUTH", "<:premium:1489151775872122911>")
PREMIUM = os.getenv("EMOJI_PREMIUM", "<:premium:1489151775872122911>")
CROWN = os.getenv("EMOJI_CROWN", "<:owner:1489151600680370206>")

# --- Webhook / Logs ---
WEBHOOK = os.getenv("EMOJI_WEBHOOK", "<:FakeNitroEmoji:1483130979806609429>")
SHARD_READY = os.getenv("EMOJI_SHARD_READY", "<:check:1466333427304497153>")
SHARD_RECONNECT = os.getenv("EMOJI_SHARD_RECONNECT", "<a:1min:1543046641534111744>")
SHARD_RESUME = os.getenv("EMOJI_SHARD_RESUME", "<a:Pingg:1500695882922852493>")
SHARD_DISCONNECT = os.getenv("EMOJI_SHARD_DISCONNECT", "<:x_cross:1499466025492545556>")

# --- Misc ---
PING = os.getenv("EMOJI_PING", "<a:Pingg:1500695882922852493>")
SETTINGS = os.getenv("EMOJI_SETTINGS", "<a:settings:1544754613591212134>")
LINK = os.getenv("EMOJI_LINK", "<:FakeNitroEmoji:1483130979806609429>")
SUPPORT = os.getenv("EMOJI_SUPPORT", "<:meow:1480945099306438718>")  # huh
INVITE = os.getenv("EMOJI_INVITE", "<:weed:1542141541722628179>")
HELP = os.getenv("EMOJI_HELP", "<:info:1489151388830142524>")
TIMER = os.getenv("EMOJI_TIMER", "<a:1min:1543046641534111744>")
FILTERS = os.getenv("EMOJI_FILTERS", "<:filters:1499439571648381041>")
WEED = os.getenv("EMOJI_WEED", "<:weed:1542141541722628179>")
MEOW = os.getenv("EMOJI_MEOW", "<:meow:1480945099306438718>")
TICK = os.getenv("EMOJI_TICK", "<a:Tick:1464029649620307970>")
CHECK = os.getenv("EMOJI_CHECK", "<:check:1466333427304497153>")
X_TICK = os.getenv("EMOJI_X_TICK", "<:x_tick:1499465998179373236>")
X_CROSS = os.getenv("EMOJI_X_CROSS", "<:x_cross:1499466025492545556>")
USER_EMOJI = os.getenv("EMOJI_USER_EMOJI", "<:user:1466123380209221890>")
FAKENITRO = os.getenv("EMOJI_FAKENITRO", "<:FakeNitroEmoji:1483130979806609429>")
NEW1 = os.getenv("EMOJI_NEW1", "<:new1:1499904554953605351>")
NEW2 = os.getenv("EMOJI_NEW2", "<:new2:1499904594904350902>")
UPDATE_1 = os.getenv("EMOJI_UPDATE_1", "<:update_1:1499904247200747590>")
UPDATE_2 = os.getenv("EMOJI_UPDATE_2", "<:update_2:1499904288229560451>")

# Combined
NEW_FULL = f"{NEW1}{NEW2}"
UPDATE_FULL = f"{UPDATE_1}{UPDATE_2}"

EMOJIS = {
    "brand": BRAND, "ellen": ELLEN, "raff": RAFF,
    "success": SUCCESS, "success_anim": SUCCESS_ANIM, "error": ERROR, "warn": WARN, "info": INFO, "loading": LOADING,
    "owner": OWNER, "client": CLIENT, "application": APPLICATION, "key": KEY, "server": SERVER, "user": USER,
    "premium": PREMIUM, "hwid": HWID, "auth": AUTH,
    "create": CREATE, "new": NEW, "update": UPDATE, "delete": DELETE, "ban": BAN, "unban": UNBAN, "pause": PAUSE, "reset": RESET, "edit": EDIT,
    "shard": SHARD, "shard_ready": SHARD_READY, "shard_reconnect": SHARD_RECONNECT, "shard_resume": SHARD_RESUME,
    "ping": PING, "settings": SETTINGS, "dot": DOT, "filters": FILTERS, "timer": TIMER,
}
