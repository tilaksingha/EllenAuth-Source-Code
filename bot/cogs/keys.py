"""
Project Raff — ELLEN AUTH — Keys Cog (dual logging, public-safe)
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, get_app, create_licenses, list_licenses, get_license, update_license, delete_license, can_create_keys, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_license
from common.console import success as clog_success, warn as clog_warn, info as clog_info

class KeysCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="key-create", description="Create license keys (login credential) for app")
    @app_commands.describe(app_name="app name", amount="1-100", duration_days="0=lifetime", level="1-10", note="note", hwid_lock="lock to HWID (WindowsIdentity SID) — per key")
    @app_commands.choices(hwid_lock=[app_commands.Choice(name="True (lock to HWID)", value="True"), app_commands.Choice(name="False (no lock)", value="False")])
    async def key_create(self, interaction: discord.Interaction, app_name: str, hwid_lock: str, amount: int = 1, duration_days: int = 30, level: int = 1, note: str | None = None):
        await interaction.response.defer(ephemeral=True)
        if not 1 <= amount <= 100:
            await interaction.followup.send(embed=error_embed("Invalid", "1-100"), ephemeral=True); return
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register`"), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app:
            await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}`"), ephemeral=True); return
        ok, msg = await can_create_keys(str(interaction.user.id), app_name, amount)
        if not ok:
            await interaction.followup.send(embed=error_embed("Limit", msg), ephemeral=True)
            await log_license("Key Create Failed", str(interaction.user.id), app_name, None, msg, success_flag=False)
            return
        hwid_lock_bool = (hwid_lock == "True")
        keys = await create_licenses(app_name, client["ownerid"], amount, level, duration_days, note, created_by_discord=str(interaction.user.id), hwid_lock=hwid_lock_bool)
        e = success_embed("Keys Created", f"{len(keys)} key(s) for `{app_name}` — HWID Lock `{hwid_lock_bool}`")
        # Show FULL keys (ephemeral, only user sees — needed to share)
        full_list = "\n".join(f"`{k['key']}`" for k in keys[:15])
        if len(keys) > 15:
            full_list += f"\n*+{len(keys)-15} more — use `/key-list` to see all*"
        e.add_field(name=f"Keys ({len(keys)}) — full, copy to share", value=full_list, inline=False)
        e.add_field(name="HWID Lock (per-key)", value=f"`{hwid_lock_bool}` — each key {'locked to SID' if hwid_lock_bool else 'no HWID check'}", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"Keys {len(keys)} for {app_name} hwid_lock {hwid_lock_bool} by {interaction.user.id}")
        await log_license("Key Create", str(interaction.user.id), app_name, f"{len(keys)} keys hwid_lock {hwid_lock_bool}", f"amount {amount} level {level} duration {duration_days} hwid_lock {hwid_lock_bool}")

    @app_commands.command(name="key-list", description="List keys for app")
    @app_commands.describe(app_name="app name", status_filter="filter")
    @app_commands.choices(status_filter=[app_commands.Choice(name="active", value="active"), app_commands.Choice(name="banned", value="banned"), app_commands.Choice(name="expired", value="expired"), app_commands.Choice(name="paused", value="paused")])
    async def key_list(self, interaction: discord.Interaction, app_name: str, status_filter: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("App not found",""), ephemeral=True); return
        licenses = await list_licenses(app_name, client["ownerid"], status=status_filter, limit=20)
        if not licenses: await interaction.followup.send(embed=brand_embed("No keys", f"No keys {status_filter or ''}"), ephemeral=True); return
        e = brand_embed(f"Keys {app_name} ({len(licenses)})")
        for lic in licenses:
            e.add_field(name=lic["key"][:12]+"...", value=f"`{lic.get('status')}` Lvl{lic.get('level')} HWID `{lic.get('hwid','')[:6] if lic.get('hwid') else 'none'}`", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key List", str(interaction.user.id), app_name, None, f"listed {len(licenses)} status {status_filter}")

    @app_commands.command(name="key-info", description="Info + sessions + data for key")
    async def key_info(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        lic = await get_license(key)
        if not lic:
            await interaction.followup.send(embed=error_embed("Not found", f"`{key[:10]}...`"), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden", "Not your app's key"), ephemeral=True); return
        from bot.embeds import license_embed
        # Use redacted embed
        e = brand_embed(f"Key {key[:10]}...{key[-4:]}", color=0x3498DB)
        e.add_field(name="App", value=f"`{lic.get('app_name')}`", inline=True)
        e.add_field(name="Status", value=f"`{lic.get('status')}`", inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Info", str(interaction.user.id), lic.get("app_name",""), key, "viewed")

    @app_commands.command(name="key-ban", description="Ban key (block license)")
    async def key_ban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="banned")
        await interaction.followup.send(embed=success_embed("Banned", f"`{key[:10]}...` banned"), ephemeral=True)
        clog_warn(f"Key banned {key[:10]} by {interaction.user.id}")
        await log_license("Key Ban", str(interaction.user.id), lic.get("app_name",""), key, "banned")

    @app_commands.command(name="key-unban", description="Unban key")
    async def key_unban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="active")
        await interaction.followup.send(embed=success_embed("Unbanned", f"`{key[:10]}...`"), ephemeral=True)
        await log_license("Key Unban", str(interaction.user.id), lic.get("app_name",""), key, "unbanned")

    @app_commands.command(name="key-pause", description="Pause key (temp disable)")
    async def key_pause(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="paused")
        await interaction.followup.send(embed=success_embed("Paused", f"`{key[:10]}...` paused"), ephemeral=True)
        await log_license("Key Pause", str(interaction.user.id), lic.get("app_name",""), key, "paused")

    @app_commands.command(name="key-delete", description="Delete key")
    async def key_delete(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await delete_license(key)
        await interaction.followup.send(embed=success_embed("Deleted", f"`{key[:10]}...`"), ephemeral=True)
        await log_license("Key Delete", str(interaction.user.id), lic.get("app_name",""), key, "deleted")

    @app_commands.command(name="key-reset-hwid", description="Reset HWID (WindowsIdentity SID) so key can be used on new PC")
    async def key_reset_hwid(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, hwid=None)
        if settings.is_mongo:
            from api.mongo import get_mongo
            await get_mongo()["users"].update_many({"license_key": key}, {"$set": {"hwid": None}})
        await interaction.followup.send(embed=success_embed("HWID Reset", f"`{key[:10]}...` HWID cleared"), ephemeral=True)
        await log_license("Key Reset HWID", str(interaction.user.id), lic.get("app_name",""), key, "HWID reset (SID cleared)")

    @app_commands.command(name="key-edit", description="Edit key note/level/expiry")
    @app_commands.describe(key="key", note="new note", level="new level 1-10", extend_days="extend expiry by days (0=lifetime)")
    async def key_edit(self, interaction: discord.Interaction, key: str, note: str | None = None, level: int | None = None, extend_days: int | None = None):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        upd = {}
        if note is not None: upd["note"] = note
        if level is not None:
            if not 1 <= level <= 10: await interaction.followup.send(embed=error_embed("Invalid level","1-10"), ephemeral=True); return
            upd["level"] = level
        if extend_days is not None:
            from datetime import datetime, timezone, timedelta
            if extend_days == 0: upd["expires_at"] = None; upd["duration_days"] = None
            else:
                base = lic.get("expires_at")
                if base and base.tzinfo is None: base = base.replace(tzinfo=timezone.utc)
                base = base or datetime.now(timezone.utc)
                upd["expires_at"] = base + timedelta(days=extend_days)
                upd["duration_days"] = extend_days
        if not upd:
            await interaction.followup.send(embed=error_embed("Nothing to edit","Provide note/level/extend_days"), ephemeral=True); return
        await update_license(key, **upd)
        await interaction.followup.send(embed=success_embed("Edited", f"`{key[:10]}...` updated {list(upd.keys())}"), ephemeral=True)
        await log_license("Key Edit", str(interaction.user.id), lic.get("app_name",""), key, f"updated {list(upd.keys())}")

async def setup(bot): await bot.add_cog(KeysCog(bot))
