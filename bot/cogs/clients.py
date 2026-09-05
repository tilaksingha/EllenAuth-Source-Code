"""
Project Raff — ELLEN AUTH — Clients Cog (webhook + console dual logging, public-safe)
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import (
    generate_ownerid, ensure_client, get_client_by_discord, get_client_by_ownerid,
    is_owner_discord, set_client_premium, set_client_limits,
    update_client_id, update_client_secret, update_client_version
)
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_client, log_owner
from common.console import info, success as clog_success, warn

class ClientsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="register", description="Register as client — get your static ownerid (10 chars) for SDK")
    async def register(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        discord_id = str(interaction.user.id)
        existing = await get_client_by_discord(discord_id)
        if existing:
            e = brand_embed("Already Registered", f"You already have ownerid `{existing['ownerid']}`")
            e.add_field(name="ownerid (static for SDK)", value=f"```{existing['ownerid']}```", inline=False)
            e.add_field(name="premium", value=str(existing.get("premium", False)), inline=True)
            await interaction.followup.send(embed=e, ephemeral=True)
            info(f"[CLIENT] register already {discord_id} ownerid {existing['ownerid']}")
            await log_client("Register (already)", discord_id, f"ownerid `{existing['ownerid']}` premium `{existing.get('premium')}`")
            return
        client = await ensure_client(discord_id)
        e = success_embed("Registered", f"Welcome to **{settings.auth_name}**!")
        e.add_field(name="ownerid (10 chars)", value=f"```{client['ownerid']}```", inline=False)
        e.add_field(name="secret (64)", value=f"```{client['secret'][:12]}...``` (full in /details)", inline=False)
        e.add_field(name="version", value=f"`{client['version']}`", inline=True)
        e.add_field(name="Use in SDK", value="`api = new api(name, ownerid, secret, version)`", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"Client registered {discord_id} -> {client['ownerid']}")
        await log_client("Register", discord_id, f"ownerid `{client['ownerid']}`")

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
        app_names = ", ".join(f"`{a['name']}`" for a in apps) if apps else "*none — use /app-create*"
        e = brand_embed(f"Details for {interaction.user.display_name}", f"**{settings.auth_name}** login: `app name` + `client id` + `secret` + `version`")
        e.add_field(name="client id (ownerid)", value=f"```{c['ownerid']}```", inline=False)
        e.add_field(name="secret (64)", value=f"```{c.get('secret','') }```", inline=False)
        e.add_field(name="version", value=f"`{c.get('version','1.0')}`", inline=True)
        e.add_field(name="premium", value=f"`{c.get('premium')}`", inline=True)
        e.add_field(name="limits", value=f"max_apps `{c.get('limits',{}).get('max_apps')}` • max_keys `{c.get('limits',{}).get('max_keys_per_app')}`", inline=False)
        e.add_field(name=f"Applications ({len(apps)})", value=app_names, inline=False)
        e.add_field(name="How end-user logs in", value=f"`new api(name=\"<app>\", ownerid=\"{c['ownerid']}\", secret=\"...\", version=\"{c.get('version','1.0')}\")` then `init(); license(\"RAFF-XXXX...\")`", inline=False)
        e.set_footer(text="Change via /update-client-id, /update-client-secret, /update-client-version")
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
            await interaction.followup.send(embed=success_embed("Secret updated", f"New `secret` = ```{msg[:24]}...``` (full in /details) — update SDK!"), ephemeral=True)
            clog_success(f"Client {interaction.user.id} secret updated")
            await log_client("Update Secret", str(interaction.user.id), "secret regenerated (redacted)")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            await log_client("Update Secret Failed", str(interaction.user.id), msg, success_flag=False)

    @app_commands.command(name="update-client-version", description="Change your version (default 1.0) — changeable")
    @app_commands.describe(new_version="e.g. 1.0, 2.5")
    async def update_client_version(self, interaction: discord.Interaction, new_version: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        ok, msg = await update_client_version(str(interaction.user.id), new_version.strip())
        if ok:
            await interaction.followup.send(embed=success_embed("Version updated", f"New `version` = `{msg}` — all apps updated."), ephemeral=True)
            clog_success(f"Client {interaction.user.id} version -> {msg}")
            await log_client("Update Version", str(interaction.user.id), f"version `{msg}`")
        else:
            await interaction.followup.send(embed=error_embed("Failed", msg), ephemeral=True)
            await log_client("Update Version Failed", str(interaction.user.id), msg, success_flag=False)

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
        e = brand_embed(f"Clients ({len(clients)})")
        for c in clients[:20]:
            e.add_field(name=f"<@{c['discord_id']}> `{c['ownerid']}`", value=f"premium `{c.get('premium')}` • `{c.get('version','1.0')}`", inline=False)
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
        e = brand_embed(f"Client {c['discord_id']}")
        e.add_field(name="ownerid", value=f"`{c['ownerid']}`", inline=False)
        e.add_field(name="version", value=f"`{c.get('version','1.0')}`", inline=True)
        e.add_field(name="premium", value=str(c.get("premium")), inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_owner("Client Info", str(interaction.user.id), user, f"viewed {c['discord_id']}")

    @app_commands.command(name="client-set-premium", description="Owner: set premium true/false for client")
    @app_commands.describe(user="Discord ID / ownerid / @mention", premium="true/false")
    @app_commands.choices(premium=[app_commands.Choice(name="true (unlimited)", value="true"), app_commands.Choice(name="false (1 app 50 keys)", value="false")])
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
        if not (1 <= max_apps <= 9999 and 1 <= max_keys <= 999999):
            await interaction.followup.send(embed=error_embed("Invalid", "1-9999, 1-999999"), ephemeral=True)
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

async def setup(bot): await bot.add_cog(ClientsCog(bot))
