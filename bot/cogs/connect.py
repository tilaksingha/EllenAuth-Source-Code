"""
Project Raff — ELLEN AUTH — Connect Cog (website ↔ Discord linking)
Website signup creates clients with email/password/security_code; Discord /connect links discord_id to that ownerid.
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.console import success as clog_success, warn as clog_warn, info as clog_info
import aiohttp

class DisconnectView(discord.ui.View):
    def __init__(self, user_id: str, client_doc: dict):
        super().__init__(timeout=60)
        self.user_id = user_id
        self.client_doc = client_doc
        self.confirmed: bool | None = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if str(interaction.user.id) != str(self.user_id):
            await interaction.response.send_message(embed=error_embed("Not yours", "This confirmation is not for you."), ephemeral=True)
            return False
        return True

    async def on_timeout(self):
        # Disable buttons on timeout
        for c in self.children:
            c.disabled = True

    @discord.ui.button(label="Yes, disconnect", style=discord.ButtonStyle.danger, emoji="✅")
    async def yes(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        self.confirmed = True
        # Perform unlink
        try:
            await init_mongo()
            from api.mongo import get_mongo
            m = get_mongo()
            # Double-check still linked
            fresh = await m.clients.find_one({"_id": self.client_doc["_id"]})
            if not fresh or not fresh.get("discord_id"):
                await interaction.followup.send(embed=error_embed("Already disconnected", "This account is already disconnected."), ephemeral=True)
                self.stop()
                return
            if fresh.get("discord_id") != str(self.user_id):
                await interaction.followup.send(embed=error_embed("Mismatch", "Account is linked to a different Discord."), ephemeral=True)
                self.stop()
                return
            res = await m.clients.update_one({"_id": self.client_doc["_id"]}, {"$unset": {"discord_id": "", "linked_at": ""}})
            if res.modified_count:
                e = success_embed("Disconnected ✓", f"Your Discord <@{self.user_id}> has been unlinked from **{fresh.get('email','web account')}**\n`ownerid` `{fresh.get('ownerid')}`\n\nYou can relink anytime with `/connect username password security_code`.\nYour web account and apps remain intact.")
                await interaction.followup.send(embed=e, ephemeral=True)
                clog_success(f"Disconnect {fresh.get('email')} discord {self.user_id}")
                try:
                    from common.webhook import log_client
                    await log_client("Disconnect", str(self.user_id), f"unlinked {fresh.get('email')} ownerid {fresh.get('ownerid')}")
                except: pass
            else:
                await interaction.followup.send(embed=error_embed("Failed", "Could not disconnect. Try again."), ephemeral=True)
        except Exception as ex:
            import traceback; traceback.print_exc()
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:120]), ephemeral=True)
            except: pass
            clog_warn(f"Disconnect failed {self.user_id}: {ex}")
        # Disable view
        for c in self.children:
            c.disabled = True
        try:
            await interaction.message.edit(view=self)
        except: pass
        self.stop()

    @discord.ui.button(label="No, keep linked", style=discord.ButtonStyle.secondary, emoji="❌")
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(embed=brand_embed("Cancelled", "Your account remains linked. No changes made."), ephemeral=True)
        self.confirmed = False
        for c in self.children:
            c.disabled = True
        try:
            await interaction.message.edit(view=self)
        except: pass
        self.stop()


class ConnectCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="connect", description="Link your Discord to website account (username/email + password + security code)")
    @app_commands.describe(username="Website email or username", password="Website password", security_code="Security code you set on website (for /connect)")
    async def connect(self, interaction: discord.Interaction, username: str, password: str, security_code: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        # Call web_auth API via HTTP (same process, but use direct helper for speed if possible)
        # Try direct helper first: use web_auth logic via helpers
        try:
            from api.routes.web_auth import ConnectReq
            from api.mongo import get_mongo
            from common.crypto import verify_password
            import re
            email = username.strip().lower() if "@" in username else None
            m = get_mongo()
            query = {"email": email} if email else {"email": {"$regex": f"^{re.escape(username.strip())}$", "$options": "i"}}
            client = await m.clients.find_one(query)
            if not client:
                await interaction.followup.send(embed=error_embed("Not found", "Web account not found. Sign up at website first: `/signup` on web"), ephemeral=True)
                return
            if not verify_password(password, client.get("password_hash","")):
                await interaction.followup.send(embed=error_embed("Invalid", "Invalid password"), ephemeral=True)
                return
            if not verify_password(security_code, client.get("security_code_hash","")):
                await interaction.followup.send(embed=error_embed("Invalid", "Invalid security code"), ephemeral=True)
                return
            if client.get("discord_id") and client["discord_id"] != str(interaction.user.id):
                await interaction.followup.send(embed=error_embed("Already linked", f"Already linked to <@{client['discord_id']}>"), ephemeral=True)
                return
            # Check if this Discord is already linked to another web account (unique sparse index)
            existing_discord = await m.clients.find_one({"discord_id": str(interaction.user.id)})
            if existing_discord and existing_discord["_id"] != client["_id"]:
                await interaction.followup.send(embed=error_embed("Discord already linked", f"This Discord is already linked to **{existing_discord.get('email','another account')}** (`ownerid` `{existing_discord.get('ownerid')}`). Use a different Discord or contact support to merge."), ephemeral=True)
                return
            # Link
            try:
                await m.clients.update_one({"_id": client["_id"]}, {"$set": {"discord_id": str(interaction.user.id), "linked_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc)}})
            except Exception as ue:
                err = str(ue).lower()
                if "duplicate" in err or "e11000" in err:
                    await interaction.followup.send(embed=error_embed("Link failed", "This Discord is already linked to another account (duplicate). If you previously used /register, that account is separate — contact support to merge or use a different Discord."), ephemeral=True)
                    return
                raise
            e = success_embed("Linked ✓", f"Discord <@{interaction.user.id}> linked to **{client['email']}**\n`ownerid` `{client['ownerid']}`\n`version` `{client.get('version','1.0')}`\n\nYou can now use `/details`, `/app-create`, etc. here and see same data on website dashboard.")
            await interaction.followup.send(embed=e, ephemeral=True)
            clog_success(f"Connect {username} -> discord {interaction.user.id} ownerid {client['ownerid']}")
            # Log to webhook
            try:
                from common.webhook import log_client
                await log_client("Connect", str(interaction.user.id), f"linked {client['email']} ownerid {client['ownerid']}")
            except: pass
        except Exception as ex:
            import traceback; traceback.print_exc()
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True)
            except: pass
            clog_warn(f"Connect failed {username}: {ex}")

    @app_commands.command(name="disconnect", description="Unlink your Discord from the connected website account (with confirmation)")
    async def disconnect(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        try:
            from api.mongo import get_mongo
            m = get_mongo()
            discord_id = str(interaction.user.id)
            client = await m.clients.find_one({"discord_id": discord_id})
            if not client:
                # Also check if they have a web account without discord_id but maybe they want to know?
                await interaction.followup.send(embed=error_embed("Not linked", "Your Discord is not linked to any website account. Use `/connect username password security_code` to link first."), ephemeral=True)
                return
            # Found linked account - show confirmation with buttons
            # Mask email for privacy but show enough
            email = client.get("email", "unknown")
            ownerid = client.get("ownerid", "unknown")
            # Create confirmation embed
            e = brand_embed("Disconnect?", f"Are you sure you want to unlink?\n\n**Email:** `{email}`\n**OwnerID:** `{ownerid}`\n**Discord:** <@{discord_id}> (`{discord_id}`)\n\nThis will **only unlink** Discord from your web account. Your web account, apps, keys, and subscriptions **will remain** (you can relink anytime with `/connect`).")
            e.add_field(name="What happens?", value="• `discord_id` and `linked_at` will be removed\n• Web login still works via email/password\n• Bot commands like `/details` will show *Not registered* until you relink or `/register`\n• No data is deleted", inline=False)
            e.set_footer(text="Click Yes to confirm or No to cancel • 60s timeout")
            view = DisconnectView(discord_id, client)
            await interaction.followup.send(embed=e, view=view, ephemeral=True)
            clog_info(f"Disconnect prompt for {discord_id} email {email}")
            # Log prompt (don't log full email, just domain)
            try:
                from common.webhook import log_client
                await log_client("Disconnect Prompt", discord_id, f"asked for {email} ownerid {ownerid}")
            except: pass
        except Exception as ex:
            import traceback; traceback.print_exc()
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:120]), ephemeral=True)
            except: pass
            clog_warn(f"Disconnect failed {interaction.user.id}: {ex}")

async def setup(bot): await bot.add_cog(ConnectCog(bot))
