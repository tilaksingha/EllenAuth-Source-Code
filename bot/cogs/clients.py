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
        e = success_embed("Registered — FULL CREDENTIALS (copy for SDK)", f"Welcome to **{settings.auth_name}**!")
        e.add_field(name="ownerid (10 chars) — FULL", value=f"```{client['ownerid']}```", inline=False)
        e.add_field(name="secret (64) — FULL", value=f"```{client['secret']}```", inline=False)
        e.add_field(name="version", value=f"`{client['version']}`", inline=True)
        e.add_field(name="Use in SDK", value=f"```cs\nnew EllenAuth(myAppName, \"{client['ownerid']}\", \"{client['secret']}\", \"{client['version']}\")\n```", inline=False)
        e.add_field(name="Next", value="`/details` → full app overview • `/app-create` → make app • then `/key-create`", inline=False)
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
        e.add_field(name="premium", value=f"`{c.get('premium')}`", inline=True)
        e.add_field(name="Discord", value=f"<@{c['discord_id']}> `ID` `{c['discord_id']}`", inline=True)
        e.add_field(name="limits — FULL", value=f"`max_apps` `{c.get('limits',{}).get('max_apps')}` • `max_keys` `{c.get('limits',{}).get('max_keys_per_app')}` • `features` `{c.get('limits',{}).get('features')}`", inline=False)
        if c.get("created_at"):
            try: e.add_field(name="Created", value=f"<t:{int(c['created_at'].timestamp())}:F>", inline=True)
            except: e.add_field(name="Created", value=str(c["created_at"]), inline=True)
        e.add_field(name="SDK Example", value=f"```cs\nnew EllenAuth(myApp, \"{c['ownerid']}\", \"{c.get('secret','')}\", \"{c.get('version','1.0')}\")\n```", inline=False)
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
