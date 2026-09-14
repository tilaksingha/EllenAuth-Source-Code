"""
Project Raff — ELLEN AUTH — Admin Access Cog (owner-only /admin-access)
Manages is_admin perk via Mongo clients collection.
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import is_owner_discord, set_client_admin
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_owner
from common.console import info as clog_info, success as clog_success, warn as clog_warn

class AdminAccessCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="admin-access", description="Owner only: grant/revoke admin panel access (by ownerid/discord_id/email)")
    @app_commands.describe(ownerid="Target ownerid, discord_id, or email", enabled="Grant admin? true/false")
    @app_commands.choices(enabled=[
        app_commands.Choice(name="true (grant admin)", value="true"),
        app_commands.Choice(name="false (revoke)", value="false"),
    ])
    async def admin_access(self, interaction: discord.Interaction, ownerid: str, enabled: str):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", "Only project owner can manage admin access."), ephemeral=True)
            return
        await init_mongo()
        is_admin = enabled.lower() == "true"
        ownerid_clean = ownerid.strip()
        if not ownerid_clean:
            await interaction.followup.send(embed=error_embed("Invalid", "ownerid cannot be empty"), ephemeral=True)
            return
        try:
            ok, msg = await set_client_admin(ownerid_clean, is_admin)
        except Exception as e:
            import traceback; traceback.print_exc()
            await interaction.followup.send(embed=error_embed("Error", str(e)[:200]), ephemeral=True)
            clog_warn(f"admin-access error {ownerid_clean} -> {is_admin}: {e}")
            return
        if ok:
            e = success_embed("Admin Access Updated", f"Target `{ownerid_clean}`\n**is_admin** → `{is_admin}`\n{msg}")
            e.add_field(name="Next", value="User can now see `/dashboard/admin` on website (if linked). Owner can revoke with `/admin-access ownerid false`.", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            clog_success(f"admin-access {ownerid_clean} -> {is_admin} by owner {interaction.user.id}")
            try:
                await log_owner("Admin Access", str(interaction.user.id), ownerid_clean, f"is_admin `{is_admin}` — {msg}")
            except: pass
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            clog_warn(f"admin-access failed {ownerid_clean}: {msg}")
            try:
                await log_owner("Admin Access Failed", str(interaction.user.id), ownerid_clean, msg, )
            except: pass

async def setup(bot): await bot.add_cog(AdminAccessCog(bot))
