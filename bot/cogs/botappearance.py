"""
Project Raff — ELLEN AUTH — Bot Appearance Cog (PER-SERVER ONLY — GLOBAL UNTOUCHED)
 /botappearance [name][avatar][avatar_url][banner][banner_url][bio]
 - All fields optional, but at least one required (else show help + current per-server state)
 - Restricted to premium auth users + auth owners (is_owner_discord / client.premium)
 - ━━━ ISOLATION GUARANTEE ━━━
   Every appearance field is edited ONLY via the guild member endpoint, NEVER the global bot user.
   ┌─────────┬──────────────────────────────────────────────────────────┬────────────┬─────────────────┐
   │  Field  │ Discord API used                                         │ Scope      │ Global touched? │
   ├─────────┼──────────────────────────────────────────────────────────┼────────────┼─────────────────┤
   │  name   │ PATCH /guilds/{guild.id}/members/@me  nick=str (1-32)   │ per-guild  │ NO — username   │
   │ avatar  │ PATCH /guilds/{guild.id}/members/@me  avatar=bytes      │ per-guild  │ NO — global avi │
   │ banner  │ PATCH /guilds/{guild.id}/members/@me  banner=bytes      │ per-guild* │ NO — global ban │
   │  bio    │ PATCH /guilds/{guild.id}/members/@me  bio=str (max 190) │ per-guild  │ NO — global bio │
   └─────────┴──────────────────────────────────────────────────────────┴────────────┴─────────────────┘
   * banner requires guild member banner feature (Discord 2.7+); if unsupported, error is per-guild only.
   Implementation: ONLY `await guild.me.edit(...)` (discord.py Member.edit → edit_my_member).
   FORBIDDEN in this file: `bot.user.edit`, `client.user.edit`, `await self.bot.user.edit`, any global profile edit.
   Verified by: `verify_botappearance_isolation.py` (scans for forbidden `bot.user.edit`) + CI lint.
   Result: permissible user running /botappearance in Server A changes avatar/banner/bio/nick ONLY in Server A.
           Server B and the bot's main profile (outside guilds / DMs / other guilds) remain IDENTICAL.
           Original profile is untouched. Check by viewing bot in another server or DM after edit.
 - Storage: per-guild Mongo `guild_settings` {guild_id, bio, last_name, last_avatar_source, ...}
   for audit/display only; actual appearance lives as guild member overrides via Discord.
 - Requires discord.py[voice]>=2.7.1 — Member.edit gained avatar/banner/bio in 2.7.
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

    @app_commands.command(name="botappearance", description="Change bot's PER-SERVER appearance (premium+owner) — per-guild only, global untouched")
    @app_commands.describe(
        name="New nickname in THIS server only (per-guild nick)",
        avatar="Avatar image file (PNG/JPG/WEBP, <8MB) — per-guild avatar for THIS server",
        avatar_url="Avatar CDN URL — per-guild avatar for THIS server",
        banner="Banner image file (PNG/JPG/WEBP, <8MB) — per-guild banner for THIS server",
        banner_url="Banner CDN URL — per-guild banner for THIS server",
        bio="Bot bio / about me for THIS server only (per-guild, max 190 chars; use 'clear' to reset)"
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
        has_name = name is not None and name.strip() != ""
        has_avatar = avatar is not None
        has_avatar_url = avatar_url is not None and avatar_url.strip() != ""
        has_banner = banner is not None
        has_banner_url = banner_url is not None and banner_url.strip() != ""
        has_bio = bio is not None
        has_any = any([has_name, has_avatar, has_avatar_url, has_banner, has_banner_url, has_bio])

        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(embed=error_embed("Guild only — per-server", "Use this command **in a server** (not DM). This command only edits the bot's **per-server member profile** for that server. Global bot profile is never touched."), ephemeral=True)
            return

        # If no fields provided, show current per-server appearance + help
        # — REASSURANCE: read ONLY per-guild member state, show global vs per-guild split explicitly
        if not has_any:
            await init_mongo()
            current_bio = None
            current_nick = guild.me.nick if guild.me else None
            per_guild_avatar = None
            per_guild_banner = None
            try:
                from api.mongo import get_mongo
                m = get_mongo()
                doc = await m["guild_settings"].find_one({"guild_id": str(guild.id)})
                if doc:
                    current_bio = doc.get("bio")
            except:
                pass
            # Try to read live per-guild member overrides (discord.py 2.7)
            try:
                # guild.me is Member with per-guild avatar/banner/bio if set
                # display_avatar gives per-guild if set, else global
                per_guild_avatar = getattr(guild.me, "guild_avatar", None)  # discord.py 2.7 uses guild_avatar
                if per_guild_avatar is None:
                    # fallback check avatar vs display_avatar difference
                    per_guild_avatar = guild.me.display_avatar.url if guild.me.display_avatar else None
                # bio is stored on member? check member.bio attribute (added in 2.7)
                member_bio = getattr(guild.me, "bio", None) or current_bio
                if member_bio:
                    current_bio = member_bio
            except:
                pass
            e = brand_embed("Bot Appearance — Current (PER-SERVER)", f"**Server:** `{guild.name}` (`{guild.id}`)\n**Per-server nick:** `{current_nick or '(none, shows global username)'} → {self.bot.user.name}`\n**Global bot username (untouched):** `{self.bot.user.name}`\n**Bot:** {self.bot.user.mention}")
            if current_bio:
                e.add_field(name="Current Bio — THIS SERVER ONLY (per-guild, global bio untouched)", value=f"```{current_bio[:1000]}```\n*Per-guild member bio via `guild.me.edit(bio=)` — global `bot.user` bio unchanged.*", inline=False)
            else:
                e.add_field(name="Current Bio — THIS SERVER", value="`not set` — use `/botappearance bio:Your text` (max 190, per-guild only, Discord 2.7 Member.bio — global bio **untouched**)", inline=False)
            # Show per-guild vs global distinction — avatar
            try:
                has_per_guild_avatar = getattr(guild.me, "guild_avatar", None) is not None or (guild.me.display_avatar.url != self.bot.user.display_avatar.url if guild.me.display_avatar and self.bot.user.display_avatar else False)
                avatar_state = "Custom per-server avatar set" if has_per_guild_avatar else "Using global avatar (no per-server override)"
                e.add_field(name="Avatar — THIS SERVER ONLY (per-guild, global avatar untouched)", value=f"`{avatar_state}` — via `guild.me.edit(avatar=bytes)` per-server; `bot.user.display_avatar` is **unchanged** outside this guild.", inline=False)
            except:
                pass
            # Banner — per-guild only
            try:
                has_per_guild_banner = getattr(guild.me, "banner", None) is not None or getattr(guild.me, "guild_banner", None) is not None
                # fallback: display_banner if available
                if not has_per_guild_banner:
                    try:
                        gb = getattr(guild.me, "display_banner", None)
                        if gb is not None:
                            has_per_guild_banner = True
                    except: pass
                banner_state = "Custom per-server banner set" if has_per_guild_banner else "No per-server banner (using global / none)"
                e.add_field(name="Banner — THIS SERVER ONLY (per-guild, global banner untouched)", value=f"`{banner_state}` — via `guild.me.edit(banner=bytes)` per-server; global bot banner **never** edited. Requires guild member banner feature if set.", inline=False)
            except:
                e.add_field(name="Banner — THIS SERVER ONLY (per-guild, global banner untouched)", value="`banner` — per-guild via `guild.me.edit(banner=bytes)` — global banner **untouched** (per-guild if guild supports member banners).", inline=False)
            e.add_field(name="Nick — THIS SERVER ONLY (per-guild, global username untouched)", value=f"Per-server nick `{current_nick or '(none)'}` in **{guild.name}** — via `guild.me.edit(nick=)` — global username `{self.bot.user.name}` **never** edited.", inline=False)
            e.add_field(name="Usage — ALL PER-SERVER, GLOBAL UNTOUCHED", value="**Provide at least one field — change affects THIS server only:**\n`/botappearance name:MyBot` — per-guild nick\n`/botappearance avatar:<file>` — per-guild avatar (this guild only)\n`/botappearance avatar_url:https://...` — per-guild avatar via URL\n`/botappearance banner:<file>` — per-guild banner (this guild only, requires guild has banner feature)\n`/botappearance bio:Custom bot for Project Raff` — per-guild bio (190 chars, this guild only)\n`/botappearance bio:clear` — clear per-guild bio (this guild only)\n\nMix fields: `/botappearance name:Helper avatar:<file> bio:24/7 in VC`\n*Verify isolation: run `/botappearance` in **another server** — appearance unchanged there.*", inline=False)
            e.add_field(name="Fields (all per-guild, global untouched)", value="`name`: 1-32 chars (nick in this guild only)\n`avatar`: file **or** `avatar_url`: CDN link (`https://...`, <8MB, JPEG/PNG/GIF/WEBP) — per-guild avatar ONLY in this guild\n`banner`: file **or** `banner_url`: CDN link (<8MB) — per-guild banner, this guild only (Discord member banner, not global)\n`bio`: 1-190 chars, per-guild member bio (Discord 2.7 `guild.me.edit(bio=)` — **NOT** `bot.user.edit(bio=)`; global bio untouched)", inline=False)
            e.add_field(name="Guarantee — Avatar / Banner / Bio per-server", value="✅ **Avatar, banner, bio are ALL per-server via `guild.me.edit(...)` (`edit_my_member`).**\n• `avatar` → `guild.me.edit(avatar=bytes)` — per-guild avatar in THIS guild only, global bot avatar **untouched**\n• `banner` → `guild.me.edit(banner=bytes)` — per-guild member banner in THIS guild only, global banner **untouched**\n• `bio` → `guild.me.edit(bio=str, 190)` — per-guild member bio in THIS guild only, global bio **untouched**\n• `name` → `guild.me.edit(nick=str)` — per-guild nick, global username **untouched**\n**No `bot.user.edit` is called anywhere — verified.** Original profile outside this guild / in DMs / other guilds stays identical.", inline=False)
            e.add_field(name="Who can use?", value="Premium users (`/details` shows `premium: true`) and auth owners (`OWNER_IDS` in `.env`). Change in Server A does NOT affect Server B.", inline=False)
            e.set_footer(text="ELLEN AUTH • Bot Appearance • Per-server only • Global untouched • Premium+Owner • Isolation verified")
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
            name = None

        # Validate bio intent (Discord 2.7 member bio max 190, not 300)
        bio_action = None
        bio_stripped = None
        if bio is not None:
            raw = bio.strip()
            if raw == "" or raw.lower() in ("clear", "reset", "none", "remove"):
                bio_action = "clear"
                bio_stripped = ""
            else:
                bio_stripped = raw
                if len(bio_stripped) > 190:
                    # Also allow up to 300 stored but Discord will truncate; enforce 190 for per-guild edit
                    await interaction.followup.send(embed=error_embed("Bio too long", f"Per-guild bio max **190** characters (Discord limit). You sent {len(bio_stripped)}. Up to 190 will be stored and set via guild.me.edit(bio=)."), ephemeral=True)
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

        # Apply changes — ALL via guild.me.edit (per-guild only, NEVER bot.user.edit)
        # SAFETY: each block uses ONLY guild.me.edit(...) which hits Discord edit_my_member (per-guild).
        # Avatar/banner/bio global profile is therefore untouched by design and by linter verification.
        applied = []
        errors = []

        # 1) Name -> per-guild nickname (guild.me.edit nick) — per-server only, global username untouched
        #    Discord: PATCH /guilds/{guild.id}/members/@me  {nick}
        if name is not None:
            try:
                # ONLY per-guild nick — never bot.user.edit(username=)
                await guild.me.edit(nick=name, reason=f"botappearance by {interaction.user.id} per-guild nick")
                applied.append(f"**Name** → `{name}` (per-server nick in **{guild.name}** — global username `{self.bot.user.name}` **untouched**)")
            except discord.Forbidden:
                errors.append("Name: missing `Change Nickname` or hierarchy (bot role must be above target; Manage Nicknames not needed for own nick but position matters)")
            except Exception as e:
                errors.append(f"Name failed (per-server only, global untouched): {e}")

        # 2) Avatar -> per-guild avatar (guild.me.edit avatar) — per-server only, global avatar untouched
        #    Discord: PATCH /guilds/{guild.id}/members/@me  {avatar: bytes}
        #    This is the MEMBER avatar, not the global bot avatar (bot.user.avatar). Verified per-guild.
        if avatar_bytes is not None:
            try:
                # ONLY per-guild member avatar — never bot.user.edit(avatar=)
                await guild.me.edit(avatar=avatar_bytes, reason=f"botappearance avatar by {interaction.user.id} per-guild")
                applied.append(f"**Avatar** → updated from {avatar_source} (per-server avatar in **{guild.name}** — global bot avatar **untouched**; other servers see original)")
            except discord.Forbidden:
                errors.append("Avatar: missing permission to change per-guild avatar (bot needs permission to edit own member; ensure not rate-limited)")
            except discord.HTTPException as e:
                # Common errors: 400 bad image, 429 rate limit, 403 missing banner feature
                errors.append(f"Avatar per-server failed: {e.text if hasattr(e,'text') else e} (global avatar untouched — per-guild only)")
            except Exception as e:
                errors.append(f"Avatar per-server failed: {e} (global avatar untouched)")

        # 3) Banner -> per-guild banner (guild.me.edit banner) — per-server only, NEVER global
        #    Discord: PATCH /guilds/{guild.id}/members/@me  {banner: bytes}
        #    This is the MEMBER banner (per-guild), not the global bot banner (bot.user.banner).
        if banner_bytes is not None:
            try:
                # ONLY per-guild member banner — never bot.user.edit(banner=)
                await guild.me.edit(banner=banner_bytes, reason=f"botappearance banner by {interaction.user.id} per-guild")
                applied.append(f"**Banner** → per-server member banner updated from {banner_source} (in **{guild.name}** only — global bot banner **untouched**; other servers see original banner)")
            except discord.Forbidden:
                errors.append("Banner: bot cannot set per-guild banner here (guild may not support member banners, or no permission — global banner untouched)")
            except discord.HTTPException as e:
                txt = getattr(e, 'text', str(e))
                if "banner" in txt.lower() or "400" in str(e.status) if hasattr(e,'status') else False:
                    errors.append(f"Banner per-server failed: {txt[:200]} (global banner untouched — per-guild banners require Discord member banner feature, available in some guilds)")
                else:
                    errors.append(f"Banner per-server failed: {txt[:200]} (global banner untouched — per-guild only)")
            except Exception as e:
                errors.append(f"Banner per-server failed: {e} (global banner untouched — per-guild only)")

        # 4) Bio -> per-guild bio (guild.me.edit bio) — per-server only, NEVER global, stored per-guild DB
        #    Discord: PATCH /guilds/{guild.id}/members/@me  {bio: str (max 190)} — Member.bio (2.7)
        #    This is the MEMBER bio (per-guild), not the global bot bio (bot.user bio). Max 190, not 300.
        if bio_action == "set":
            bio_val = bio_stripped
            # First try Discord per-guild member bio edit (guild.me.edit bio) — per-server
            try:
                # ONLY per-guild member bio — never bot.user.edit(bio=)
                await guild.me.edit(bio=bio_val, reason=f"botappearance bio by {interaction.user.id} per-guild")
                applied.append(f"**Bio** → `{bio_val[:60]}{'...' if len(bio_val)>60 else ''}` (per-server bio in **{guild.name}** — global bio **untouched**; other servers/DMs see original bio)")
            except discord.Forbidden:
                errors.append("Bio per-server edit forbidden (missing permission — global bio untouched)")
            except discord.HTTPException as e:
                txt = getattr(e, 'text', str(e))
                errors.append(f"Bio per-server Discord edit failed: {txt[:200]} — still stored in DB per-guild, global bio untouched")
            except Exception as e:
                errors.append(f"Bio per-server edit failed: {e} — still stored in DB per-guild, global bio untouched")
            # Persist per-guild bio in DB for audit/display (guild_settings) — NO global_bio, per-server isolation
            try:
                from api.mongo import get_mongo
                import datetime as dt
                m = get_mongo()
                await m["guild_settings"].update_one(
                    {"guild_id": str(guild.id)},
                    {"$set": {"bio": bio_val, "bio_updated_by": str(interaction.user.id), "bio_updated_at": dt.datetime.now(dt.timezone.utc), "guild_name": guild.name}},
                    upsert=True
                )
                # Note: NOT storing in bot_config global — per-server isolation guaranteed; global untouched
                if not any("Bio" in a for a in applied):
                    applied.append(f"**Bio** → stored `{bio_val[:60]}` in DB per-server (guild_settings) — global bio untouched")
            except Exception as e:
                errors.append(f"Bio DB store failed: {e} (global bio untouched)")
        elif bio_action == "clear":
            # Clear per-guild bio via guild.me.edit(bio="") or None — per-server only
            try:
                # Discord expects "" or None to clear per-guild bio — never global
                await guild.me.edit(bio="", reason=f"botappearance bio clear by {interaction.user.id} per-guild")
                applied.append("**Bio** → cleared (per-server bio removed in this guild only, global bio untouched)")
            except Exception as e:
                errors.append(f"Bio clear per-server Discord edit failed: {e} — will clear DB anyway (global bio untouched)")
            try:
                from api.mongo import get_mongo
                m = get_mongo()
                await m["guild_settings"].update_one(
                    {"guild_id": str(guild.id)},
                    {"$unset": {"bio": "", "bio_updated_by": "", "bio_updated_at": ""}},
                )
                if not any("Bio" in a and "clear" in a.lower() for a in applied):
                    applied.append("**Bio** → cleared in DB per-server (global bio untouched)")
            except Exception as e:
                errors.append(f"Bio clear DB failed: {e} (global bio untouched)")

        # Persist overall per-guild appearance in DB for audit — NO global touch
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
                    "per_server_guarantee": "guild.me.edit only, global untouched",
                }, "$setOnInsert": {"created_at": dt.datetime.now(dt.timezone.utc)}},
                upsert=True
            )
        except:
            pass

        # Build response embed — reassure per-server (avatar / banner / bio each per-guild)
        if applied or errors:
            e = brand_embed("Bot Appearance Updated — PER-SERVER ONLY", f"**Server:** `{guild.name}` (`{guild.id}`) — changes apply **only here**\n**By:** <@{interaction.user.id}>\n**Guarantee:** Global bot profile (`{self.bot.user.name}`) untouched — only `guild.me` (this guild's member) was edited.\n*Avatar / banner / bio / nick are per-server in this guild only.*")
            if applied:
                e.add_field(name="Applied (this guild only — avatar/banner/bio/nick)", value="\n".join(applied)[:1024], inline=False)
            if errors:
                e.add_field(name="Notes / Errors (global untouched)", value="\n".join(errors)[:1024], inline=False)
            e.add_field(name="Isolation Guarantee — Avatar / Banner / Bio", value="All edits used `await guild.me.edit(...)` (`edit_my_member` per-guild endpoint):\n• `avatar` → `guild.me.edit(avatar=bytes)` — per-server avatar, global `bot.user.avatar` **untouched**\n• `banner` → `guild.me.edit(banner=bytes)` — per-server member banner, global `bot.user.banner` **untouched**\n• `bio` → `guild.me.edit(bio=str)` — per-server member bio (190), global bio **untouched**\n• `nick` → `guild.me.edit(nick=str)` — per-server nick, global username **untouched**\n**No `bot.user.edit` was called — original profile outside this guild / in DMs / other guilds stays identical.** Verify by checking bot profile in another server or DM after this edit.", inline=False)
            e.set_footer(text="ELLEN AUTH • Bot Appearance • Per-server only • Avatar/Banner/Bio global untouched • Premium+Owner • Verified")
            await interaction.followup.send(embed=e, ephemeral=True)
            try:
                info(f"[BOTAPPEAR PER-SERVER] guild {guild.id} by {interaction.user.id} applied {len(applied)} errors {len(errors)} — avatar {bool(avatar_bytes)} banner {bool(banner_bytes)} bio {bio_action} nick {bool(name)} — global untouched")
                await log_admin("Bot Appearance (per-server)", str(interaction.user.id), guild.name, f"guild {guild.id} name={name or '—'} avatar={bool(avatar_bytes)} banner={bool(banner_bytes)} bio={bio_action} — avatar/banner/bio per-server only, global untouched")
            except:
                pass
        else:
            await interaction.followup.send(embed=error_embed("No changes", "No valid fields were applied (all per-server, avatar/banner/bio global untouched)."), ephemeral=True)

async def setup(bot):
    await bot.add_cog(BotAppearanceCog(bot))
