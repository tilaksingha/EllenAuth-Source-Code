"""
RAFF AUTH — Keys Cog (rewritten, login credential)
Spec: two things = Application + Key (RAFF-XXXX). Keys are the login credential.
"""
import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select
from datetime import datetime, timezone, timedelta
from api.database import AsyncSessionLocal, init_db
from api.models import Application, License, User
from common.crypto import generate_license_key
from bot.embeds import brand_embed, success_embed, error_embed, license_embed

class KeysCog(commands.Cog):
    def __init__(self, bot): self.bot = bot
    async def _get_app(self, db, name, owner_id): return (await db.execute(select(Application).where(Application.name == name, Application.owner_id == owner_id))).scalar_one_or_none()
    @app_commands.command(name="key-create", description="Create login key(s) for app")
    @app_commands.describe(app_name="app name", amount="1-25", duration_days="0=lifetime", level="1-10", note="note")
    async def key_create(self, interaction: discord.Interaction, app_name: str, amount: int = 1, duration_days: int = 30, level: int = 1, note: str | None = None):
        await interaction.response.defer(ephemeral=True)
        if not 1 <= amount <= 25: await interaction.followup.send(embed=error_embed("Invalid", "1-25"), ephemeral=True); return
        await init_db()
        async with AsyncSessionLocal() as db:
            app = await self._get_app(db, app_name, str(interaction.user.id))
            if not app: await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}`"), ephemeral=True); return
            duration = None if duration_days == 0 else duration_days
            expires = datetime.now(timezone.utc)+timedelta(days=duration) if duration else None
            keys=[]
            for _ in range(amount):
                k=generate_license_key()
                for _ in range(5):
                    if not (await db.execute(select(License).where(License.key==k))).scalar_one_or_none(): break
                    k=generate_license_key()
                db.add(License(key=k, app_id=app.id, level=level, duration_days=duration, expires_at=expires, note=note, created_by=str(interaction.user.id))); keys.append(k)
            await db.commit()
            e=success_embed("Keys Created", f"{len(keys)} key(s) for `{app_name}` (login credential)")
            e.add_field(name=f"Keys ({len(keys)})", value="\n".join(f"`{k}`" for k in keys[:15]), inline=False)
            if len(keys)>15: e.add_field(name="More", value=f"+{len(keys)-15} via /key-list", inline=False)
            e.add_field(name="Duration", value="Lifetime" if duration is None else f"{duration}d", inline=True)
            await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="key-list", description="List keys")
    @app_commands.describe(app_name="app name", status_filter="filter")
    @app_commands.choices(status_filter=[app_commands.Choice(name="active", value="active"), app_commands.Choice(name="banned", value="banned"), app_commands.Choice(name="expired", value="expired")])
    async def key_list(self, interaction: discord.Interaction, app_name: str, status_filter: str | None = None):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            app=await self._get_app(db, app_name, str(interaction.user.id))
            if not app: await interaction.followup.send(embed=error_embed("Not found", f"`{app_name}`"), ephemeral=True); return
            q=select(License).where(License.app_id==app.id).order_by(License.created_at.desc()).limit(20)
            if status_filter: q=select(License).where(License.app_id==app.id, License.status==status_filter).order_by(License.created_at.desc()).limit(20)
            licenses=(await db.execute(q)).scalars().all()
            if not licenses: await interaction.followup.send(embed=brand_embed("No keys", f"No keys"), ephemeral=True); return
            e=brand_embed(f"🔑 Keys for {app_name} ({len(licenses)})")
            for lic in licenses: e.add_field(name=lic.key, value=f"`{lic.status}` Lvl{lic.level} {('<t:'+str(int(lic.expires_at.timestamp()))+':R>') if lic.expires_at else '♾️'} HWID `{lic.hwid[:8] if lic.hwid else 'none'}`", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="key-info", description="Key info")
    async def key_info(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            lic=(await db.execute(select(License).where(License.key==key))).scalar_one_or_none()
            if not lic: await interaction.followup.send(embed=error_embed("Not found", f"`{key}`"), ephemeral=True); return
            app=(await db.execute(select(Application).where(Application.id==lic.app_id))).scalar_one_or_none()
            if not app or app.owner_id!=str(interaction.user.id): await interaction.followup.send(embed=error_embed("Forbidden", "Not your app"), ephemeral=True); return
            await interaction.followup.send(embed=license_embed(lic, app.name), ephemeral=True)

    @app_commands.command(name="key-ban", description="Ban key")
    async def key_ban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            lic=(await db.execute(select(License).where(License.key==key))).scalar_one_or_none()
            if not lic: await interaction.followup.send(embed=error_embed("Not found", f"`{key}`"), ephemeral=True); return
            app=(await db.execute(select(Application).where(Application.id==lic.app_id))).scalar_one_or_none()
            if not app or app.owner_id!=str(interaction.user.id): await interaction.followup.send(embed=error_embed("Forbidden","Not your app"), ephemeral=True); return
            lic.status="banned"; await db.commit()
            await interaction.followup.send(embed=success_embed("Banned", f"`{key}` banned"), ephemeral=True)

    @app_commands.command(name="key-unban", description="Unban key")
    async def key_unban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            lic=(await db.execute(select(License).where(License.key==key))).scalar_one_or_none()
            if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            app=(await db.execute(select(Application).where(Application.id==lic.app_id))).scalar_one_or_none()
            if not app or app.owner_id!=str(interaction.user.id): await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
            lic.status="active"; await db.commit()
            await interaction.followup.send(embed=success_embed("Unbanned", f"`{key}`"), ephemeral=True)

    @app_commands.command(name="key-delete", description="Delete key")
    async def key_delete(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            lic=(await db.execute(select(License).where(License.key==key))).scalar_one_or_none()
            if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            app=(await db.execute(select(Application).where(Application.id==lic.app_id))).scalar_one_or_none()
            if not app or app.owner_id!=str(interaction.user.id): await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
            await db.delete(lic); await db.commit()
            await interaction.followup.send(embed=success_embed("Deleted", f"`{key}`"), ephemeral=True)

    @app_commands.command(name="key-reset-hwid", description="Reset HWID")
    async def key_reset_hwid(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_db()
        async with AsyncSessionLocal() as db:
            lic=(await db.execute(select(License).where(License.key==key))).scalar_one_or_none()
            if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            app=(await db.execute(select(Application).where(Application.id==lic.app_id))).scalar_one_or_none()
            if not app or app.owner_id!=str(interaction.user.id): await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
            lic.hwid=None
            for u in (await db.execute(select(User).where(User.license_id==lic.id))).scalars().all(): u.hwid=None
            await db.commit()
            await interaction.followup.send(embed=success_embed("HWID Reset", f"`{key}`"), ephemeral=True)

async def setup(bot): await bot.add_cog(KeysCog(bot))
