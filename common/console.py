"""
RAFF AUTH — Stunning, Professional, Modern Advanced Console
ELLEN AUTH • Project Raff — Beyond Authentication
Hosting-aware, ultra-informative, user-friendly.

Features:
 - Rich (Pterodactyl/Linux) with gradient panels, tables, spinners
 - ANSI fallback for Windows/piped
 - Hosting diagnostics: detects bot-hosting.net (fi16, SERVER_PORT), warns about Errno 99,
   shows both internal bind (0.0.0.0:PORT) and external URL (fi16.bot-hosting.cloud:PORT)
 - System HUD: python, platform, env mode, node, uptime
 - Timeline steps with elapsed, icons, colors
 - Masked env summary, route table, actionable hints

Design goals: stunning • clean • modern • readable on hosting terminal.
"""
import sys
import os
import time
import platform
from datetime import datetime
from pathlib import Path

# ---- ANSI palette (fallback / legacy exports) ----
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"

BRAND = "\033[38;5;93m"
BRAND_LIGHT = "\033[38;5;135m"
BRAND_NEON = "\033[38;5;171m"
CYAN = "\033[38;5;51m"
CYAN_DIM = "\033[38;5;44m"
CYAN_BRIGHT = "\033[38;5;87m"
GREEN = "\033[38;5;84m"
GREEN_BOLD = "\033[1;38;5;84m"
GREEN_NEON = "\033[38;5;82m"
YELLOW = "\033[38;5;221m"
YELLOW_BRIGHT = "\033[38;5;228m"
RED = "\033[38;5;196m"
RED_SOFT = "\033[38;5;203m"
ORANGE = "\033[38;5;208m"
GRAY = "\033[38;5;245m"
GRAY_DARK = "\033[38;5;240m"
GRAY_LIGHT = "\033[38;5;250m"
WHITE = "\033[97m"
MAGENTA = "\033[38;5;201m"
PINK = "\033[38;5;205m"

# Box chars (ANSI fallback)
V = "│"; H = "─"; TL = "╭"; TR = "╮"; BL = "╰"; BR = "╯"
SEP = "·"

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

if sys.platform == "win32":
    TL = TR = BL = BR = "+"
    H = "-"
    V = "|"
    SEP = "-"

IS_WIN = sys.platform == "win32"

# ---- Rich detection ----
RICH_AVAILABLE = False
_console = None
_rich_box = None
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.align import Align
    from rich import box as rich_box
    from rich.rule import Rule
    from rich.columns import Columns
    from rich.traceback import install as rich_trace_install
    _console = Console(highlight=False, legacy_windows=False, soft_wrap=False, force_terminal=False)
    _rich_box = rich_box
    RICH_AVAILABLE = True
    try:
        rich_trace_install(show_locals=False, suppress=[__import__('click')] if 'click' in sys.modules else [])
    except:
        pass
except Exception:
    RICH_AVAILABLE = False
    _console = None
    _rich_box = None

# ---- Helpers -------------------------------------------------------------
def _now_ms() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def _now() -> str:
    return datetime.now().strftime("%H:%M:%S")

def _detect_hosting() -> bool:
    """True if on bot-hosting.net / Pterodactyl."""
    # Legacy .env_hosting still counts, but primary is SERVER_PORT/PUBLIC_HOST or production env
    if Path(".env_hosting").exists():
        return True
    if os.getenv("SERVER_PORT") or os.getenv("PORT"):
        return True
    if os.getenv("PUBLIC_HOST"):
        return True
    # Also check config's is_hosting if available (production + SERVER_PORT)
    try:
        from config import settings as _s
        if getattr(_s, "is_hosting", False):
            return True
    except:
        pass
    return False

def _hosting_details() -> dict:
    """Gather hosting info for display."""
    d = {
        "is_hosting": _detect_hosting(),
        "node": "local",
        "host": "127.0.0.1",
        "ip": "127.0.0.1",
        "port": "8000",
        "bind": "0.0.0.0:8000",
        "external": "127.0.0.1:8000",
        "env_file": ".env_hosting" if Path(".env_hosting").exists() else ".env" if Path(".env").exists() else "env vars",
    }
    # Try read from .env / .env_hosting (legacy) — unified .env now
    try:
        # Prefer legacy .env_hosting if exists, else .env
        env_path = Path(".env_hosting") if Path(".env_hosting").exists() else Path(".env")
        if env_path.exists():
            txt = env_path.read_text(encoding="utf-8", errors="ignore")
            for line in txt.splitlines():
                line=line.strip()
                if line.startswith("#") or not line:
                    continue
                if line.startswith("PUBLIC_HOST="):
                    d["host"] = line.split("=",1)[1].strip()
                    d["node"] = d["host"].split(".")[0] if "." in d["host"] else d["host"]
                elif line.startswith("PUBLIC_IP="):
                    d["ip"] = line.split("=",1)[1].strip()
                elif line.startswith("SERVER_PORT="):
                    d["port"] = line.split("=",1)[1].strip()
                elif line.startswith("API_PORT=") and d["port"]=="8000":
                    d["port"] = line.split("=",1)[1].strip()
    except: pass
    # Override from live env
    if os.getenv("SERVER_PORT"):
        d["port"] = os.getenv("SERVER_PORT").strip()
    elif os.getenv("PORT"):
        d["port"] = os.getenv("PORT").strip()
    if os.getenv("PUBLIC_HOST"):
        d["host"] = os.getenv("PUBLIC_HOST").strip()
        d["node"] = d["host"].split(".")[0] if "." in d["host"] else d["host"]
    if os.getenv("PUBLIC_IP"):
        d["ip"] = os.getenv("PUBLIC_IP").strip()
    # Also try settings live if available
    try:
        from config import settings
        d["bind"] = f"{settings.effective_api_host}:{settings.effective_api_port}"
        d["external"] = f"{settings.external_host}:{settings.external_port}"
        d["node"] = getattr(settings, "hosting_node", d["node"])
        d["host"] = getattr(settings, "external_host", d["host"])
        d["port"] = str(getattr(settings, "effective_api_port", d["port"]))
        d["is_hosting"] = bool(getattr(settings, "is_hosting", d["is_hosting"]))
    except: pass
    if d["host"] == "127.0.0.1" and d["is_hosting"]:
        d["host"] = "fi16.bot-hosting.cloud"
        d["node"] = "fi16"
        d["ip"] = "37.27.141.177"
    # Known node IP mapping (fi16 panel IP, never bind)
    if d["is_hosting"] and d["ip"] == "127.0.0.1":
        if d["node"] == "fi16" or d["host"] == "fi16.bot-hosting.cloud":
            d["ip"] = "37.27.141.177"
    if d["is_hosting"] and not d["external"].startswith(d["host"]):
        d["external"] = f"{d['host']}:{d['port']}"
        d["bind"] = f"0.0.0.0:{d['port']}"
    return d

# ---- Level helpers ----
_LEVEL_ICONS = {
    "INFO": "⬢",
    "OK": "✔",
    "SUCCESS": "✔",
    "WARN": "⚠",
    "WARNING": "⚠",
    "ERROR": "✘",
    "FAIL": "✘",
    "DEBUG": "◈",
    "VOICE": "🎙",
    "SHARD": "⬣",
    "API": "⚡",
    "MONGO": "🍃",
    "HOSTING": "☁",
    "SYSTEM": "⬢",
    "STEP": "→",
}

_LEVEL_ASCII = {
    "INFO": "[i]",
    "OK": "[OK]",
    "SUCCESS": "[OK]",
    "WARN": "[!!]",
    "WARNING": "[!!]",
    "ERROR": "[XX]",
    "FAIL": "[XX]",
    "DEBUG": "[--]",
    "VOICE": "[VC]",
    "SHARD": "[SH]",
    "API": "[API]",
    "MONGO": "[DB]",
    "HOSTING": "[HOST]",
    "SYSTEM": "[SYS]",
}

_LEVEL_COLORS_ANSI = {
    "INFO": CYAN,
    "OK": GREEN,
    "SUCCESS": GREEN,
    "WARN": YELLOW,
    "WARNING": YELLOW,
    "ERROR": RED,
    "FAIL": RED,
    "DEBUG": GRAY,
    "VOICE": BRAND_NEON,
    "SHARD": BRAND_LIGHT,
    "API": CYAN,
    "MONGO": GREEN,
    "HOSTING": CYAN_BRIGHT,
    "SYSTEM": GRAY_LIGHT,
    "STEP": GRAY,
}

_RICH_STYLES = {
    "INFO": "bold cyan",
    "OK": "bold green",
    "SUCCESS": "bold green",
    "WARN": "bold yellow",
    "WARNING": "bold yellow",
    "ERROR": "bold red",
    "FAIL": "bold red",
    "DEBUG": "dim white",
    "VOICE": "bold magenta",
    "SHARD": "bold #8b5cf6",
    "API": "bold cyan",
    "MONGO": "bold green",
    "HOSTING": "bold #38bdf8",
    "SYSTEM": "dim white",
    "STEP": "dim cyan",
}

def _tag(level: str, color: str) -> str:
    return f"{GRAY_DARK}[{DIM}{_now()}{RESET}{GRAY_DARK}]{RESET} {color}{BOLD}[{level}]{RESET}"

def _log_rich(level: str, msg: str, *, extra: str = ""):
    level = level.upper()
    if not RICH_AVAILABLE or _console is None:
        col = _LEVEL_COLORS_ANSI.get(level, WHITE)
        icon = _LEVEL_ICONS.get(level, "•") if not IS_WIN else _LEVEL_ASCII.get(level, "•")
        ts = _now_ms()
        badge = f"{col}{BOLD} {icon} {level:7s} {RESET}"
        time_s = f"{GRAY_DARK}{DIM}{ts}{RESET}"
        extra_s = f" {DIM}{GRAY}{extra}{RESET}" if extra else ""
        # For errors, add suggestion
        print(f"{time_s} {badge} {WHITE}{msg}{RESET}{extra_s}")
        return
    ts = _now_ms()
    icon = _LEVEL_ICONS.get(level, "•")
    style = _RICH_STYLES.get(level, "white")
    from rich.text import Text
    t = Text()
    t.append(f" {ts} ", style="dim")
    t.append(f" {icon} ", style=style)
    t.append(f"{level:<7}", style=style)
    t.append("  ")
    # Message style: errors in red, warns in yellow, else white
    if level in ("ERROR","FAIL"):
        t.append(msg, style="bold red")
    elif level in ("WARN","WARNING"):
        t.append(msg, style="yellow")
    elif level in ("SUCCESS","OK"):
        t.append(msg, style="bold white")
    else:
        t.append(msg, style="white")
    if extra:
        t.append(f"  {extra}", style="dim")
    _console.print(t)

def info(msg: str, extra: str = ""): _log_rich("INFO", msg, extra=extra)
def success(msg: str, extra: str = ""): _log_rich("SUCCESS", msg, extra=extra)
def warn(msg: str, extra: str = ""): _log_rich("WARN", msg, extra=extra)
def error(msg: str, extra: str = ""): _log_rich("ERROR", msg, extra=extra)
def debug(msg: str, extra: str = ""): _log_rich("DEBUG", msg, extra=extra)
def voice(msg: str, extra: str = ""): _log_rich("VOICE", msg, extra=extra)
def shard(msg: str, extra: str = ""): _log_rich("SHARD", msg, extra=extra)
def api(msg: str, extra: str = ""): _log_rich("API", msg, extra=extra)
def mongo(msg: str, extra: str = ""): _log_rich("MONGO", msg, extra=extra)
def hosting(msg: str, extra: str = ""): _log_rich("HOSTING", msg, extra=extra)
def system(msg: str, extra: str = ""): _log_rich("SYSTEM", msg, extra=extra)

def divider(label: str = ""):
    if RICH_AVAILABLE and _console:
        from rich.rule import Rule
        style = "magenta" if "HOSTING" in label else "dim"
        _console.print(Rule(label, style=style, characters="─"))
    else:
        w = 68
        if label:
            print(f"{GRAY_DARK}{H*8} {label} {H*(w-10-len(label))}{RESET}")
        else:
            print(f"{GRAY_DARK}{H*w}{RESET}")

def section(title: str, subtitle: str = ""):
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.text import Text
        from rich.align import Align
        t = Text(title, style="bold white")
        if subtitle:
            t.append(f"\n{subtitle}", style="dim")
        _console.print(Panel(Align.center(t), box=_rich_box.ROUNDED, border_style="magenta", padding=(0,2)))
    else:
        print(f"\n{BOLD}{WHITE}{title}{RESET}")
        if subtitle:
            print(f"{DIM}{GRAY}{subtitle}{RESET}")

def step(num: int, total: int, msg: str, status: str = "..."):
    # Enhanced step with timing and icons, rich or ANSI
    elapsed = ""
    # Try to provide elapsed if we have global start
    try:
        if hasattr(step, "_start") and step._start:
            elapsed = f" {int((time.time()-step._start)*1000)}ms"
    except: pass
    if RICH_AVAILABLE and _console:
        from rich.text import Text
        n = f"[{num}/{total}]"
        if status == "...":
            icon = "◷"
            col = "yellow"
            stat = "…"
        elif status == "ok":
            icon = "✔"
            col = "green"
            stat = "ok"
        elif status == "fail":
            icon = "✘"
            col = "red"
            stat = "fail"
        elif status == "fallback":
            icon = "◈"
            col = "yellow"
            stat = "fallback"
        elif status == "warn":
            icon = "⚠"
            col = "yellow"
            stat = "warn"
        else:
            icon = "•"
            col = "cyan" if status != "fallback" else "yellow"
            stat = status
        t = Text()
        t.append(f" {n} ", style="dim")
        t.append(f" {icon} ", style=f"bold {col}")
        t.append(f"{msg:<38}", style="white")
        t.append(f" {stat}", style=f"dim {col}" if status=="..." else col)
        if elapsed and status != "...":
            t.append(f" {elapsed}", style="dim")
        _console.print(t)
    else:
        col = YELLOW if status == "..." else GREEN if status == "ok" else RED if status in ("fail","error") else YELLOW if status in ("fallback","warn") else CYAN
        if IS_WIN:
            icon = "*" if status == "..." else "[OK]" if status == "ok" else "[X]" if status in ("fail","error") else "[~]"
        else:
            icon = "◷" if status == "..." else "✔" if status == "ok" else "✘" if status in ("fail","error") else "⚠" if status in ("fallback","warn") else "•"
        stat_disp = status + (f" {elapsed}" if elapsed and status!="..." else "")
        print(f"{GRAY_DARK}[{num}/{total}]{RESET} {col}{icon}{RESET} {WHITE}{msg}{RESET} {DIM}{GRAY}{stat_disp}{RESET}")

# Track step start for elapsed
step._start = time.time()

# ---- Banner / Panel — stunning + hosting-aware ----
_banner_shown = False

def print_banner():
    global _banner_shown
    if _banner_shown:
        return
    _banner_shown = True
    hd = _hosting_details()
    py_v = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    plat_s = f"{platform.system()} {platform.release()}"
    env_file = hd["env_file"]
    hosting_badge = f"☁ {hd['node']} • {hd['host']}:{hd['port']} • SERVER_PORT" if hd["is_hosting"] else "Local Dev"
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.table import Table
        from rich.text import Text
        from rich.align import Align
        from rich import box
        from rich.console import Group
        if IS_WIN:
            ascii_lines = [
                Text("   _____ _     _     _____ _   _      _    _   _ _____ _   _ ", style="bold #7c3aed"),
                Text("  | ____| |   | |   | ____| \\ | |    / \\  | | | |_   _| | | |", style="bold #7c3aed"),
                Text("  |  _| | |   | |   |  _| |  \\| |   / _ \\ | | | | | | | |_| |", style="bold #a78bfa"),
                Text("  | |___| |___| |___| |___| |\\  |  / ___ \\| |_| | | | |  _  |", style="bold #a78bfa"),
                Text("  |_____|_____|_____|_____|_| \\_| /_/   \\_\\___/  |_| |_| |_|", style="bold #c4b5fd"),
            ]
        else:
            ascii_lines = [
                Text("  ███████╗██╗     ██╗     ███████╗███╗   ██╗     █████╗ ██╗   ██╗████████╗██╗  ██╗", style="bold #6d28d9"),
                Text("  ██╔════╝██║     ██║     ██╔════╝████╗  ██║    ██╔══██╗██║   ██║╚══██╔══╝██║  ██║", style="bold #7c3aed"),
                Text("  █████╗  ██║     ██║     █████╗  ██╔██╗ ██║    ███████║██║   ██║   ██║   ███████║", style="bold #8b5cf6"),
                Text("  ██╔══╝  ██║     ██║     ██╔══╝  ██║╚██╗██║    ██╔══██║██║   ██║   ██║   ██╔══██║", style="bold #a78bfa"),
                Text("  ███████╗███████╗███████╗███████╗██║ ╚████║    ██║  ██║╚██████╔╝   ██║   ██║  ██║", style="bold #c4b5fd"),
                Text("  ╚══════╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═══╝    ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚═╝  ╚═╝", style="bold #ddd6fe"),
            ]
        title = Align.center(Text("ELLEN AUTH  •  Project Raff  —  Beyond Authentication", style="bold white"))
        sub = Align.center(Text("Self-Hosted  EllenAuth  via  Discord  •  MongoDB 7  •  Sharded  •  Pterodactyl", style="dim"))
        ascii_block = Align.center(Group(*ascii_lines))
        # Meta row: hosting vs local + env file + py
        meta_style = "bold cyan" if hd["is_hosting"] else "dim"
        meta = Align.center(Text(f"Bot ID 1545410426588897401  •  v2.5  •  {env_file}  •  Python {py_v}  •  {hosting_badge}", style=meta_style))
        plat_line = Align.center(Text(f"{plat_s}  •  Crimson AMOLED  •  Rich {'ON' if RICH_AVAILABLE else 'OFF'}", style="dim"))
        content = Group(ascii_block, Text(""), title, sub, Text(""), meta, plat_line)
        panel = Panel(
            content,
            box=box.DOUBLE if not IS_WIN else box.HEAVY,
            border_style="#6d28d9" if not hd["is_hosting"] else "#38bdf8",
            padding=(1,2),
            title="[bold #c4b5fd] RAFF AUTH [/]" if not hd["is_hosting"] else "[bold #38bdf8] RAFF AUTH  ☁ HOSTING [/]",
            subtitle="[dim] Pterodactyl • Production • E2EE [/]" if hd["is_hosting"] else "[dim] Pterodactyl • Sharded • E2EE [/]",
        )
        _console.print(panel)
        divider(f" {hosting_badge} " if hd["is_hosting"] else "")
        # Hosting tip line for clarity
        if hd["is_hosting"]:
            tip = Text()
            tip.append("↳ Hosting: ", style="dim")
            tip.append(f"internal bind {hd['bind']}", style="cyan")
            tip.append("  →  external ", style="dim")
            tip.append(f"{hd['external']}", style="bold cyan")
            tip.append(f"  (node {hd['node']})", style="dim")
            _console.print(tip)
            _console.print()
    else:
        width = 72
        print()
        print(f"{GRAY_DARK}{TL}{H*width}{TR}{RESET}")
        if IS_WIN:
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
        tagline = f"{WHITE}Self-Hosted {BRAND_NEON}EllenAuth{WHITE} via Discord  •  MongoDB 7  •  Sharded  •  Pterodactyl{RESET}"
        print(f"{GRAY_DARK}{V}{RESET} {tagline: <68} {GRAY_DARK}{V}{RESET}")
        host_line = f"{CYAN_BRIGHT if hd['is_hosting'] else GRAY}{hosting_badge}{RESET}  {DIM}{GRAY}{env_file} • Python {py_v}{RESET}"
        print(f"{GRAY_DARK}{V}{RESET} {host_line}")
        if hd["is_hosting"]:
            print(f"{GRAY_DARK}{V}{RESET} {DIM}{GRAY}  internal {CYAN}{hd['bind']}{GRAY} → external {CYAN}{hd['external']}{RESET} {GRAY_DARK}{V}{RESET}")
        print(f"{GRAY_DARK}{BL}{H*width}{BR}{RESET}")
        print(f"{DIM}{GRAY}  Bot ID 1545410426588897401  •  github.com/tilaksingha/RAFF_AUTH  •  v2.5  Crimson AMOLED{RESET}")
        print()

def print_panel(api_host: str, api_port: int, mongo: bool, bot_token: str):
    # Use effective values if caller passed raw but hosting overrides exists
    try:
        from config import settings
        eff_host = settings.effective_api_host
        eff_port = settings.effective_api_port
        ext_host = settings.external_host
        ext_port = settings.external_port
        is_hosting = settings.is_hosting
        node = settings.hosting_node
        # Detect if caller passed outdated raw values
        if str(api_host) != str(eff_host) or str(api_port) != str(eff_port):
            api_host, api_port = eff_host, eff_port
    except:
        eff_host, eff_port = api_host, api_port
        ext_host, ext_port = api_host, api_port
        is_hosting = _detect_hosting()
        node = _hosting_details()["node"]
        ext_host = _hosting_details()["host"]

    hd = _hosting_details()
    # Prefer live external
    if is_hosting:
        ext_host = hd["host"]
        ext_port = int(hd["port"]) if str(hd["port"]).isdigit() else api_port

    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.table import Table
        from rich import box
        table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold magenta", expand=True, padding=(0,1))
        table.add_column("Service", style="cyan", width=16)
        table.add_column("Endpoint / Details", style="white", overflow="fold")
        table.add_column("Status", style="bold", justify="center", width=10)
        # API row — show internal + external when hosting
        if is_hosting:
            api_url = f"http://{api_host}:{api_port}"
            ext_url = f"http://{ext_host}:{ext_port}"
            docs = f"{ext_url}/docs"
            api_detail = f"[cyan]{api_url}[/]  [dim]bind[/]\n[bold cyan]{ext_url}[/]  [dim]-> public[/]  [cyan]{docs}[/]"
            table.add_row("🌐 API", api_detail, "[green]✔ live[/]")
            table.add_row("☁ Node", f"{node}  [dim]{ext_host} ({hd['ip']})  PRIMARY={ext_port}  SERVER_PORT[/]", "[cyan]hosting[/]")
        else:
            api_url = f"http://{api_host}:{api_port}"
            docs = f"{api_url}/docs"
            table.add_row("🌐 API", f"{api_url}  →  {docs}", "[green]✔ live[/]")
        bot_ok = bool(bot_token)
        tok_preview = f"{bot_token[:6]}...{bot_token[-4:]}" if bot_token and len(bot_token) > 12 else "—"
        bot_status = "[green]✔ connected[/]" if bot_ok else "[red]✘ missing DISCORD_TOKEN[/]"
        bot_detail = f"ELLEN AUTH  ([dim]{tok_preview}[/])"
        if is_hosting:
            bot_detail += f"  [dim]env {hd['env_file']}[/]"
        table.add_row("🤖 Bot", bot_detail, bot_status)
        if mongo:
            table.add_row("🍃 Database", "MongoDB 7  mongodb+srv://…/raff_auth", "[green]✔ Atlas[/]")
        else:
            table.add_row("🗄️ Database", "SQLite  ./raff_auth.db  [dim](fallback dev)[dim]", "[yellow]◷ dev[/]")
        # HWID & hierarchy
        table.add_row("🔐 HWID", "WindowsIdentity SID  [dim](S-1-5-21-…)[/]", "[dim]ready[/]")
        table.add_row("📂 Hierarchy", "Owner → Clients (1 app 50 keys) → Premium → App → Key", "[dim]ready[/]")
        # Env hint row when hosting — show actual env file
        if is_hosting:
            env_disp = hd['env_file']
            # Show unified .env, not legacy .env_hosting
            if env_disp == "env vars":
                env_disp = ".env (panel vars)"
            table.add_row("⚙ Env", f"[dim]{env_disp}  API_HOST=0.0.0.0  SERVER_PORT={ext_port}  (fix Errno 99)[/]", "[green]hosting[/]")
        panel = Panel(
            table,
            box=box.ROUNDED,
            border_style="#38bdf8" if is_hosting else "#7c3aed",
            title="[bold #c4b5fd] ● SERVICE STATUS [/]" if not is_hosting else "[bold #38bdf8] ● SERVICE STATUS — HOSTING [/]",
            subtitle="[dim] Use /register → /details → /app-create  •  /help for all commands  •  docs /docs [/]",
            padding=(0,1),
        )
        _console.print(panel)
        # Actionable hint for Errno 99
        if is_hosting:
            hint = _console.print
            # Show correction if needed
            if api_host != "0.0.0.0":
                warn(f"Corrected bind {api_host}:{api_port} → 0.0.0.0:{api_port} (Pterodactyl requires 0.0.0.0, not public IP)")
    else:
        w = 72
        def row(icon, label, value, color=WHITE):
            label_p = f"{GRAY}{label:<12}{RESET}"
            val_p = f"{color}{BOLD}{value}{RESET}"
            print(f"{GRAY_DARK}{V}{RESET}  {icon}  {label_p} {val_p}")
        icons = {"api": "[API]", "bot": "[BOT]", "db": "[DB]", "hwid": "[HWID]", "hier": "[TREE]"} if IS_WIN else {"api": "🌐", "bot": "🤖", "db": "🍃", "hwid": "🔐", "hier": "📂"}
        if not mongo and not IS_WIN:
            icons["db"] = "🗄️"
        print(f"{GRAY_DARK}{TL}{H*w}{TR}{RESET}")
        dot = "*" if IS_WIN else "●"
        title = "● SERVICE STATUS — HOSTING" if is_hosting else "● SERVICE STATUS"
        col = CYAN_BRIGHT if is_hosting else BRAND_NEON
        print(f"{GRAY_DARK}{V}{RESET}  {col}{BOLD}{dot} {title}{RESET} {' '* (w-24-len(title))}{GRAY_DARK}{V}{RESET}")
        print(f"{GRAY_DARK}{V}{H*w}{V}{RESET}")
        if is_hosting:
            api_url = f"http://{api_host}:{api_port}"
            ext_url = f"http://{ext_host}:{ext_port}"
            docs = f"{ext_url}/docs"
            arrow = "->" if IS_WIN else "→"
            print(f"{GRAY_DARK}{V}{RESET}  {icons['api']}  {GRAY}API bind    {RESET}{CYAN}{api_url}{RESET} {DIM}{GRAY}(internal){RESET}")
            print(f"{GRAY_DARK}{V}{RESET}  {CYAN}  {' '*12} {CYAN_BRIGHT}{ext_url}{RESET} {DIM}{GRAY}{arrow} public  {docs}{RESET}")
            print(f"{GRAY_DARK}{V}{RESET}  {CYAN}  {' '*12} {DIM}{GRAY}node {node} {ext_host} ({hd['ip']}) PRIMARY={ext_port} SERVER_PORT{RESET}")
        else:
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
            check = "[OK]" if IS_WIN else "✔"
            row(icons["db"], "Database", f"MongoDB 7  mongodb+srv://.../raff_auth  {check}", GREEN)
        else:
            row(icons["db"], "Database", "SQLite  ./raff_auth.db  (fallback dev)", YELLOW)
        row(icons["hwid"], "HWID", "WindowsIdentity SID  (S-1-5-21-...)", GRAY)
        row(icons["hier"], "Hierarchy", "Owner -> Clients (1 app 50 keys) -> Premium -> App -> Key", WHITE)
        if is_hosting:
            env_disp = hd['env_file']
            if env_disp == "env vars":
                env_disp = ".env (panel vars)"
            row("⚙" if not IS_WIN else "[ENV]", "Env", f"{env_disp}  API_HOST=0.0.0.0  SERVER_PORT={ext_port}  (fix Errno 99)", YELLOW if not IS_WIN else GRAY)
        print(f"{GRAY_DARK}{V}{RESET}  {DIM}{GRAY}  Use {WHITE}/register{GRAY} then {WHITE}/details{GRAY} to get ownerid/secret/version + app names{RESET}")
        print(f"{GRAY_DARK}{BL}{H*w}{BR}{RESET}")
        print()

def print_startup_start():
    print_banner()
    hd = _hosting_details()
    if RICH_AVAILABLE and _console:
        from rich.text import Text
        from rich.align import Align
        t = Text("Booting ELLEN AUTH…", style="bold white")
        t.append(f"  Pterodactyl • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", style="dim")
        if hd["is_hosting"]:
            t.append(f"  •  {hd['node']} • {hd['host']}:{hd['port']}", style="bold cyan")
        _console.print(Align.center(t))
        # System HUD line
        hud = Text()
        hud.append(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", style="dim")
        hud.append(f"  •  {platform.system()} {platform.release()}", style="dim")
        hud.append(f"  •  {hd['env_file']}", style="cyan" if hd["is_hosting"] else "dim")
        hud.append(f"  •  Rich ON" if RICH_AVAILABLE else "  •  Rich OFF", style="dim")
        _console.print(Align.center(hud))
        _console.print()
    else:
        host_tag = f"{CYAN_BRIGHT}{hd['node']} {hd['host']}:{hd['port']}{RESET} " if hd["is_hosting"] else ""
        print(f"{BOLD}{WHITE}  Booting ELLEN AUTH...{RESET}  {DIM}{GRAY}Pterodactyl • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {host_tag}{RESET}\n")
    # Reset step timer
    step._start = time.time()

def print_startup_done(api_host, api_port, mongo, token, guilds=0, latency="--"):
    # Use effective for display
    try:
        from config import settings
        api_host = settings.effective_api_host
        api_port = settings.effective_api_port
        is_hosting = settings.is_hosting
        ext_host = settings.external_host
        ext_port = settings.external_port
        node = settings.hosting_node
    except:
        hd = _hosting_details()
        is_hosting = hd["is_hosting"]
        ext_host = hd["host"]
        ext_port = int(hd["port"]) if str(hd["port"]).isdigit() else api_port
        node = hd["node"]
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.columns import Columns
        from rich.text import Text
        from rich import box
        header = Text("✔  ELLEN AUTH READY  —  all systems online", style="bold green")
        _console.print(header)
        _console.print(Text("─" * 72, style="dim"))
        t1 = Text()
        t1.append("● API   ", style="bold green")
        if is_hosting:
            t1.append(f"0.0.0.0:{api_port} ", style="cyan")
            t1.append(f"→ {ext_host}:{ext_port}", style="bold cyan")
            t1.append("  docs /docs", style="dim")
        else:
            t1.append(f"{api_host}:{api_port}", style="cyan")
            t1.append("  docs /docs", style="dim")
        t2 = Text()
        t2.append("● Bot   ", style="bold green")
        # Try get bot name if available via settings?
        t2.append("ELLEN AUTH#9823", style="bold white")
        t2.append(f"  guilds {guilds}  latency {latency}", style="dim")
        if is_hosting:
            t3 = Text()
            t3.append("☁ Hosting ", style="bold cyan")
            t3.append(f"{node}  {ext_host}:{ext_port}", style="cyan")
            cols = Columns([t1, t2, t3], equal=False, expand=True)
        else:
            cols = Columns([t1, t2], equal=False, expand=True)
        title = " READY — HOSTING " if is_hosting else " READY "
        border = "cyan" if is_hosting else "green"
        panel = Panel(cols, box=box.ROUNDED, border_style=border, title=f"[bold {border}]{title}[/]", subtitle="[dim] Pterodactyl [/]" if is_hosting else "[dim] Local [/]")
        _console.print(panel)
        inv = Text("Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands", style="dim")
        _console.print(inv)
        _console.print()
        help_line = Text()
        help_line.append("→  Type ", style="yellow")
        help_line.append("/help", style="bold white")
        help_line.append(" in Discord  |  ", style="yellow")
        help_line.append("/register", style="bold white")
        help_line.append(" → ", style="dim")
        help_line.append("/details", style="bold white")
        help_line.append(" → ", style="dim")
        help_line.append("/app-create", style="bold white")
        help_line.append("  |  SDK: api(name, ownerid, secret, version)", style="dim")
        _console.print(help_line)
        if is_hosting:
            host_tip = Text()
            host_tip.append("☁ Hosting tip: ", style="bold cyan")
            host_tip.append(f"API externally at {ext_host}:{ext_port}  —  internal bind 0.0.0.0:{api_port}  —  port from SERVER_PORT", style="dim")
            _console.print(host_tip)
        _console.print()
    else:
        ok = "[OK]" if IS_WIN else "✔"
        arrow = "->" if IS_WIN else "→"
        dot = "*" if IS_WIN else "●"
        print(f"{GREEN_BOLD}  {ok}  ELLEN AUTH READY{RESET}  {DIM}{GRAY}-- all systems online{RESET}")
        print(f"{GRAY}  ----------------------------------------------------------{RESET}")
        if is_hosting:
            print(f"  {GREEN}{dot} API{RESET}    {CYAN}0.0.0.0:{api_port}{RESET} {DIM}{GRAY}{arrow} {CYAN_BRIGHT}{ext_host}:{ext_port}{RESET} {DIM}{GRAY}docs /docs  (node {node}){RESET}")
        else:
            print(f"  {GREEN}{dot} API{RESET}    {CYAN}{api_host}:{api_port}{RESET} {DIM}{GRAY}docs /docs{RESET}   {GREEN}{dot} Bot{RESET}  {WHITE}ELLEN AUTH#9823{RESET} {DIM}{GRAY}guilds {guilds}  latency {latency}{RESET}")
        if not is_hosting:
            print(f"  {GREEN}{dot} Bot{RESET}   {WHITE}ELLEN AUTH#9823{RESET} {DIM}{GRAY}guilds {guilds}  latency {latency}  (local){RESET}")
        print(f"  {DIM}{GRAY}  Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands{RESET}")
        print()
        print(f"{YELLOW}{BOLD}  {arrow}  Type {WHITE}/help{YELLOW} in Discord  |  {WHITE}/register{YELLOW} -> {WHITE}/details{YELLOW} -> {WHITE}/app-create{YELLOW}  |  SDK: api(name, ownerid, secret, version){RESET}\n")
        if is_hosting:
            print(f"{CYAN_BRIGHT}  ☁ Hosting: {ext_host}:{ext_port}  internal 0.0.0.0:{api_port}  (SERVER_PORT){RESET}\n")

# ---- Extra diagnostics ---------------------------------------------------
def print_env_summary(masked: bool = True):
    """Pretty table of key env vars (masked secrets) for debugging startup."""
    keys = ["API_HOST","API_PORT","SERVER_PORT","PORT","PUBLIC_HOST","PUBLIC_IP","ENVIRONMENT","MONGODB_URI","DISCORD_TOKEN","BOT_STATUS","SHARD_COUNT"]
    rows = []
    for k in keys:
        v = os.getenv(k, "")
        if not v:
            try:
                from config import settings as s
                v = str(getattr(s, k.lower(), "") or "")
            except: pass
        if masked and k in ("DISCORD_TOKEN","MONGODB_URI","SECRET_KEY"):
            if v and len(v) > 12:
                v = f"{v[:6]}...{v[-4:]} ({len(v)} chars, masked)"
            elif v:
                v = "***"
            else:
                v = "(empty)"
        if not v:
            v = "(empty)"
        rows.append((k, v))
    if RICH_AVAILABLE and _console:
        from rich.table import Table
        from rich import box
        t = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan", title="[bold] Env Summary (masked) [/]", title_style="dim")
        t.add_column("Var", style="cyan", width=16)
        t.add_column("Value", style="white", overflow="fold")
        for k,v in rows:
            t.add_row(k, v)
        _console.print(t)
    else:
        print(f"{GRAY}  Env summary (masked):{RESET}")
        for k,v in rows:
            print(f"    {CYAN}{k:<14}{RESET} {GRAY}{v}{RESET}")

def print_hosting_diagnostics():
    """Dedicated hosting diagnostics panel."""
    hd = _hosting_details()
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.text import Text
        from rich import box
        body = Text()
        body.append(f"Node: {hd['node']}\n", style="bold cyan")
        body.append(f"Host: {hd['host']}\n", style="white")
        body.append(f"IP  : {hd['ip']}  (external only, never bind)\n", style="dim")
        body.append(f"Port: {hd['port']}  (SERVER_PORT PRIMARY)\n", style="bold white")
        body.append(f"Bind: {hd['bind']}  (internal, Pterodactyl requires 0.0.0.0)\n", style="green")
        body.append(f"Public URL: http://{hd['host']}:{hd['port']}  →  docs /docs\n", style="cyan")
        body.append("Fix Errno 99: set API_HOST=0.0.0.0 & use SERVER_PORT variable\n", style="yellow")
        _console.print(Panel(body, title="[bold cyan] ☁ Hosting Diagnostics [/]", box=box.ROUNDED, border_style="cyan"))
    else:
        print(f"{CYAN_BRIGHT}  Hosting diagnostics:{RESET}")
        print(f"    Node {hd['node']}  Host {hd['host']}  IP {hd['ip']}  Port {hd['port']}  Bind {hd['bind']}")

def warn_bind_correction(raw_host, corrected_host, port):
    if raw_host != corrected_host:
        warn(f"Bind corrected {raw_host}:{port} → {corrected_host}:{port} — containers must use 0.0.0.0 (Errno 99 fix)", extra="hosting")

# Simple progress helper
class Spinner:
    def __init__(self, msg): self.msg = msg
    def __enter__(self):
        if RICH_AVAILABLE and _console:
            from rich.console import Console
            self._status = _console.status(f"[white]{self.msg}[/] [dim]…[/]", spinner="dots")
            self._status.__enter__()
        else:
            print(f"{GRAY_DARK}[...]{RESET} {WHITE}{self.msg}{RESET}", end="\r", flush=True)
        return self
    def __exit__(self, *a):
        if RICH_AVAILABLE and hasattr(self, "_status"):
            try:
                self._status.__exit__(*a)
                _console.print(f"[green]✔[/] [white]{self.msg}[/] [dim]done[/]")
            except:
                pass
        else:
            print(f"{GREEN}[✔]{RESET} {WHITE}{self.msg}{RESET} {DIM}{GREEN}done{RESET}      ")

# Convenience: export console for advanced usage
try:
    __all__ = ["RESET","BOLD","DIM","BRAND","BRAND_LIGHT","BRAND_NEON","CYAN","GREEN","YELLOW","RED","GRAY","WHITE","V","H","TL","TR","BL","BR","IS_WIN","_console","RICH_AVAILABLE","_now","_tag","info","success","warn","error","debug","voice","shard","api","mongo","hosting","system","divider","section","step","print_banner","print_panel","print_startup_start","print_startup_done","print_env_summary","print_hosting_diagnostics","warn_bind_correction","Spinner","divider","section"]
except:
    pass
