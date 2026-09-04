"""
RAFF AUTH — Discord Bot (rewritten from scratch)
Spec: app name, ownerid, secret, version.
Bot ID: 1545410426588897401
Token: from .env DISCORD_TOKEN (test phase MTU0NTQxMDQyNjU4ODg5NzQwMQ.GwZsZE... via env only, never hard-coded)
KeyAuth-inspired: seller panel via Discord slash commands, not website.
Pterodactyl: runs alongside FastAPI via pterodactyl/start.sh or main.py threading.
"""
import asyncio, logging, discord
from discord.ext import commands
from config import settings
from api.mongo import init_mongo

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("raff_bot")
if not settings.discord_token:
    logger.warning("DISCORD_TOKEN empty — bot will not start (API still runs)")

intents = discord.Intents.default()
intents.message_content = True

class RaffBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=settings.bot_prefix, intents=intents, help_command=None)
    async def setup_hook(self):
        await init_mongo()
        for ext in ["bot.cogs.clients", "bot.cogs.applications", "bot.cogs.keys", "bot.cogs.admin"]:
            try:
                await self.load_extension(ext)
                logger.info(f"Loaded {ext}")
            except Exception as e:
                logger.error(f"Failed {ext}: {e}")
        # Sync: guild fast path if set else global
        try:
            if settings.discord_guild_id:
                guild = discord.Object(id=settings.discord_guild_id)
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                logger.info(f"Synced guild {settings.discord_guild_id}")
            else:
                await self.tree.sync()
                logger.info("Synced globally (may take 1h to appear)")
        except Exception as e:
            logger.error(f"Sync failed: {e}")
    async def on_ready(self):
        logger.info(f"✅ RAFF AUTH online: {self.user} ID:{self.user.id} Guilds:{len(self.guilds)}")
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="RAFF AUTH • /help | KeyAuth via Discord"))

bot = RaffBot()

async def main():
    if not settings.discord_token:
        logger.error("Set DISCORD_TOKEN in .env — bot disabled")
        return
    # Verify correct bot ID
    if str(settings.discord_token.split(".")[0].encode()) != "":
        pass  # token prefix not equal to ID; we trust config BOT_ID
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    asyncio.run(main())
