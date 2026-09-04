"""
RAFF AUTH — Applications Cog (rewritten, spec-faithful)
Spec params: app name, ownerid (auto from Discord), secret (generated), app version.
"""
import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select
from api.database import AsyncSessionLocal, init_db
from api.models import Application
from common.crypto import generate_secret, generate_seller_key
from bot.embeds import brand_embed, success_embed, error_embed, app_embed

class ApplicationsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="app-create", description="Create application (KeyAuth: name, ownerid, secret, version)")
    @app_commands.describe(name="app name (unique per you)", version="app version e.g. 1.0", hwid_lock="HWID lock")
    async def app_create(self, interaction: discord.Interaction, name: str, version: str = "1.0", hwid_lock: bool = True):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            if (await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))).scalar_one_or_none():
                await interaction.followup.send(embed=error_embed("Exists", f"App `{name}` already for you"), ephemeral=True); return
            app = Application(name=name, owner_id=str(interaction.user.id), secret=generate_secret(64), seller_key=generate_seller_key(), version=version, hwid_lock=hwid_lock)
            db.add(app); await db.commit(); await db.refresh(app)
            e = success_embed("Application Created", f"**{app.name}** — spec: `name`=`{app.name}` `ownerid`=`{app.owner_id}` `version`=`{app.version}`")
            e.add_field(name="secret (SDK `secret`)", value=f"```{app.secret}```", inline=False)
            e.add_field(name="seller_key (X-Seller-Key)", value=f"```{app.seller_key}```", inline=False)
            e.add_field(name="ownerid", value=f"`{app.owner_id}` (your Discord ID, use in SDK)", inline=False)
            e.set_footer(text=f"App ID {app.id} — save secret/seller_key now (secret shown once)")
            await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="app-list", description="List your applications")
    async def app_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            apps = (await db.execute(select(Application).where(Application.owner_id == str(interaction.user.id)))).scalars().all()
            if not apps: await interaction.followup.send(embed=error_embed("No apps", "Use `/app-create`"), ephemeral=True); return
            e = brand_embed(f"📦 Your Applications ({len(apps)}) — each: name / ownerid / secret / version")
            for a in apps[:25]: e.add_field(name=f"{a.name} v{a.version}", value=f"`ownerid` `{a.owner_id}` • `secret` `{a.secret[:8]}…` • {'🔒' if a.hwid_lock else '🔓'}", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="app-info", description="View app (shows spec params)")
    @app_commands.describe(name="app name")
    async def app_info(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app = (await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found", f"No `{name}`"), ephemeral=True); return
            await interaction.followup.send(embed=app_embed(app), ephemeral=True)

    @app_commands.command(name="app-delete", description="Delete application (and all keys)")
    async def app_delete(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app = (await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found", f"No `{name}`"), ephemeral=True); return
            await db.delete(app); await db.commit()
            await interaction.followup.send(embed=success_embed("Deleted", f"`{name}` and keys deleted"), ephemeral=True)

    @app_commands.command(name="app-regen-secret", description="Regenerate secret or seller_key")
    @app_commands.describe(name="app name", what="what to regen")
    @app_commands.choices(what=[app_commands.Choice(name="secret", value="secret"), app_commands.Choice(name="seller_key", value="seller_key"), app_commands.Choice(name="both", value="both")])
    async def app_regen(self, interaction: discord.Interaction, name: str, what: str = "secret"):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app = (await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found", f"No `{name}`"), ephemeral=True); return
            if what in ("secret","both"): app.secret = generate_secret(64)
            if what in ("seller_key","both"): app.seller_key = generate_seller_key()
            await db.commit(); await db.refresh(app)
            e = success_embed("Regenerated", f"`{what}` for `{name}`")
            if what in ("secret","both"): e.add_field(name="new secret", value=f"```{app.secret}```", inline=False)
            if what in ("seller_key","both"): e.add_field(name="new seller_key", value=f"```{app.seller_key}```", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(ApplicationsCog(bot))
