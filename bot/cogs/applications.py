"""
RAFF AUTH — Applications Cog (owner->client->app hierarchy, Mongo 7)
App spec: name, ownerid (static 10char via /register), secret (64), version
HWID note via KeyAuth.cs: HWID = WindowsIdentity.GetCurrent().User.Value — licenses store that string.
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, ensure_client, can_create_app, create_app, list_apps_by_ownerid, list_apps_by_discord, get_app, delete_app, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed, app_embed

class ApplicationsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="app-create", description="Create app (name, ownerid static, secret, version) — uses your /register ownerid")
    @app_commands.describe(name="app name (unique per ownerid)", version="version e.g. 1.0", hwid_lock="lock to HWID (WindowsIdentity SID)")
    async def app_create(self, interaction: discord.Interaction, name: str, version: str = "1.0", hwid_lock: bool = True):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        discord_id = str(interaction.user.id)
        client = await get_client_by_discord(discord_id)
        if not client:
            # Auto-register for convenience? Spec says register command, but we guide
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first to get your static `ownerid`"), ephemeral=True)
            return
        # Check limits (1 app 50 keys default, premium unlimited)
        ok, msg = await can_create_app(discord_id)
        if not ok:
            await interaction.followup.send(embed=error_embed("Limit reached", msg), ephemeral=True)
            return
        ownerid = client["ownerid"]
        # Check duplicate
        if await get_app(name, ownerid):
            await interaction.followup.send(embed=error_embed("Exists", f"App `{name}` already for ownerid `{ownerid}`"), ephemeral=True)
            return
        app = await create_app(name, ownerid, discord_id, version, hwid_lock)
        e = success_embed("Application Created", f"**{app['name']}** — spec 4: `name` `{app['name']}` `ownerid` `{app['ownerid']}` `secret` (below) `version` `{app['version']}`")
        e.add_field(name="ownerid (static, use in SDK)", value=f"```{app['ownerid']}```", inline=False)
        e.add_field(name="secret (64 hex, SDK `secret`)", value=f"```{app['secret']}```", inline=False)
        e.add_field(name="version", value=f"`{app['version']}`", inline=True)
        e.add_field(name="hwid_lock (KeyAuth.cs SID)", value="🔒 HWID = WindowsIdentity.GetCurrent().User.Value" if hwid_lock else "🔓 disabled", inline=False)
        e.set_footer(text=f"App ID {app['id']} • Save secret now! | Limits: {'unlimited' if client.get('premium') else '1 app 50 keys'}")
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="app-list", description="List your apps (via your static ownerid)")
    async def app_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register`"), ephemeral=True)
            return
        apps = await list_apps_by_ownerid(client["ownerid"])
        # Also include legacy apps where discord_owner_id == discord_id but ownerid mismatch? For owner, show all?
        if is_owner_discord(str(interaction.user.id)):
            # Owner sees apps created via discord_owner_id plus own ownerid
            more = await list_apps_by_discord(str(interaction.user.id))
            # merge unique by id
            seen = {a["id"] for a in apps}
            for a in more:
                if a["id"] not in seen:
                    apps.append(a)
        if not apps:
            await interaction.followup.send(embed=error_embed("No apps", "Use `/app-create` — default 1 app limit (premium unlimited)"), ephemeral=True)
            return
        e = brand_embed(f"📦 Your Applications ({len(apps)}) — each: name / ownerid / secret / version")
        for a in apps[:25]:
            e.add_field(name=f"{a['name']} v{a['version']}", value=f"`ownerid` `{a['ownerid']}` • `secret` `{a['secret'][:8]}…` • {'🔒' if a.get('hwid_lock') else '🔓'} • `id` `{a['id'][:8]}…`", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="app-info", description="View app full spec")
    @app_commands.describe(name="app name")
    async def app_info(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", ""), ephemeral=True)
            return
        # Try own ownerid first, then discord fallback for owner
        app = await get_app(name, client["ownerid"])
        if not app and is_owner_discord(str(interaction.user.id)):
            # Owner can view any app by name global search? Try to find by name where discord_owner matches?
            from api.helpers import get_app_by_name_global
            candidates = await get_app_by_name_global(name)
            if candidates:
                # filter where discord_owner is you or you are owner
                for c in candidates:
                    if c.get("discord_owner_id") == str(interaction.user.id) or is_owner_discord(str(interaction.user.id)):
                        app = c
                        break
        if not app:
            await interaction.followup.send(embed=error_embed("Not found", f"No `{name}` for your ownerid `{client['ownerid']}`"), ephemeral=True)
            return
        # Build embed using dict
        e = brand_embed(f"📦 {app['name']}", color=0x3498DB)
        e.add_field(name="app name", value=f"`{app['name']}`", inline=True)
        e.add_field(name="ownerid", value=f"`{app['ownerid']}`", inline=True)
        e.add_field(name="app version", value=f"`{app['version']}`", inline=True)
        e.add_field(name="secret", value=f"`{app['secret'][:24]}…`", inline=False)
        e.add_field(name="seller_key", value=f"`{app.get('seller_key','')[:24]}…`", inline=False)
        e.add_field(name="hwid_lock", value="🔒 WindowsIdentity SID" if app.get("hwid_lock") else "🔓", inline=True)
        e.add_field(name="enabled", value="🟢" if app.get("enabled") else "🔴", inline=True)
        e.add_field(name="created", value=str(app.get("created_at")), inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="app-delete", description="Delete app and all keys")
    async def app_delete(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", ""), ephemeral=True)
            return
        ok = await delete_app(name, client["ownerid"])
        # Owner can delete any app via discord_owner fallback?
        if not ok and is_owner_discord(str(interaction.user.id)):
            # Try delete by discord_owner
            from api.mongo import get_mongo
            from config import settings
            if settings.is_mongo:
                res = await get_mongo()["applications"].delete_one({"name": name, "discord_owner_id": str(interaction.user.id)})
                if res.deleted_count:
                    ok = True
        if not ok:
            await interaction.followup.send(embed=error_embed("Not found", f"No `{name}`"), ephemeral=True)
            return
        await interaction.followup.send(embed=success_embed("Deleted", f"`{name}` and keys deleted"), ephemeral=True)

    @app_commands.command(name="app-regen-secret", description="Regenerate secret/seller_key")
    @app_commands.describe(name="app name", what="what")
    @app_commands.choices(what=[app_commands.Choice(name="secret", value="secret"), app_commands.Choice(name="seller_key", value="seller_key"), app_commands.Choice(name="both", value="both")])
    async def app_regen(self, interaction: discord.Interaction, name: str, what: str = "secret"):
        await interaction.response.defer(ephemeral=True)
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
        from config import settings
        upd = {}
        if what in ("secret", "both"): upd["secret"] = generate_secret(64)
        if what in ("seller_key", "both"): upd["seller_key"] = generate_seller_key()
        if settings.is_mongo:
            await get_mongo()["applications"].update_one({"name": name, "ownerid": client["ownerid"]}, {"$set": upd})
        else:
            # SQLite fallback
            from api.database import AsyncSessionLocal
            from sqlalchemy import select
            from api.models import Application
            async with AsyncSessionLocal() as db:
                res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == client["ownerid"]))
                a = res.scalar_one_or_none()
                if not a:
                    await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
                if "secret" in upd: a.secret = upd["secret"]
                if "seller_key" in upd: a.seller_key = upd["seller_key"]
                await db.commit()
        e = success_embed("Regenerated", f"`{what}` for `{name}`")
        if "secret" in upd: e.add_field(name="new secret", value=f"```{upd['secret']}```", inline=False)
        if "seller_key" in upd: e.add_field(name="new seller_key", value=f"```{upd['seller_key']}```", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(ApplicationsCog(bot))
