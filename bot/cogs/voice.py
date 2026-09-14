"""
Project Raff — ELLEN AUTH — Voice Cog
/join, /247 (prefer /247, fallback /24-7), /leave — VC 24/7 marketing + reconnect on restart
- All checks: user must be in VC, bot must be in same VC for leave/toggle, perms, etc.
- /247 shows Enable/Disable button, stores per-guild 24/7 in Mongo, rejoin on restart + auto-reconnect if disconnected
"""
import discord
from discord import app_commands
from discord.ext import commands
import asyncio
from config import settings
from api.mongo import init_mongo, get_mongo
from api.helpers import get_client_by_discord, is_owner_discord
from bot.embeds import brand_embed, error_embed, success_embed
from common.console import info, warn, success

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
        doc = {
            "guild_id": str(guild_id),
            "channel_id": str(channel_id) if channel_id else None,
            "enabled": bool(enabled),
            "set_by": str(set_by),
            "updated_at": dt.datetime.now(dt.timezone.utc),
        }
        if enabled:
            doc["created_at"] = dt.datetime.now(dt.timezone.utc)
        await m["vc_247"].update_one({"guild_id": str(guild_id)}, {"$set": doc, "$setOnInsert": {"created_at": dt.datetime.now(dt.timezone.utc)}}, upsert=True)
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
            # Enable
            if not bot_vc or not bot_vc.is_connected():
                try:
                    # Check perms before join
                    perms = user_vc.permissions_for(self.guild.me)
                    if not perms.connect or not perms.speak:
                        await interaction.response.send_message(embed=error_embed("No permission", f"Bot cannot `Connect`/`Speak` in **{user_vc.name}**."), ephemeral=True)
                        return
                    await user_vc.connect(reconnect=True, timeout=10, self_deaf=True)
                    info(f"[VOICE] 247 enable join guild {self.guild.id} channel {user_vc.id} by {self.author_id}")
                    bot_vc = self.guild.voice_client
                except Exception as e:
                    await interaction.response.send_message(embed=error_embed("Join failed", f"Could not join **{user_vc.name}**: {e}"[:300]), ephemeral=True)
                    return
            else:
                if bot_vc.channel.id != user_vc.id:
                    await interaction.response.send_message(embed=error_embed("Wrong VC", f"Bot is in **{bot_vc.channel.name}**, you are in **{user_vc.name}**. Join the bot's VC to toggle."), ephemeral=True)
                    return
            # Persist
            target_channel_id = user_vc.id
            # Use bot_vc channel if already there (same as user_vc anyway)
            if bot_vc and bot_vc.is_connected() and bot_vc.channel:
                target_channel_id = bot_vc.channel.id
            await _set_247(self.guild.id, target_channel_id, True, self.author_id)
            self.enabled = True
            self.toggle_btn.label = "Disable 24/7"
            self.toggle_btn.style = discord.ButtonStyle.danger
            try:
                self.toggle_btn.emoji = discord.PartialEmoji(name="🔴")
            except:
                pass
            await interaction.response.send_message(embed=success_embed("24/7 Enabled", f"Bot will stay in **{user_vc.name}** 24/7 and rejoin on restart/reload."), ephemeral=True)
            try:
                # Edit original message to reflect new state (button toggle)
                await interaction.message.edit(view=self)
            except:
                pass
        else:
            await _clear_247(self.guild.id)
            self.enabled = False
            self.toggle_btn.label = "Enable 24/7"
            self.toggle_btn.style = discord.ButtonStyle.success
            try:
                self.toggle_btn.emoji = discord.PartialEmoji(name="🟢")
            except:
                pass
            await interaction.response.send_message(embed=success_embed("24/7 Disabled", "Bot will no longer auto-rejoin on restart. Use `/leave` to make it leave now, or it will stay until you move it."), ephemeral=True)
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
        try:
            await interaction.response.defer(ephemeral=True)
            await user_vc.connect(reconnect=True, timeout=10, self_deaf=True)
            await interaction.followup.send(embed=success_embed("Joined", f"Joined **{user_vc.name}**. Use `/247` for 24/7 or `/leave` to leave."), ephemeral=True)
            info(f"[VOICE] join guild {interaction.guild.id} channel {user_vc.id} by {interaction.user.id}")
        except Exception as e:
            msg = str(e)
            if "PyNaCl" in msg or "voice" in msg.lower():
                msg += " (install PyNaCl: pip install PyNaCl)"
            await interaction.followup.send(embed=error_embed("Join failed", msg[:400]), ephemeral=True)

    # ---------- /247 ----------
    @app_commands.command(name="247", description="Toggle 24/7 — bot stays in VC and rejoins on restart (shows Enable/Disable button)")
    async def two47(self, interaction: discord.Interaction):
        await self._handle_247(interaction)

    @app_commands.command(name="24-7", description="Toggle 24/7 — bot stays in VC and rejoins on restart (shows Enable/Disable button)")
    async def two47_dash(self, interaction: discord.Interaction):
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
