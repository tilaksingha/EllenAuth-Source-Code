"""
RAFF AUTH — Keys Cog (owner->client->app->keys, HWID via KeyAuth.cs SID, limits 1app/50keys)
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timezone, timedelta
from config import settings
from api.helpers import get_client_by_discord, get_app, create_licenses, list_licenses, get_license_for_app, get_license, update_license, delete_license, can_create_keys, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed

class KeysCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="key-create", description="Create license keys (login credential) for app")
    @app_commands.describe(app_name="app name", amount="1-25 (premium unlimited but capped 100 per cmd)", duration_days="0=lifetime, else days", level="1-10", note="note")
    async def key_create(self, interaction: discord.Interaction, app_name: str, amount: int = 1, duration_days: int = 30, level: int = 1, note: str | None = None):
        await interaction.response.defer(ephemeral=True)
        if not 1 <= amount <= 100:
            await interaction.followup.send(embed=error_embed("Invalid", "1-100"), ephemeral=True); return
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register`"), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app:
            await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}` not for ownerid `{client['ownerid']}`"), ephemeral=True); return
        # Premium check for unlimited; default 50 per app
        ok, msg = await can_create_keys(str(interaction.user.id), app_name, amount)
        if not ok:
            await interaction.followup.send(embed=error_embed("Limit", msg), ephemeral=True); return
        # If not premium and amount > remaining, cap? can_create_keys already checks.
        try:
            keys = await create_licenses(app_name, client["ownerid"], amount, level, duration_days, note, created_by_discord=str(interaction.user.id))
        except Exception as e:
            await interaction.followup.send(embed=error_embed("Error", str(e)), ephemeral=True); return
        e = success_embed("Keys Created", f"{len(keys)} key(s) for `{app_name}` ownerid `{client['ownerid']}`")
        e.add_field(name=f"Keys ({len(keys)})", value="\n".join(f"`{k['key']}`" for k in keys[:15]), inline=False)
        if len(keys) > 15: e.add_field(name="More", value=f"+{len(keys)-15} via /key-list", inline=False)
        e.add_field(name="Duration", value="Lifetime" if duration_days == 0 else f"{duration_days}d", inline=True)
        e.add_field(name="HWID", value="🔒 WindowsIdentity SID bound on first `license` call" if app.get("hwid_lock") else "🔓 disabled", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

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
        e = brand_embed(f"🔑 Keys {app_name} ({len(licenses)}) ownerid {client['ownerid']}")
        for lic in licenses:
            exp = f"<t:{int(lic['expires_at'].timestamp())}:R>" if lic.get("expires_at") else "♾️"
            e.add_field(name=lic["key"], value=f"`{lic.get('status')}` Lvl{lic.get('level')} {exp} HWID `{lic.get('hwid','')[:10] if lic.get('hwid') else 'none'}` uses {lic.get('uses',0)}", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="key-info", description="Info + sessions + data for key")
    async def key_info(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        lic = await get_license(key)
        if not lic:
            await interaction.followup.send(embed=error_embed("Not found", f"`{key}`"), ephemeral=True); return
        # Verify ownership via ownerid must match client's ownerid or owner
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        # Owner can view any?
        if lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Forbidden", "Not your app's key"), ephemeral=True); return
        e = brand_embed(f"🔑 {lic['key']}", color=0x3498DB)
        e.add_field(name="app", value=f"`{lic.get('app_name')}` ownerid `{lic.get('ownerid')}`", inline=False)
        e.add_field(name="level", value=str(lic.get("level")), inline=True)
        e.add_field(name="status", value=f"`{lic.get('status')}`", inline=True)
        e.add_field(name="HWID (SID)", value=f"`{lic.get('hwid') or 'not bound — WindowsIdentity.GetCurrent().User.Value on first license'}`", inline=False)
        e.add_field(name="expires", value=f"<t:{int(lic['expires_at'].timestamp())}:R>" if lic.get("expires_at") else "♾️ Lifetime", inline=True)
        e.add_field(name="uses", value=str(lic.get("uses",0)), inline=True)
        if lic.get("note"): e.add_field(name="note", value=lic["note"], inline=False)
        # Sessions count
        if settings.is_mongo:
            from api.mongo import get_mongo
            sess_count = await get_mongo()["sessions"].count_documents({"license_key": key})
            e.add_field(name="sessions", value=str(sess_count), inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="key-ban", description="Ban key (block license)")
    async def key_ban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="banned")
        await interaction.followup.send(embed=success_embed("Banned", f"`{key}` status → banned (license will fail)"), ephemeral=True)

    @app_commands.command(name="key-unban", description="Unban key")
    async def key_unban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="active")
        await interaction.followup.send(embed=success_embed("Unbanned", f"`{key}` → active"), ephemeral=True)

    @app_commands.command(name="key-pause", description="Pause key (temp disable, editable)")
    async def key_pause(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="paused")
        await interaction.followup.send(embed=success_embed("Paused", f"`{key}` → paused (use /key-unban to resume)"), ephemeral=True)

    @app_commands.command(name="key-delete", description="Delete key")
    async def key_delete(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await delete_license(key)
        await interaction.followup.send(embed=success_embed("Deleted", f"`{key}`"), ephemeral=True)

    @app_commands.command(name="key-reset-hwid", description="Reset HWID (WindowsIdentity SID) so key can be used on new PC")
    async def key_reset_hwid(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, hwid=None)
        # Also clear users linked? For mongo, users collection
        if settings.is_mongo:
            from api.mongo import get_mongo
            await get_mongo()["users"].update_many({"license_key": key}, {"$set": {"hwid": None}})
        await interaction.followup.send(embed=success_embed("HWID Reset", f"`{key}` HWID (SID) cleared → next license binds new `WindowsIdentity.GetCurrent().User.Value`"), ephemeral=True)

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
        await interaction.followup.send(embed=success_embed("Edited", f"`{key}` updated {list(upd.keys())}"), ephemeral=True)

async def setup(bot): await bot.add_cog(KeysCog(bot))
