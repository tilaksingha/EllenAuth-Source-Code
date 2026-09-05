"""
Project Raff — ELLEN AUTH — Embeds (branded, emoji-aware)
"""
import discord
from datetime import datetime
from config import settings
import common.emojis as emojis

BRAND = 0x6A0DAD
SUCCESS = 0x00FF7F
ERROR = 0xFF2856
INFO = 0x3498DB

def brand_embed(title: str, desc: str | None = None, color: int = BRAND) -> discord.Embed:
    e = discord.Embed(title=title, description=desc, color=color, timestamp=datetime.utcnow())
    e.set_footer(text=f"{settings.auth_name} • {settings.project_name} • Discord Managed")
    # Use project branding
    e.set_author(name=f"{settings.auth_name}", icon_url="https://cdn.discordapp.com/embed/avatars/0.png")
    return e

def success_embed(t: str, d: str) -> discord.Embed:
    return brand_embed(f"{emojis.SUCCESS} {t}", d, SUCCESS)

def error_embed(t: str, d: str) -> discord.Embed:
    return brand_embed(f"{emojis.ERROR} {t}", d, ERROR)

def app_embed(app) -> discord.Embed:
    # app is dict or object; handle both
    name = app.get("name") if isinstance(app, dict) else app.name
    ownerid = app.get("ownerid") if isinstance(app, dict) else app.owner_id
    version = app.get("version") if isinstance(app, dict) else app.version
    secret = app.get("secret") if isinstance(app, dict) else app.secret
    seller = app.get("seller_key") if isinstance(app, dict) else app.seller_key
    hwid_lock = app.get("hwid_lock") if isinstance(app, dict) else app.hwid_lock
    enabled = app.get("enabled") if isinstance(app, dict) else app.enabled
    created = app.get("created_at") if isinstance(app, dict) else app.created_at
    app_id = app.get("id") if isinstance(app, dict) else app.id
    e = brand_embed(f"{emojis.APPLICATION} {name}", color=INFO)
    e.add_field(name="app name", value=f"`{name}`", inline=True)
    e.add_field(name="client id (ownerid)", value=f"`{ownerid}`", inline=True)
    e.add_field(name="version", value=f"`{version}`", inline=True)
    e.add_field(name="secret", value=f"`{secret[:12]}...`", inline=False)
    e.add_field(name="seller_key", value=f"`{seller[:12]}...`", inline=False)
    e.add_field(name="HWID", value=f"{emojis.HWID} WindowsIdentity SID" if hwid_lock else f"{emojis.OFFLINE} disabled", inline=True)
    e.add_field(name="Status", value=f"{emojis.ONLINE} Enabled" if enabled else f"{emojis.OFFLINE} Disabled", inline=True)
    if created:
        try:
            e.add_field(name="Created", value=f"<t:{int(created.timestamp())}:R>", inline=True)
        except: pass
    e.add_field(name="App ID", value=f"`{app_id}`", inline=False)
    return e

def license_embed(lic, app_name="") -> discord.Embed:
    key = lic.get("key") if isinstance(lic, dict) else lic.key
    level = lic.get("level") if isinstance(lic, dict) else lic.level
    status = lic.get("status") if isinstance(lic, dict) else lic.status
    hwid = lic.get("hwid") if isinstance(lic, dict) else lic.hwid
    expires = lic.get("expires_at") if isinstance(lic, dict) else lic.expires_at
    uses = lic.get("uses") if isinstance(lic, dict) else lic.uses
    note = lic.get("note") if isinstance(lic, dict) else lic.note
    e = brand_embed(f"{emojis.KEY} {key[:10]}...{key[-4:]}", color=INFO)
    if app_name: e.add_field(name="App", value=f"`{app_name}`", inline=True)
    e.add_field(name="Level", value=str(level), inline=True)
    e.add_field(name="Status", value=f"`{status}`", inline=True)
    e.add_field(name="HWID (SID)", value=f"`{hwid[:14]}...`" if hwid else f"`not bound`", inline=False)
    if expires:
        try: e.add_field(name="Expires", value=f"<t:{int(expires.timestamp())}:R>", inline=True)
        except: e.add_field(name="Expires", value=str(expires), inline=True)
    else:
        e.add_field(name="Expires", value="Lifetime", inline=True)
    e.add_field(name="Uses", value=str(uses), inline=True)
    if note: e.add_field(name="Note", value=note, inline=False)
    return e
