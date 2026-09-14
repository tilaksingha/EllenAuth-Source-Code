"""
RAFF AUTH — Aesthetic Console for Pterodactyl & Terminal
Vibrant ANSI colors, no external dep required (colorama auto-init if available).
Designed for hosting terminal: compact, readable, branded purple.
"""
import sys, os, time
from datetime import datetime

# ANSI — works on Pterodactyl (Linux) and Windows 10+ (enable via colorama)
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"

# Brand palette (purple vibrant)
BRAND = "\033[38;5;93m"      # deep purple
BRAND_LIGHT = "\033[38;5;135m" # light purple
BRAND_NEON = "\033[38;5;171m"  # neon
CYAN = "\033[38;5;51m"
CYAN_DIM = "\033[38;5;44m"
GREEN = "\033[38;5;84m"
GREEN_BOLD = "\033[1;38;5;84m"
YELLOW = "\033[38;5;221m"
RED = "\033[38;5;196m"
ORANGE = "\033[38;5;208m"
GRAY = "\033[38;5;245m"
GRAY_DARK = "\033[38;5;240m"
WHITE = "\033[97m"

# Box chars
V = "│"; H = "─"; TL = "╭"; TR = "╮"; BL = "╰"; BR = "╯"

def _enable_ansi():
    try:
        import colorama
        colorama.just_fix_windows_console()
    except Exception:
        pass
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

_enable_ansi()

# On Windows, force ASCII box to avoid cp1252 encode errors when piped
if sys.platform == "win32":
    TL = TR = BL = BR = "+"
    H = "-"
    V = "|"

IS_WIN = sys.platform == "win32"

def _now():
    return datetime.now().strftime("%H:%M:%S")

def _tag(level: str, color: str) -> str:
    return f"{GRAY_DARK}[{DIM}{_now()}{RESET}{GRAY_DARK}]{RESET} {color}{BOLD}[{level}]{RESET}"

def info(msg: str): print(f"{_tag('INFO', CYAN)} {WHITE}{msg}{RESET}")
def success(msg: str): print(f"{_tag('OK', GREEN)} {GREEN}{msg}{RESET}")
def warn(msg: str): print(f"{_tag('WARN', YELLOW)} {YELLOW}{msg}{RESET}")
def error(msg: str): print(f"{_tag('ERR', RED)} {RED}{msg}{RESET}")
def step(num: int, total: int, msg: str, status: str = "..."):
    col = YELLOW if status == "..." else GREEN if status == "ok" else RED
    if IS_WIN:
        icon = "*" if status == "..." else "[OK]" if status == "ok" else "[X]"
    else:
        icon = "◷" if status == "..." else "✔" if status == "ok" else "✘"
    print(f"{GRAY_DARK}[{num}/{total}]{RESET} {col}{icon}{RESET} {WHITE}{msg}{RESET} {DIM}{GRAY}{status}{RESET}")

_banner_shown = False
def print_banner():
    global _banner_shown
    if _banner_shown:
        return
    _banner_shown = True
    width = 68
    print()
    print(f"{GRAY_DARK}{TL}{H*width}{TR}{RESET}")
    if IS_WIN:
        # ASCII fallback
        lines = [
            f"{BRAND}{BOLD}   _____ _     _     _____ _   _      _    _   _ _____ _   _ {RESET}",
            f"{BRAND}{BOLD}  | ____| |   | |   | ____| \\ | |    / \\  | | | |_   _| | | |{RESET}",
            f"{BRAND_LIGHT}{BOLD}  |  _| | |   | |   |  _| |  \\| |   / _ \\ | | | | | | | |_| |{RESET}",
            f"{BRAND_LIGHT}{BOLD}  | |___| |___| |___| |___| |\\  |  / ___ \\| |_| | | | |  _  |{RESET}",
            f"{BRAND_NEON}{BOLD}  |_____|_____|_____|_____|_| \\_| /_/   \\_\\___/  |_| |_| |_|{RESET}",
            f"{BRAND_NEON}{BOLD}            ELLEN AUTH  -  Project Raff  |  Pterodactyl{RESET}",
        ]
    else:
        lines = [
            f"{BRAND}{BOLD}  ███████╗██╗     ██╗     ███████╗███╗   ██╗     █████╗ ██╗   ██╗████████╗██╗  ██╗{RESET}",
            f"{BRAND}{BOLD}  ██╔════╝██║     ██║     ██╔════╝████╗  ██║    ██╔══██╗██║   ██║╚══██╔══╝██║  ██║{RESET}",
            f"{BRAND_LIGHT}{BOLD}  █████╗  ██║     ██║     █████╗  ██╔██╗ ██║    ███████║██║   ██║   ██║   ███████║{RESET}",
            f"{BRAND_LIGHT}{BOLD}  ██╔══╝  ██║     ██║     ██╔══╝  ██║╚██╗██║    ██╔══██║██║   ██║   ██║   ██╔══██║{RESET}",
            f"{BRAND_NEON}{BOLD}  ███████╗███████╗███████╗███████╗██║ ╚████║    ██║  ██║╚██████╔╝   ██║   ██║  ██║{RESET}",
            f"{BRAND_NEON}{BOLD}  ╚══════╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═══╝    ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚═╝  ╚═╝{RESET}",
        ]
    for l in lines:
        print(f"{GRAY_DARK}{V}{RESET} {l} {GRAY_DARK}{V}{RESET}")
    # Tagline
    if IS_WIN:
        tagline = f"{WHITE}Self-Hosted {BRAND_NEON}EllenAuth{WHITE} via Discord  |  MongoDB 7  |  Pterodactyl{RESET}"
    else:
        tagline = f"{WHITE}Self-Hosted {BRAND_NEON}EllenAuth{WHITE} via Discord  •  MongoDB 7  •  Pterodactyl{RESET}"
    print(f"{GRAY_DARK}{V}{RESET} {tagline: <66} {GRAY_DARK}{V}{RESET}")
    print(f"{GRAY_DARK}{BL}{H*width}{BR}{RESET}")
    if IS_WIN:
        print(f"{DIM}{GRAY}  Bot ID 1545410426588897401  |  github.com/tilaksingha/RAFF_AUTH  |  ELLEN AUTH v2.3{RESET}")
    else:
        print(f"{DIM}{GRAY}  Bot ID 1545410426588897401  •  github.com/tilaksingha/RAFF_AUTH  •  v2.2{RESET}")
    print()

def print_panel(api_host: str, api_port: int, mongo: bool, bot_token: str):
    w = 68
    def row(icon, label, value, color=WHITE):
        label_p = f"{GRAY}{label:<12}{RESET}"
        val_p = f"{color}{BOLD}{value}{RESET}"
        print(f"{GRAY_DARK}{V}{RESET}  {icon}  {label_p} {val_p}")
    # icons fallback for Windows
    if IS_WIN:
        icons = {"api": "[API]", "bot": "[BOT]", "db": "[DB]", "hwid": "[HWID]", "hier": "[TREE]"}
    else:
        icons = {"api": "🌐", "bot": "🤖", "db": "🍃", "hwid": "🔐", "hier": "📂"}
        if not mongo:
            icons["db"] = "🗄️"
    print(f"{GRAY_DARK}{TL}{H*w}{TR}{RESET}")
    dot = "*" if IS_WIN else "●"
    ok_dot = f"{BRAND_NEON}{BOLD}{dot} SERVICE STATUS{RESET}"
    print(f"{GRAY_DARK}{V}{RESET}  {ok_dot} {' '*48}{GRAY_DARK}{V}{RESET}")
    print(f"{GRAY_DARK}{V}{H*w}{V}{RESET}")
    api_url = f"http://{api_host}:{api_port}"
    docs = f"{api_url}/docs"
    arrow = "->" if IS_WIN else "→"
    check = "[OK]" if IS_WIN else "✔"
    row(icons["api"], "API", f"{api_url}  {DIM}{GRAY}{arrow} {docs}{RESET}", CYAN)
    bot_ok = bool(bot_token)
    bot_status = f"{GREEN}connected{RESET}" if bot_ok else f"{RED}DISCORD_TOKEN missing{RESET}"
    tok_preview = f"{bot_token[:6]}...{bot_token[-4:]}" if bot_token and len(bot_token) > 12 else "--"
    row(icons["bot"], "Bot", f"ELLEN AUTH  {DIM}{GRAY}({tok_preview}){RESET}  {bot_status}", WHITE)
    if mongo:
        row(icons["db"], "Database", f"MongoDB 7  mongodb+srv://.../raff_auth  {check}", GREEN)
    else:
        row(icons["db"], "Database", "SQLite  ./raff_auth.db  (fallback dev)", YELLOW)
    row(icons["hwid"], "HWID", "WindowsIdentity SID  (S-1-5-21-...)", GRAY)
    row(icons["hier"], "Hierarchy", "Owner -> Clients (1 app 50 keys) -> Premium -> App -> Key", WHITE)
    print(f"{GRAY_DARK}{V}{RESET}  {DIM}{GRAY}  Use {WHITE}/register{GRAY} then {WHITE}/details{GRAY} to get ownerid/secret/version + app names{RESET}")
    print(f"{GRAY_DARK}{BL}{H*w}{BR}{RESET}")
    print()

def print_startup_start():
    print_banner()
    print(f"{BOLD}{WHITE}  Booting ELLEN AUTH...{RESET}  {DIM}{GRAY}Pterodactyl • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}\n")

def print_startup_done(api_host, api_port, mongo, token, guilds=0, latency="--"):
    print()
    ok = "[OK]" if IS_WIN else "✔"
    arrow = "->" if IS_WIN else "→"
    dot = "*" if IS_WIN else "●"
    print(f"{GREEN_BOLD}  {ok}  ELLEN AUTH READY{RESET}  {DIM}{GRAY}-- all systems online{RESET}")
    print(f"{GRAY}  ----------------------------------------------------------{RESET}")
    print(f"  {GREEN}{dot} API{RESET}    {CYAN}{api_host}:{api_port}{RESET} {DIM}{GRAY}docs /docs{RESET}   {GREEN}{dot} Bot{RESET}  {WHITE}ELLEN AUTH#9823{RESET} {DIM}{GRAY}guilds {guilds}  latency {latency}{RESET}")
    print(f"  {DIM}{GRAY}  Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands{RESET}")
    print()
    print(f"{YELLOW}{BOLD}  {arrow}  Type {WHITE}/help{YELLOW} in Discord  |  {WHITE}/register{YELLOW} -> {WHITE}/details{YELLOW} -> {WHITE}/app-create{YELLOW}  |  SDK: api(name, ownerid, secret, version){RESET}\n")

# Simple progress helper
class Spinner:
    def __init__(self, msg): self.msg = msg
    def __enter__(self): print(f"{GRAY_DARK}[...]{RESET} {WHITE}{self.msg}{RESET}", end="\r", flush=True); return self
    def __exit__(self, *a): print(f"{GREEN}[✔]{RESET} {WHITE}{self.msg}{RESET} {DIM}{GREEN}done{RESET}      ")
