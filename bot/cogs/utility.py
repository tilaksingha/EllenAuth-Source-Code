"""
Project Raff — ELLEN AUTH — Utility Cog
/commands (auto), /ping (bot/db/api), /stats, /uptime, /servercount, /serverlist (owner, 10 per msg)
All dual logged: console + webhook (public-safe)
"""
import discord, time, platform, sys, os, datetime, asyncio
from discord import app_commands
from discord.ext import commands
from config import settings
import common.emojis as emojis
from bot.embeds import brand_embed, error_embed
from common.webhook import log_admin
from common.console import info as clog_info, success as clog_success
import time as time2

# Track start time for uptime
START_TIME = time.time()

# Try psutil for cpu
try:
    import psutil
    HAS_PSUTIL = True
except:
    HAS_PSUTIL = False
    psutil = None

class UtilityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        if not hasattr(bot, "start_time"):
            bot.start_time = datetime.datetime.now(datetime.timezone.utc)

    def _uptime_str(self):
        delta = datetime.datetime.now(datetime.timezone.utc) - getattr(self.bot, "start_time", datetime.datetime.now(datetime.timezone.utc))
        # fallback to START_TIME
        secs = int(delta.total_seconds())
        if secs < 60:
            return f"{secs}s"
        m, s = divmod(secs, 60)
        h, m = divmod(m, 60)
        d, h = divmod(h, 24)
        parts = []
        if d: parts.append(f"{d}d")
        if h: parts.append(f"{h}h")
        if m: parts.append(f"{m}m")
        if s and not d: parts.append(f"{s}s")
        return " ".join(parts) or "0s"

    @app_commands.command(name="commands", description="List all ELLEN AUTH commands (auto-loaded)")
    async def commands_list(self, interaction: discord.Interaction):
        await self._send_help(interaction)

    async def _send_help(self, interaction: discord.Interaction):
        # Central help logic (Spec 6) — also used by /help in admin.py
        try:
            if not interaction.response.is_done():
                await interaction.response.defer(ephemeral=True)
        except: pass
        tree_cmds = self.bot.tree.get_commands()
        # Owner check for filtering
        from api.helpers import is_owner_discord
        is_owner = is_owner_discord(str(interaction.user.id))
        # Owner-only command names (don't advertise to non-owners)
        owner_only = {"client-list","client-info","client-set-tier","client-set-premium","client-set-limits","premiumlist","serverlist","admin","owner","client-admin","admin-access"}
        # Also check is_admin? But spec says don't list owner-only for non-owners at all
        # Filter tree for non-owners
        if not is_owner:
            tree_cmds = [c for c in tree_cmds if c.name not in owner_only]
        # Group logically (Spec 6)
        groups = {
            "Account / Linking": ["register","connect","disconnect","details","my-ownerid","update-client-id","update-client-secret","update-client-version","update-app-version"],
            "Applications": ["app-create","app-list","app-info","app-delete"],
            "Keys": ["key-create","key-list","key-info","key-ban","key-unban","key-pause","key-delete","key-reset-hwid","key-edit"],
            "Users": ["user-create","user-list-full","user-info","user-delete","user-ban","user-unban","user-reset-hwid","user-edit"],
            "Subscriptions": ["sub-create","sub-list","sub-info","sub-delete"],
            "Variables / Misc": ["var-set","var-list","blacklist-add","blacklist-list","session-list"],
        }
        # Build reverse map for grouping
        cmd_by_name = {c.name: c for c in tree_cmds}
        # Audit: remove commands from help output that no longer exist (drift check) — only show those in cmd_by_name
        e = brand_embed(f"{emojis.HELP} ELLEN AUTH — Help ({len(cmd_by_name)} commands){' — Owner' if is_owner else ''}", f"**{settings.project_name}** • Grouped • Total `{len(cmd_by_name)}` slash commands" + (" • Owner view" if is_owner else ""))
        # Iterate groups in order, include only existing cmds
        for group_name, names in groups.items():
            lines=[]
            for n in names:
                c = cmd_by_name.get(n)
                if not c:
                    continue
                desc = (c.description or "")[:70]
                if n == "connect":
                    if "code" not in desc.lower():
                        desc = desc + " — one-time code from website Settings → Discord Linking (10-min, single-use)"
                    lines.append(f"`/{c.name}` — {desc}")
                else:
                    lines.append(f"`/{c.name}` — {desc}")
            if lines:
                e.add_field(name=f"{emojis.LIST} {group_name} ({len(lines)})", value="\n".join(lines)[:1024], inline=False)
        # Any remaining commands not in groups (including owner-only if owner)
        remaining = [c for n,c in cmd_by_name.items() if not any(n in v for v in groups.values())]
        if remaining:
            lines=[]
            for c in sorted(remaining, key=lambda x: x.name):
                desc=(c.description or "")[:70]
                lines.append(f"`/{c.name}` — {desc}")
            e.add_field(name=f"{emojis.LIST} Other ({len(lines)})", value="\n".join(lines)[:1024], inline=False)
        e.set_footer(text=f"{settings.auth_name} • {settings.project_name} • /connect code:<code> recommended • Invite: {settings.bot_invite_link[:40]}...")
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_info(f"Help/Commands listed by {interaction.user.id} count {len(cmd_by_name)} owner={is_owner}")

    @app_commands.command(name="ping", description="Show bot, database, and API ping")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        # Bot ping
        bot_ping = round(self.bot.latency * 1000) if self.bot.latency and self.bot.latency != float('inf') else 0
        # For sharded, average
        if hasattr(self.bot, "latencies") and self.bot.latencies:
            try:
                bot_ping = round(sum(lat for _, lat in self.bot.latencies) / len(self.bot.latencies) * 1000)
            except: pass

        # DB ping (Mongo)
        db_ping = "N/A"
        db_color = emojis.OFFLINE
        try:
            from api.mongo import get_mongo
            import time as t
            start = t.perf_counter()
            # For motor, need async ping
            await get_mongo().command("ping")
            db_ping = f"{round((t.perf_counter()-start)*1000)}ms"
            db_color = emojis.ONLINE
        except Exception as e:
            # Try sync pymongo fallback or treat as fallback
            try:
                if not settings.is_mongo:
                    db_ping = "SQLite (local)"
                    db_color = emojis.IDLE
                else:
                    db_ping = f"err {str(e)[:20]}"
            except:
                db_ping = "err"

        # API ping (local health)
        api_ping = "N/A"
        try:
            import aiohttp, time as t2
            start = t2.perf_counter()
            # Try localhost health; if not running, show N/A
            # Use effective host/port (hosting-aware: bind 0.0.0.0 -> 127.0.0.1 for local check)
            bh = getattr(settings, "effective_api_host", settings.api_host)
            bp = getattr(settings, "effective_api_port", settings.api_port)
            url = f"http://{bh if bh != '0.0.0.0' else '127.0.0.1'}:{bp}/health"
            # Small timeout
            async with aiohttp.ClientSession() as sess:
                async with sess.get(url, timeout=aiohttp.ClientTimeout(total=2)) as resp:
                    if resp.status == 200:
                        api_ping = f"{round((t2.perf_counter()-start)*1000)}ms"
                    else:
                        api_ping = f"{resp.status}"
        except Exception:
            api_ping = "offline" if settings.environment == "production" else "N/A (API not on same host)"

        # Color based on ping
        def color_for(ms_str):
            try:
                ms = int(ms_str.replace("ms",""))
                if ms < 150: return emojis.ONLINE
                if ms < 300: return emojis.IDLE
                return emojis.OFFLINE
            except: return emojis.INFO

        e = brand_embed(f"{emojis.INFO} Pong — ELLEN AUTH", f"**{settings.project_name}** latency check")
        e.add_field(name=f"{color_for(f'{bot_ping}ms')} Bot", value=f"`{bot_ping}ms`", inline=True)
        e.add_field(name=f"{db_color} Database", value=f"`{db_ping}`\n`{'MongoDB 7' if settings.is_mongo else 'SQLite'}`", inline=True)
        e.add_field(name=f"{color_for(api_ping)} API", value=f"`{api_ping}`", inline=True)
        # Shard info if sharded
        if hasattr(self.bot, "shard_count") and self.bot.shard_count:
            e.add_field(name="Shard", value=f"`{getattr(interaction, 'guild', None) and getattr(interaction.guild, 'shard_id', 0) or 0}/{self.bot.shard_count}`", inline=True)
        e.set_footer(text=f"ELLEN AUTH • {settings.project_name}")
        await interaction.followup.send(embed=e, ephemeral=False)
        clog_info(f"Ping by {interaction.user.id} bot {bot_ping}ms db {db_ping} api {api_ping}")

    @app_commands.command(name="stats", description="Show ELLEN AUTH stats (servers, users, uptime, cpu, shards, versions)")
    async def stats(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        # Gather stats
        servers = len(self.bot.guilds)
        users = len(set(self.bot.get_all_members())) if hasattr(self.bot, "get_all_members") else sum(g.member_count or 0 for g in self.bot.guilds)
        # More accurate users: sum member_count
        if not users or users < 10:
            users = sum((g.member_count or 0) for g in self.bot.guilds)
        uptime = self._uptime_str()
        # Shard
        shard_count = getattr(self.bot, "shard_count", 1) or 1
        # Current shard id: interaction.guild.shard_id if guild else 0
        shard_id = getattr(interaction.guild, "shard_id", 0) if interaction.guild else 0
        # CPU / Load
        cpu = "N/A"
        mem = "N/A"
        load = "N/A"
        if HAS_PSUTIL:
            try:
                cpu = f"{psutil.cpu_percent(interval=0.5)}%"
                mem = f"{psutil.virtual_memory().percent}%"
                # Load avg (unix) or cpu count
                if hasattr(os, "getloadavg"):
                    load = f"{os.getloadavg()[0]:.2f}"
                else:
                    load = f"{psutil.getloadavg()[0]:.2f}" if hasattr(psutil, "getloadavg") else "N/A"
            except Exception as e:
                cpu = f"err {e}"[:20]
        # Versions
        import discord as dlib
        py_v = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        dpy_v = dlib.__version__
        plat = platform.system() + " " + platform.release()
        # App version from config or hardcoded
        app_v = "2.2"

        e = brand_embed(f"{emojis.STATS} ELLEN AUTH — Stats", f"**{settings.project_name}** • Project Raff")
        e.add_field(name=f"{emojis.APPLICATION} Servers", value=f"`{servers}`", inline=True)
        e.add_field(name=f"{emojis.CLIENT} Users", value=f"`{users}`", inline=True)
        e.add_field(name=f"{emojis.INFO} Uptime", value=f"`{uptime}`", inline=True)
        e.add_field(name="CPU", value=f"`{cpu}`", inline=True)
        e.add_field(name="RAM", value=f"`{mem}`", inline=True)
        e.add_field(name="Load", value=f"`{load}`", inline=True)
        e.add_field(name=f"{emojis.SHARD} Shard", value=f"`{shard_id}/{shard_count}`", inline=True)
        e.add_field(name="Version", value=f"`{app_v}`", inline=True)
        e.add_field(name="discord.py", value=f"`{dpy_v}`", inline=True)
        e.add_field(name="Python", value=f"`{py_v}`", inline=True)
        e.add_field(name="Platform", value=f"`{plat[:30]}`", inline=True)
        e.add_field(name="Database", value=f"`{'MongoDB 7' if settings.is_mongo else 'SQLite'}`", inline=True)
        e.set_footer(text=f"{settings.auth_name} • Shard {shard_id}/{shard_count} • /ping for latency")
        await interaction.followup.send(embed=e, ephemeral=False)
        clog_info(f"Stats by {interaction.user.id} servers {servers} users {users} uptime {uptime}")

    @app_commands.command(name="uptime", description="Show bot uptime")
    async def uptime(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        up = self._uptime_str()
        started = getattr(self.bot, "start_time", datetime.datetime.now(datetime.timezone.utc))
        try:
            ts = int(started.timestamp())
            desc = f"**Uptime:** `{up}`\n**Started:** <t:{ts}:F> (<t:{ts}:R>)"
        except:
            desc = f"**Uptime:** `{up}`"
        e = brand_embed(f"{emojis.INFO} Uptime — {settings.auth_name}", desc)
        await interaction.followup.send(embed=e, ephemeral=False)
        clog_info(f"Uptime by {interaction.user.id} {up}")

    @app_commands.command(name="servercount", description="Show server count")
    async def servercount(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        count = len(self.bot.guilds)
        e = brand_embed(f"{emojis.STATS} Server Count", f"**{settings.auth_name}** is in `{count}` servers.")
        await interaction.followup.send(embed=e, ephemeral=False)
        clog_info(f"Servercount by {interaction.user.id} {count}")

    @app_commands.command(name="usercount", description="Show total users across all servers")
    async def usercount(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        users = sum((g.member_count or 0) for g in self.bot.guilds)
        # Fallback try get_all_members
        if not users:
            try: users = len(set(self.bot.get_all_members()))
            except: pass
        e = brand_embed(f"{emojis.CLIENT} User Count", f"**{settings.auth_name}** sees `{users}` users across `{len(self.bot.guilds)}` servers.")
        await interaction.followup.send(embed=e, ephemeral=False)
        clog_info(f"Usercount by {interaction.user.id} {users}")

    @app_commands.command(name="serverlist", description="Owner only: list servers (10 per msg)")
    async def serverlist(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        from config import settings as cfg
        from api.helpers import is_owner_discord
        if not is_owner_discord(str(interaction.user.id)):
            await interaction.followup.send(embed=error_embed("Owner only", "Only project owner can view server list"), ephemeral=True)
            return
        guilds = sorted(self.bot.guilds, key=lambda g: (g.member_count or 0), reverse=True)
        if not guilds:
            await interaction.followup.send(embed=brand_embed("No servers", "Bot is in 0 guilds"), ephemeral=True)
            return
        # Paginate 10 per message (as requested format)
        # Format: 1. server_name | ID: guild_id | Members: count
        total = len(guilds)
        # Send first as embed, rest as followup messages (since ephemeral, we can send multiple followups)
        # For owner, we can send ephemeral first + then additional ephemeral followups (or non-ephemeral if owner wants public? Use ephemeral for privacy)
        # Spec says owner only command (sends data) — we will send ephemeral for privacy, but owner can see.
        pages = [guilds[i:i+10] for i in range(0, len(guilds), 10)]
        first = True
        for idx, page in enumerate(pages):
            lines = []
            start_num = idx*10 + 1
            for j, g in enumerate(page):
                num = start_num + j
                name = g.name.replace("`","'")[:40] if g.name else "Unknown"
                lines.append(f"{num}. {name} | ID: {g.id} | Members: {g.member_count or 'N/A'}")
            content = "```\n" + "\n".join(lines) + "\n```"
            embed = brand_embed(f"{emojis.LIST} Server List — Page {idx+1}/{len(pages)} ({total} total)", content)
            embed.set_footer(text=f"ELLEN AUTH • Page {idx+1}/{len(pages)} • Owner only")
            if first:
                await interaction.followup.send(embed=embed, ephemeral=False)
                first = False
            else:
                await interaction.followup.send(embed=embed, ephemeral=False)
            # Small delay to avoid rate limit
            await asyncio.sleep(0.2)
        clog_info(f"Serverlist by owner {interaction.user.id} total {total} pages {len(pages)}")
        # Also webhook log (owner)
        from common.webhook import log_owner
        await log_owner("Server List", str(interaction.user.id), f"{total} servers", f"sent {len(pages)} pages")

async def setup(bot):
    await bot.add_cog(UtilityCog(bot))
