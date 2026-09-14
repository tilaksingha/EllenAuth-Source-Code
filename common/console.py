"""
RAFF AUTH — Stunning, Professional, Modern Advanced Console
ELLEN AUTH • Project Raff — Beyond Authentication
Uses `rich` for Pterodactyl/Linux (gradient panels, tables, spinners) and ANSI fallback for Windows/piped.

Design goals: absolutely stunning, clean, modern, readable in hosting terminal.
- Banner: double-panel with neon gradient, version, bot ID, links
- Panels: service status with icons + table
- Logs: timestamp ms, level badge with icon + color, message, optional context
- Steps: progress with icons, colors, timing
- All exports kept for backward compat: WHITE, RESET, etc. + new helpers
"""
import sys
import os
import time
from datetime import datetime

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
GREEN = "\033[38;5;84m"
GREEN_BOLD = "\033[1;38;5;84m"
YELLOW = "\033[38;5;221m"
RED = "\033[38;5;196m"
ORANGE = "\033[38;5;208m"
GRAY = "\033[38;5;245m"
GRAY_DARK = "\033[38;5;240m"
WHITE = "\033[97m"

# Box chars (ANSI fallback)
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

if sys.platform == "win32":
    TL = TR = BL = BR = "+"
    H = "-"
    V = "|"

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

def _now_ms() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def _now() -> str:
    return datetime.now().strftime("%H:%M:%S")

# ---- Level helpers ----
_LEVEL_ICONS = {
    "INFO": "⬢",
    "OK": "✔",
    "SUCCESS": "✔",
    "WARN": "⚠",
    "ERROR": "✘",
    "DEBUG": "◈",
    "VOICE": "🎙",
    "SHARD": "⬣",
    "API": "⚡",
    "MONGO": "🍃",
}

_LEVEL_COLORS_ANSI = {
    "INFO": CYAN,
    "OK": GREEN,
    "SUCCESS": GREEN,
    "WARN": YELLOW,
    "ERROR": RED,
    "DEBUG": GRAY,
    "VOICE": BRAND_NEON,
    "SHARD": BRAND_LIGHT,
    "API": CYAN,
    "MONGO": GREEN,
}

_RICH_STYLES = {
    "INFO": "bold cyan",
    "OK": "bold green",
    "SUCCESS": "bold green",
    "WARN": "bold yellow",
    "ERROR": "bold red",
    "DEBUG": "dim white",
    "VOICE": "bold magenta",
    "SHARD": "bold #8b5cf6",
    "API": "bold cyan",
    "MONGO": "bold green",
}

def _tag(level: str, color: str) -> str:
    return f"{GRAY_DARK}[{DIM}{_now()}{RESET}{GRAY_DARK}]{RESET} {color}{BOLD}[{level}]{RESET}"

def _log_rich(level: str, msg: str, *, extra: str = ""):
    if not RICH_AVAILABLE or _console is None:
        # fallback
        col = _LEVEL_COLORS_ANSI.get(level, WHITE)
        icon = _LEVEL_ICONS.get(level, "•")
        ts = _now_ms()
        # modern ANSI fallback with ms, icon, badge
        badge = f"{col}{BOLD} {icon} {level:7s} {RESET}"
        time_s = f"{GRAY_DARK}{DIM}{ts}{RESET}"
        extra_s = f" {DIM}{GRAY}{extra}{RESET}" if extra else ""
        print(f"{time_s} {badge} {WHITE}{msg}{RESET}{extra_s}")
        return
    # Rich path — stunning
    ts = _now_ms()
    icon = _LEVEL_ICONS.get(level, "•")
    style = _RICH_STYLES.get(level, "white")
    # Badge: level with icon, colored bg-like
    from rich.text import Text
    t = Text()
    t.append(f" {ts} ", style="dim")
    t.append(f" {icon} ", style=style)
    t.append(f"{level:<7}", style=style)
    t.append("  ")
    t.append(msg, style="white" if level not in ("ERROR","WARN") else style)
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

def divider(label: str = ""):
    if RICH_AVAILABLE and _console:
        from rich.rule import Rule
        _console.print(Rule(label, style="dim", characters="─"))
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
        else:
            icon = "•"
            col = "cyan" if status != "fallback" else "yellow"
            stat = status
        t = Text()
        t.append(f" {n} ", style="dim")
        t.append(f" {icon} ", style=f"bold {col}")
        t.append(f"{msg:<36}", style="white")
        t.append(f" {stat}", style=f"dim {col}" if status=="..." else col)
        _console.print(t)
    else:
        col = YELLOW if status == "..." else GREEN if status == "ok" else RED
        if IS_WIN:
            icon = "*" if status == "..." else "[OK]" if status == "ok" else "[X]"
        else:
            icon = "◷" if status == "..." else "✔" if status == "ok" else "✘"
        print(f"{GRAY_DARK}[{num}/{total}]{RESET} {col}{icon}{RESET} {WHITE}{msg}{RESET} {DIM}{GRAY}{status}{RESET}")

# ---- Banner / Panel — stunning ----
_banner_shown = False

def print_banner():
    global _banner_shown
    if _banner_shown:
        return
    _banner_shown = True
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.table import Table
        from rich.text import Text
        from rich.align import Align
        from rich import box
        # Gradient ASCII — using branded colors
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
        # Build panel content
        from rich.console import Group
        from rich.text import Text as T
        title = Align.center(Text("ELLEN AUTH  •  Project Raff  —  Beyond Authentication", style="bold white"))
        sub = Align.center(Text("Self-Hosted  EllenAuth  via  Discord  •  MongoDB 7  •  Sharded  •  Pterodactyl", style="dim"))
        ascii_block = Align.center(Group(*ascii_lines))
        meta = Align.center(Text("Bot ID 1545410426588897401  •  github.com/tilaksingha/RAFF_AUTH  •  v2.5  •  Crimson AMOLED", style="dim"))
        content = Group(ascii_block, Text(""), title, sub, Text(""), meta)
        panel = Panel(
            content,
            box=box.DOUBLE if not IS_WIN else box.HEAVY,
            border_style="#6d28d9",
            padding=(1,2),
            title="[bold #c4b5fd] RAFF AUTH [/]",
            subtitle="[dim] Pterodactyl • Production • E2EE [/]",
        )
        _console.print(panel)
        # Thin divider after banner
        divider()
    else:
        # Fallback ANSI — enhanced but still stunning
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
        print(f"{GRAY_DARK}{BL}{H*width}{BR}{RESET}")
        print(f"{DIM}{GRAY}  Bot ID 1545410426588897401  •  github.com/tilaksingha/RAFF_AUTH  •  v2.5  Crimson AMOLED{RESET}")
        print()

def print_panel(api_host: str, api_port: int, mongo: bool, bot_token: str):
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.table import Table
        from rich import box
        table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold magenta", expand=True, padding=(0,1))
        table.add_column("Service", style="cyan", width=14)
        table.add_column("Endpoint / Details", style="white", overflow="fold")
        table.add_column("Status", style="bold", justify="center", width=10)
        api_url = f"http://{api_host}:{api_port}"
        docs = f"{api_url}/docs"
        table.add_row("🌐 API", f"{api_url}  →  {docs}", "[green]✔ live[/]")
        bot_ok = bool(bot_token)
        tok_preview = f"{bot_token[:6]}...{bot_token[-4:]}" if bot_token and len(bot_token) > 12 else "—"
        bot_status = "[green]✔ connected[/]" if bot_ok else "[red]✘ missing DISCORD_TOKEN[/]"
        table.add_row("🤖 Bot", f"ELLEN AUTH  ({tok_preview})", bot_status)
        if mongo:
            table.add_row("🍃 Database", "MongoDB 7  mongodb+srv://…/raff_auth", "[green]✔ Atlas[/]")
        else:
            table.add_row("🗄️ Database", "SQLite  ./raff_auth.db  (fallback dev)", "[yellow]◷ dev[/]")
        table.add_row("🔐 HWID", "WindowsIdentity SID  (S-1-5-21-…)", "[dim]ready[/]")
        table.add_row("📂 Hierarchy", "Owner → Clients (1 app 50 keys) → Premium → App → Key", "[dim]ready[/]")
        panel = Panel(
            table,
            box=box.ROUNDED,
            border_style="#7c3aed",
            title="[bold #c4b5fd] ● SERVICE STATUS [/]",
            subtitle="[dim] Use /register → /details → /app-create  •  /help for all commands [/]",
            padding=(0,1),
        )
        _console.print(panel)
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
        ok_dot = f"{BRAND_NEON}{BOLD}{dot} SERVICE STATUS{RESET}"
        print(f"{GRAY_DARK}{V}{RESET}  {ok_dot} {' '*52}{GRAY_DARK}{V}{RESET}")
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
    if RICH_AVAILABLE and _console:
        from rich.text import Text
        from rich.align import Align
        t = Text("Booting ELLEN AUTH…", style="bold white")
        t.append(f"  Pterodactyl • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", style="dim")
        _console.print(Align.center(t))
        _console.print()
    else:
        print(f"{BOLD}{WHITE}  Booting ELLEN AUTH...{RESET}  {DIM}{GRAY}Pterodactyl • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}\n")

def print_startup_done(api_host, api_port, mongo, token, guilds=0, latency="--"):
    if RICH_AVAILABLE and _console:
        from rich.panel import Panel
        from rich.columns import Columns
        from rich.text import Text
        from rich import box
        # Header
        header = Text("✔  ELLEN AUTH READY  —  all systems online", style="bold green")
        _console.print(header)
        _console.print(Text("─" * 72, style="dim"))
        # Stats row
        t1 = Text()
        t1.append("● API   ", style="bold green")
        t1.append(f"{api_host}:{api_port}", style="cyan")
        t1.append("  docs /docs", style="dim")
        t2 = Text()
        t2.append("● Bot   ", style="bold green")
        t2.append("ELLEN AUTH#9823", style="bold white")
        t2.append(f"  guilds {guilds}  latency {latency}", style="dim")
        # Invite line
        inv = Text("Invite: https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands", style="dim")
        cols = Columns([t1, t2], equal=False, expand=True)
        panel = Panel(cols, box=box.ROUNDED, border_style="green", title="[bold green] READY [/]", subtitle="[dim] Pterodactyl [/]")
        _console.print(panel)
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
        _console.print()
    else:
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
    __all__ = ["RESET","BOLD","DIM","BRAND","BRAND_LIGHT","BRAND_NEON","CYAN","GREEN","YELLOW","RED","GRAY","WHITE","V","H","TL","TR","BL","BR","IS_WIN","_console","RICH_AVAILABLE","_now","_tag","info","success","warn","error","debug","voice","shard","api","mongo","divider","section","step","print_banner","print_panel","print_startup_start","print_startup_done","Spinner","divider","section"]
except:
    pass
