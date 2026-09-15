"""
RAFF AUTH — Combined entrypoint for Pterodactyl (API + Bot concurrently) with aesthetic console
Hosting-aware: fixes bot-hosting.net Errno 99 by binding 0.0.0.0:SERVER_PORT
"""
import asyncio, threading, time, sys, os, platform
import uvicorn
from config import settings
from common.console import print_banner, print_startup_start, print_panel, WHITE, RESET, GRAY, GREEN, CYAN, BRAND_NEON, CYAN_BRIGHT, IS_WIN

def run_api():
    # Hosting-aware bind: always 0.0.0.0 + SERVER_PORT priority (fixes Errno 99 on bot-hosting.net)
    host = settings.effective_api_host
    port = settings.effective_api_port
    # Diagnostics if correction happened
    if host != settings.api_host:
        try:
            from common.console import warn
            warn(f"API_HOST corrected {settings.api_host}:{settings.api_port} → {host}:{port}  (Pterodactyl requires 0.0.0.0; public IP {settings.api_host} would cause [Errno 99])", extra="hosting fix")
        except: pass
    # Show hosting hint
    if settings.is_hosting:
        try:
            from common.console import hosting, info
            hosting(f"Binding API → {host}:{port}  •  Public → {settings.external_host}:{settings.external_port}  (node {settings.hosting_node})")
            if port != 26139 and settings.hosting_node == "fi16":
                info(f"Panel expects 26139 but got {port} — verify Network → Exposed ports → PRIMARY = SERVER_PORT", extra="check panel")
        except: pass
    try:
        uvicorn.run("api.main:app", host=host, port=port, log_level="warning")
    except OSError as e:
        # Enhanced actionable error for Errno 99
        msg = str(e)
        if "99" in msg or "cannot assign requested address" in msg.lower():
            try:
                from common.console import error, info as cinfo, print_hosting_diagnostics
                error(f"Bind failed {host}:{port} → {msg}")
                cinfo("Fix: set API_HOST=0.0.0.0 (never public IP 37.27.141.177) and port from SERVER_PORT (26139 on fi16)")
                cinfo(f"Current: API_HOST={settings.api_host}  API_PORT={settings.api_port}  SERVER_PORT={os.getenv('SERVER_PORT','—')}  effective {host}:{port}")
                print_hosting_diagnostics()
            except: pass
        raise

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
    # Hosting-aware env summary & diagnostics
    try:
        from common.console import print_hosting_diagnostics, print_env_summary, info, success
        if settings.is_hosting:
            print_hosting_diagnostics()
        # Lightweight env summary (masked) for debugging startup issues
        # print_env_summary()
    except: pass
    # Start API thread
    t = threading.Thread(target=run_api, daemon=True, name="RAFF-API")
    t.start()
    # Give API a sec to print its panel (lifespan will print)
    time.sleep(1.2)
    # Panel already printed by API lifespan & bot setup_hook, but show combined hint
    from common.console import _hosting_details
    hd = _hosting_details()
    print(f"{WHITE}  Starting combined services...{RESET}")
    dot = "*" if IS_WIN else "●"
    if settings.is_hosting:
        print(f"{GRAY}  API thread {GREEN}{dot} running{RESET}  {CYAN}0.0.0.0:{settings.effective_api_port}{RESET} {GRAY}(bind) {CYAN_BRIGHT}{hd['host']}:{hd['port']}{RESET} {GRAY}(public)  {GRAY}|  Bot {BRAND_NEON}{dot} connecting{RESET}{GRAY}...{RESET}")
        print(f"{GRAY}  Node {CYAN_BRIGHT}{settings.hosting_node}{GRAY} • Env {hd['env_file']} • Python {platform.python_version()} • {settings.environment}{RESET}\n")
    else:
        print(f"{GRAY}  API thread {GREEN}{dot} running{RESET}  {CYAN}{settings.effective_api_host}:{settings.effective_api_port}{RESET}  {GRAY}|  Bot {BRAND_NEON}{dot} connecting{RESET}{GRAY}...{RESET}\n")
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        print(f"\n{GRAY}  Shutting down...{RESET}")
        sys.exit(0)
