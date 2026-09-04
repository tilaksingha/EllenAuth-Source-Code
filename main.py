"""
RAFF AUTH — Combined entrypoint for Pterodactyl (API + Bot concurrently) with aesthetic console
"""
import asyncio, threading, time, sys
import uvicorn
from config import settings
from common.console import print_banner, print_startup_start, print_panel, WHITE, RESET, GRAY, GREEN, CYAN, BRAND_NEON, IS_WIN

def run_api():
    # uvicorn log level info, but our lifespan already prints panel
    uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, log_level="warning")

async def run_bot():
    if not settings.discord_token:
        # No bot, just keep API alive
        while True:
            await asyncio.sleep(3600)
    from bot.main import bot
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    print_banner()
    print_startup_start()
    # Start API thread
    t = threading.Thread(target=run_api, daemon=True, name="RAFF-API")
    t.start()
    # Give API a sec to print its panel (lifespan will print)
    time.sleep(1.2)
    # Panel already printed by API lifespan & bot setup_hook, but show combined hint
    print(f"{WHITE}  Starting combined services...{RESET}")
    dot = "*" if IS_WIN else "●"
    print(f"{GRAY}  API thread {GREEN}{dot} running{RESET}  {CYAN}{settings.api_host}:{settings.api_port}{RESET}  {GRAY}|  Bot {BRAND_NEON}{dot} connecting{RESET}{GRAY}...{RESET}\n")
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        print(f"\n{GRAY}  Shutting down...{RESET}")
        sys.exit(0)
