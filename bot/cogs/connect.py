"""
Project Raff — ELLEN AUTH — Connect Cog (website ↔ Discord linking)
Website signup creates clients with email/password/security_code; Discord /connect links discord_id to that ownerid.
Consolidated: /connect now optionally accepts code OR legacy email/password/security_code (single command, Bug 2).
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.console import success as clog_success, warn as clog_warn, info as clog_info
import aiohttp
from datetime import datetime, timezone, timedelta
import re as _re

# Rate limiting for /connect per Discord user ID (10min window)
_connect_attempts: dict[str, list[datetime]] = {}
def _check_rate_limit(discord_id: str) -> tuple[bool, str]:
    now = datetime.now(timezone.utc)
    lst = _connect_attempts.get(discord_id, [])
    lst = [t for t in lst if (now - t).total_seconds() < 600]
    _connect_attempts[discord_id] = lst
    recent_60 = [t for t in lst if (now - t).total_seconds() < 60]
    if len(recent_60) >= 5:
        return False, "Too many attempts (5 per minute). Please wait 60 seconds before retrying."
    if len(lst) >= 10:
        return False, "Too many attempts (10 per 10 minutes). Please wait a bit before retrying."
    return True, ""
def _record_attempt(discord_id: str):
    _connect_attempts.setdefault(discord_id, []).append(datetime.now(timezone.utc))

# Legacy stricter limit: 3 per hour for deprecated email/password flow
_legacy_attempts: dict[str, list[datetime]] = {}
def _check_legacy_rate_limit(discord_id: str) -> tuple[bool, str]:
    now = datetime.now(timezone.utc)
    lst = _legacy_attempts.get(discord_id, [])
    lst = [t for t in lst if (now - t).total_seconds() < 3600]
    _legacy_attempts[discord_id] = lst
    if len(lst) >= 3:
        return False, "Legacy /connect is rate-limited to 3 per hour (deprecated). Please use `/connect code:<code>` instead (generate code from website Settings → Discord Linking)."
    return True, ""
def _record_legacy(discord_id: str):
    _legacy_attempts.setdefault(discord_id, []).append(datetime.now(timezone.utc))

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
        for c in self.children:
            c.disabled = True

    @discord.ui.button(label="Yes, disconnect", style=discord.ButtonStyle.danger, emoji="✅")
    async def yes(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        self.confirmed = True
        try:
            await init_mongo()
            from api.mongo import get_mongo
            m = get_mongo()
            fresh = await m.clients.find_one({"_id": self.client_doc["_id"]})
            if not fresh or not fresh.get("discord_id"):
                await interaction.followup.send(embed=error_embed("Already disconnected", "This account is already disconnected."), ephemeral=True)
                self.stop()
                return
            if fresh.get("discord_id") != str(self.user_id):
                await interaction.followup.send(embed=error_embed("Mismatch", "Account is linked to a different Discord."), ephemeral=True)
                self.stop()
                return
            # Call shared unlink function (Bug 3)
            from api.helpers import unlink_discord_account
            ok, msg = await unlink_discord_account(str(self.user_id), initiated_by="discord")
            if ok:
                is_owner = str(self.user_id) in settings.owner_id_list
                owner_note = "\n\n⚠️ **Note: this account will lose Owner Panel access.**" if is_owner else ""
                e = success_embed("Disconnected ✓", f"Your Discord <@{self.user_id}> has been unlinked from **{fresh.get('email','web account')}**\n`ownerid` `{fresh.get('ownerid')}`{owner_note}\n\nYou can relink anytime with `/connect code:<code>` (generate from website Settings → Discord Linking).\nYour web account and apps remain intact.")
                await interaction.followup.send(embed=e, ephemeral=True)
                clog_success(f"Disconnect via shared fn {fresh.get('email')} discord {self.user_id} initiated_by discord")
            else:
                await interaction.followup.send(embed=error_embed("Failed", msg[:200]), ephemeral=True)
        except Exception as ex:
            import traceback; traceback.print_exc()
            try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:120]), ephemeral=True)
            except: pass
            clog_warn(f"Disconnect failed {self.user_id}: {ex}")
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

    @app_commands.command(name="connect", description="Link your Discord to website account (code or legacy email/password)")
    @app_commands.describe(
        code="One-time linking code from website (8 chars, e.g. AB12CD34) — recommended",
        email="Website email (legacy, deprecated — use code instead)",
        password="Website password (legacy, deprecated)",
        security_code="Security code you set on website (legacy, deprecated)"
    )
    async def connect(self, interaction: discord.Interaction, code: str | None = None, email: str | None = None, password: str | None = None, security_code: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        discord_id = str(interaction.user.id)
        # Global rate limit
        ok, msg = _check_rate_limit(discord_id)
        if not ok:
            await interaction.followup.send(embed=error_embed("Rate limited", msg), ephemeral=True)
            return
        _record_attempt(discord_id)

        # --- Branch 1: code flow (recommended) ---
        if code and code.strip():
            try:
                from api.mongo import get_mongo
                m = get_mongo()
                c = code.strip().upper()
                if not _re.match(r"^[A-Z0-9]{6,12}$", c):
                    await interaction.followup.send(embed=error_embed("Invalid code", "Code must be 6-12 chars A-Z0-9 (generated via website Settings → Discord Linking → Generate Code, valid 10 minutes, single-use)"), ephemeral=True)
                    return
                doc = await m.link_codes.find_one({"code": c})
                if not doc:
                    await interaction.followup.send(embed=error_embed("Invalid code", "Code not found. Generate a fresh one on website Settings → Discord Linking (expires after 10min, single-use)."), ephemeral=True)
                    return
                if doc.get("used"):
                    await interaction.followup.send(embed=error_embed("Already used", "Code already used. Generate a new one on website."), ephemeral=True)
                    return
                exp = doc.get("expires_at")
                if exp and exp.tzinfo is None:
                    exp = exp.replace(tzinfo=timezone.utc)
                if exp and exp < datetime.now(timezone.utc):
                    await interaction.followup.send(embed=error_embed("Expired", "Code expired (10min). Generate a new one on website Settings → Discord Linking."), ephemeral=True)
                    return
                client = await m.clients.find_one({"ownerid": doc["ownerid"]})
                if not client:
                    await interaction.followup.send(embed=error_embed("Not found", "Account for code not found (ownerid mismatch)."), ephemeral=True)
                    return
                if client.get("discord_id") and client["discord_id"] != discord_id:
                    await interaction.followup.send(embed=error_embed("Already linked", f"Account already linked to <@{client['discord_id']}> — owner must `/disconnect` first (prevents takeover)."), ephemeral=True)
                    return
                existing_discord = await m.clients.find_one({"discord_id": discord_id})
                if existing_discord and existing_discord["_id"] != client["_id"]:
                    await interaction.followup.send(embed=error_embed("Discord already linked", f"This Discord already linked to {existing_discord.get('email')} (`{existing_discord.get('ownerid')}`). Use a different Discord or disconnect first."), ephemeral=True)
                    return
                await m.clients.update_one({"_id": client["_id"]}, {"$set": {"discord_id": discord_id, "linked_at": datetime.now(timezone.utc)}})
                await m.link_codes.update_one({"code": c}, {"$set": {"used": True, "used_by": discord_id, "used_at": datetime.now(timezone.utc)}})
                try: await m.link_codes.delete_one({"code": c})
                except: pass
                e = success_embed("Linked via Code ✓", f"Discord <@{interaction.user.id}> linked to **{client['email']}**\n`ownerid` `{client['ownerid']}` via one-time code `{c}`\n_Secure flow — password never typed in Discord DM._")
                await interaction.followup.send(embed=e, ephemeral=True)
                clog_success(f"Connect code {c} -> discord {interaction.user.id} ownerid {client['ownerid']}")
                try:
                    from common.webhook import log_client
                    await log_client("Connect (code)", discord_id, f"linked {client['email']} ownerid {client['ownerid']} via one-time code {c}")
                except: pass
            except Exception as ex:
                import traceback; traceback.print_exc()
                try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:120]), ephemeral=True)
                except: pass
                clog_warn(f"Connect code failed {code}: {ex}")
            return

        # --- Branch 2: legacy email/password/security_code flow (deprecated) ---
        if email and password and security_code:
            # Tightened rate limit for legacy
            ok2, msg2 = _check_legacy_rate_limit(discord_id)
            if not ok2:
                await interaction.followup.send(embed=error_embed("Rate limited (legacy)", msg2), ephemeral=True)
                return
            _record_legacy(discord_id)
            # Strip
            email = email.strip()
            password = password.strip()
            security_code = security_code.strip()
            # Validate not empty
            if not email or not password or not security_code:
                await interaction.followup.send(embed=error_embed("Missing fields", "Legacy requires `email`, `password`, and `security_code` all provided. Recommended: use `/connect code:<code>` instead (generate from website Settings → Discord Linking)."), ephemeral=True)
                return
            try:
                from api.mongo import get_mongo
                from common.crypto import verify_password
                import re
                m = get_mongo()
                # username can be email
                em = email.lower() if "@" in email else None
                query = {"email": em} if em else {"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}}
                client = await m.clients.find_one(query)
                if not client:
                    await interaction.followup.send(embed=error_embed("Not found", "Web account not found. Sign up on website first. Prefer `/connect code:<code>` (secure)."), ephemeral=True)
                    return
                if not verify_password(password, client.get("password_hash","")):
                    await interaction.followup.send(embed=error_embed("Invalid", "Invalid password"), ephemeral=True)
                    return
                if not verify_password(security_code, client.get("security_code_hash","")):
                    await interaction.followup.send(embed=error_embed("Invalid", "Invalid security code"), ephemeral=True)
                    return
                if client.get("discord_id") and client["discord_id"] != discord_id:
                    await interaction.followup.send(embed=error_embed("Already linked", f"Already linked to <@{client['discord_id']}>"), ephemeral=True)
                    return
                existing_discord = await m.clients.find_one({"discord_id": discord_id})
                if existing_discord and existing_discord["_id"] != client["_id"]:
                    await interaction.followup.send(embed=error_embed("Discord already linked", f"This Discord is already linked to **{existing_discord.get('email','another account')}** (`ownerid` `{existing_discord.get('ownerid')}`). Use a different Discord or contact support to merge."), ephemeral=True)
                    return
                try:
                    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"discord_id": discord_id, "linked_at": datetime.now(timezone.utc)}})
                except Exception as ue:
                    err = str(ue).lower()
                    if "duplicate" in err or "e11000" in err:
                        await interaction.followup.send(embed=error_embed("Link failed", "This Discord is already linked to another account (duplicate). If you previously used /register, that account is separate — contact support to merge or use a different Discord."), ephemeral=True)
                        return
                    raise
                e = success_embed("Linked ✓ (legacy — deprecated)", f"Discord <@{interaction.user.id}> linked to **{client['email']}**\n`ownerid` `{client['ownerid']}`")
                e.add_field(name="⚠️ Deprecated", value="You used legacy `email/password/security_code` in Discord DM (Discord logs DMs). **Please use `/connect code:<code>` next time** — generate a one-time 10-min code from website **Settings → Discord Linking → Generate Code** (secure, password never typed in Discord). This legacy method is rate-limited to 3/hour and will be removed.", inline=False)
                await interaction.followup.send(embed=e, ephemeral=True)
                clog_success(f"Connect legacy {email} -> discord {interaction.user.id} ownerid {client['ownerid']} (deprecated)")
                try:
                    from common.webhook import log_client
                    await log_client("Connect (legacy deprecated)", discord_id, f"linked {client['email']} ownerid {client['ownerid']} via legacy email/password (deprecated)")
                except: pass
            except Exception as ex:
                import traceback; traceback.print_exc()
                try: await interaction.followup.send(embed=error_embed("Error", str(ex)[:120]), ephemeral=True)
                except: pass
                clog_warn(f"Connect legacy failed {email}: {ex}")
            return

        # --- Branch 3: neither code nor legacy provided -> usage help ---
        e = brand_embed("How to Link — `/connect`", "Link your Discord to your website account. **Recommended: one-time code (secure)** — no password typed in Discord.")
        e.add_field(name="✅ Recommended", value="1) Go to website → **Settings → Discord Linking → Generate One-time Code** (10-min, single-use, tied to your account)\n2) In Discord run `/connect code:AB12CD34` (paste your code)\n3) Done — then use `/details`, `/app-create`, etc.", inline=False)
        e.add_field(name="⚠️ Legacy (deprecated, rate-limited)", value="`/connect email:you@example.com password:yourpass security_code:yourcode`\nStill works but **rate-limited to 3/hour** and discouraged (password in DM is logged by Discord, visible in history). Please prefer the code method.", inline=False)
        e.set_footer(text="ELLEN AUTH • /connect code:<code> recommended • 10min expiry • single-use")
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_info(f"Connect help shown to {discord_id}")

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
                await interaction.followup.send(embed=error_embed("Not linked", "Your Discord is not linked to any website account. Generate a code in **Settings → Discord Linking → Generate Link Code** on the website, then use `/connect code:<code>` to link first."), ephemeral=True)
                return
            email = client.get("email", "unknown")
            ownerid = client.get("ownerid", "unknown")
            e = brand_embed("Disconnect?", f"Are you sure you want to unlink?\n\n**Email:** `{email}`\n**OwnerID:** `{ownerid}`\n**Discord:** <@{discord_id}> (`{discord_id}`)\n\nThis will **only unlink** Discord from your web account. Your web account, apps, keys, and subscriptions **will remain** (you can relink anytime with `/connect code:<code>` via a 10-min code from **Settings → Discord Linking**).")
            e.add_field(name="What happens?", value="• `discord_id` and `linked_at` will be removed\n• Web login still works via email/password\n• Bot commands like `/details` will show *Not registered* until you relink or `/register`\n• No data is deleted", inline=False)
            e.set_footer(text="Click Yes to confirm or No to cancel • 60s timeout")
            view = DisconnectView(discord_id, client)
            await interaction.followup.send(embed=e, view=view, ephemeral=True)
            clog_info(f"Disconnect prompt for {discord_id} email {email}")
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
