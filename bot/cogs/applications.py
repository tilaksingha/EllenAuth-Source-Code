"""
RAFF AUTH - Application Management Cog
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
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="app-create", description="Create a new RAFF AUTH application")
    @app_commands.describe(name="Application name (unique)", version="Version string e.g. 1.0", hwid_lock="Enable HWID lock")
    async def app_create(self, interaction: discord.Interaction, name: str, version: str = "1.0", hwid_lock: bool = True):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            # Check duplicate
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))
            if res.scalar_one_or_none():
                await interaction.followup.send(embed=error_embed("Already exists", f"App `{name}` already exists for you."), ephemeral=True)
                return
            app = Application(
                name=name,
                owner_id=str(interaction.user.id),
                secret=generate_secret(64),
                seller_key=generate_seller_key(),
                version=version,
                hwid_lock=hwid_lock,
            )
            db.add(app)
            await db.commit()
            await db.refresh(app)
            embed = success_embed("Application Created", f"**{app.name}** created successfully!")
            embed.add_field(name="Secret (for SDK)", value=f"```{app.secret}```", inline=False)
            embed.add_field(name="Seller Key (keep private)", value=f"```{app.seller_key}```", inline=False)
            embed.add_field(name="Version", value=app.version, inline=True)
            embed.add_field(name="HWID Lock", value=str(app.hwid_lock), inline=True)
            embed.set_footer(text=f"App ID: {app.id} • Save seller_key securely!")
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="app-list", description="List your RAFF AUTH applications")
    async def app_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.owner_id == str(interaction.user.id)))
            apps = res.scalars().all()
            if not apps:
                await interaction.followup.send(embed=error_embed("No apps", "You have no applications. Use `/app-create`."), ephemeral=True)
                return
            embed = brand_embed(f"📦 Your Applications ({len(apps)})")
            for app in apps[:25]:
                embed.add_field(name=f"{app.name} v{app.version}", value=f"ID: `{app.id[:8]}...` • {'🔒' if app.hwid_lock else '🔓'} • {'🟢' if app.enabled else '🔴'}", inline=False)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="app-info", description="View application details")
    @app_commands.describe(name="Application name")
    async def app_info(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{name}` owned by you."), ephemeral=True)
                return
            await interaction.followup.send(embed=app_embed(app), ephemeral=True)

    @app_commands.command(name="app-delete", description="Delete an application (dangerous)")
    @app_commands.describe(name="Application name")
    async def app_delete(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{name}`."), ephemeral=True)
                return
            await db.delete(app)
            await db.commit()
            await interaction.followup.send(embed=success_embed("Deleted", f"Application `{name}` deleted with all keys/users."), ephemeral=True)

    @app_commands.command(name="app-regen-secret", description="Regenerate secret/seller_key")
    @app_commands.describe(name="App name", what="What to regenerate")
    @app_commands.choices(what=[app_commands.Choice(name="secret", value="secret"), app_commands.Choice(name="seller_key", value="seller_key"), app_commands.Choice(name="both", value="both")])
    async def app_regen(self, interaction: discord.Interaction, name: str, what: str = "secret"):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{name}`."), ephemeral=True)
                return
            if what in ("secret", "both"):
                app.secret = generate_secret(64)
            if what in ("seller_key", "both"):
                app.seller_key = generate_seller_key()
            await db.commit()
            await db.refresh(app)
            embed = success_embed("Regenerated", f"`{what}` regenerated for `{name}`")
            if what in ("secret", "both"):
                embed.add_field(name="New Secret", value=f"```{app.secret}```", inline=False)
            if what in ("seller_key", "both"):
                embed.add_field(name="New Seller Key", value=f"```{app.seller_key}```", inline=False)
            await interaction.followup.send(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(ApplicationsCog(bot))
