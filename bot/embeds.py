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
    # app is dict or object; handle both — FULL DATA (no truncation)
    name = app.get("name") if isinstance(app, dict) else app.name
    ownerid = app.get("ownerid") if isinstance(app, dict) else app.owner_id
    version = app.get("version") if isinstance(app, dict) else app.version
    secret = app.get("secret") if isinstance(app, dict) else app.secret
    seller = app.get("seller_key") if isinstance(app, dict) else app.seller_key
    hwid_lock = app.get("hwid_lock") if isinstance(app, dict) else app.hwid_lock
    enabled = app.get("enabled") if isinstance(app, dict) else app.enabled
    created = app.get("created_at") if isinstance(app, dict) else app.created_at
    app_id = app.get("id") if isinstance(app, dict) else app.id
    discord_owner = app.get("discord_owner_id") if isinstance(app, dict) else getattr(app, "discord_owner_id", None)
    e = brand_embed(f"{emojis.APPLICATION} {name}", color=INFO)
    e.add_field(name="app name", value=f"`{name}`", inline=True)
    e.add_field(name="client id (ownerid)", value=f"`{ownerid}`", inline=True)
    e.add_field(name="version", value=f"`{version}`", inline=True)
    e.add_field(name="secret (64) — FULL", value=f"```{secret}```", inline=False)
    e.add_field(name="seller_key — FULL", value=f"```{seller}```", inline=False)
    e.add_field(name="HWID Lock", value=f"{emojis.HWID} Enabled (WindowsIdentity SID `S-1-5-21-...`)" if hwid_lock else f"{emojis.OFFLINE} Disabled (no HWID check)", inline=False)
    e.add_field(name="Status", value=f"{emojis.ONLINE} Enabled" if enabled else f"{emojis.OFFLINE} Disabled", inline=True)
    if created:
        try:
            e.add_field(name="Created", value=f"<t:{int(created.timestamp())}:F> (<t:{int(created.timestamp())}:R>)", inline=True)
        except:
            e.add_field(name="Created", value=str(created), inline=True)
    e.add_field(name="App ID — FULL", value=f"```{app_id}```", inline=False)
    if discord_owner:
        e.add_field(name="Discord Owner ID", value=f"`{discord_owner}` (<@{discord_owner}>)", inline=False)
    e.set_footer(text=f"{settings.auth_name} • Full details • Use in SDK: new EllenAuth(name, ownerid, secret, version)")
    return e

def license_embed(lic, app_name="") -> discord.Embed:
    # FULL DATA license embed — no truncation, now with subscription
    key = lic.get("key") if isinstance(lic, dict) else lic.key
    level = lic.get("level") if isinstance(lic, dict) else lic.level
    status = lic.get("status") if isinstance(lic, dict) else lic.status
    hwid = lic.get("hwid") if isinstance(lic, dict) else lic.hwid
    expires = lic.get("expires_at") if isinstance(lic, dict) else lic.expires_at
    uses = lic.get("uses") if isinstance(lic, dict) else lic.uses
    note = lic.get("note") if isinstance(lic, dict) else lic.note
    hwid_lock = lic.get("hwid_lock") if isinstance(lic, dict) else getattr(lic, "hwid_lock", None)
    ownerid = lic.get("ownerid") if isinstance(lic, dict) else getattr(lic, "ownerid", None)
    lic_app_name = lic.get("app_name") if isinstance(lic, dict) else getattr(lic, "app_name", None)
    lic_id = lic.get("id") if isinstance(lic, dict) else lic.id
    created_at = lic.get("created_at") if isinstance(lic, dict) else getattr(lic, "created_at", None)
    last_login = lic.get("last_login") if isinstance(lic, dict) else getattr(lic, "last_login", None)
    duration = lic.get("duration_days") if isinstance(lic, dict) else getattr(lic, "duration_days", None)
    created_by = lic.get("created_by") if isinstance(lic, dict) else getattr(lic, "created_by", None)
    subscription = lic.get("subscription") if isinstance(lic, dict) else getattr(lic, "subscription", None)
    subscription_id = lic.get("subscription_id") if isinstance(lic, dict) else getattr(lic, "subscription_id", None)
    display_app = app_name or lic_app_name or "?"
    e = brand_embed(f"{emojis.KEY} {key}", color=INFO)
    e.add_field(name="Key — FULL (copy)", value=f"```{key}```", inline=False)
    if display_app: e.add_field(name="App", value=f"`{display_app}`", inline=True)
    if ownerid: e.add_field(name="ownerid", value=f"`{ownerid}`", inline=True)
    e.add_field(name="Level", value=f"`{level}`", inline=True)
    e.add_field(name="Subscription", value=f"`{subscription or 'default'}` level `{level}`", inline=True)
    if subscription_id: e.add_field(name="Subscription ID", value=f"`{subscription_id}`", inline=True)
    e.add_field(name="Status", value=f"`{status}`", inline=True)
    e.add_field(name="HWID (SID) — FULL", value=f"```{hwid}```" if hwid else "`not bound` (first login will bind SID)", inline=False)
    e.add_field(name="HWID Lock (per-key)", value=f"`{hwid_lock}`" if hwid_lock is not None else "`?`", inline=True)
    if expires:
        try: e.add_field(name="Expires", value=f"<t:{int(expires.timestamp())}:F> (<t:{int(expires.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Expires", value=str(expires), inline=True)
    else:
        e.add_field(name="Expires", value="`Lifetime (duration 0)`", inline=True)
    if duration is not None:
        e.add_field(name="Duration", value=f"`{duration} days`", inline=True)
    e.add_field(name="Uses", value=f"`{uses}`", inline=True)
    if note: e.add_field(name="Note", value=f"```{note}```", inline=False)
    if created_at:
        try: e.add_field(name="Created", value=f"<t:{int(created_at.timestamp())}:F> (<t:{int(created_at.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Created", value=str(created_at), inline=True)
    if last_login:
        try: e.add_field(name="Last Login", value=f"<t:{int(last_login.timestamp())}:F> (<t:{int(last_login.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Last Login", value=str(last_login), inline=True)
    e.add_field(name="License ID — FULL", value=f"```{lic_id}```", inline=False)
    if created_by: e.add_field(name="Created By (Discord ID)", value=f"`{created_by}` (<@{created_by}>)", inline=False)
    return e

def subscription_embed(sub, ownerid="") -> discord.Embed:
    name = sub.get("name") if isinstance(sub, dict) else sub.name
    level = sub.get("level") if isinstance(sub, dict) else sub.level
    oid = sub.get("ownerid") if isinstance(sub, dict) else sub.owner_id
    sid = sub.get("id") if isinstance(sub, dict) else sub.id
    created = sub.get("created_at") if isinstance(sub, dict) else getattr(sub, "created_at", None)
    e = brand_embed(f"{emojis.KEY} Subscription {name}", color=INFO)
    e.add_field(name="Name — FULL", value=f"```{name}```", inline=False)
    e.add_field(name="Level", value=f"`{level}`", inline=True)
    e.add_field(name="ownerid", value=f"`{oid or ownerid}`", inline=True)
    e.add_field(name="Subscription ID — FULL", value=f"```{sid}```", inline=False)
    if created:
        try: e.add_field(name="Created", value=f"<t:{int(created.timestamp())}:F> (<t:{int(created.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Created", value=str(created), inline=True)
    e.set_footer(text=f"{settings.auth_name} • Use in /key-create or /user-create via subscription:<name>")
    return e

def user_embed(user, app_name="") -> discord.Embed:
    username = user.get("username") if isinstance(user, dict) else user.username
    app = user.get("app_name") if isinstance(user, dict) else getattr(user, "app_name", app_name)
    ownerid = user.get("ownerid") if isinstance(user, dict) else getattr(user, "ownerid", None)
    subscription = user.get("subscription") if isinstance(user, dict) else getattr(user, "subscription", None)
    subscription_id = user.get("subscription_id") if isinstance(user, dict) else getattr(user, "subscription_id", None)
    level = user.get("level") if isinstance(user, dict) else getattr(user, "level", 1)
    hwid = user.get("hwid") if isinstance(user, dict) else getattr(user, "hwid", None)
    hwid_lock = user.get("hwid_lock") if isinstance(user, dict) else getattr(user, "hwid_lock", True)
    banned = user.get("banned") if isinstance(user, dict) else getattr(user, "banned", False)
    uid = user.get("id") if isinstance(user, dict) else user.id
    created = user.get("created_at") if isinstance(user, dict) else getattr(user, "created_at", None)
    last_login = user.get("last_login") if isinstance(user, dict) else getattr(user, "last_login", None)
    lic_key = user.get("license_key") if isinstance(user, dict) else getattr(user, "license_key", None)
    e = brand_embed(f"{emojis.CLIENT} User {username}", color=INFO)
    e.add_field(name="Username — FULL", value=f"```{username}```", inline=False)
    if app: e.add_field(name="App", value=f"`{app}`", inline=True)
    if ownerid: e.add_field(name="ownerid", value=f"`{ownerid}`", inline=True)
    e.add_field(name="Subscription", value=f"`{subscription or 'default'}` level `{level}`", inline=True)
    if subscription_id: e.add_field(name="Subscription ID", value=f"`{subscription_id}`", inline=True)
    e.add_field(name="HWID — FULL", value=f"```{hwid}```" if hwid else "`not bound`", inline=False)
    e.add_field(name="HWID Lock", value=f"`{hwid_lock}`", inline=True)
    e.add_field(name="Banned", value=f"`{banned}`", inline=True)
    if lic_key: e.add_field(name="License Key — FULL", value=f"```{lic_key}```", inline=False)
    if created:
        try: e.add_field(name="Created", value=f"<t:{int(created.timestamp())}:F> (<t:{int(created.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Created", value=str(created), inline=True)
    if last_login:
        try: e.add_field(name="Last Login", value=f"<t:{int(last_login.timestamp())}:F> (<t:{int(last_login.timestamp())}:R>)", inline=True)
        except: e.add_field(name="Last Login", value=str(last_login), inline=True)
    e.add_field(name="User ID — FULL", value=f"```{uid}```", inline=False)
    return e
