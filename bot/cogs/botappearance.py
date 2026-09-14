"""
Project Raff — ELLEN AUTH — Bot Appearance Cog
/botappearance [name][avatar][avatar_url][banner][banner_url][bio] — per-guild appearance
- All fields optional, but at least one required (else show help + current)
- Restricted to premium auth users + auth owners
- Avatar/banner support both attachments and CDN links
Per-guild: nick + guild avatar via guild.me.edit
Global: banner + username + bio (bio stored per-guild + global, shown via presence & embed)
Bio note: Discord has no API to set bot "About Me" via token - we store bio in DB and apply as temporary presence (Playing <bio>) for immediate feedback.
"""
import discord
from discord import app_commands
from discord.ext import commands
import aiohttp
from config import settings
from api.helpers import get_client_by_discord, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, error_embed, success_embed
from common.webhook import log_admin
from common.console import info, warn

def _is_premium_or_owner(client: dict, discord_id: str) -> bool:
    if is_owner_discord(discord_id):
        return True
    if client and client.get("premium"):
        return True
    return False

async def _fetch_bytes_from_url(url: str) -> bytes | None:
    if not url or not url.startswith(("http://","https://")):
        return None
    try:
        async with aiohttp.ClientSession() as sess:
            async with sess.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    return None
                data = await resp.read()
                if len(data) > 8 * 1024 * 1024:
                    return None
                return data
    except:
        return None

async def _bytes_from_attachment(att: discord.Attachment) -> bytes | None:
    try:
        return await att.read()
    except:
        return None

class BotAppearanceCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="botappearance", description="Change bot's per-server appearance (premium+owner) — name/avatar/banner/bio")
    @app_commands.describe(
        name="New nickname in this server (or global username if no guild)",
        avatar="Avatar image file (PNG/JPG, <8MB) — per-server guild avatar",
        avatar_url="Avatar CDN URL (alternative to file)",
        banner="Banner image file (PNG/JPG, <8MB) — global banner",
        banner_url="Banner CDN URL (alternative to file)",
        bio="Bot bio / about me (stored per-guild, max 300 chars; use 'clear' to reset)"
    )
    async def botappearance(
        self,
        interaction: discord.Interaction,
        name: str | None = None,
        avatar: discord.Attachment | None = None,
        avatar_url: str | None = None,
        banner: discord.Attachment | None = None,
        banner_url: str | None = None,
        bio: str | None = None
    ):
        # Resolve if any field provided (None means not provided; "" or "   " treated as not provided except bio clear intent)
        # For avatar/banner Attachment, None = not provided, else provided.
        # For strings, None = not provided, "" = considered provided only if user explicitly passed empty to clear bio (Discord won't send "" though)
        has_name = name is not None and name.strip() != ""
        has_avatar = avatar is not None
        has_avatar_url = avatar_url is not None and avatar_url.strip() != ""
        has_banner = banner is not None
        has_banner_url = banner_url is not None and banner_url.strip() != ""
        has_bio = bio is not None  # including empty/clear intent
        has_any = any([has_name, has_avatar, has_avatar_url, has_banner, has_banner_url, has_bio])

        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(embed=error_embed("Guild only", "Use this command **in a server** (not DM) to change per-server appearance. The bot's nickname/avatar are per-server; banner/bio are global."), ephemeral=True)
            return

        # If no fields provided, show current appearance + help
        if not has_any:
            await init_mongo()
            # Try fetch current settings
            current_bio = None
            current_nick = guild.me.nick if guild.me else None
            try:
                from api.mongo import get_mongo
                m = get_mongo()
                doc = await m["guild_settings"].find_one({"guild_id": str(guild.id)})
                if doc:
                    current_bio = doc.get("bio")
                # also check global
                gdoc = await m["bot_config"].find_one({"_id": "global_bio"})
                if not current_bio and gdoc:
                    current_bio = gdoc.get("bio")
            except:
                pass
            e = brand_embed("Bot Appearance — Current", f"**Server:** `{guild.name}` (`{guild.id}`)\n**Bot nick:** `{current_nick or self.bot.user.name}`\n**Bot:** {self.bot.user.mention}")
            if current_bio:
                e.add_field(name="Current Bio (stored)", value=f"```{current_bio[:1000]}```", inline=False)
            else:
                e.add_field(name="Current Bio", value="`not set` — use `/botappearance bio:Your text`", inline=False)
            e.add_field(name="Usage", value="**You must provide at least one field:**\n`/botappearance name:MyBot`\n`/botappearance avatar:<file> banner:<file>`\n`/botappearance avatar_url:https://...`\n`/botappearance bio:Custom bot for Project Raff`\n`/botappearance bio:clear` — to clear bio", inline=False)
            e.add_field(name="Fields", value="`name`: 1-32 chars (per-server nick)\n`avatar`: file **or** `avatar_url`: CDN link (`https://...`)\n`banner`: file **or** `banner_url`: CDN link (global)\n`bio`: 1-300 chars, stored per-guild in DB", inline=False)
            e.add_field(name="Who can use?", value="Premium users (`/details` shows `premium: true`) and auth owners (`OWNER_IDS` in `.env`).", inline=False)
            e.set_footer(text="ELLEN AUTH • Bot Appearance • Premium+Owner only")
            await interaction.response.send_message(embed=e, ephemeral=True)
            return

        # Permission: premium or owner only
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not _is_premium_or_owner(client, str(interaction.user.id)):
            e = error_embed("Premium only", "This command is restricted to **premium** users and **auth owners**.\n\nYour `premium` is `false`. Upgrade via owner: `/client-set-premium @you true` or contact support.")
            if client:
                e.add_field(name="Your status", value=f"premium `{client.get('premium', False)}` • owner `{is_owner_discord(str(interaction.user.id))}`", inline=False)
            await interaction.response.send_message(embed=e, ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        # Validate name
        if name is not None and name.strip() != "":
            name = name.strip()
            if len(name) < 1 or len(name) > 32:
                await interaction.followup.send(embed=error_embed("Invalid name", "Name must be 1-32 characters."), ephemeral=True)
                return
        elif name is not None and name.strip() == "":
            name = None  # ignore empty

        # Validate bio intent (including clear)
        bio_action = None  # "set" or "clear" or None
        bio_stripped = None
        if bio is not None:
            # bio provided (could be "clear", "reset", "none", "" or actual text)
            raw = bio.strip()
            if raw == "" or raw.lower() in ("clear", "reset", "none", "remove"):
                bio_action = "clear"
                bio_stripped = ""
            else:
                bio_stripped = raw
                if len(bio_stripped) > 300:
                    await interaction.followup.send(embed=error_embed("Bio too long", f"Bio max 300 characters (you sent {len(bio_stripped)})."), ephemeral=True)
                    return
                bio_action = "set"

        # Resolve avatar bytes: prefer attachment over URL
        avatar_bytes = None
        avatar_source = None
        if avatar is not None:
            avatar_bytes = await _bytes_from_attachment(avatar)
            avatar_source = f"attachment {avatar.filename}"
            if avatar_bytes is None:
                await interaction.followup.send(embed=error_embed("Avatar download failed", f"Could not read attachment `{avatar.filename}`."), ephemeral=True)
                return
            if len(avatar_bytes) < 10:
                await interaction.followup.send(embed=error_embed("Invalid avatar", "Attachment is empty or too small."), ephemeral=True)
                return
        elif avatar_url is not None and avatar_url.strip() != "":
            avatar_url = avatar_url.strip()
            if not avatar_url.startswith(("http://","https://")):
                await interaction.followup.send(embed=error_embed("Invalid avatar URL", "URL must start with `https://`."), ephemeral=True)
                return
            avatar_bytes = await _fetch_bytes_from_url(avatar_url)
            avatar_source = f"url {avatar_url[:40]}..."
            if avatar_bytes is None:
                await interaction.followup.send(embed=error_embed("Avatar URL failed", f"Could not download image from URL. Check CDN link is public and <8MB."), ephemeral=True)
                return

        # Resolve banner bytes similarly
        banner_bytes = None
        banner_source = None
        if banner is not None:
            banner_bytes = await _bytes_from_attachment(banner)
            banner_source = f"attachment {banner.filename}"
            if banner_bytes is None:
                await interaction.followup.send(embed=error_embed("Banner download failed", f"Could not read `{banner.filename}`."), ephemeral=True)
                return
        elif banner_url is not None and banner_url.strip() != "":
            banner_url = banner_url.strip()
            if not banner_url.startswith(("http://","https://")):
                await interaction.followup.send(embed=error_embed("Invalid banner URL", "URL must start with `https://`."), ephemeral=True)
                return
            banner_bytes = await _fetch_bytes_from_url(banner_url)
            banner_source = f"url {banner_url[:40]}..."
            if banner_bytes is None:
                await interaction.followup.send(embed=error_embed("Banner URL failed", "Could not download from URL."), ephemeral=True)
                return

        # Apply changes
        applied = []
        errors = []

        # 1) Name -> per-guild nickname (guild.me.edit nick)
        if name is not None:
            try:
                await guild.me.edit(nick=name)
                applied.append(f"**Name** → `{name}` (per-server nick in **{guild.name}**)")
            except discord.Forbidden:
                errors.append("Name: missing `Manage Nicknames` or hierarchy (bot role must be above its own nick)")
                # Try global username as fallback
                try:
                    await self.bot.user.edit(username=name)
                    applied.append(f"**Name** → `{name}` (global username fallback)")
                except Exception as e2:
                    errors.append(f"Name global fallback failed: {e2}")
            except Exception as e:
                try:
                    await self.bot.user.edit(username=name)
                    applied.append(f"**Name** → `{name}` (global username, per-guild nick failed: {e})")
                except Exception as e2:
                    errors.append(f"Name failed: {e2}")

        # 2) Avatar -> per-guild avatar (guild.me.edit avatar)
        if avatar_bytes is not None:
            try:
                await guild.me.edit(avatar=avatar_bytes)
                applied.append(f"**Avatar** → updated from {avatar_source} (per-server in **{guild.name}**)")
            except discord.Forbidden:
                errors.append("Avatar: missing permission to change guild avatar (try moving bot role higher)")
                try:
                    await self.bot.user.edit(avatar=avatar_bytes)
                    applied.append(f"**Avatar** → global avatar updated (guild avatar not permitted, used global)")
                except Exception as e2:
                    errors.append(f"Avatar global also failed: {e2}")
            except Exception as e:
                errors.append(f"Avatar failed: {e}")
                try:
                    await self.bot.user.edit(avatar=avatar_bytes)
                    applied.append(f"**Avatar** → global avatar updated (fallback)")
                except:
                    pass

        # 3) Banner -> global (bot.user.edit banner)
        if banner_bytes is not None:
            try:
                await self.bot.user.edit(banner=banner_bytes)
                applied.append(f"**Banner** → global banner updated from {banner_source}")
            except discord.Forbidden:
                errors.append("Banner: bot cannot change banner (needs Nitro/bot banner feature)")
            except Exception as e:
                errors.append(f"Banner global edit failed: {e} — stored for reference")

        # 4) Bio -> stored per-guild in DB + global fallback + presence feedback
        if bio_action == "set":
            bio_val = bio_stripped
            try:
                from api.mongo import get_mongo
                import datetime as dt
                m = get_mongo()
                await m["guild_settings"].update_one(
                    {"guild_id": str(guild.id)},
                    {"$set": {"bio": bio_val, "bio_updated_by": str(interaction.user.id), "bio_updated_at": dt.datetime.now(dt.timezone.utc), "guild_name": guild.name}},
                    upsert=True
                )
                await m["bot_config"].update_one(
                    {"_id": "global_bio"},
                    {"$set": {"bio": bio_val, "guild_id": str(guild.id), "updated_by": str(interaction.user.id), "updated_at": dt.datetime.now(dt.timezone.utc)}},
                    upsert=True
                )
                applied.append(f"**Bio** → `{bio_val[:60]}{'...' if len(bio_val)>60 else ''}` (stored per-server in DB)")
                # Immediate presence feedback (will rotate after 10s via main.py rotation)
                try:
                    from config import settings as _s
                    if _s.bot_status_resolved != "streaming":
                        await self.bot.change_presence(
                            status=discord.Status.online,
                            activity=discord.Activity(type=discord.ActivityType.playing, name=bio_val[:128])
                        )
                        applied.append(f"**Bio** → presence temporarily `Playing {bio_val[:40]}` (rotates every 10s)")
                except Exception as pe:
                    warn(f"Bio presence set failed: {pe}")
            except Exception as e:
                errors.append(f"Bio store failed: {e}")
        elif bio_action == "clear":
            try:
                from api.mongo import get_mongo
                m = get_mongo()
                await m["guild_settings"].update_one(
                    {"guild_id": str(guild.id)},
                    {"$unset": {"bio": "", "bio_updated_by": "", "bio_updated_at": ""}},
                )
                # Only clear global if this guild was the source
                try:
                    g = await m["bot_config"].find_one({"_id": "global_bio"})
                    if g and g.get("guild_id") == str(guild.id):
                        await m["bot_config"].delete_one({"_id": "global_bio"})
                except:
                    pass
                applied.append("**Bio** → cleared (per-server)")
            except Exception as e:
                errors.append(f"Bio clear failed: {e}")

        # Persist overall per-guild appearance in DB for audit
        try:
            from api.mongo import get_mongo
            import datetime as dt
            m = get_mongo()
            await m["guild_settings"].update_one(
                {"guild_id": str(guild.id)},
                {"$set": {
                    "guild_name": guild.name,
                    "last_botappearance_by": str(interaction.user.id),
                    "last_update": dt.datetime.now(dt.timezone.utc),
                    "last_name": name,
                    "last_avatar_source": avatar_source,
                    "last_banner_source": banner_source,
                    "last_bio_action": bio_action,
                }, "$setOnInsert": {"created_at": dt.datetime.now(dt.timezone.utc)}},
                upsert=True
            )
        except:
            pass

        # Build response embed
        if applied or errors:
            e = brand_embed("Bot Appearance Updated", f"**Server:** `{guild.name}` (`{guild.id}`)\n**By:** <@{interaction.user.id}>")
            if applied:
                e.add_field(name="Applied", value="\n".join(applied)[:1024], inline=False)
            if errors:
                e.add_field(name="Notes / Errors", value="\n".join(errors)[:1024], inline=False)
            e.add_field(name="Note", value="Name/avatar are **per-server** (this guild only). Banner is **global** (all guilds). Bio is stored per-server in DB (`guild_settings.bio`) and global fallback (`bot_config`), shown in `/botappearance` and as temporary presence. Discord has no bot BIO API - presence is best visible feedback.", inline=False)
            e.set_footer(text="ELLEN AUTH • Bot Appearance • Premium+Owner only")
            await interaction.followup.send(embed=e, ephemeral=True)
            try:
                info(f"[BOTAPPEAR] guild {guild.id} by {interaction.user.id} applied {len(applied)} errors {len(errors)}")
                await log_admin("Bot Appearance", str(interaction.user.id), guild.name, f"guild {guild.id} name={name or '—'} avatar={bool(avatar_bytes)} banner={bool(banner_bytes)} bio={bio_action}")
            except:
                pass
        else:
            await interaction.followup.send(embed=error_embed("No changes", "No valid fields were applied."), ephemeral=True)

async def setup(bot):
    await bot.add_cog(BotAppearanceCog(bot))
