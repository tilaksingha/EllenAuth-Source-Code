"""
Project Raff — ELLEN AUTH — Discord Bot (sharded, aesthetic, webhooks)
Bot ID 1545410426588897401 — ELLEN AUTH
All confidential via .env
Every action -> console + webhook (public-safe)
"""
import asyncio, discord
from discord.ext import commands
from config import settings
from api.mongo import init_mongo
from common.console import print_banner, print_panel, info, success, warn, error, step, WHITE, RESET, GREEN, CYAN, GRAY, BRAND_NEON, IS_WIN
from common.webhook import log_shard
import common.emojis as emojis

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

# Sharding: use AutoShardedBot for Pterodactyl (scales). Shard count auto or via env SHARD_COUNT.
try:
    shard_count = int(os.getenv("SHARD_COUNT", "0") or 0)
except: shard_count = 0
import os

class RaffBot(commands.AutoShardedBot):
    def __init__(self):
        # AutoShardedBot handles sharding; if shard_count 0, auto
        kwargs = dict(command_prefix=settings.bot_prefix, intents=intents, help_command=None)
        if shard_count and shard_count > 0:
            kwargs["shard_count"] = shard_count
        super().__init__(**kwargs)

    async def setup_hook(self):
        print_banner()
        print(f"{WHITE}  Booting {settings.auth_name} ({settings.project_name})...{RESET}")
        step(1,4, "Checking DISCORD_TOKEN", "ok" if settings.discord_token else "fail")
        if not settings.discord_token:
            error("DISCORD_TOKEN missing — bot disabled, API only")
            return
        step(2,4, "Connecting MongoDB 7", "...")
        try:
            await init_mongo()
            step(2,4, "Connecting MongoDB 7", "ok")
            success("MongoDB ready")
        except Exception as e:
            step(2,4, "Connecting MongoDB 7", "fail")
            error(f"Mongo fail: {e}")
        step(3,4, "Loading cogs clients/applications/keys/admin/utility/subscriptions/users", "...")
        loaded = 0
        for ext in ["bot.cogs.clients", "bot.cogs.applications", "bot.cogs.keys", "bot.cogs.admin", "bot.cogs.utility", "bot.cogs.subscriptions", "bot.cogs.users"]:
            try:
                await self.load_extension(ext)
                loaded += 1
            except Exception as e:
                error(f"Failed {ext}: {e}")
                import traceback; traceback.print_exc()
        step(3,4, f"Loading cogs ({loaded}/7)", "ok")
        success(f"Cogs loaded {loaded}/7")
        step(4,4, "Syncing slash commands", "...")
        try:
            if settings.discord_guild_id:
                guild = discord.Object(id=settings.discord_guild_id)
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                success(f"Synced to guild {settings.discord_guild_id}")
            else:
                await self.tree.sync()
                success("Synced globally (may take 1h)")
            step(4,4, "Syncing slash commands", "ok")
        except Exception as e:
            step(4,4, "Syncing slash commands", "fail")
            error(f"Sync failed: {e}")
        print_panel(settings.api_host, settings.api_port, settings.is_mongo, settings.discord_token)

    async def on_ready(self):
        latency = f"{round(self.latency*1000)}ms" if self.latency else "--"
        guilds = len(self.guilds)
        shards = self.shard_count or 1
        if IS_WIN:
            print()
            print(f"{GREEN}  [OK]  {settings.auth_name} READY -- {self.user}  |  ID {self.user.id}  |  Shards {shards}{RESET}")
            print(f"{GRAY}  ----------------------------------------------------------{RESET}")
            print(f"  {CYAN}* Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}  shards {shards}{RESET}")
            print(f"  {GRAY}  Invite: {settings.bot_invite_link}{RESET}")
            print(f"  {BRAND_NEON}* Commands{RESET}  {WHITE}/register -> /details -> /app-create -> /key-create{RESET} {GRAY}|  /help{RESET}")
            print()
        else:
            print()
            print(f"{GREEN}  ✔  {settings.auth_name} READY — {self.user}  •  ID {self.user.id}  •  Shards {shards}{RESET}")
            print(f"{GRAY}  ──────────────────────────────────────────────────────────{RESET}")
            print(f"  {CYAN}● Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}  shards {shards}{RESET}")
            print(f"  {GRAY}  Invite: {settings.bot_invite_link}{RESET}")
            print(f"  {BRAND_NEON}● Commands{RESET}  {WHITE}/register → /details → /app-create → /key-create{RESET} {GRAY}•  /help{RESET}")
            print()
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=f"{settings.auth_name} • /help | Project Raff"))

    # --- Shard events (7th webhook, image style) ---
    async def on_shard_ready(self, shard_id):
        success(f"Shard {shard_id} ready")
        await log_shard(shard_id, "Shard Ready", f"Shard **{shard_id}** is now ready.")

    async def on_shard_connect(self, shard_id):
        info(f"Shard {shard_id} connecting")
        await log_shard(shard_id, "Shard Connecting", f"Shard **{shard_id}** is connecting...")

    async def on_connect(self):
        # Global connect = yellow per spec (shard connected)
        info("Shard connected")
        # For sharded, log shard 0 as representative; per-shard connected is via on_shard_connect, this is global
        try:
            await log_shard(0, "Shard connected", f"Shard **0** connected.")
        except: pass

    async def on_shard_disconnect(self, shard_id):
        warn(f"Shard {shard_id} disconnected")
        await log_shard(shard_id, "Shard disconnected", f"Shard **{shard_id}** disconnected.")

    async def on_shard_resumed(self, shard_id):
        success(f"Shard {shard_id} reconnected")
        await log_shard(shard_id, "Shard reconnected", f"Shard **{shard_id}** has reconnected.", replayed=0)

    async def on_shard_reconnect(self, shard_id):
        warn(f"Shard {shard_id} reconnecting")
        await log_shard(shard_id, "Shard Reconnecting", f"Shard **{shard_id}** is attempting to reconnect...")

    # --- Mention handler (visible to all, short) ---
    async def on_message(self, message):
        if message.author.bot:
            return
        # If bot is mentioned
        if self.user in message.mentions:
            # Short public response, no ephemerals, no secrets
            embed = discord.Embed(
                title=f"{emojis.BRAND} {settings.auth_name} — {settings.project_name}",
                description=f"Hey {message.author.mention}!\n\n"
                            f"{emojis.INFO} **How to use:**\n"
                            f"`/register` → get your `client id` `secret` `version`\n"
                            f"`/details` → see your credentials + apps\n"
                            f"`/app-create` → make application\n"
                            f"`/key-create` → make `RAFF-XXXX` keys\n"
                            f"`/help` → full list\n\n"
                            f"{emojis.LINK} **Invite:** [Click here]({settings.bot_invite_link})\n"
                            f"{emojis.SUPPORT} **Support:** [Join here]({settings.support_server_link})",
                color=0x6A0DAD
            )
            embed.set_footer(text=f"{settings.auth_name} • Project Raff • Mention help • ELLEN AUTH")
            # Visible to all (not ephemeral)
            try:
                await message.channel.send(embed=embed, allowed_mentions=discord.AllowedMentions(users=[message.author]))
                info(f"Mention help sent to {message.author} in {message.guild.name if message.guild else 'DM'}")
            except Exception as e:
                warn(f"Mention reply failed: {e}")
        # Still process commands
        await self.process_commands(message)

bot = RaffBot()

async def main():
    print_banner()
    if not settings.discord_token:
        error("Set DISCORD_TOKEN in .env — bot disabled")
        while True:
            await asyncio.sleep(3600)
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    import asyncio as _aio
    _aio.run(main())
