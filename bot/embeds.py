"""
RAFF AUTH — Embeds (rewritten)
"""
import discord
from datetime import datetime
BRAND = 0x6A0DAD
SUCCESS = 0x00FF7F
ERROR = 0xFF2856
INFO = 0x3498DB

def brand_embed(title: str, desc: str | None = None, color: int = BRAND) -> discord.Embed:
    e = discord.Embed(title=title, description=desc, color=color, timestamp=datetime.utcnow())
    e.set_footer(text="RAFF AUTH • Self-hosted KeyAuth • Discord Managed")
    return e
def success_embed(t: str, d: str) -> discord.Embed: return brand_embed(f"✅ {t}", d, SUCCESS)
def error_embed(t: str, d: str) -> discord.Embed: return brand_embed(f"❌ {t}", d, ERROR)
def app_embed(app) -> discord.Embed:
    e = brand_embed(f"📦 {app.name}", color=INFO)
    e.add_field(name="app name", value=f"`{app.name}`", inline=True)
    e.add_field(name="ownerid", value=f"`{app.owner_id}`", inline=True)
    e.add_field(name="app version", value=f"`{app.version}`", inline=True)
    e.add_field(name="secret", value=f"`{app.secret[:24]}…`", inline=False)
    e.add_field(name="seller_key", value=f"`{app.seller_key[:24]}…` (X-Seller-Key)", inline=False)
    e.add_field(name="HWID lock", value="🔒" if app.hwid_lock else "🔓", inline=True)
    e.add_field(name="Status", value="🟢" if app.enabled else "🔴", inline=True)
    e.add_field(name="Created", value=f"<t:{int(app.created_at.timestamp())}:R>", inline=True)
    e.add_field(name="App ID", value=f"`{app.id}`", inline=False)
    return e
def license_embed(lic, app_name="") -> discord.Embed:
    e = brand_embed(f"🔑 {lic.key}", color=INFO)
    if app_name: e.add_field(name="App", value=app_name, inline=True)
    e.add_field(name="Level", value=str(lic.level), inline=True)
    e.add_field(name="Status", value=lic.status, inline=True)
    e.add_field(name="HWID", value=f"`{lic.hwid or 'not bound'}`", inline=False)
    e.add_field(name="Expires", value=f"<t:{int(lic.expires_at.timestamp())}:R>" if lic.expires_at else "♾️ Lifetime", inline=True)
    e.add_field(name="Uses", value=str(lic.uses), inline=True)
    if lic.note: e.add_field(name="Note", value=lic.note, inline=False)
    return e
