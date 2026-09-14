"""
Project Raff — ELLEN AUTH — Voice Cog
/join, /247, /leave — VC 24/7 marketing + reconnect on restart
- All checks: user must be in VC, bot must be in same VC for leave/toggle, perms, etc.
- /247 (only) shows Enable/Disable button, stores per-guild 24/7 in Mongo, rejoin on restart + auto-reconnect if disconnected
- FIX: ensure PyNaCl voice deps are validated; /join no longer shows truncated \"davey library needed\" — auto-install + clear admin guidance
"""
import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import sys
from config import settings
from api.mongo import init_mongo, get_mongo
from api.helpers import get_client_by_discord, is_owner_discord
from bot.embeds import brand_embed, error_embed, success_embed
from common.console import info, warn, success, error as clog_error

# ---------- Voice dependency pre-check (fixes \"PyNaCl library needed\" / \"davey library needed\" join failed) ----------
# discord.py 2.7+ voice requires BOTH PyNaCl and davey (pip install davey). Host must have both.
VOICE_DEPS_OK = True
VOICE_DEPS_ERROR = ""
VOICE_MISSING = []  # populated if any missing
try:
    import nacl  # PyNaCl
    try:
        import davey  # required for DAVE E2EE voice in discord.py >=2.7
    except ImportError as _de:
        VOICE_DEPS_OK = False
        VOICE_DEPS_ERROR = f"davey missing: {_de}"
        VOICE_MISSING = ["davey"]
        warn(f"[VOICE] davey missing at import: {_de} — /join will fail with 'davey library needed' until installed (pip install davey)")
    else:
        # Also try to ensure discord voice can load opus (optional but logged)
        if not discord.opus.is_loaded():
            try:
                discord.opus.load_opus("libopus.so.0")
            except Exception:
                try:
                    discord.opus.load_opus("opus")
                except Exception:
                    pass  # opus load is not required for /join — only for audio transmission; join needs PyNaCl+davey
        # Patch has_nacl/has_dave flags in case they were False at import time but we just imported
        try:
            import discord.voice_client as _vc
            import discord.voice_state as _vs
            if 'nacl' in globals():
                _vc.has_nacl = True
            try:
                import davey
                _vs.has_dave = True
                _vc.has_dave = True  # voice_client expects has_dave from voice_state import, but set both
            except: pass
        except: pass
except Exception as _e:
    VOICE_DEPS_OK = False
    VOICE_DEPS_ERROR = str(_e)
    # Determine what is missing
    try:
        import nacl
        VOICE_MISSING = ["davey"] if "davey" in str(_e).lower() else ["PyNaCl/davey"]
    except:
        VOICE_MISSING = ["PyNaCl"]
        try:
            import davey
        except:
            VOICE_MISSING = ["PyNaCl", "davey"]
    warn(f"[VOICE] voice deps missing at import: {_e} — /join will fail until installed (pip install PyNaCl davey && apt install libsodium-dev libopus-dev ffmpeg) missing={VOICE_MISSING}")

def _voice_dep_embed_hint(missing: list | None = None) -> str:
    miss = missing or VOICE_MISSING or ["PyNaCl", "davey"]
    miss_str = " + ".join(f"`{m}`" for m in miss)
    return (
        "**Voice dependencies missing on host.**\n"
        f"Host needs {miss_str} + `libsodium` + `opus`:\n"
        "```bash\n"
        "pip install -U PyNaCl davey discord.py[voice]\n"
        "# or (repo has correct pins):\n"
        "pip install -r requirements.txt  # contains discord.py[voice] PyNaCl davey\n"
        "# Debian/Ubuntu host / Docker:\n"
        "apt update && apt install -y libsodium-dev libopus-dev ffmpeg libffi-dev gcc python3-dev\n"
        "pip install -r requirements.txt\n"
        "```\n"
        "Pterodactyl: reinstall via `egg.json` install script or run above in Startup console, then restart.\n"
        "After install, retry `/join`. Bot also tries auto-install at runtime before failing."
    )

async def _ensure_voice_deps_runtime() -> tuple[bool, str]:
    """
    Runtime auto-install: if PyNaCl or davey missing, attempt pip install.
    Returns (ok, log). Runs pip in thread to not block event loop.
    Called from /join and 24/7 toggle before connect.
    """
    global VOICE_DEPS_OK, VOICE_DEPS_ERROR, VOICE_MISSING  # type: ignore
    # Fast path — both importable
    try:
        import nacl
        import davey
        # Patch flags for discord.py if needed
        try:
            import discord.voice_client as _vc
            import discord.voice_state as _vs
            _vc.has_nacl = True
            _vs.has_dave = True
            # voice_client imports has_dave from voice_state, so set there too
            try:
                import discord.voice_client as _vc2
                _vc2.has_dave = True
            except: pass
        except: pass
        return True, "already ok"
    except Exception as _e:
        pass
    # Need install
    import subprocess
    import sys as _sys
    info("[VOICE] runtime auto-install attempting PyNaCl + davey ...")
    def _pip_install():
        cmd = [_sys.executable, "-m", "pip", "install", "--no-cache-dir", "--upgrade", "PyNaCl", "davey", "discord.py[voice]"]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            return res.returncode, (res.stdout or "") + "\n" + (res.stderr or "")
        except Exception as e:
            return 1, str(e)
    try:
        ret, log = await asyncio.to_thread(_pip_install)
        # Truncate log
        log_short = (log or "")[-1200:]
        if ret != 0:
            warn(f"[VOICE] pip auto-install returned {ret}: {log_short[-500:]}")
        # Try re-import after install
        try:
            # Invalidate caches and re-import
            import importlib
            import sys as _sys2
            # Force reimport by clearing
            for mod in ["nacl", "davey"]:
                if mod in _sys2.modules:
                    try: del _sys2.modules[mod]
                    except: pass
            import nacl  # noqa
            import davey  # noqa
            # Patch discord flags again
            try:
                import discord.voice_client as _vc
                import discord.voice_state as _vs
                _vc.has_nacl = True
                _vs.has_dave = True
                _vc.has_dave = True
            except: pass
            success(f"[VOICE] runtime auto-install succeeded — PyNaCl + davey now available")
            # Also update global flag for next calls (global already declared at top)
            VOICE_DEPS_OK = True
            VOICE_DEPS_ERROR = ""
            VOICE_MISSING = []
            return True, f"auto-installed ok: {log_short[-400:]}"
        except Exception as e2:
            warn(f"[VOICE] auto-install failed still missing after pip: {e2} log {log_short[-400:]}")
            return False, f"pip ret={ret} log={log_short[-600:]} import_err={e2}"
    except Exception as e:
        warn(f"[VOICE] auto-install exception: {e}")
        return False, str(e)

# ---------- Helpers ----------
def _is_premium_or_owner_sync(client, did: str) -> bool:
    if is_owner_discord(did):
        return True
    if client and client.get("premium"):
        return True
    return False

async def _get_247_setting(guild_id: str) -> dict | None:
    try:
        m = get_mongo()
        return await m["vc_247"].find_one({"guild_id": str(guild_id)})
    except:
        return None

async def _set_247(guild_id: str, channel_id: str | None, enabled: bool, set_by: str):
    import datetime as dt
    try:
        await init_mongo()
        m = get_mongo()
        now = dt.datetime.now(dt.timezone.utc)
        doc = {
            "guild_id": str(guild_id),
            "channel_id": str(channel_id) if channel_id else None,
            "enabled": bool(enabled),
            "set_by": str(set_by),
            "updated_at": now,
        }
        # FIX: 'created_at' must only be in $setOnInsert, NOT in $set — previous
        # code did doc['created_at']=now when enabled and also $setOnInsert created_at,
        # causing Mongo error: "Updating the path 'created_at' would create a conflict at 'created_at'" (code 40).
        # Now: $set never touches created_at; $setOnInsert creates it only on insert.
        await m["vc_247"].update_one(
            {"guild_id": str(guild_id)},
            {"$set": doc, "$setOnInsert": {"created_at": now}},
            upsert=True,
        )
    except Exception as e:
        warn(f"[VOICE] _set_247 failed guild {guild_id}: {e}")

async def _clear_247(guild_id: str):
    try:
        m = get_mongo()
        await m["vc_247"].delete_one({"guild_id": str(guild_id)})
    except:
        pass

async def _ensure_mongo():
    try:
        await init_mongo()
    except:
        pass

# ---------- Views ----------
class ConfirmLeaveView(discord.ui.View):
    def __init__(self, author_id: int, guild: discord.Guild):
        super().__init__(timeout=30)
        self.author_id = author_id
        self.guild = guild
        self.value = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(embed=error_embed("Not yours", "This confirmation is not for you."), ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Yes, leave", style=discord.ButtonStyle.danger, emoji="👋")
    async def yes(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = True
        vc = self.guild.voice_client
        if not vc or not vc.is_connected():
            await interaction.response.send_message(embed=error_embed("Not in VC", "Bot is not in a voice channel."), ephemeral=True)
            self.stop()
            return
        if not interaction.user.voice or not interaction.user.voice.channel or interaction.user.voice.channel.id != vc.channel.id:
            await interaction.response.send_message(embed=error_embed("Wrong VC", f"You must be in **{vc.channel.name}** to make the bot leave."), ephemeral=True)
            return
        try:
            await vc.disconnect(force=False)
            await _clear_247(self.guild.id)
            await interaction.response.send_message(embed=success_embed("Left VC", f"Left **{vc.channel.name}** and disabled 24/7."), ephemeral=True)
            info(f"[VOICE] leave confirmed guild {self.guild.id} by {self.author_id}")
        except Exception as e:
            await interaction.response.send_message(embed=error_embed("Failed to leave", str(e)[:200]), ephemeral=True)
        self.stop()

    @discord.ui.button(label="No, stay", style=discord.ButtonStyle.secondary, emoji="❌")
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = False
        await interaction.response.send_message(embed=brand_embed("Cancelled", "Bot will stay in VC."), ephemeral=True)
        self.stop()

    async def on_timeout(self):
        try:
            for c in self.children:
                c.disabled = True
        except:
            pass

class Toggle247View(discord.ui.View):
    def __init__(self, author_id: int, guild: discord.Guild, currently_enabled: bool, channel: discord.VoiceChannel | None):
        super().__init__(timeout=60)
        self.author_id = author_id
        self.guild = guild
        self.enabled = currently_enabled
        self.channel = channel
        self.toggle_btn = discord.ui.Button(
            label="Disable 24/7" if currently_enabled else "Enable 24/7",
            style=discord.ButtonStyle.danger if currently_enabled else discord.ButtonStyle.success,
            emoji="🔴" if currently_enabled else "🟢"
        )
        self.toggle_btn.callback = self.toggle_callback
        self.add_item(self.toggle_btn)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(embed=error_embed("Not yours", "This button is not for you."), ephemeral=True)
            return False
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(embed=error_embed("Not in VC", "You must be in a voice channel to toggle 24/7."), ephemeral=True)
            return False
        return True

    async def toggle_callback(self, interaction: discord.Interaction):
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(embed=error_embed("Not in VC", "Join a VC first."), ephemeral=True)
            return
        user_vc = interaction.user.voice.channel
        bot_vc = self.guild.voice_client

        if not self.enabled:
            # Enable 24/7 — ensure voice deps (PyNaCl + davey) with runtime auto-install
            # Defer because pip install may take >3s
            if not interaction.response.is_done():
                await interaction.response.defer(ephemeral=True)
            ok, log = await _ensure_voice_deps_runtime()
            if not ok:
                e_emb = error_embed("Enable 24/7 failed — voice deps missing", _voice_dep_embed_hint())
                e_emb.add_field(name="Error", value=f"```{log[-800:]}```", inline=False)
                await interaction.followup.send(embed=e_emb, ephemeral=True)
                return
            # Check perms / join if needed
            if not bot_vc or not bot_vc.is_connected():
                try:
                    perms = user_vc.permissions_for(self.guild.me)
                    if not perms.connect or not perms.speak:
                        await interaction.followup.send(embed=error_embed("No permission", f"Bot cannot `Connect`/`Speak` in **{user_vc.name}**."), ephemeral=True)
                        return
                    await user_vc.connect(reconnect=True, timeout=10, self_deaf=True)
                    info(f"[VOICE] 247 enable join guild {self.guild.id} channel {user_vc.id} by {self.author_id}")
                    bot_vc = self.guild.voice_client
                except Exception as e:
                    msg = str(e)
                    low = msg.lower()
                    is_dep = "pynacl" in low or "nacl" in low or "davey" in low or ("voice" in low and "library needed" in low)
                    if is_dep:
                        ok2, log2 = await _ensure_voice_deps_runtime()
                        if ok2:
                            try:
                                await user_vc.connect(reconnect=True, timeout=10, self_deaf=True)
                                info(f"[VOICE] 247 retry join success guild {self.guild.id}")
                                bot_vc = self.guild.voice_client
                            except Exception as e2:
                                e_emb = error_embed("Join failed — voice deps missing (retry)", _voice_dep_embed_hint())
                                e_emb.add_field(name="Error", value=f"```{str(e2)[:600]}```", inline=False)
                                await interaction.followup.send(embed=e_emb, ephemeral=True)
                                return
                        else:
                            e_emb = error_embed("Join failed — voice deps missing", _voice_dep_embed_hint())
                            e_emb.add_field(name="Error", value=f"```{msg[:600]}```", inline=False)
                            e_emb.add_field(name="Auto-install log", value=f"```{log2[-800:]}```", inline=False)
                            await interaction.followup.send(embed=e_emb, ephemeral=True)
                            return
                    else:
                        await interaction.followup.send(embed=error_embed("Join failed", f"Could not join **{user_vc.name}**: {e}"[:300]), ephemeral=True)
                        return
            else:
                if bot_vc.channel.id != user_vc.id:
                    await interaction.followup.send(embed=error_embed("Wrong VC", f"Bot is in **{bot_vc.channel.name}**, you are in **{user_vc.name}**. Join the bot's VC to toggle."), ephemeral=True)
                    return
            # Persist 24/7 enabled
            target_channel_id = bot_vc.channel.id if bot_vc and bot_vc.is_connected() and bot_vc.channel else user_vc.id
            await _set_247(self.guild.id, target_channel_id, True, self.author_id)
            self.enabled = True
            self.toggle_btn.label = "Disable 24/7"
            self.toggle_btn.style = discord.ButtonStyle.danger
            try:
                self.toggle_btn.emoji = discord.PartialEmoji(name="🔴")
            except:
                pass
            await interaction.followup.send(embed=success_embed("24/7 Enabled", f"Bot will stay in **{user_vc.name}** 24/7 and rejoin on restart/reload."), ephemeral=True)
            try:
                await interaction.message.edit(view=self)
            except:
                pass
        else:
            # Disable 24/7 — no voice deps needed
            await _clear_247(self.guild.id)
            self.enabled = False
            self.toggle_btn.label = "Enable 24/7"
            self.toggle_btn.style = discord.ButtonStyle.success
            try:
                self.toggle_btn.emoji = discord.PartialEmoji(name="🟢")
            except:
                pass
            # This branch may be from button interaction that is not yet deferred; handle both
            try:
                if interaction.response.is_done():
                    await interaction.followup.send(embed=success_embed("24/7 Disabled", "Bot will no longer auto-rejoin on restart. Use `/leave` to make it leave now, or it will stay until you move it."), ephemeral=True)
                else:
                    await interaction.response.send_message(embed=success_embed("24/7 Disabled", "Bot will no longer auto-rejoin on restart. Use `/leave` to make it leave now, or it will stay until you move it."), ephemeral=True)
            except:
                await interaction.followup.send(embed=success_embed("24/7 Disabled", "24/7 disabled."), ephemeral=True)
            try:
                await interaction.message.edit(view=self)
            except:
                pass

# ---------- Cog ----------
class VoiceCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._did_rejoin = False

    @commands.Cog.listener()
    async def on_ready(self):
        if self._did_rejoin:
            return
        self._did_rejoin = True
        await asyncio.sleep(4)
        await self._rejoin_all_247()

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        # Auto-reconnect for 24/7 if bot is disconnected externally / kicked / network drop
        # Only act when bot itself leaves a channel
        if member.id != self.bot.user.id:
            return
        # Bot disconnected (before.channel != None and after.channel is None)
        if before.channel is not None and after.channel is None:
            guild = member.guild
            if not guild:
                return
            # Check if 24/7 enabled for this guild
            await _ensure_mongo()
            setting = await _get_247_setting(str(guild.id))
            if not setting or not setting.get("enabled"):
                return
            channel_id = setting.get("channel_id")
            if not channel_id:
                return
            # Avoid rapid loop if we just left via /leave (which clears 247); if cleared, above check fails
            # Wait 3s then attempt rejoin
            await asyncio.sleep(3)
            # Double-check still enabled and not already connected
            setting2 = await _get_247_setting(str(guild.id))
            if not setting2 or not setting2.get("enabled"):
                return
            if guild.voice_client and guild.voice_client.is_connected():
                return
            # Try rejoin original channel, or fallback to stored channel_id
            ch = guild.get_channel(int(channel_id))
            if not ch:
                try:
                    ch = await guild.fetch_channel(int(channel_id))
                except:
                    ch = None
            if not ch or not isinstance(ch, (discord.VoiceChannel, discord.StageChannel)):
                # For Stage, need to check type maybe
                if ch and ch.type not in (discord.ChannelType.voice, discord.ChannelType.stage_voice):
                    warn(f"[VOICE] Auto-reconnect guild {guild.id} channel {channel_id} not voice, clearing")
                    await _clear_247(guild.id)
                    return
                if not ch:
                    warn(f"[VOICE] Auto-reconnect channel {channel_id} not found guild {guild.id}, clearing")
                    await _clear_247(guild.id)
                    return
            try:
                perms = ch.permissions_for(guild.me)
                if not perms.connect or not perms.speak:
                    warn(f"[VOICE] Auto-reconnect no perms guild {guild.id} channel {channel_id}")
                    return
                await ch.connect(reconnect=True, timeout=10, self_deaf=True)
                success(f"[VOICE] Auto-rejoined 24/7 guild {guild.id} -> {ch.name} ({ch.id}) after disconnect")
            except Exception as e:
                warn(f"[VOICE] Auto-rejoin failed guild {guild.id} channel {channel_id}: {e}")
                # Retry once after 10s
                await asyncio.sleep(10)
                try:
                    if not guild.voice_client or not guild.voice_client.is_connected():
                        await ch.connect(reconnect=True, timeout=10, self_deaf=True)
                        success(f"[VOICE] Auto-rejoined retry guild {guild.id} -> {ch.name}")
                except Exception as e2:
                    warn(f"[VOICE] Retry failed guild {guild.id}: {e2}")

    async def _rejoin_all_247(self):
        try:
            await init_mongo()
            m = get_mongo()
            docs = await m["vc_247"].find({"enabled": True}).to_list(length=200)
            if not docs:
                info("[VOICE] No 24/7 VCs to rejoin")
                return
            info(f"[VOICE] Rejoining {len(docs)} 24/7 VCs...")
            for doc in docs:
                guild_id = int(doc["guild_id"])
                channel_id = int(doc["channel_id"]) if doc.get("channel_id") else None
                guild = self.bot.get_guild(guild_id)
                if not guild:
                    try:
                        guild = await self.bot.fetch_guild(guild_id)
                    except:
                        warn(f"[VOICE] Guild {guild_id} not found, skipping 24/7 rejoin")
                        continue
                if not guild:
                    continue
                if guild.voice_client and guild.voice_client.is_connected():
                    info(f"[VOICE] Already in VC guild {guild_id}, skipping")
                    continue
                if not channel_id:
                    warn(f"[VOICE] No channel_id for guild {guild_id}, skipping")
                    continue
                channel = guild.get_channel(channel_id)
                if not channel:
                    try:
                        channel = await guild.fetch_channel(channel_id)
                    except:
                        channel = None
                # Validate channel type
                if not channel:
                    warn(f"[VOICE] Channel {channel_id} not found guild {guild_id}, clearing")
                    await _clear_247(guild_id)
                    continue
                # Accept Voice and Stage
                is_voice = isinstance(channel, (discord.VoiceChannel, discord.StageChannel))
                if not is_voice:
                    # Check via type enum fallback
                    try:
                        if channel.type not in (discord.ChannelType.voice, discord.ChannelType.stage_voice):
                            warn(f"[VOICE] Channel {channel_id} not a voice channel, clearing 24/7 guild {guild_id}")
                            await _clear_247(guild_id)
                            continue
                    except:
                        warn(f"[VOICE] Channel {channel_id} unknown type guild {guild_id}")
                        continue
                try:
                    # Need guild.me may not be cached yet for fetch_guild case, wait a bit
                    if not guild.me:
                        await asyncio.sleep(1)
                    perms = channel.permissions_for(guild.me) if guild.me else None
                    if perms and (not perms.connect or not perms.speak):
                        warn(f"[VOICE] No perms to rejoin guild {guild_id} channel {channel_id}")
                        continue
                    await channel.connect(reconnect=True, timeout=10, self_deaf=True)
                    success(f"[VOICE] Rejoined 24/7 guild {guild_id} -> {channel.name} ({channel_id})")
                    await asyncio.sleep(1)
                except Exception as e:
                    warn(f"[VOICE] Rejoin failed guild {guild_id} channel {channel_id}: {e}")
        except Exception as e:
            warn(f"[VOICE] Rejoin all failed: {e}")

    # ---------- /join ----------
    @app_commands.command(name="join", description="Make bot join your voice channel")
    async def join(self, interaction: discord.Interaction):
        if not interaction.guild:
            await interaction.response.send_message(embed=error_embed("Guild only", "Use this in a server, not DM."), ephemeral=True)
            return
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(embed=error_embed("Not in VC", "You must be in a voice channel to use `/join`."), ephemeral=True)
            return
        user_vc = interaction.user.voice.channel
        # Voice channel type check
        if user_vc.type not in (discord.ChannelType.voice, discord.ChannelType.stage_voice):
            await interaction.response.send_message(embed=error_embed("Not a voice channel", "You must be in a voice/stage channel."), ephemeral=True)
            return
        perms = user_vc.permissions_for(interaction.guild.me)
        if not perms.connect:
            await interaction.response.send_message(embed=error_embed("No permission", f"Bot cannot `Connect` to **{user_vc.name}**. Check role permissions / channel overrides."), ephemeral=True)
            return
        if not perms.speak:
            # Still allow join but warn
            warn(f"[VOICE] join without speak perm guild {interaction.guild.id} channel {user_vc.id}")

        bot_vc = interaction.guild.voice_client
        if bot_vc and bot_vc.is_connected():
            if bot_vc.channel.id == user_vc.id:
                await interaction.response.send_message(embed=brand_embed("Already here", f"Bot is already in **{user_vc.name}**."), ephemeral=True)
                return
            else:
                try:
                    await bot_vc.move_to(user_vc)
                    await interaction.response.send_message(embed=success_embed("Moved", f"Moved to **{user_vc.name}**."), ephemeral=True)
                    info(f"[VOICE] join move guild {interaction.guild.id} to {user_vc.id} by {interaction.user.id}")
                    return
                except Exception as e:
                    await interaction.response.send_message(embed=error_embed("Move failed", str(e)[:300]), ephemeral=True)
                    return
        # Pre-check voice deps with runtime auto-install — fixes "davey library needed" / "PyNaCl library needed"
        # Defer early (pip install may take 10-20s)
        if not interaction.response.is_done():
            await interaction.response.defer(ephemeral=True)
        # Ensure both PyNaCl and davey are available; auto-install if missing
        ok, log = await _ensure_voice_deps_runtime()
        if not ok:
            # Auto-install failed — show hint + technical log
            e_embed = error_embed("Join failed — voice deps missing", _voice_dep_embed_hint())
            e_embed.add_field(name="Error", value=f"```{VOICE_DEPS_ERROR or log[:800]}```", inline=False)
            e_embed.add_field(name="Auto-install log", value=f"```{log[-800:]}```", inline=False)
            await interaction.followup.send(embed=e_embed, ephemeral=True)
            warn(f"[VOICE] /join abort guild {interaction.guild.id} deps still missing after auto-install: {log[:300]}")
            return
        # Now try to connect — if still raises voice dep error, retry auto-install once more then retry
        try:
            await user_vc.connect(reconnect=True, timeout=12, self_deaf=True)
            await interaction.followup.send(embed=success_embed("Joined", f"Joined **{user_vc.name}**. Use `/247` for 24/7 or `/leave` to leave."), ephemeral=True)
            info(f"[VOICE] join guild {interaction.guild.id} channel {user_vc.id} by {interaction.user.id}")
        except Exception as e:
            msg = str(e)
            low = msg.lower()
            is_voice_dep = "pynacl" in low or "nacl" in low or "davey" in low or ("voice" in low and ("library needed" in low or "could not" in low or "not installed" in low or "has_dave" in low or "has_nacl" in low))
            if is_voice_dep:
                warn(f"[VOICE] Join failed voice dep (retry auto-install) guild {interaction.guild.id}: {msg}")
                # Retry auto-install once more
                ok2, log2 = await _ensure_voice_deps_runtime()
                if ok2:
                    try:
                        await user_vc.connect(reconnect=True, timeout=12, self_deaf=True)
                        await interaction.followup.send(embed=success_embed("Joined (after auto-install)", f"Joined **{user_vc.name}** after installing voice deps. Use `/247` for 24/7."), ephemeral=True)
                        info(f"[VOICE] join retry success guild {interaction.guild.id}")
                        return
                    except Exception as e2:
                        msg = str(e2)
                        low = msg.lower()
                        is_voice_dep = "pynacl" in low or "davey" in low or "nacl" in low
                        if is_voice_dep:
                            e_embed = error_embed("Join failed — voice deps missing (after retry)", _voice_dep_embed_hint())
                            e_embed.add_field(name="Error", value=f"```{msg[:600]}```", inline=False)
                            e_embed.add_field(name="Auto-install log", value=f"```{log2[-800:]}```", inline=False)
                            await interaction.followup.send(embed=e_embed, ephemeral=True)
                            return
                        else:
                            await interaction.followup.send(embed=error_embed("Join failed", msg[:400]), ephemeral=True)
                            return
                else:
                    e_embed = error_embed("Join failed — voice deps missing", _voice_dep_embed_hint())
                    e_embed.add_field(name="Error", value=f"```{msg[:600]}```", inline=False)
                    e_embed.add_field(name="Auto-install log", value=f"```{log2[-800:]}```", inline=False)
                    await interaction.followup.send(embed=e_embed, ephemeral=True)
            else:
                await interaction.followup.send(embed=error_embed("Join failed", msg[:400]), ephemeral=True)

    # ---------- /247 (only — /24-7 removed per spec) ----------
    @app_commands.command(name="247", description="Toggle 24/7 — bot stays in VC and rejoins on restart (shows Enable/Disable button)")
    async def two47(self, interaction: discord.Interaction):
        await self._handle_247(interaction)

    async def _handle_247(self, interaction: discord.Interaction):
        if not interaction.guild:
            await interaction.response.send_message(embed=error_embed("Guild only", "Use in a server."), ephemeral=True)
            return
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(embed=error_embed("Not in VC", "You must be in a voice channel to use `/247`. Join a VC first."), ephemeral=True)
            return
        user_vc = interaction.user.voice.channel
        bot_vc = interaction.guild.voice_client

        if bot_vc and bot_vc.is_connected() and bot_vc.channel.id != user_vc.id:
            await interaction.response.send_message(embed=error_embed("Wrong VC", f"Bot is in **{bot_vc.channel.name}**, you are in **{user_vc.name}**. Join the bot's VC to toggle 24/7."), ephemeral=True)
            return

        await _ensure_mongo()
        setting = await _get_247_setting(str(interaction.guild.id))
        currently_enabled = bool(setting and setting.get("enabled"))
        # Determine current channel for embed display
        if bot_vc and bot_vc.is_connected() and bot_vc.channel:
            current_channel = bot_vc.channel
        else:
            current_channel = user_vc

        embed = brand_embed(
            f"24/7 — {'Enabled 🟢' if currently_enabled else 'Disabled 🔴'}",
            f"**Server:** `{interaction.guild.name}`\n"
            f"**Channel:** `{current_channel.name}` (`{current_channel.id}`)\n"
            f"**Status:** `{'🟢 Enabled — bot will rejoin on restart & auto-reconnect if disconnected' if currently_enabled else '🔴 Disabled — bot leaves when empty / on restart'}`\n\n"
            f"Click the button below to `{'Disable' if currently_enabled else 'Enable'}` 24/7.\n"
            f"You must be in the same VC as the bot to toggle."
        )
        embed.add_field(name="How it works", value="When **Enabled**, bot stays in VC even when alone and **rejoins on restart/reload/disconnect**. Stored in `vc_247` collection. Enable joins your VC if bot not already there.", inline=False)
        if currently_enabled and setting and setting.get("channel_id"):
            embed.add_field(name="Stored", value=f"Guild `{setting['guild_id']}` → Channel `{setting['channel_id']}` • by <@{setting.get('set_by','?')}>", inline=False)
        view = Toggle247View(interaction.user.id, interaction.guild, currently_enabled, current_channel)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    # ---------- /leave ----------
    @app_commands.command(name="leave", description="Make bot leave VC (asks Yes/No confirmation)")
    async def leave(self, interaction: discord.Interaction):
        if not interaction.guild:
            await interaction.response.send_message(embed=error_embed("Guild only", "Use in a server."), ephemeral=True)
            return
        bot_vc = interaction.guild.voice_client
        if not bot_vc or not bot_vc.is_connected():
            await interaction.response.send_message(embed=error_embed("Not in VC", "Bot is not in a voice channel."), ephemeral=True)
            return
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(embed=error_embed("Not in VC", "You must be in a voice channel to make the bot leave."), ephemeral=True)
            return
        if interaction.user.voice.channel.id != bot_vc.channel.id:
            await interaction.response.send_message(embed=error_embed("Wrong VC", f"You must be in **{bot_vc.channel.name}** (bot's VC) to make it leave. You are in **{interaction.user.voice.channel.name}**."), ephemeral=True)
            return
        embed = brand_embed("Leave VC?", f"Bot is in **{bot_vc.channel.name}**.\nAre you sure you want it to leave?\n\nThis will also **disable 24/7** if enabled.")
        view = ConfirmLeaveView(interaction.user.id, interaction.guild)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

async def setup(bot):
    await bot.add_cog(VoiceCog(bot))
