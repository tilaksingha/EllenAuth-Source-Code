"""
RAFF AUTH - Discord Embed Helpers
"""
import discord
from datetime import datetime

BRAND_COLOR = 0x6A0DAD  # RAFF purple
SUCCESS_COLOR = 0x00FF7F
ERROR_COLOR = 0xFF2856
INFO_COLOR = 0x3498DB


def brand_embed(title: str, description: str | None = None, color: int = BRAND_COLOR) -> discord.Embed:
    e = discord.Embed(title=title, description=description, color=color, timestamp=datetime.utcnow())
    e.set_footer(text="RAFF AUTH • Secure Licensing")
    e.set_author(name="RAFF AUTH", icon_url="https://cdn.discordapp.com/embed/avatars/0.png")
    return e


def success_embed(title: str, desc: str) -> discord.Embed:
    return brand_embed(f"✅ {title}", desc, SUCCESS_COLOR)


def error_embed(title: str, desc: str) -> discord.Embed:
    return brand_embed(f"❌ {title}", desc, ERROR_COLOR)


def app_embed(app) -> discord.Embed:
    e = brand_embed(f"📦 Application: {app.name}", color=INFO_COLOR)
    e.add_field(name="Owner ID", value=f"`{app.owner_id}`", inline=True)
    e.add_field(name="Version", value=f"`{app.version}`", inline=True)
    e.add_field(name="HWID Lock", value="🔒 Enabled" if app.hwid_lock else "🔓 Disabled", inline=True)
    e.add_field(name="Secret", value=f"`{app.secret[:16]}...`", inline=False)
    e.add_field(name="Seller Key", value=f"`{app.seller_key[:20]}...`", inline=False)
    e.add_field(name="Status", value="🟢 Enabled" if app.enabled else "🔴 Disabled", inline=True)
    e.add_field(name="Created", value=f"<t:{int(app.created_at.timestamp())}:R>", inline=True)
    e.add_field(name="App ID", value=f"`{app.id}`", inline=False)
    return e


def license_embed(lic, app_name: str = "") -> discord.Embed:
    e = brand_embed(f"🔑 License: {lic.key}", color=INFO_COLOR)
    if app_name:
        e.add_field(name="App", value=app_name, inline=True)
    e.add_field(name="Level", value=str(lic.level), inline=True)
    e.add_field(name="Status", value=lic.status, inline=True)
    e.add_field(name="HWID", value=f"`{lic.hwid or 'Not bound'}`", inline=False)
    e.add_field(name="Expires", value=f"<t:{int(lic.expires_at.timestamp())}:R>" if lic.expires_at else "♾️ Lifetime", inline=True)
    e.add_field(name="Uses", value=str(lic.uses), inline=True)
    if lic.note:
        e.add_field(name="Note", value=lic.note, inline=False)
    e.add_field(name="Created", value=f"<t:{int(lic.created_at.timestamp())}:R>", inline=True)
    return e
