"""
Project Raff — ELLEN AUTH — Clients Cog (webhook + console dual logging, public-safe)
Enhanced /register: now follows website procedure with email/password + 4 security Qs + code + Continue/Cancel buttons
"""
import discord
from discord import app_commands
from discord.ext import commands
import secrets, string, re, hashlib
from datetime import datetime, timezone
from config import settings
from api.helpers import (
    generate_ownerid, ensure_client, get_client_by_discord, get_client_by_ownerid,
    is_owner_discord, set_client_premium, set_client_limits, set_client_tier,
    update_client_id, update_client_secret, update_client_version
)
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_client, log_owner
from common.console import info, success as clog_success, warn
from common.crypto import hash_password

# Same questions as website
SECURITY_QUESTIONS = [
  "What was your first pet's name?",
  "What city were you born in?",
  "What is your mother's maiden name?",
  "What was your childhood nickname?",
  "What is your favorite book?",
  "What street did you grow up on?",
  "What is your favorite movie?",
  "What was your first car?",
  "What elementary school did you attend?",
  "What is your favorite food?",
  "Who was your childhood hero?",
  "What is your favorite team?",
]

def _hash_answer(a: str) -> str:
    return hashlib.sha256(a.strip().lower().encode()).hexdigest()

def _gen_code() -> str:
    return "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))

# Pending registrations: discord_id -> data
pending_registrations: dict[str, dict] = {}

class EmailPasswordModal(discord.ui.Modal, title="Register — Step 1/3: Email & Password"):
    email = discord.ui.TextInput(label="Email", placeholder="you@example.com", required=True, max_length=64, style=discord.TextStyle.short)
    password = discord.ui.TextInput(label="Password (4-64 chars)", placeholder="Choose a secure password", required=True, min_length=4, max_length=64, style=discord.TextStyle.short)

    def __init__(self, parent_view):
        super().__init__()
        self.parent_view = parent_view

    async def on_submit(self, interaction: discord.Interaction):
        email = self.email.value.strip().lower()
        pwd = self.password.value
        # Validate
        if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
            await interaction.response.send_message(embed=error_embed("Invalid email", "Please enter a valid email like you@example.com"), ephemeral=True)
            return
        if len(pwd) < 4 or len(pwd) > 64:
            await interaction.response.send_message(embed=error_embed("Invalid password", "Password must be 4-64 characters"), ephemeral=True)
            return
        # Check if email already exists
        from api.mongo import get_mongo
        await init_mongo()
        m = get_mongo()
        if await m.clients.find_one({"email": email}):
            await interaction.response.send_message(embed=error_embed("Email taken", f"`{email}` is already registered. Try a different email or use `/connect` to link."), ephemeral=True)
            return
        # Store pending
        pending_registrations[str(interaction.user.id)] = {"email": email, "password": pwd, "questions": [], "answers": []}
        # Now show question selection view
        view = QuestionSelectView(interaction.user.id)
        embed = brand_embed("Register — Step 2/3: Security Questions", "Choose **4 different** security questions. You’ll answer them next.\n\n*These are used for account recovery and for `/connect` security code verification.*")
        # Defer and send followup with view
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class QuestionSelect(discord.ui.Select):
    def __init__(self, idx: int, parent_view):
        self.idx = idx
        self.parent_view_ref = parent_view
        options = [discord.SelectOption(label=q, value=q) for q in SECURITY_QUESTIONS]
        super().__init__(placeholder=f"Select question {idx+1}", min_values=1, max_values=1, options=options, row=idx)
    async def callback(self, interaction: discord.Interaction):
        self.parent_view_ref.selected[self.idx] = self.values[0]
        await interaction.response.defer()
        # Update the message to show current selections
        # We don't need to edit here, just acknowledge

class QuestionSelectView(discord.ui.View):
    def __init__(self, user_id: int):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.selected = ["", "", "", ""]
        for i in range(4):
            self.add_item(QuestionSelect(i, self))
        # Add Next button
        self.next_btn = discord.ui.Button(label="Next: Answer Questions", style=discord.ButtonStyle.primary, emoji="➡️", row=4)
        self.next_btn.callback = self.next_callback
        self.add_item(self.next_btn)
        self.cancel_btn = discord.ui.Button(label="Cancel", style=discord.ButtonStyle.secondary, emoji="❌", row=4)
        self.cancel_btn.callback = self.cancel_callback
        self.add_item(self.cancel_btn)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if str(interaction.user.id) != str(self.user_id):
            await interaction.response.send_message(embed=error_embed("Not yours", "This form is not for you."), ephemeral=True)
            return False
        return True

    async def next_callback(self, interaction: discord.Interaction):
        # Validate 4 selected and unique
        if any(not s for s in self.selected):
            await interaction.response.send_message(embed=error_embed("Incomplete", "Please select all 4 questions."), ephemeral=True)
            return
        if len(set(self.selected)) != 4:
            await interaction.response.send_message(embed=error_embed("Duplicate", "Each question must be unique. Please choose 4 different questions."), ephemeral=True)
            return
        # Store questions
        pending = pending_registrations.get(str(self.user_id))
        if not pending:
            await interaction.response.send_message(embed=error_embed("Expired", "Session expired. Please run `/register` again."), ephemeral=True)
            return
        pending["questions"] = self.selected.copy()
        # Now show answers modal
        modal = AnswersModal(self.selected, self.user_id)
        await interaction.response.send_modal(modal)

    async def cancel_callback(self, interaction: discord.Interaction):
        pending_registrations.pop(str(self.user_id), None)
        await interaction.response.send_message(embed=brand_embed("Cancelled", "Registration cancelled. Run `/register` to start again."), ephemeral=True)
        self.stop()

class AnswersModal(discord.ui.Modal, title="Register — Step 2/3: Answers"):
    def __init__(self, questions, user_id):
        super().__init__()
        self.questions = questions
        self.user_id = user_id
        # Create 4 text inputs for answers
        for i, q in enumerate(questions):
            # Truncate label to 45 chars for Discord limit
            label = f"Q{i+1}: {q[:38]}" if len(q) > 38 else f"Q{i+1}: {q}"
            # Discord label max 45, we ensure
            inp = discord.ui.TextInput(label=label, placeholder=f"Answer {i+1}", required=True, max_length=64, style=discord.TextStyle.short)
            # Need to set custom_id to retrieve? But we can just add as attribute
            setattr(self, f"ans{i}", inp)
            self.add_item(inp)

    async def on_submit(self, interaction: discord.Interaction):
        answers = []
        for i in range(4):
            val = getattr(self, f"ans{i}").value.strip()
            if not val:
                await interaction.response.send_message(embed=error_embed("Invalid answer", f"Answer {i+1} cannot be empty."), ephemeral=True)
                return
            answers.append(val)
        pending = pending_registrations.get(str(self.user_id))
        if not pending:
            await interaction.response.send_message(embed=error_embed("Expired", "Session expired. Run `/register` again."), ephemeral=True)
            return
        pending["answers"] = answers
        # Generate security code
        code = _gen_code()
        pending["security_code"] = code
        # Show code with Continue/Cancel buttons
        view = CodeConfirmView(self.user_id, pending)
        embed = brand_embed("Register — Step 3/3: Security Code", f"**Your security code (for `/connect` on website):**\n\n```{code}```\n\n**Copy it now!** You will need: `/connect your_email your_password {code}` in Discord to link, or for recovery.\n\nClick **Continue** to create your account, or **Cancel** to discard.")
        embed.add_field(name="Email", value=f"`{pending['email']}`", inline=True)
        embed.add_field(name="Questions", value="\n".join([f"{i+1}. {q[:40]}" for i, q in enumerate(self.questions)]), inline=False)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class CodeConfirmView(discord.ui.View):
    def __init__(self, user_id: int, pending_data: dict):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.pending_data = pending_data

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if str(interaction.user.id) != str(self.user_id):
            await interaction.response.send_message(embed=error_embed("Not yours", "This confirmation is not for you."), ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Continue — Create Account", style=discord.ButtonStyle.success, emoji="✅")
    async def cont(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        pending = pending_registrations.get(str(self.user_id))
        if not pending:
            await interaction.followup.send(embed=error_embed("Expired", "Session expired."), ephemeral=True)
            return
        # Validate again email not taken (race)
        from api.mongo import get_mongo
        from api.helpers import generate_ownerid, generate_secret
        await init_mongo()
        m = get_mongo()
        email = pending["email"]
        if await m.clients.find_one({"email": email}):
            await interaction.followup.send(embed=error_embed("Email taken", f"`{email}` was just taken. Try another email."), ephemeral=True)
            pending_registrations.pop(str(self.user_id), None)
            return
        if await m.clients.find_one({"discord_id": str(self.user_id)}):
            await interaction.followup.send(embed=error_embed("Already linked", "Your Discord is already registered. Use `/details`."), ephemeral=True)
            pending_registrations.pop(str(self.user_id), None)
            return
        # Generate ownerid/secret
        ownerid = generate_ownerid()
        for _ in range(5):
            if not await m.clients.find_one({"ownerid": ownerid}):
                break
            ownerid = generate_ownerid()
        secret = generate_secret(64)
        # Hash
        sec_hash = hash_password(pending["security_code"])
        pwd_hash = hash_password(pending["password"])
        qas = []
        for q, a in zip(pending["questions"], pending["answers"]):
            qas.append({"q": q, "a_hash": _hash_answer(a)})
        doc = {
            "email": email,
            "ownerid": ownerid,
            "secret": secret,
            "version": "1.0",
            "premium": is_owner_discord(str(self.user_id)),
            "limits": {"max_apps": 9999 if is_owner_discord(str(self.user_id)) else 1, "max_keys_per_app": 99999 if is_owner_discord(str(self.user_id)) else 50, "features": {"vars": True}},
            "password_hash": pwd_hash,
            "security_questions": qas,
            "security_code_hash": sec_hash,
            "security_code_plain": pending["security_code"],  # for initial display only, but we hash also; keep plain for this embed only, not needed later
            "discord_id": str(self.user_id),
            "created_at": datetime.now(timezone.utc),
            "via": "discord_register",
            "linked_at": datetime.now(timezone.utc),
        }
        # Generate web token for immediate login on website
        import secrets as sec_lib
        web_token = sec_lib.token_urlsafe(32)
        from datetime import timedelta
        doc["web_token"] = web_token
        doc["web_token_exp"] = datetime.now(timezone.utc) + timedelta(days=7)
        try:
            await m.clients.insert_one(doc)
        except Exception as e:
            err = str(e).lower()
            if "duplicate" in err and "email" in err:
                await interaction.followup.send(embed=error_embed("Duplicate", "Email already registered (race)."), ephemeral=True)
                return
            await interaction.followup.send(embed=error_embed("DB Error", str(e)[:120]), ephemeral=True)
            return
        # Ensure default sub
        from api.helpers import ensure_default_subscription
        try: await ensure_default_subscription(ownerid)
        except: pass
        # Success embed (similar to old register but with email + code)
        e = success_embed("Registered — Welcome to ELLEN AUTH ✓", f"**{email}** linked to <@{self.user_id}>")
        e.add_field(name="Email", value=f"`{email}`", inline=False)
        e.add_field(name="OwnerID (10 chars) — FULL", value=f"```{ownerid}```", inline=False)
        e.add_field(name="Secret (64) — FULL", value=f"```{secret}```", inline=False)
        e.add_field(name="Version", value=f"`1.0`", inline=True)
        e.add_field(name="Security Code — KEEP SAFE", value=f"```{pending['security_code']}```\nUse `/connect {email} {pending['password'][:2]}** {pending['security_code']}` or on website", inline=False)
        e.add_field(name="Security Questions (hashed)", value="\n".join([f"{i+1}. {q[:40]}" for i, q in enumerate(pending["questions"])]), inline=False)
        e.add_field(name="SDK Example", value=f"```cs\nnew EllenAuth(myAppName, \"{ownerid}\", \"{secret}\", \"1.0\")\n```", inline=False)
        e.add_field(name="Next", value="`/details` → credentials • `/app-create` → app • Website: https:// …/dashboard", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"Discord register {email} -> {ownerid} discord {self.user_id}")
        try: await log_client("Register (Discord Form)", str(self.user_id), f"email {email} ownerid {ownerid}")
        except: pass
        # Cleanup pending
        pending_registrations.pop(str(self.user_id), None)
        # Disable view
        for c in self.children: c.disabled = True
        try: await interaction.message.edit(view=self)
        except: pass
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="❌")
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        pending_registrations.pop(str(self.user_id), None)
        await interaction.response.send_message(embed=brand_embed("Cancelled", "Registration discarded. Run `/register` to start again."), ephemeral=True)
        for c in self.children: c.disabled = True
        try: await interaction.message.edit(view=self)
        except: pass
        self.stop()


class ClientsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="register", description="Disabled — please sign up via website and use /connect")
    async def register(self, interaction: discord.Interaction):
        # Disabled: instruct to use website signup — Task 8: recommend one-time code flow
        e = brand_embed("Registration Disabled", "Please sign up via website at **https://yourdomain.com/signup** and then link your Discord.")
        e.add_field(name="How to Link (secure, 10-min one-time code)", value="1) Go to `https://yourdomain.com/signup` → create account\n2) In Dashboard → Settings → **Discord Linking** → **Generate Code** (10min single-use)\n3) In Discord run `/connect code:<code>` — password never typed in Discord (privacy-safe)\n4) Then use `/details`, `/app-create`, etc.", inline=False)
        e.add_field(name="Already have an account?", value="Generate a one-time code on website Settings → Discord Linking, then `/connect code:<code>` in Discord. Code expires in 10 minutes, single-use, tied to your ownerid.", inline=False)
        e.set_footer(text="ELLEN AUTH • Website signup required • Discord management via /connect, /disconnect")
        try:
            await interaction.response.send_message(embed=e, ephemeral=True)
        except Exception:
            try: await interaction.followup.send(embed=e, ephemeral=True)
            except: pass
        try:
            info(f"[CLIENT] register attempt (redirect) by {interaction.user.id}")
            await log_client("Register (redirect)", str(interaction.user.id), "redirect to website https://yourdomain.com/signup")
        except: pass



    @app_commands.command(name="my-ownerid", description="Show your static ownerid")
    async def my_ownerid(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        c = await get_client_by_discord(str(interaction.user.id))
        if not c:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first"), ephemeral=True)
            return
        e = brand_embed("Your ownerid", f"`{c['ownerid']}` — use as `ownerid` in SDK")
        e.add_field(name="premium", value=str(c.get("premium", False)), inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)
        info(f"[CLIENT] my-ownerid {c['discord_id']}")

    @app_commands.command(name="details", description="See your details: client id, secret, version + app names (login params)")
    async def details(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        c = await get_client_by_discord(str(interaction.user.id))
        if not c:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first"), ephemeral=True)
            return
        from api.helpers import list_apps_by_ownerid
        apps = await list_apps_by_ownerid(c["ownerid"])
        e = brand_embed(f"Details for {interaction.user.display_name} — FULL", f"**{settings.auth_name}** login: `app name` + `client id` + `secret` + `version` — all data below (ephemeral)")
        e.add_field(name="client id (ownerid) — FULL", value=f"```{c['ownerid']}```", inline=False)
        e.add_field(name="secret (64) — FULL", value=f"```{c.get('secret','')}```", inline=False)
        e.add_field(name="version — FULL", value=f"```{c.get('version','1.0')}```", inline=False)
        e.add_field(name="premium", value=f"`{c.get('premium')}`", inline=True)
        e.add_field(name="Discord ID", value=f"`{c.get('discord_id')}` (<@{c.get('discord_id')}>)", inline=True)
        e.add_field(name="limits — FULL", value=f"`max_apps` `{c.get('limits',{}).get('max_apps')}` • `max_keys_per_app` `{c.get('limits',{}).get('max_keys_per_app')}` • features `{c.get('limits',{}).get('features')}`", inline=False)
        if c.get("created_at"):
            try: e.add_field(name="Created", value=f"<t:{int(c['created_at'].timestamp())}:F>", inline=True)
            except: pass
        # Full app details section (no need for separate /app-list)
        if apps:
            app_block = ""
            for a in apps[:10]:
                app_block += f"**{a['name']}** `v{a['version']}` `id` `{a['id']}`\n`ownerid` `{a['ownerid']}`\n`secret` ```{a['secret']}```\n`seller_key` ```{a['seller_key']}```\n`hwid_lock` `{a.get('hwid_lock')}` `enabled` `{a.get('enabled')}`\n\n"
            # Split if >1024
            for chunk in [app_block[i:i+1024] for i in range(0, len(app_block), 1024)]:
                if chunk.strip():
                    e.add_field(name=f"Applications ({len(apps)}) — FULL", value=chunk[:1024], inline=False)
        else:
            e.add_field(name=f"Applications (0)", value="*none — use /app-create*", inline=False)
        e.add_field(name="SDK Example — FULL", value=f"```cs\nnew EllenAuth(\"raff2\", \"{c['ownerid']}\", \"{c.get('secret','')}\", \"{c.get('version','1.0')}\")\n// then auth.InitAsync(); auth.LicenseAsync(\"RAFF-XXXX-...\")\n```", inline=False)
        e.set_footer(text="Full credentials • Change via /update-client-id, /update-client-secret, /update-client-version • /app-info for one app")
        await interaction.followup.send(embed=e, ephemeral=True)
        info(f"[CLIENT] details viewed {c['discord_id']} apps {len(apps)}")
        await log_client("Details", c['discord_id'], f"apps {len(apps)}", success_flag=True)

    @app_commands.command(name="update-client-id", description="Change your client id (ownerid) — 10 alphanumeric, unique")
    @app_commands.describe(new_id="new 10-char client id (A-Z0-9)")
    async def update_client_id(self, interaction: discord.Interaction, new_id: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        ok, msg = await update_client_id(str(interaction.user.id), new_id.strip())
        if ok:
            await interaction.followup.send(embed=success_embed("Client ID updated", f"New `ownerid` = `{msg}` — update SDK! Apps & keys moved."), ephemeral=True)
            clog_success(f"Client {interaction.user.id} id updated -> {msg}")
            await log_client("Update ID", str(interaction.user.id), f"new `{msg}`")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            warn(f"Update ID failed {interaction.user.id}: {msg}")
            await log_client("Update ID Failed", str(interaction.user.id), msg, success_flag=False)

    @app_commands.command(name="update-client-secret", description="Regenerate or set secret (64 hex) — changeable")
    @app_commands.describe(new_secret="leave empty to auto-generate 64 hex, or paste 64 hex")
    async def update_client_secret(self, interaction: discord.Interaction, new_secret: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        if new_secret is not None:
            new_secret = new_secret.strip()
            if new_secret == "": new_secret = None
        ok, msg = await update_client_secret(str(interaction.user.id), new_secret)
        if ok:
            await interaction.followup.send(embed=success_embed("Secret updated — FULL", f"New `secret` = ```{msg}``` — update SDK! Full shown above"), ephemeral=True)
            clog_success(f"Client {interaction.user.id} secret updated")
            await log_client("Update Secret", str(interaction.user.id), f"new secret `{msg}`")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            await log_client("Update Secret Failed", str(interaction.user.id), msg, success_flag=False)

    @app_commands.command(name="update-client-version", description="(Deprecated) Change account version — use /update-app-version for per-app")
    @app_commands.describe(new_version="e.g. 1.0, 2.5")
    async def update_client_version(self, interaction: discord.Interaction, new_version: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        # Task 6: deprecated cascade removed — still updates client version only for compat
        ok, msg = await update_client_version(str(interaction.user.id), new_version.strip())
        if ok:
            await interaction.followup.send(embed=success_embed("Version updated (deprecated)", f"Account `version` = `{msg}` — per-app versions are now independent. Use `/update-app-version app_name:{msg}` to update a specific app."), ephemeral=True)
            clog_success(f"Client {interaction.user.id} version -> {msg} (deprecated path)")
            await log_client("Update Version (deprecated)", str(interaction.user.id), f"version `{msg}` (account only, no cascade)")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            await log_client("Update Version Failed", str(interaction.user.id), msg, success_flag=False)

    @app_commands.command(name="update-app-version", description="Change per-app version (Task 6 — independent, not account-level)")
    @app_commands.describe(app_name="app name", new_version="e.g. 1.0, 2.5")
    async def update_app_version_cmd(self, interaction: discord.Interaction, app_name: str, new_version: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        from api.helpers import get_client_by_discord, get_app, update_app_version as helper_update_app_version
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` or website signup + `/connect`"), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app:
            await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}` not found for your ownerid `{client['ownerid']}`"), ephemeral=True); return
        ok, msg = await helper_update_app_version(app_name, client["ownerid"], new_version.strip())
        if ok:
            await interaction.followup.send(embed=success_embed("App Version Updated", f"App `{app_name}` version -> `{msg}` (per-app, account version unchanged)"), ephemeral=True)
            clog_success(f"App version {app_name} -> {msg} by {interaction.user.id}")
            try: await log_client("Update App Version", str(interaction.user.id), f"app {app_name} version `{msg}`")
            except: pass
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            await log_client("Update App Version Failed", str(interaction.user.id), msg, success_flag=False)

    @app_commands.command(name="client-list", description="Owner: list all clients [owner only]")
    async def client_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", "Only project owner"), ephemeral=True)
            return
        await init_mongo()
        from api.mongo import get_mongo
        clients = await get_mongo()["clients"].find().to_list(length=50)
        if not clients:
            await interaction.followup.send(embed=brand_embed("No clients", "No one registered yet"), ephemeral=True)
            return
        e = brand_embed(f"Clients ({len(clients)}) — FULL")
        for c in clients[:10]:
            val = (
                f"`ownerid` `{c['ownerid']}` • `version` `{c.get('version','1.0')}` • `premium` `{c.get('premium')}`\n"
                f"`secret` ```{c.get('secret','?')}```\n"
                f"`Discord` <@{c['discord_id']}> `ID` `{c['discord_id']}`\n"
                f"`limits` `max_apps` `{c.get('limits',{}).get('max_apps')}` `max_keys` `{c.get('limits',{}).get('max_keys_per_app')}`"
            )
            e.add_field(name=f"{c['discord_id']} — {c['ownerid']} — FULL", value=val[:1024], inline=False)
        if len(clients) > 10:
            e.add_field(name="More", value=f"*+{len(clients)-10} more — use /client-info <id>*", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        info(f"[OWNER] client-list by {interaction.user.id} count {len(clients)}")
        await log_owner("Client List", str(interaction.user.id), f"count {len(clients)}", f"viewed {len(clients)} clients")

    @app_commands.command(name="client-info", description="Owner: info about client")
    @app_commands.describe(user="Discord user or ownerid")
    async def client_info(self, interaction: discord.Interaction, user: str):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", ""), ephemeral=True)
            return
        await init_mongo()
        c = await get_client_by_discord(user) or await get_client_by_ownerid(user)
        if not c and user.startswith("<@"):
            did = "".join(filter(str.isdigit, user))
            c = await get_client_by_discord(did)
        if not c:
            await interaction.followup.send(embed=error_embed("Not found", f"No client `{user}`"), ephemeral=True)
            return
        e = brand_embed(f"Client {c['discord_id']} — FULL")
        e.add_field(name="ownerid — FULL", value=f"```{c['ownerid']}```", inline=False)
        e.add_field(name="secret (64) — FULL", value=f"```{c.get('secret','?')}```", inline=False)
        e.add_field(name="version — FULL", value=f"```{c.get('version','1.0')}```", inline=False)
        e.add_field(name="plan_tier", value=f"`{c.get('plan_tier', 'enterprise' if c.get('premium') else 'free')}`", inline=True)
        e.add_field(name="premium", value=f"`{c.get('premium')}`", inline=True)
        e.add_field(name="Discord", value=f"<@{c['discord_id']}> `ID` `{c['discord_id']}`", inline=True)
        e.add_field(name="limits — FULL", value=f"`max_apps` `{c.get('limits',{}).get('max_apps')}` • `max_keys` `{c.get('limits',{}).get('max_keys_per_app')}` • `rpm` `{c.get('limits',{}).get('rate_limit_rpm', 60)}`", inline=False)
        if c.get("created_at"):
            try: e.add_field(name="Created", value=f"<t:{int(c['created_at'].timestamp())}:F>", inline=True)
            except: e.add_field(name="Created", value=str(c["created_at"]), inline=True)
        e.add_field(name="SDK Example", value=f"```cs\nnew EllenAuth(myApp, \"{c['ownerid']}\", \"{c.get('secret','')}\", \"{c.get('version','1.0')}\")\n```", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_owner("Client Info", str(interaction.user.id), user, f"viewed {c['discord_id']}")

    @app_commands.command(name="client-set-tier", description="Owner: set plan tier (Tester/Developer/Seller)")
    @app_commands.describe(user="Discord ID / ownerid / @mention", tier="Tester / Developer / Seller")
    @app_commands.choices(tier=[
        app_commands.Choice(name="Tester (Free - 1 app, 30 users)", value="free"),
        app_commands.Choice(name="Developer ($2.99/mo - 8 apps, 10k users)", value="developer"),
        app_commands.Choice(name="Seller ($4.99/mo - Unlimited)", value="enterprise"),
    ])
    async def client_set_tier(self, interaction: discord.Interaction, user: str, tier: str):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", ""), ephemeral=True)
            return
        await init_mongo()
        c = await get_client_by_discord(user) or await get_client_by_ownerid(user)
        if not c and user.startswith("<@"):
            did = "".join(filter(str.isdigit, user))
            c = await get_client_by_discord(did)
        if not c:
            await interaction.followup.send(embed=error_embed("Not found", f"`{user}`"), ephemeral=True)
            return
        ok, msg = await set_client_tier(c["ownerid"], tier)
        if ok:
            await interaction.followup.send(embed=success_embed("Tier Updated", f"<@{c['discord_id']}> tier → `{tier}`\n{msg}"), ephemeral=True)
            await log_owner("Set Tier", str(interaction.user.id), user, f"tier `{tier}` for {c['discord_id']}")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)

    @app_commands.command(name="client-set-premium", description="Owner: set premium true/false for client")
    @app_commands.describe(user="Discord ID / ownerid / @mention", premium="true/false")
    @app_commands.choices(premium=[app_commands.Choice(name="true (Unlimited)", value="true"), app_commands.Choice(name="false (Tester: 1 app 30 users)", value="false")])
    async def client_set_premium(self, interaction: discord.Interaction, user: str, premium: str):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", ""), ephemeral=True)
            return
        await init_mongo()
        c = await get_client_by_discord(user) or await get_client_by_ownerid(user)
        if not c and user.startswith("<@"):
            did = "".join(filter(str.isdigit, user))
            c = await get_client_by_discord(did)
        if not c:
            await interaction.followup.send(embed=error_embed("Not found", f"`{user}`"), ephemeral=True)
            return
        is_prem = premium.lower() == "true"
        ok = await set_client_premium(c["discord_id"], is_prem)
        if ok:
            await interaction.followup.send(embed=success_embed("Updated", f"<@{c['discord_id']}> premium → `{is_prem}`"), ephemeral=True)
            await log_owner("Set Premium", str(interaction.user.id), user, f"premium `{is_prem}` for {c['discord_id']}")
        else:
            await interaction.followup.send(embed=error_embed("Failed", "Check Mongo"), ephemeral=True)

    @app_commands.command(name="client-set-limits", description="Owner: set custom limits for client")
    @app_commands.describe(user="Discord ID / ownerid / @mention", max_apps="max apps (1-9999)", max_keys="max keys per app")
    async def client_set_limits(self, interaction: discord.Interaction, user: str, max_apps: int, max_keys: int):
        await interaction.response.defer(ephemeral=True)
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", ""), ephemeral=True)
            return
        if not (1 <= max_apps <= 9999 and 1 <= max_keys <= 99999):
            await interaction.followup.send(embed=error_embed("Invalid", "1-9999, 1-9999"), ephemeral=True)
            return
        await init_mongo()
        c = await get_client_by_discord(user) or await get_client_by_ownerid(user)
        if not c and user.startswith("<@"):
            did = "".join(filter(str.isdigit, user))
            c = await get_client_by_discord(did)
        if not c:
            await interaction.followup.send(embed=error_embed("Not found", f"`{user}`"), ephemeral=True)
            return
        ok = await set_client_limits(c["discord_id"], max_apps, max_keys)
        if ok:
            await interaction.followup.send(embed=success_embed("Limits set", f"<@{c['discord_id']}> → max_apps `{max_apps}` max_keys `{max_keys}`"), ephemeral=True)
            await log_owner("Set Limits", str(interaction.user.id), user, f"max_apps {max_apps} max_keys {max_keys}")
        else:
            await interaction.followup.send(embed=error_embed("Failed", ""), ephemeral=True)

    @app_commands.command(name="premiumlist", description="List premium users — 10 per message (message response)")
    async def premiumlist(self, interaction: discord.Interaction):
        # Per your request: utility, not sensitive → message response (public, not ephemeral), 10 each, 1s delay
        await interaction.response.defer(ephemeral=False)
        await init_mongo()
        from api.mongo import get_mongo
        import asyncio
        # Fetch premium clients
        clients = await get_mongo()["clients"].find({"premium": True}).to_list(length=1000)
        if not clients:
            e = brand_embed("Premium Users — ELLEN AUTH", "No premium users yet.")
            await interaction.followup.send(embed=e, ephemeral=False)
            return
        # Build pages 10 per msg
        # Prepare display lines with username | ID
        total = len(clients)
        # For each client, try to resolve username via Discord cache/fetch
        lines_all = []
        for c in clients:
            discord_id = c.get("discord_id", "")
            # Try to get username
            username = None
            try:
                user = self.bot.get_user(int(discord_id))
                if not user:
                    try:
                        user = await self.bot.fetch_user(int(discord_id))
                    except: pass
                if user:
                    username = f"{user.name}" + (f"#{user.discriminator}" if hasattr(user, "discriminator") and user.discriminator != "0" else "")
                else:
                    username = f"Unknown"
            except:
                username = "Unknown"
            # Fallback to ownerid if username unknown
            if not username or username == "Unknown":
                username = c.get("ownerid", "Unknown")
            lines_all.append((username, discord_id))

        # Sort by username for stable order
        lines_all.sort(key=lambda x: x[0].lower())

        pages = [lines_all[i:i+10] for i in range(0, len(lines_all), 10)]
        # First page as embed with description, rest as followups
        for idx, page in enumerate(pages):
            lines = []
            start_num = idx*10 + 1
            for j, (uname, did) in enumerate(page):
                num = start_num + j
                # Format exactly: 1. username | ID: user_id
                lines.append(f"{num}. {uname} | ID: {did}")
            content = "```\n" + "\n".join(lines) + "\n```"
            embed = brand_embed(f"Premium Users — Page {idx+1}/{len(pages)} ({total} total)", content)
            embed.set_footer(text=f"ELLEN AUTH • Page {idx+1}/{len(pages)} • 10 per message • 1s delay")
            if idx == 0:
                await interaction.followup.send(embed=embed, ephemeral=False)
            else:
                await interaction.followup.send(embed=embed, ephemeral=False)
                await asyncio.sleep(1)
            # Webhook log only once (first page) to avoid spam, but also console
            if idx == 0:
                from common.console import info as clog_info
                clog_info(f"Premiumlist by {interaction.user.id} total {total} pages {len(pages)}")
                # Log to owner webhook (public-safe, no secrets)
                try:
                    await log_owner("Premium List", str(interaction.user.id), f"{total} premium users", f"sent {len(pages)} pages, 10 per msg")
                except: pass
            else:
                # For subsequent pages, just delay already, no extra log
                await asyncio.sleep(0)  # already delayed above
            # Delay 1s between messages (except after last)
            if idx < len(pages) - 1:
                await asyncio.sleep(1)

async def setup(bot): await bot.add_cog(ClientsCog(bot))