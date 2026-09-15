"""
Project Raff — ELLEN AUTH — Discord Bot (sharded, aesthetic, webhooks)
Bot ID 1545410426588897401 — ELLEN AUTH
All confidential via .env
Every action -> console + webhook (public-safe)
"""
import asyncio, discord
from discord.ext import commands
from config import settings
from api.mongo import init_mongo
from common.console import print_banner, print_panel, print_hosting_diagnostics, hosting as log_hosting, info, success, warn, error, step, WHITE, RESET, GREEN, CYAN, GRAY, BRAND_NEON, CYAN_BRIGHT, IS_WIN
from common.webhook import log_shard
import common.emojis as emojis

import os
import platform

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.voice_states = True
intents.members = True  # for usercount, voice member checks, and 24/7 rejoin

# Stunning console helpers (rich if available)
try:
    from common.console import print_startup_done as _print_ready
except:
    _print_ready = None

# Sharding: use AutoShardedBot for Pterodactyl (scales). Shard count auto or via env SHARD_COUNT.
try:
    shard_count = int(os.getenv("SHARD_COUNT", "0") or 0)
except: shard_count = 0

class RaffBot(commands.AutoShardedBot):
    def __init__(self):
        # AutoShardedBot handles sharding; if shard_count 0, auto
        kwargs = dict(command_prefix=settings.bot_prefix, intents=intents, help_command=None)
        if shard_count and shard_count > 0:
            kwargs["shard_count"] = shard_count
        super().__init__(**kwargs)

    async def setup_hook(self):
        print_banner()
        # Hosting badge for bot
        if settings.is_hosting:
            log_hosting(f"Bot booting on {settings.hosting_node} • API {settings.bind_display} → {settings.external_display}")
            if settings.api_host != settings.effective_api_host:
                warn(f"API_HOST corrected {settings.api_host} → {settings.effective_api_host} (hosting bind fix)")
        print(f"{WHITE}  Booting {settings.auth_name} ({settings.project_name})...{RESET}  {GRAY}[{settings.environment}] Python {platform.python_version()} { '☁ hosting' if settings.is_hosting else 'local'}{RESET}")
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
        step(3,4, "Loading cogs clients/applications/keys/admin/utility/subscriptions/users/connect/admin_access/botappearance/voice", "...")
        loaded = 0
        for ext in ["bot.cogs.clients", "bot.cogs.applications", "bot.cogs.keys", "bot.cogs.admin", "bot.cogs.utility", "bot.cogs.subscriptions", "bot.cogs.users", "bot.cogs.connect", "bot.cogs.admin_access", "bot.cogs.botappearance", "bot.cogs.voice"]:
            try:
                await self.load_extension(ext)
                loaded += 1
            except Exception as e:
                error(f"Failed {ext}: {e}")
                import traceback; traceback.print_exc()
        step(3,4, f"Loading cogs ({loaded}/11)", "ok")
        success(f"Cogs loaded {loaded}/11")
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
        print_panel(settings.effective_api_host, settings.effective_api_port, settings.is_mongo, settings.discord_token)
        if settings.is_hosting:
            success(f"Service panel ready — API public http://{settings.external_display}/docs  •  bind 0.0.0.0:{settings.effective_api_port} (node {settings.hosting_node})")

    async def on_ready(self):
        latency = f"{round(self.latency*1000)}ms" if self.latency else "--"
        guilds = len(self.guilds)
        shards = self.shard_count or 1
        # Hosting-aware ready
        if settings.is_hosting:
            success(f"Hosting ONLINE — Node {settings.hosting_node} • Bind {settings.bind_display} → Public {settings.external_display} • {guilds} guilds • {latency}")
            info(f"Docs: http://{settings.external_display}/docs  •  Health: http://{settings.external_display}/health")
        # Stunning, modern, professional ready banner — uses rich panel if available
        try:
            if _print_ready:
                # Reuse common.console's stunning ready panel (hosting-aware internally)
                _print_ready(settings.effective_api_host, settings.effective_api_port, settings.is_mongo, settings.discord_token, guilds=guilds, latency=latency)
                # Also log bot identity with new level helpers for extra sparkle
                from common.console import success as _succ, info as _info
                _succ(f"{settings.auth_name} READY — {self.user}  •  ID {self.user.id}  •  Shards {shards}  •  Guilds {guilds}  •  {latency}", extra="shard 0" if shards==1 else f"{shards} shards")
                _info(f"Invite: {settings.bot_invite_link}")
                _info(f"Commands: website signup → /connect code:<code> → /details → /app-create  •  /help  •  Voice: /join /247 /leave")
            else:
                raise ImportError
        except:
            # Fallback ANSI (kept for ultra-minimal env)
            if IS_WIN:
                print()
                print(f"{GREEN}  [OK]  {settings.auth_name} READY -- {self.user}  |  ID {self.user.id}  |  Shards {shards}{RESET}")
                print(f"{GRAY}  ----------------------------------------------------------{RESET}")
                print(f"  {CYAN}* Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}  shards {shards}{RESET}")
                print(f"  {GRAY}  Invite: {settings.bot_invite_link}{RESET}")
                print(f"  {BRAND_NEON}* Commands{RESET}  {WHITE}website signup -> /connect code:<code> -> /details -> /app-create{RESET} {GRAY}|  /help{RESET}")
                print()
            else:
                print()
                print(f"{GREEN}  ✔  {settings.auth_name} READY — {self.user}  •  ID {self.user.id}  •  Shards {shards}{RESET}")
                print(f"{GRAY}  ──────────────────────────────────────────────────────────{RESET}")
                print(f"  {CYAN}● Bot{RESET}   {WHITE}{self.user}{RESET} {GRAY}guilds {guilds}  latency {latency}  shards {shards}{RESET}")
                print(f"  {GRAY}  Invite: {settings.bot_invite_link}{RESET}")
                print(f"  {BRAND_NEON}● Commands{RESET}  {WHITE}website signup → /connect code:<code> → /details → /app-create{RESET} {GRAY}•  /help{RESET}")
                print()
        # Global appearance from .env — status + rotating status texts every 10s
        # BOT_STATUS: online/idle/dnd/invisible/streaming, BOT_STREAM_URL required for streaming, BOT_STATUSES array
        try:
            await self._start_status_rotation()
        except Exception as e:
            warn(f"Status rotation failed: {e}")
            # Fallback static
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=f"{settings.auth_name} • /help | Project Raff"))

    async def _start_status_rotation(self):
        # Validate BOT_STATUS
        raw_status = settings.bot_status_resolved
        stream_url = settings.bot_stream_url
        if raw_status == "streaming" and not stream_url:
            warn("BOT_STATUS=streaming but BOT_STREAM_URL not set — falling back to online")
            raw_status = "online"
        # Resolve discord.Status
        status_map = {
            "online": discord.Status.online,
            "idle": discord.Status.idle,
            "dnd": discord.Status.dnd,
            "do_not_disturb": discord.Status.dnd,
            "invisible": discord.Status.invisible,
            "offline": discord.Status.invisible,
            "streaming": discord.Status.online,  # streaming still online status
        }
        d_status = status_map.get(raw_status, discord.Status.online)
        # Get rotating texts
        statuses = settings.bot_statuses_list
        # If empty, use default
        if not statuses:
            statuses = [f"{settings.auth_name} • /help | Project Raff"]
        # Log
        info(f"Bot status: {raw_status} ({d_status}) stream={stream_url or '—'} rotating {len(statuses)} texts every 10s")
        for idx, txt in enumerate(statuses):
            info(f"  Status[{idx}]: {txt}")

        # Cancel previous task if any
        if hasattr(self, "_status_task") and getattr(self, "_status_task", None) and not self._status_task.done():
            self._status_task.cancel()
            try: await self._status_task
            except: pass

        async def _rotate():
            idx = 0
            while not self.is_closed():
                try:
                    # Resolve placeholders {usercount} {servercount} {users} {servers} {uptime}
                    # Note: bio is per-server (guild.me.edit bio) and does NOT affect global presence rotation;
                    # global presence uses only BOT_STATUSES placeholders above (per-server bio stays isolated)
                    raw = statuses[idx % len(statuses)]
                    # Compute dynamic values
                    try:
                        usercount = sum((g.member_count or 0) for g in self.guilds) or len(set(self.get_all_members())) if hasattr(self, "get_all_members") else len(self.guilds)*10
                    except:
                        usercount = len(self.guilds)*10
                    servercount = len(self.guilds)
                    # Uptime placeholder
                    try:
                        delta = __import__("datetime").datetime.now(__import__("datetime").timezone.utc) - getattr(self, "start_time", __import__("datetime").datetime.now(__import__("datetime").timezone.utc))
                        secs = int(delta.total_seconds())
                        m, s = divmod(secs, 60); h, m = divmod(m, 60); d, h = divmod(h, 24)
                        uptime = f"{d}d {h}h {m}m" if d else f"{h}h {m}m" if h else f"{m}m"
                    except:
                        uptime = "0m"
                    text = raw.replace("{usercount}", str(usercount)).replace("{users}", str(usercount)).replace("{servercount}", str(servercount)).replace("{servers}", str(servercount)).replace("{uptime}", uptime).replace("{guilds}", str(servercount))
                    # Parse activity type prefix: "Listening to X", "Watching X", "Playing X", "Competing in X"
                    lower = text.lower()
                    act = None
                    name = text
                    # Detect prefix
                    if lower.startswith("listening to"):
                        name = text[len("Listening to"):].strip(" :")
                        act = discord.Activity(type=discord.ActivityType.listening, name=name)
                    elif lower.startswith("listening"):
                        name = text[len("Listening"):].strip(" :")
                        act = discord.Activity(type=discord.ActivityType.listening, name=name)
                    elif lower.startswith("watching"):
                        name = text[len("Watching"):].strip(" :")
                        act = discord.Activity(type=discord.ActivityType.watching, name=name)
                    elif lower.startswith("playing"):
                        name = text[len("Playing"):].strip(" :")
                        act = discord.Game(name=name)
                    elif lower.startswith("competing"):
                        name = text[len("Competing"):].strip(" :in")
                        act = discord.Activity(type=discord.ActivityType.competing, name=name)
                    elif lower.startswith("streaming"):
                        name = text[len("Streaming"):].strip(" :")
                        # Streaming needs URL
                        if stream_url and raw_status == "streaming":
                            act = discord.Streaming(name=name or "ELLEN AUTH", url=stream_url)
                        else:
                            act = discord.Activity(type=discord.ActivityType.watching, name=name)
                    else:
                        # Default watching
                        act = discord.Activity(type=discord.ActivityType.watching, name=text)
                    # For streaming global status, use Streaming activity regardless of prefix if status is streaming
                    if raw_status == "streaming" and stream_url:
                        # Override to streaming if not already
                        if not isinstance(act, discord.Streaming):
                            act = discord.Streaming(name=name or text, url=stream_url)
                    await self.change_presence(status=d_status, activity=act)
                except Exception as e:
                    warn(f"Status rotate error: {e}")
                idx += 1
                await asyncio.sleep(10)
        # Start task
        self._status_task = asyncio.create_task(_rotate())

    # --- Shard events (7th webhook, image style) ---
    async def on_shard_ready(self, shard_id):
        success(f"Shard {shard_id} ready")
        await log_shard(shard_id, "Shard Ready", f"Shard **{shard_id}** is now ready.")

    async def on_shard_connect(self, shard_id):
        info(f"Shard {shard_id} connecting")
        await log_shard(shard_id, "Shard Connecting", f"Shard **{shard_id}** is connecting...")

    async def on_connect(self):
        # Global connect = yellow per spec (shard connected)
        info("Shard connected")
        # For sharded, log shard 0 as representative; per-shard connected is via on_shard_connect, this is global
        try:
            await log_shard(0, "Shard connected", f"Shard **0** connected.")
        except: pass

    async def on_shard_disconnect(self, shard_id):
        warn(f"Shard {shard_id} disconnected")
        await log_shard(shard_id, "Shard disconnected", f"Shard **{shard_id}** disconnected.")

    async def on_shard_resumed(self, shard_id):
        success(f"Shard {shard_id} reconnected")
        await log_shard(shard_id, "Shard reconnected", f"Shard **{shard_id}** has reconnected.", replayed=0)

    async def on_shard_reconnect(self, shard_id):
        warn(f"Shard {shard_id} reconnecting")
        await log_shard(shard_id, "Shard Reconnecting", f"Shard **{shard_id}** is attempting to reconnect...")

    # --- Mention handler (visible to all, short) ---
    async def on_message(self, message):
        if message.author.bot:
            return
        # If bot is mentioned
        if self.user in message.mentions:
            # Short public response, no ephemerals, no secrets
            embed = discord.Embed(
                title=f"{emojis.BRAND} {settings.auth_name} — {settings.project_name}",
                description=f"Hey {message.author.mention}!\n\n"
                            f"{emojis.INFO} **How to use:**\n"
                            f"Website `https://yourdomain.com/signup` → create account\n"
                            f"`/connect code:<code>` → link Discord (10-min code from Settings → Discord Linking)\n"
                            f"`/details` → see your credentials + apps\n"
                            f"`/app-create` → make application\n"
                            f"`/key-create` → make `RAFF-XXXX` keys\n"
                            f"`/help` → full list\n\n"
                            f"{emojis.LINK} **Invite:** [Click here]({settings.bot_invite_link})\n"
                            f"{emojis.SUPPORT} **Support:** [Join here]({settings.support_server_link})",
                color=0x6A0DAD
            )
            embed.set_footer(text=f"{settings.auth_name} • Project Raff • Mention help • ELLEN AUTH")
            # Visible to all (not ephemeral)
            try:
                await message.channel.send(embed=embed, allowed_mentions=discord.AllowedMentions(users=[message.author]))
                info(f"Mention help sent to {message.author} in {message.guild.name if message.guild else 'DM'}")
            except Exception as e:
                warn(f"Mention reply failed: {e}")
        # Still process commands
        await self.process_commands(message)

bot = RaffBot()

async def main():
    print_banner()
    if settings.is_hosting:
        print_hosting_diagnostics()
    if not settings.discord_token:
        error("Set DISCORD_TOKEN in .env / .env_hosting — bot disabled")
        while True:
            await asyncio.sleep(3600)
    async with bot:
        await bot.start(settings.discord_token)

if __name__ == "__main__":
    import asyncio as _aio
    _aio.run(main())
