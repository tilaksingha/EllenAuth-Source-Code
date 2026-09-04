"""
RAFF AUTH — Discord Bot (aesthetic console, Mongo 7, Pterodactyl)
Bot ID 1545410426588897401 — token via .env DISCORD_TOKEN
"""
import asyncio, discord
from discord.ext import commands
from config import settings
from api.mongo import init_mongo
from common.console import print_banner, print_panel, print_startup_done, info, success, warn, error, step, WHITE, RESET, GREEN, CYAN, GRAY, BRAND_NEON, IS_WIN

if not settings.discord_token:
    # will warn in console later with color
    pass

intents = discord.Intents.default()
intents.message_content = True

class RaffBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=settings.bot_prefix, intents=intents, help_command=None)
    async def setup_hook(self):
        print_banner()
        print(f"{WHITE}  Booting Bot...{RESET}")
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
        step(3,4, "Loading cogs clients/applications/keys/admin", "...")
        loaded = 0
        for ext in ["bot.cogs.clients", "bot.cogs.applications", "bot.cogs.keys", "bot.cogs.admin"]:
            try:
                await self.load_extension(ext)
                loaded += 1
            except Exception as e:
                error(f"Failed {ext}: {e}")
        step(3,4, f"Loading cogs ({loaded}/4)", "ok")
        success(f"Cogs loaded {loaded}/4")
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
        # Panel after boot
        print_panel(settings.api_host, settings.api_port, settings.is_mongo, settings.discord_token)

    async def on_ready(self):
        latency = f"{round(self.latency*1000)}ms" if self.latency else "--"
        guilds = len(self.guilds)
        if IS_WIN:
            print()
            print(f"{GREEN}  [OK]  BOT READY -- {self.user}  |  ID {self.user.id}{RESET}")
            print(f"{GRAY}  ----------------------------------------------------------{RESET}")
            print(f"  {CYAN}* Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}{RESET}")
            print(f"  {GRAY}  Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands{RESET}")
            print(f"  {BRAND_NEON}* Commands{RESET}  {WHITE}/register -> /details -> /app-create -> /key-create{RESET} {GRAY}|  /help{RESET}")
            print()
        else:
            print()
            print(f"{GREEN}  ✔  BOT READY — {self.user}  •  ID {self.user.id}{RESET}")
            print(f"{GRAY}  ──────────────────────────────────────────────────────────{RESET}")
            print(f"  {CYAN}● Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}{RESET}")
            print(f"  {GRAY}  Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands{RESET}")
            print(f"  {BRAND_NEON}● Commands{RESET}  {WHITE}/register → /details → /app-create → /key-create{RESET} {GRAY}•  /help{RESET}")
            print()
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="RAFF AUTH • /help | MongoDB 7"))

bot = RaffBot()

async def main():
    print_banner()
    if not settings.discord_token:
        error("Set DISCORD_TOKEN in .env — bot disabled")
        # keep alive for API-only mode when run via main.py threading
        while True:
            await asyncio.sleep(3600)
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    import asyncio as _aio
    _aio.run(main())
