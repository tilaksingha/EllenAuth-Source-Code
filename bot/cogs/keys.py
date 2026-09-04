"""
RAFF AUTH - Key/License Management Cog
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
    def __init__(self, bot):
        self.bot = bot

    async def _get_app(self, db, name: str, owner_id: str):
        res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == owner_id))
        return res.scalar_one_or_none()

    @app_commands.command(name="key-create", description="Create license key(s)")
    @app_commands.describe(app_name="Application name", amount="Number of keys (1-25)", duration_days="Duration in days (0=lifetime)", level="License level 1-10", note="Optional note")
    async def key_create(self, interaction: discord.Interaction, app_name: str, amount: int = 1, duration_days: int = 30, level: int = 1, note: str | None = None):
        await interaction.response.defer(ephemeral=True)
        if amount < 1 or amount > 25:
            await interaction.followup.send(embed=error_embed("Invalid amount", "Amount must be 1-25"), ephemeral=True)
            return
        await init_db()
        async with AsyncSessionLocal() as db:
            app = await self._get_app(db, app_name, str(interaction.user.id))
            if not app:
                await interaction.followup.send(embed=error_embed("App not found", f"No app `{app_name}`."), ephemeral=True)
                return
            keys = []
            duration = None if duration_days == 0 else duration_days
            expires = None
            if duration is not None:
                expires = datetime.now(timezone.utc) + timedelta(days=duration)
            for _ in range(amount):
                k = generate_license_key()
                # ensure unique
                for _ in range(5):
                    exists = await db.execute(select(License).where(License.key == k))
                    if not exists.scalar_one_or_none():
                        break
                    k = generate_license_key()
                lic = License(key=k, app_id=app.id, level=level, duration_days=duration, expires_at=expires, note=note, created_by=str(interaction.user.id))
                db.add(lic)
                keys.append(k)
            await db.commit()
            embed = success_embed("Keys Created", f"Generated **{len(keys)}** key(s) for `{app_name}`")
            # Discord field value limit 1024, so chunk
            chunk = "\n".join(f"`{k}`" for k in keys[:15])
            embed.add_field(name=f"Keys ({len(keys)})", value=chunk, inline=False)
            if len(keys) > 15:
                embed.add_field(name="More", value=f"...and {len(keys)-15} more (use /key-list)", inline=False)
            embed.add_field(name="Duration", value="Lifetime" if duration is None else f"{duration} days", inline=True)
            embed.add_field(name="Level", value=str(level), inline=True)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="key-list", description="List keys for an app")
    @app_commands.describe(app_name="Application name", status_filter="Filter by status")
    @app_commands.choices(status_filter=[app_commands.Choice(name="active", value="active"), app_commands.Choice(name="banned", value="banned"), app_commands.Choice(name="expired", value="expired")])
    async def key_list(self, interaction: discord.Interaction, app_name: str, status_filter: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            app = await self._get_app(db, app_name, str(interaction.user.id))
            if not app:
                await interaction.followup.send(embed=error_embed("App not found", f"No app `{app_name}`."), ephemeral=True)
                return
            q = select(License).where(License.app_id == app.id).order_by(License.created_at.desc()).limit(20)
            if status_filter:
                q = select(License).where(License.app_id == app.id, License.status == status_filter).order_by(License.created_at.desc()).limit(20)
            res = await db.execute(q)
            licenses = res.scalars().all()
            if not licenses:
                await interaction.followup.send(embed=brand_embed("No keys", f"No keys for `{app_name}` with filter `{status_filter}`"), ephemeral=True)
                return
            embed = brand_embed(f"🔑 Keys for {app_name} ({len(licenses)} shown)")
            for lic in licenses:
                exp = f"<t:{int(lic.expires_at.timestamp())}:R>" if lic.expires_at else "Lifetime"
                embed.add_field(name=lic.key, value=f"`{lic.status}` • Lvl {lic.level} • {exp} • HWID: `{lic.hwid[:8] if lic.hwid else 'none'}`", inline=False)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="key-info", description="Get info about a key")
    @app_commands.describe(key="License key")
    async def key_info(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic:
                await interaction.followup.send(embed=error_embed("Not found", f"Key `{key}` not found."), ephemeral=True)
                return
            # Verify ownership
            ares = await db.execute(select(Application).where(Application.id == lic.app_id))
            app = ares.scalar_one_or_none()
            if not app or app.owner_id != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Forbidden", "You don't own this key's app."), ephemeral=True)
                return
            await interaction.followup.send(embed=license_embed(lic, app.name), ephemeral=True)

    @app_commands.command(name="key-ban", description="Ban a license key")
    async def key_ban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic:
                await interaction.followup.send(embed=error_embed("Not found", f"Key `{key}` not found."), ephemeral=True)
                return
            ares = await db.execute(select(Application).where(Application.id == lic.app_id))
            app = ares.scalar_one_or_none()
            if not app or app.owner_id != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Forbidden", "Not your app."), ephemeral=True)
                return
            lic.status = "banned"
            await db.commit()
            await interaction.followup.send(embed=success_embed("Banned", f"Key `{key}` banned."), ephemeral=True)

    @app_commands.command(name="key-unban", description="Unban a license key")
    async def key_unban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic:
                await interaction.followup.send(embed=error_embed("Not found", f"Key `{key}` not found."), ephemeral=True)
                return
            ares = await db.execute(select(Application).where(Application.id == lic.app_id))
            app = ares.scalar_one_or_none()
            if not app or app.owner_id != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Forbidden", "Not your app."), ephemeral=True)
                return
            lic.status = "active"
            await db.commit()
            await interaction.followup.send(embed=success_embed("Unbanned", f"Key `{key}` unbanned."), ephemeral=True)

    @app_commands.command(name="key-delete", description="Delete a license key")
    async def key_delete(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic:
                await interaction.followup.send(embed=error_embed("Not found", f"Key `{key}` not found."), ephemeral=True)
                return
            ares = await db.execute(select(Application).where(Application.id == lic.app_id))
            app = ares.scalar_one_or_none()
            if not app or app.owner_id != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Forbidden", "Not your app."), ephemeral=True)
                return
            await db.delete(lic)
            await db.commit()
            await interaction.followup.send(embed=success_embed("Deleted", f"Key `{key}` deleted."), ephemeral=True)

    @app_commands.command(name="key-reset-hwid", description="Reset HWID for a key")
    async def key_reset_hwid(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_db()
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic:
                await interaction.followup.send(embed=error_embed("Not found", f"Key `{key}` not found."), ephemeral=True)
                return
            ares = await db.execute(select(Application).where(Application.id == lic.app_id))
            app = ares.scalar_one_or_none()
            if not app or app.owner_id != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Forbidden", "Not your app."), ephemeral=True)
                return
            lic.hwid = None
            # also reset users
            ures = await db.execute(select(User).where(User.license_id == lic.id))
            for u in ures.scalars().all():
                u.hwid = None
            await db.commit()
            await interaction.followup.send(embed=success_embed("HWID Reset", f"HWID reset for `{key}`."), ephemeral=True)

async def setup(bot):
    await bot.add_cog(KeysCog(bot))
