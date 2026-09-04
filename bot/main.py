"""
RAFF AUTH - Discord Bot Main
Hosted on Pterodactyl (single container runs both API + Bot via main.py entrypoint)
"""
import asyncio
import logging
import discord
from discord.ext import commands
from config import settings
from api.database import init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("raff_bot")

intents = discord.Intents.default()
intents.message_content = True

class RaffBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=settings.bot_prefix, intents=intents, help_command=None)

    async def setup_hook(self):
        await init_db()
        # Load cogs
        for ext in ["bot.cogs.applications", "bot.cogs.keys", "bot.cogs.admin"]:
            try:
                await self.load_extension(ext)
                logger.info(f"Loaded {ext}")
            except Exception as e:
                logger.error(f"Failed to load {ext}: {e}")
        # Sync commands
        try:
            if settings.discord_guild_id:
                guild = discord.Object(id=settings.discord_guild_id)
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                logger.info(f"Synced to guild {settings.discord_guild_id}")
            else:
                await self.tree.sync()
                logger.info("Synced globally")
        except Exception as e:
            logger.error(f"Sync failed: {e}")

    async def on_ready(self):
        logger.info(f"Logged in as {self.user} (ID: {self.user.id})")
        logger.info(f"Guilds: {len(self.guilds)} | Users: {len(self.users)}")
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="RAFF AUTH • /help"))

bot = RaffBot()

async def main():
    if not settings.discord_token:
        logger.error("DISCORD_TOKEN not set in .env – bot will not start")
        return
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    asyncio.run(main())
