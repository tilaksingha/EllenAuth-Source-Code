"""
RAFF AUTH - Combined entrypoint (for Pterodactyl: runs API + Bot concurrently)
Usage: python main.py
"""
import asyncio
import threading
import uvicorn
from config import settings

def run_api():
    uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, log_level="info")

async def run_bot():
    if not settings.discord_token:
        print("[RAFF AUTH] DISCORD_TOKEN not set - bot disabled, API only")
        # keep alive
        while True:
            await asyncio.sleep(3600)
    from bot.main import bot
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    # Run API in thread, bot in asyncio
    t = threading.Thread(target=run_api, daemon=True)
    t.start()
    print(f"[RAFF AUTH] API starting at http://{settings.api_host}:{settings.api_port}")
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        print("Shutting down...")
