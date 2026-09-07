"""
Project Raff — ELLEN AUTH — Applications Cog (webhook+console dual, public-safe, autocomplete)
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, can_create_app, create_app, list_apps_by_ownerid, list_apps_by_discord, get_app, delete_app, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_application
from common.console import success as clog_success, info as clog_info, warn as clog_warn, error as clog_error

# Autocomplete for app names (based on user's apps)
async def app_name_autocomplete(interaction: discord.Interaction, current: str):
    try:
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            return []
        apps = await list_apps_by_ownerid(client["ownerid"])
        if is_owner_discord(str(interaction.user.id)):
            more = await list_apps_by_discord(str(interaction.user.id))
            seen = {a["id"] for a in apps}
            for a in more:
                if a["id"] not in seen:
                    apps.append(a)
        # Filter by current typing
        current = current.lower()
        choices = []
        for a in apps[:25]:
            if current in a["name"].lower():
                choices.append(app_commands.Choice(name=f"{a['name']} v{a['version']}", value=a["name"]))
        # If no filter match, show first 5
        if not choices and not current:
            for a in apps[:5]:
                choices.append(app_commands.Choice(name=a["name"], value=a["name"]))
        return choices[:25]
    except Exception:
        return []

class ApplicationsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="app-create", description="Create app (name, ownerid static, secret, version) — uses your /register ownerid")
    @app_commands.describe(name="app name (unique per ownerid)", version="version e.g. 1.0")
    async def app_create(self, interaction: discord.Interaction, name: str, version: str = "1.0"):
        await interaction.response.defer(ephemeral=True)
        try:
            await init_mongo()
            discord_id = str(interaction.user.id)
            client = await get_client_by_discord(discord_id)
            if not client:
                await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first to get your static `ownerid`"), ephemeral=True)
                clog_warn(f"App create failed not registered {discord_id}")
                await log_application("App Create Failed", discord_id, name, "not registered", success_flag=False)
                return
            ok, msg = await can_create_app(discord_id)
            if not ok:
                await interaction.followup.send(embed=error_embed("Limit reached", msg), ephemeral=True)
                await log_application("App Create Failed", discord_id, name, f"limit {msg}", success_flag=False)
                return
            ownerid = client["ownerid"]
            if await get_app(name, ownerid):
                await interaction.followup.send(embed=error_embed("Exists", f"App `{name}` already for ownerid `{ownerid}`"), ephemeral=True)
                return
            app = await create_app(name, ownerid, discord_id, version)
            e = success_embed("Application Created — FULL DETAILS (copy for SDK)", f"**{app['name']}** — `name` `{app['name']}` `ownerid` `{app['ownerid']}` `version` `{app['version']}`")
            e.add_field(name="app name", value=f"```{app['name']}```", inline=False)
            e.add_field(name="ownerid (static, 10) — FULL", value=f"```{app['ownerid']}```", inline=False)
            e.add_field(name="secret (64, SDK `secret`) — FULL", value=f"```{app['secret']}```", inline=False)
            e.add_field(name="seller_key — FULL", value=f"```{app['seller_key']}```", inline=False)
            e.add_field(name="version", value=f"`{app['version']}`", inline=True)
            e.add_field(name="HWID Lock", value=f"`{app.get('hwid_lock')}` (per-key, WindowsIdentity SID)", inline=True)
            e.add_field(name="Enabled", value=f"`{app.get('enabled')}`", inline=True)
            e.add_field(name="App ID — FULL", value=f"```{app['id']}```", inline=False)
            e.add_field(name="SDK Example (C# / .NET)", value=f"```cs\nnew EllenAuth(\"{app['name']}\", \"{app['ownerid']}\", \"{app['secret']}\", \"{app['version']}\")\n```", inline=False)
            e.add_field(name="Next", value="`app-list` → overview • `app-info` → full • `key-create` → RAFF-XXXX keys", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            clog_success(f"App created {name} ownerid {ownerid} user {discord_id}")
            await log_application("App Create", discord_id, name, f"ownerid `{ownerid}` version `{version}`")
        except Exception as ex:
            clog_error(f"App create error {ex}")
            try: await interaction.followup.send(embed=error_embed("Error", f"`{str(ex)[:100]}`"), ephemeral=True)
            except: pass
            await log_application("App Create Error", str(interaction.user.id), name, str(ex)[:100], success_flag=False)

    @app_commands.command(name="app-list", description="List your apps (via your static ownerid)")
    async def app_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            await init_mongo()
            client = await get_client_by_discord(str(interaction.user.id))
            if not client:
                await interaction.followup.send(embed=error_embed("Not registered", "Use `/register`"), ephemeral=True)
                return
            apps = await list_apps_by_ownerid(client["ownerid"])
            if is_owner_discord(str(interaction.user.id)):
                more = await list_apps_by_discord(str(interaction.user.id))
                seen = {a["id"] for a in apps}
                for a in more:
                    if a["id"] not in seen: apps.append(a)
            if not apps:
                await interaction.followup.send(embed=error_embed("No apps", "Use `/app-create` — default 1 app limit (premium unlimited)"), ephemeral=True)
                return
            e = brand_embed(f"Your Applications ({len(apps)}) — FULL DETAILS — {settings.auth_name}", f"All apps for ownerid `{client['ownerid']}` — full secrets/seller_keys/hwids shown below (ephemeral, only you see)")
            for a in apps[:10]:
                # FULL per-app block — one field per app fits within 1024 chars (secret 64 + seller ~ 40 + id 36)
                val = (
                    f"`ownerid` `{a['ownerid']}`\n"
                    f"`version` `{a['version']}` • `hwid_lock` `{a.get('hwid_lock')}` • `enabled` `{a.get('enabled')}`\n"
                    f"`secret` ```{a['secret']}```\n"
                    f"`seller_key` ```{a['seller_key']}```\n"
                    f"`app id` ```{a['id']}```"
                )
                if a.get("created_at"):
                    try:
                        val += f"\n`created` <t:{int(a['created_at'].timestamp())}:F>"
                    except:
                        val += f"\n`created` {a['created_at']}"
                e.add_field(name=f"{a['name']} v{a['version']}", value=val[:1024], inline=False)
            if len(apps) > 10:
                e.add_field(name="More", value=f"*+{len(apps)-10} more — use `/app-info name:<app>` for full detail of any app*", inline=False)
            e.set_footer(text=f"{settings.auth_name} • {len(apps)} app(s) • Full data • /app-info for single app")
            await interaction.followup.send(embed=e, ephemeral=True)
            clog_info(f"App list {interaction.user.id} count {len(apps)}")
            await log_application("App List", str(interaction.user.id), f"{len(apps)} apps", detail=f"listed {len(apps)}")
        except Exception as ex:
            clog_error(f"App list error {ex}")
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True)
            except: pass

    @app_commands.command(name="app-info", description="View app full spec")
    @app_commands.describe(name="app name")
    @app_commands.autocomplete(name=app_name_autocomplete)
    async def app_info(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        try:
            await init_mongo()
            client = await get_client_by_discord(str(interaction.user.id))
            if not client:
                await interaction.followup.send(embed=error_embed("Not registered", ""), ephemeral=True)
                return
            app = await get_app(name, client["ownerid"])
            if not app and is_owner_discord(str(interaction.user.id)):
                from api.helpers import get_app_by_name_global
                candidates = await get_app_by_name_global(name)
                if candidates:
                    for c in candidates:
                        if c.get("discord_owner_id") == str(interaction.user.id) or is_owner_discord(str(interaction.user.id)):
                            app = c; break
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No `{name}` for your ownerid `{client['ownerid']}`"), ephemeral=True)
                return
            # FULL details — single command shows everything (no need for multiple)
            from bot.embeds import app_embed
            # Build comprehensive embed (not just 3 fields) — use app_embed full
            e = app_embed(app)
            # Also ensure SDK snippet present if not in app_embed
            e.add_field(name="SDK (copy)", value=f"```cs\nnew EllenAuth(\"{app['name']}\", \"{app['ownerid']}\", \"{app['secret']}\", \"{app['version']}\")\n// HWID = WindowsIdentity.GetCurrent().User.Value (SID)\n```", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            await log_application("App Info", str(interaction.user.id), name, f"viewed")
        except Exception as ex:
            clog_error(f"App info error {ex}")
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True)
            except: pass

    @app_commands.command(name="app-delete", description="Delete app and all keys")
    @app_commands.describe(name="app name to delete")
    @app_commands.autocomplete(name=app_name_autocomplete)
    async def app_delete(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        try:
            await init_mongo()
            client = await get_client_by_discord(str(interaction.user.id))
            if not client:
                await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first"), ephemeral=True)
                return
            # Try to delete via helper (checks ownerid)
            ok = await delete_app(name, client["ownerid"])
            # Owner fallback: allow owner to delete any app by name (global)
            if not ok and is_owner_discord(str(interaction.user.id)):
                from api.mongo import get_mongo
                if settings.is_mongo:
                    # Try by discord_owner_id first, then by name alone for owner
                    res = await get_mongo()["applications"].delete_one({"name": name, "discord_owner_id": str(interaction.user.id)})
                    if res.deleted_count:
                        ok = True
                    else:
                        # Owner can delete any app with that name (first match)
                        res2 = await get_mongo()["applications"].delete_one({"name": name})
                        if res2.deleted_count:
                            ok = True
                            # Also clean licenses for that name (need ownerid, but we don't know — clean all with that name)
                            await get_mongo()["licenses"].delete_many({"app_name": name})
                            await get_mongo()["variables"].delete_many({"app_name": name})
            if not ok:
                await interaction.followup.send(embed=error_embed("Not found", f"No `{name}` found for your ownerid. Use autocomplete to pick."), ephemeral=True)
                await log_application("App Delete Failed", str(interaction.user.id), name, "not found", success_flag=False)
                return
            await interaction.followup.send(embed=success_embed("Deleted", f"`{name}` and all its keys/variables deleted"), ephemeral=True)
            clog_success(f"App deleted {name} by {interaction.user.id}")
            await log_application("App Delete", str(interaction.user.id), name, "deleted")
        except Exception as ex:
            clog_error(f"App delete error {ex}")
            import traceback; traceback.print_exc()
            try: await interaction.followup.send(embed=error_embed("Error", f"Failed: `{str(ex)[:100]}` — try again or contact support"), ephemeral=True)
            except: pass
            await log_application("App Delete Error", str(interaction.user.id), name, str(ex)[:100], success_flag=False)

    @app_commands.command(name="app-regen-secret", description="Regenerate secret/seller_key")
    @app_commands.describe(name="app name", what="what to regen")
    @app_commands.autocomplete(name=app_name_autocomplete)
    @app_commands.choices(what=[app_commands.Choice(name="secret", value="secret"), app_commands.Choice(name="seller_key", value="seller_key"), app_commands.Choice(name="both", value="both")])
    async def app_regen(self, interaction: discord.Interaction, name: str, what: str = "secret"):
        await interaction.response.defer(ephemeral=True)
        try:
            await init_mongo()
            client = await get_client_by_discord(str(interaction.user.id))
            if not client:
                await interaction.followup.send(embed=error_embed("Not registered", ""), ephemeral=True)
                return
            app = await get_app(name, client["ownerid"])
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"`{name}`"), ephemeral=True)
                return
            from api.helpers import generate_secret, generate_seller_key
            from api.mongo import get_mongo
            upd = {}
            if what in ("secret", "both"): upd["secret"] = generate_secret(64)
            if what in ("seller_key", "both"): upd["seller_key"] = generate_seller_key()
            if settings.is_mongo:
                await get_mongo()["applications"].update_one({"name": name, "ownerid": client["ownerid"]}, {"$set": upd})
            # Fetch updated app for full display
            updated = await get_app(name, client["ownerid"])
            e = success_embed("Regenerated — FULL NEW VALUES (update SDK!)", f"`{what}` for `{name}`")
            if what in ("secret", "both"):
                e.add_field(name="NEW secret (64) — FULL", value=f"```{updated['secret']}```", inline=False)
            if what in ("seller_key", "both"):
                e.add_field(name="NEW seller_key — FULL", value=f"```{updated['seller_key']}```", inline=False)
            e.add_field(name="ownerid", value=f"`{updated['ownerid']}`", inline=True)
            e.add_field(name="version", value=f"`{updated['version']}`", inline=True)
            e.add_field(name="App ID", value=f"`{updated['id']}`", inline=True)
            await interaction.followup.send(embed=e, ephemeral=True)
            clog_info(f"App regen {name} {what} by {interaction.user.id}")
            await log_application("App Regen Secret", str(interaction.user.id), name, f"{what} regenerated")
        except Exception as ex:
            clog_error(f"App regen error {ex}")
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True)
            except: pass

async def setup(bot): await bot.add_cog(ApplicationsCog(bot))
