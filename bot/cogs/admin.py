"""
RAFF AUTH — Admin Cog (rewritten)
"""
import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select, func
from api.database import AsyncSessionLocal, init_db
from api.models import Application, License, User, AppVariable
from bot.embeds import brand_embed, success_embed, error_embed

class AdminCog(commands.Cog):
    def __init__(self, bot): self.bot = bot
    @app_commands.command(name="stats", description="Stats for app")
    async def stats(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found", f"`{app_name}`"), ephemeral=True); return
            total=(await db.execute(select(func.count(License.id)).where(License.app_id==app.id))).scalar() or 0
            active=(await db.execute(select(func.count(License.id)).where(License.app_id==app.id, License.status=="active"))).scalar() or 0
            banned=(await db.execute(select(func.count(License.id)).where(License.app_id==app.id, License.status=="banned"))).scalar() or 0
            users=(await db.execute(select(func.count(User.id)).where(User.app_id==app.id))).scalar() or 0
            vars_c=(await db.execute(select(func.count(AppVariable.id)).where(AppVariable.app_id==app.id))).scalar() or 0
            e=brand_embed(f"📊 {app.name} — ownerid `{app.owner_id}` version `{app.version}`")
            e.add_field(name="Keys", value=f"Total {total}\nActive {active}\nBanned {banned}", inline=True)
            e.add_field(name="Users", value=str(users), inline=True)
            e.add_field(name="Vars", value=str(vars_c), inline=True)
            await interaction.followup.send(embed=e, ephemeral=True)
    @app_commands.command(name="user-list", description="List users")
    async def user_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            users=(await db.execute(select(User).where(User.app_id==app.id).order_by(User.created_at.desc()).limit(15))).scalars().all()
            if not users: await interaction.followup.send(embed=brand_embed("No users",""), ephemeral=True); return
            e=brand_embed(f"👥 {app_name} ({len(users)})")
            for u in users: e.add_field(name=u.username, value=f"banned:{u.banned} hwid:`{u.hwid[:8] if u.hwid else 'none'}`", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
    @app_commands.command(name="user-ban", description="Ban user")
    async def user_ban(self, interaction: discord.Interaction, app_name: str, username: str, reason: str = "Banned by seller"):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            u=(await db.execute(select(User).where(User.username==username, User.app_id==app.id))).scalar_one_or_none()
            if not u: await interaction.followup.send(embed=error_embed("Not found",f"`{username}`"), ephemeral=True); return
            u.banned=True; u.banned_reason=reason; await db.commit()
            await interaction.followup.send(embed=success_embed("Banned", f"`{username}`"), ephemeral=True)
    @app_commands.command(name="user-unban", description="Unban user")
    async def user_unban(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            u=(await db.execute(select(User).where(User.username==username, User.app_id==app.id))).scalar_one_or_none()
            if not u: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            u.banned=False; u.banned_reason=None; await db.commit()
            await interaction.followup.send(embed=success_embed("Unbanned", f"`{username}`"), ephemeral=True)
    @app_commands.command(name="var-set", description="Set var")
    async def var_set(self, interaction: discord.Interaction, app_name: str, var_id: str, value: str, authed: bool = False):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            var=(await db.execute(select(AppVariable).where(AppVariable.app_id==app.id, AppVariable.var_id==var_id))).scalar_one_or_none()
            if var: var.value=value; var.authed=authed
            else: db.add(AppVariable(app_id=app.id, var_id=var_id, value=value, authed=authed))
            await db.commit()
            await interaction.followup.send(embed=success_embed("Var Set", f"`{var_id}`=`{value}` authed={authed}"), ephemeral=True)
    @app_commands.command(name="var-list", description="List vars")
    async def var_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=(await db.execute(select(Application).where(Application.name==app_name, Application.owner_id==str(interaction.user.id)))).scalar_one_or_none()
            if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            vars_=(await db.execute(select(AppVariable).where(AppVariable.app_id==app.id))).scalars().all()
            if not vars_: await interaction.followup.send(embed=brand_embed("No vars",""), ephemeral=True); return
            e=brand_embed(f"🔧 {app_name} vars")
            for v in vars_: e.add_field(name=v.var_id, value=f"`{v.value[:100]}` authed={v.authed}", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
    @app_commands.command(name="help", description="RAFF AUTH help (KeyAuth via Discord)")
    async def help_cmd(self, interaction: discord.Interaction):
        e=brand_embed("📖 RAFF AUTH Help", "Self-hosted KeyAuth — Discord seller panel. Two things: **Application** (name, ownerid, secret, version) + **Key** (RAFF-XXXX login)")
        e.add_field(name="📦 App (spec 4)", value="`/app-create` (creates name/ownerid/secret/version) `/app-list` `/app-info` `/app-delete` `/app-regen-secret`", inline=False)
        e.add_field(name="🔑 Key (login credential)", value="`/key-create` `/key-list` `/key-info` `/key-ban` `/key-unban` `/key-delete` `/key-reset-hwid`", inline=False)
        e.add_field(name="📊 Extra", value="`/stats` `/user-list|ban|unban` `/var-set|list`", inline=False)
        e.add_field(name="🔌 SDK Constructor (all langs)", value="`RaffAuth(name, ownerid, secret, version, api_url)` — exact spec 4 + host", inline=False)
        e.add_field(name="🌐 Targets", value="EXE, DLL, localhost, websites — see `clients/` examples", inline=False)
        await interaction.response.send_message(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(AdminCog(bot))
