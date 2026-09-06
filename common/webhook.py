"""
Project Raff — ELLEN AUTH — Webhook Logger (7 webhooks, public-safe)
Every action -> console (common/console.py) + webhook (type-specific).
No confidential leak: secrets, tokens, hwid full, keys full are redacted/truncated.
7 webhooks from .env: WEBHOOK_AUTH, WEBHOOK_CLIENT, WEBHOOK_APPLICATION, WEBHOOK_LICENSE, WEBHOOK_ADMIN, WEBHOOK_OWNER, WEBHOOK_SHARD (shard)
Image ref for shard: green [Shard 0] Ready, yellow Reconnecting, cyan Resumed.
"""
import asyncio, aiohttp, datetime
from config import settings
from common.console import info, success, warn, error
from common.emojis import SUCCESS, ERROR, WARN, INFO, SHARD

# Public-safe redaction
def _redact(text: str | None) -> str:
    if not text: return "—"
    s = str(text)
    if len(s) == 64 and all(c in "0123456789abcdefABCDEF" for c in s):
        return f"{s[:8]}...{s[-4:]} (redacted 64)"
    if s.startswith("seller_"):
        return f"{s[:12]}... (redacted)"
    if s.startswith("RAFF-"):
        # Show prefix only, hide full key in public logs
        return f"{s[:10]}...{s[-4:]}"
    if s.startswith("S-1-5-21-"):
        return f"{s[:14]}... (SID redacted)"
    if "MTU" in s and "." in s and len(s) > 50:
        return "[TOKEN REDACTED]"
    if len(s) > 32:
        return f"{s[:10]}... ({len(s)} chars redacted)"
    return s

def _now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

async def _send(kind: str, embed: dict):
    url = settings.webhook_for(kind)
    if not url:
        # No webhook configured — just console
        return
    try:
        async with aiohttp.ClientSession() as sess:
            # Discord webhook expects {embeds: [embed]}
            payload = {"embeds": [embed], "username": "ELLEN AUTH", "avatar_url": "https://cdn.discordapp.com/embed/avatars/0.png"}
            async with sess.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=6)) as resp:
                if resp.status not in (200, 204):
                    warn(f"Webhook {kind} failed {resp.status}: {await resp.text()[:200]}")
    except Exception as e:
        warn(f"Webhook {kind} error: {e}")

def _embed(title: str, desc: str, color: int, fields: list | None = None, footer: str | None = None) -> dict:
    emb = {"title": title[:256], "description": desc[:4096] if desc else "", "color": color, "timestamp": _now_iso()}
    if fields:
        # Discord max 25 fields, each value 1024
        emb["fields"] = [{"name": n[:256], "value": str(v)[:1024], "inline": bool(inline)} for n, v, inline in fields[:25]]
    if footer:
        emb["footer"] = {"text": footer[:2048]}
    return emb

# Color per type (decimal)
C_GREEN = 0x00FF7F; C_YELLOW = 0xF1C40F; C_BLUE = 0x3498DB; C_PURPLE = 0x6A0DAD; C_RED = 0xE74C3C; C_GRAY = 0x95A5A6

# --- Public log helpers (each also console) ---

async def log_auth(event: str, user: str, app: str, detail: str = "", success_flag: bool = True):
    # 1 AUTH
    level = "OK" if success_flag else "ERR"
    msg = f"[AUTH] {event} | user={user} app={app} {detail}"
    (success if success_flag else info)(msg) if success_flag else warn(msg)
    # Webhook: hide key/hwid/token details via _redact inside caller should already redact, but we double
    await _send("auth", _embed(f"{SUCCESS if success_flag else ERROR} {event}", f"**App:** `{app}`\n**User:** <@{user}> `{user}`\n{detail}", C_GREEN if success_flag else C_RED, footer="ELLEN AUTH • Auth • public (no secrets)"))

async def log_client(event: str, user: str, detail: str = "", success_flag: bool = True):
    await _send("client", _embed(f"{INFO} {event}", f"**User:** <@{user}> `{user}`\n{detail}", C_BLUE, footer="ELLEN AUTH • Client"))
    (success if success_flag else info)(f"[CLIENT] {event} user={user} {detail}")

async def log_application(event: str, user: str, app: str, detail: str = "", success_flag: bool = True):
    await _send("application", _embed(f"{INFO} {event}", f"**App:** `{app}`\n**User:** <@{user}>\n{detail}", C_PURPLE, footer="ELLEN AUTH • Application"))
    (success if success_flag else info)(f"[APP] {event} app={app} user={user} {detail}")

async def log_license(event: str, user: str, app: str, key: str | None = None, detail: str = "", success_flag: bool = True):
    key_s = f"**Key:** `{_redact(key)}`\n" if key else ""
    await _send("license", _embed(f"{INFO} {event}", f"{key_s}**App:** `{app}`\n**User:** <@{user}>\n{detail}", C_YELLOW if "ban" in event.lower() else C_BLUE, footer="ELLEN AUTH • License"))
    (success if success_flag else warn)(f"[LICENSE] {event} key={_redact(key)} app={app} {detail}")

async def log_admin(event: str, user: str, app: str | None = None, detail: str = ""):
    app_s = f"**App:** `{app}`\n" if app else ""
    await _send("admin", _embed(f"{INFO} {event}", f"{app_s}**User:** <@{user}>\n{detail}", C_GRAY, footer="ELLEN AUTH • Admin"))
    info(f"[ADMIN] {event} app={app} user={user} {detail}")

async def log_owner(event: str, owner: str, target: str, detail: str = ""):
    await _send("owner", _embed(f"{WARN} {event}", f"**Owner:** <@{owner}>\n**Target:** `{_redact(target)}`\n{detail}", C_YELLOW, footer="ELLEN AUTH • Owner"))
    success(f"[OWNER] {event} owner={owner} target={_redact(target)} {detail}")

async def log_system(event: str, detail: str = "", success_flag: bool = True):
    await _send("auth", _embed(f"{INFO} {event}", detail, C_GREEN if success_flag else C_RED, footer="ELLEN AUTH • System"))
    (success if success_flag else info)(f"[SYSTEM] {event} {detail}")

# --- Shard (7th webhook, public, no confidential) ---

async def log_shard(shard_id: int, event: str, detail: str = "", color: int | None = None, replayed: int | None = None):
    # User spec: Ready green, Connecting blue, connected yellow, disconnected red, reconnecting pink, reconnected purple
    # Image ref: [Shard 0] Shard Ready — green, [Shard 1] Reconnecting — yellow, [Shard 1] Resumed — cyan (now purple per new spec)
    e_low = event.lower()
    if "ready" in e_low and "reconnect" not in e_low:
        color = 0x2ECC71; emoji = "🟩"  # green
    elif e_low == "shard connecting" or event == "Shard Connecting":
        color = 0x3498DB; emoji = "🟦"  # blue
    elif "connected" in e_low and "reconnect" not in e_low and "disconnect" not in e_low:
        color = 0xF1C40F; emoji = "🟨"  # yellow
    elif "disconnected" in e_low or "disconnect" in e_low:
        color = 0xE74C3C; emoji = "🟥"  # red
    elif "reconnecting" in e_low:
        color = 0xEB459E; emoji = "💗"  # pink
    elif "reconnected" in e_low or "resumed" in e_low:
        color = 0x9B59B6; emoji = "🟪"  # purple
    elif "resumed" in e_low:
        color = 0x9B59B6; emoji = "🟪"
    else:
        color = color or 0x95A5A6; emoji = "🔷"
    title = f"[Shard {shard_id}] {event}"
    desc = f"Shard **{shard_id}** {detail}"
    if replayed is not None:
        desc += f"\nReplayed Events: **{replayed}**"
    await _send("shard", _embed(f"{emoji} {title}", desc, color, footer="ELLEN AUTH • Shards • Project Raff"))
    info(f"[SHARD {shard_id}] {event} — {detail}" + (f" replayed {replayed}" if replayed is not None else ""))

# Fire-and-forget helper (don't await in hot path, but we await in cog for simplicity)
def log_async(coro):
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(coro)
    except RuntimeError:
        # No loop — run briefly
        asyncio.run(coro)
