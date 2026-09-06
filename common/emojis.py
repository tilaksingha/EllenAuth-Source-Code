"""
Project Raff — ELLEN AUTH — Custom Emojis (from emoji servers)
All emojis below are custom Discord emojis provided — used throughout bot responses for classy look.
Override via env EMOJI_* if needed.
"""
import os

# Provided Custom Emojis
# blue tick [animated]  <a:Tick:1464029649620307970>
TICK_ANIM = os.getenv("EMOJI_TICK_ANIM", "<a:Tick:1464029649620307970>")
# 1 min timer <a:1min:1543046641534111744>
ONE_MIN = os.getenv("EMOJI_ONE_MIN", "<a:1min:1543046641534111744>")
# ping <a:Pingg:1500695882922852493>
PING_EMOJI = os.getenv("EMOJI_PING", "<a:Pingg:1500695882922852493>")
# settings <a:settings:1544754613591212134>
SETTINGS = os.getenv("EMOJI_SETTINGS", "<a:settings:1544754613591212134>")
# weed <:weed:1542141541722628179>
WEED = os.getenv("EMOJI_WEED", "<:weed:1542141541722628179>")
# check mark [green , static] <:check:1466333427304497153>
CHECK_GREEN = os.getenv("EMOJI_CHECK_GREEN", "<:check:1466333427304497153>")
# check mark [red, static] <:x_tick:1499465998179373236>
X_TICK = os.getenv("EMOJI_X_TICK", "<:x_tick:1499465998179373236>")
# cross [wrong , red , static]  <:x_cross:1499466025492545556>
X_CROSS = os.getenv("EMOJI_X_CROSS", "<:x_cross:1499466025492545556>")
# user <:user:1466123380209221890>
USER_EMOJI = os.getenv("EMOJI_USER", "<:user:1466123380209221890>")
# huh <:meow:1480945099306438718>
MEOW = os.getenv("EMOJI_MEOW", "<:meow:1480945099306438718>")
# web <:FakeNitroEmoji:1483130979806609429>
WEB_EMOJI = os.getenv("EMOJI_WEB", "<:FakeNitroEmoji:1483130979806609429>")
# new [first half] <:new1:1499904554953605351> + second <:new2:1499904594904350902>
NEW1 = os.getenv("EMOJI_NEW1", "<:new1:1499904554953605351>")
NEW2 = os.getenv("EMOJI_NEW2", "<:new2:1499904594904350902>")
NEW = f"{NEW1}{NEW2}"
# update [first+second parts] <:update_1:1499904247200747590><:update_2:1499904288229560451>
UPDATE_1 = os.getenv("EMOJI_UPDATE1", "<:update_1:1499904247200747590>")
UPDATE_2 = os.getenv("EMOJI_UPDATE2", "<:update_2:1499904288229560451>")
UPDATE = f"{UPDATE_1}{UPDATE_2}"
# loading <a:loading:1489152375531769887>
LOADING = os.getenv("EMOJI_LOADING", "<a:loading:1489152375531769887>")
# premium <:premium:1489151775872122911>
PREMIUM = os.getenv("EMOJI_PREMIUM", "<:premium:1489151775872122911>")
# owner <:owner:1489151600680370206>
OWNER = os.getenv("EMOJI_OWNER", "<:owner:1489151600680370206>")
# dot <:dot:1489151103051239567>
DOT = os.getenv("EMOJI_DOT", "<:dot:1489151103051239567>")
# filters <:filters:1499439571648381041>
FILTERS = os.getenv("EMOJI_FILTERS", "<:filters:1499439571648381041>")
# info <:info:1489151388830142524>
INFO = os.getenv("EMOJI_INFO", "<:info:1489151388830142524>")
# server <:server:1489151955992576092>
SERVER = os.getenv("EMOJI_SERVER", "<:server:1489151955992576092>")

# --- Aliases for backward compat / branded usage (where applicable) ---
# Brand
BRAND = os.getenv("EMOJI_BRAND", TICK_ANIM)  # blue tick animated as brand
ELLEN = os.getenv("EMOJI_ELLEN", TICK_ANIM)
RAFF = os.getenv("EMOJI_RAFF", PREMIUM)

# Status — use custom checks
SUCCESS = os.getenv("EMOJI_SUCCESS", CHECK_GREEN)   # green check
ERROR = os.getenv("EMOJI_ERROR", X_CROSS)           # red cross
WARN = os.getenv("EMOJI_WARN", X_TICK)              # red tick as warn
ONLINE = os.getenv("EMOJI_ONLINE", CHECK_GREEN)
OFFLINE = os.getenv("EMOJI_OFFLINE", X_CROSS)
IDLE = os.getenv("EMOJI_IDLE", ONE_MIN)

# Hierarchy
CLIENT = USER_EMOJI
APPLICATION = os.getenv("EMOJI_APPLICATION", DOT)  # dot for app
KEY = os.getenv("EMOJI_KEY", CHECK_GREEN)
SESSION = os.getenv("EMOJI_SESSION", WEB_EMOJI)
VARIABLE = os.getenv("EMOJI_VARIABLE", SETTINGS)

# Actions
CREATE = os.getenv("EMOJI_CREATE", NEW)
DELETE = os.getenv("EMOJI_DELETE", X_CROSS)
BAN = os.getenv("EMOJI_BAN", X_TICK)
UNBAN = os.getenv("EMOJI_UNBAN", CHECK_GREEN)
PAUSE = os.getenv("EMOJI_PAUSE", ONE_MIN)
RESET = os.getenv("EMOJI_RESET", UPDATE)
EDIT = os.getenv("EMOJI_EDIT", UPDATE)
LIST = os.getenv("EMOJI_LIST", FILTERS)
STATS = os.getenv("EMOJI_STATS", SERVER)
SHARD = os.getenv("EMOJI_SHARD", SERVER)
HWID = os.getenv("EMOJI_HWID", DOT)
AUTH = os.getenv("EMOJI_AUTH", TICK_ANIM)
CROWN = os.getenv("EMOJI_CROWN", OWNER)
WEBHOOK = os.getenv("EMOJI_WEBHOOK", WEB_EMOJI)
SHARD_READY = os.getenv("EMOJI_SHARD_READY", CHECK_GREEN)
SHARD_RECONNECT = os.getenv("EMOJI_SHARD_RECONNECT", ONE_MIN)
SHARD_RESUME = os.getenv("EMOJI_SHARD_RESUME", TICK_ANIM)
SHARD_DISCONNECT = os.getenv("EMOJI_SHARD_DISCONNECT", X_CROSS)
LINK = os.getenv("EMOJI_LINK", WEB_EMOJI)
SUPPORT = os.getenv("EMOJI_SUPPORT", INFO)
INVITE = os.getenv("EMOJI_INVITE", TICK_ANIM)
HELP = os.getenv("EMOJI_HELP", INFO)
PING = PING_EMOJI
SETTINGS_EMOJI = SETTINGS

# Full dict for dynamic use
EMOJIS = {
    "tick_anim": TICK_ANIM, "one_min": ONE_MIN, "ping": PING_EMOJI, "settings": SETTINGS,
    "weed": WEED, "check_green": CHECK_GREEN, "x_tick": X_TICK, "x_cross": X_CROSS,
    "user": USER_EMOJI, "meow": MEOW, "web": WEB_EMOJI, "new1": NEW1, "new2": NEW2, "new": NEW,
    "update1": UPDATE_1, "update2": UPDATE_2, "update": UPDATE, "loading": LOADING,
    "premium": PREMIUM, "owner": OWNER, "dot": DOT, "filters": FILTERS, "info": INFO, "server": SERVER,
    "brand": BRAND, "success": SUCCESS, "error": ERROR, "warn": WARN,
    "client": CLIENT, "application": APPLICATION, "key": KEY,
}
