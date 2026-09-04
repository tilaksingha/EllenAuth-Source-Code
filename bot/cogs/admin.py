"""
RAFF AUTH - Admin / Stats Cog
"""
import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select, func
from api.database import AsyncSessionLocal, init_db
from api.models import Application, License, User, AppVariable
from bot.embeds import brand_embed, success_embed, error_embed

class AdminCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="stats", description="Show stats for your app")
    @app_commands.describe(app_name="Application name")
    async def stats(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            total_keys = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id))).scalar() or 0
            active = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id, License.status == "active"))).scalar() or 0
            banned = (await db.execute(select(func.count(License.id)).where(License.app_id == app.id, License.status == "banned"))).scalar() or 0
            users = (await db.execute(select(func.count(User.id)).where(User.app_id == app.id))).scalar() or 0
            vars_count = (await db.execute(select(func.count(AppVariable.id)).where(AppVariable.app_id == app.id))).scalar() or 0
            embed = brand_embed(f"📊 Stats: {app.name}")
            embed.add_field(name="Keys", value=f"Total: **{total_keys}**\nActive: **{active}**\nBanned: **{banned}**", inline=True)
            embed.add_field(name="Users", value=f"**{users}**", inline=True)
            embed.add_field(name="Vars", value=f"**{vars_count}**", inline=True)
            embed.add_field(name="Version", value=app.version, inline=True)
            embed.add_field(name="HWID Lock", value=str(app.hwid_lock), inline=True)
            embed.add_field(name="Owner", value=f"<@{app.owner_id}>", inline=True)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="user-list", description="List users for an app")
    @app_commands.describe(app_name="Application name")
    async def user_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            ures = await db.execute(select(User).where(User.app_id == app.id).order_by(User.created_at.desc()).limit(15))
            users = ures.scalars().all()
            if not users:
                await interaction.followup.send(embed=brand_embed("No users", f"No users for `{app_name}`"), ephemeral=True)
                return
            embed = brand_embed(f"👥 Users for {app_name} ({len(users)} shown)")
            for u in users:
                embed.add_field(name=u.username, value=f"Banned: {u.banned} • HWID: `{u.hwid[:8] if u.hwid else 'none'}` • IP: `{u.ip or '?'}`", inline=False)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="user-ban", description="Ban a user")
    async def user_ban(self, interaction: discord.Interaction, app_name: str, username: str, reason: str = "Banned by seller"):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            ures = await db.execute(select(User).where(User.username == username, User.app_id == app.id))
            u = ures.scalar_one_or_none()
            if not u:
                await interaction.followup.send(embed=error_embed("Not found", f"User `{username}` not found."), ephemeral=True)
                return
            u.banned = True
            u.banned_reason = reason
            await db.commit()
            await interaction.followup.send(embed=success_embed("User Banned", f"User `{username}` banned."), ephemeral=True)

    @app_commands.command(name="user-unban", description="Unban a user")
    async def user_unban(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            ures = await db.execute(select(User).where(User.username == username, User.app_id == app.id))
            u = ures.scalar_one_or_none()
            if not u:
                await interaction.followup.send(embed=error_embed("Not found", f"User `{username}` not found."), ephemeral=True)
                return
            u.banned = False
            u.banned_reason = None
            await db.commit()
            await interaction.followup.send(embed=success_embed("User Unbanned", f"User `{username}` unbanned."), ephemeral=True)

    @app_commands.command(name="var-set", description="Set a variable for your app")
    @app_commands.describe(app_name="App name", var_id="Variable ID", value="Variable value", authed="Require authentication to fetch?")
    async def var_set(self, interaction: discord.Interaction, app_name: str, var_id: str, value: str, authed: bool = False):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            vres = await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == var_id))
            var = vres.scalar_one_or_none()
            if var:
                var.value = value
                var.authed = authed
            else:
                var = AppVariable(app_id=app.id, var_id=var_id, value=value, authed=authed)
                db.add(var)
            await db.commit()
            await interaction.followup.send(embed=success_embed("Var Set", f"Var `{var_id}` = `{value}` (authed={authed})"), ephemeral=True)

    @app_commands.command(name="var-list", description="List variables for an app")
    async def var_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == str(interaction.user.id)))
            app = res.scalar_one_or_none()
            if not app:
                await interaction.followup.send(embed=error_embed("Not found", f"No app `{app_name}`."), ephemeral=True)
                return
            vres = await db.execute(select(AppVariable).where(AppVariable.app_id == app.id))
            vars_ = vres.scalars().all()
            if not vars_:
                await interaction.followup.send(embed=brand_embed("No vars", f"No vars for `{app_name}`"), ephemeral=True)
                return
            embed = brand_embed(f"🔧 Variables for {app_name}")
            for v in vars_:
                embed.add_field(name=v.var_id, value=f"`{v.value[:100]}` • authed={v.authed}", inline=False)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="help", description="Show RAFF AUTH help")
    async def help_cmd(self, interaction: discord.Interaction):
        embed = brand_embed("📖 RAFF AUTH Help", "Brand-grade auth system inspired by KeyAuth")
        embed.add_field(name="📦 Applications", value="`/app-create` `/app-list` `/app-info` `/app-delete` `/app-regen-secret`", inline=False)
        embed.add_field(name="🔑 Keys", value="`/key-create` `/key-list` `/key-info` `/key-ban` `/key-unban` `/key-delete` `/key-reset-hwid`", inline=False)
        embed.add_field(name="👥 Users & Stats", value="`/stats` `/user-list` `/user-ban` `/user-unban`", inline=False)
        embed.add_field(name="🔧 Variables", value="`/var-set` `/var-list` (use for remote config, kill-switch, etc)", inline=False)
        embed.add_field(name="🔌 API", value="Docs: `http://your-host:8000/docs`\nSeller header: `X-Seller-Key`\nCustomer header: `X-App-Secret`", inline=False)
        embed.add_field(name="📚 SDKs", value="See `clients/` folder: `python`, `csharp`, `cpp`, `java`, `web`", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(AdminCog(bot))
