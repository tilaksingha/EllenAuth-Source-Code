# Bot Appearance — Per-Server Isolation Guarantee

> **Reassurance:** `/botappearance` is **per-server only**. If a permissible user (premium or `OWNER_IDS`) runs it in a server, the bot's appearance changes **only in that specific server**. The bot's **original / global / main profile** (username, avatar, banner, bio outside that guild — in DMs, other servers, global profile) is **untouched / unchanged**.

## Guarantee Table — Avatar / Banner / Bio / Nick

| Field | What changes | Discord API used | Scope | Global profile touched? | Code |
|-------|--------------|------------------|-------|-------------------------|------|
| **Avatar** | Bot's avatar in that server only | `PATCH /guilds/{guild.id}/members/@me` `avatar=bytes` via `await guild.me.edit(avatar=bytes)` | **Per-guild (member avatar)** | **NO** — `bot.user.avatar` / `bot.user.display_avatar` outside this guild still shows original | `bot/cogs/botappearance.py:234` |
| **Banner** | Bot's banner in that server only (if guild supports member banners, Discord 2.7) | `PATCH /guilds/{guild.id}/members/@me` `banner=bytes` via `await guild.me.edit(banner=bytes)` | **Per-guild (member banner)** | **NO** — global `bot.user.banner` untouched | `bot/cogs/botappearance.py:247` |
| **Bio / About Me** | Bot's bio in that server only (max 190, Discord 2.7 `Member.bio`) | `PATCH /guilds/{guild.id}/members/@me` `bio=str` via `await guild.me.edit(bio=str)` | **Per-guild (member bio)** | **NO** — global bio untouched | `bot/cogs/botappearance.py:265` `bot/cogs/botappearance.py:293` (clear) |
| **Name** | Bot's nickname in that server only (1-32) | `PATCH /guilds/{guild.id}/members/@me` `nick=str` via `await guild.me.edit(nick=str)` | **Per-guild nick** | **NO** — global username `bot.user.name` untouched | `bot/cogs/botappearance.py:224` |

**All four** use *only* `guild.me.edit(...)` (`discord.py` `Member.edit` → Discord `edit_my_member` endpoint).  
**Forbidden:** `bot.user.edit`, `client.user.edit`, `self.bot.user.edit`, any global profile edit — **nowhere in the codebase**. Verified by `verify_botappearance_isolation.py`.

## How It Works (technical)

- `guild.me` is the bot's **Member** object in *that* guild — a per-guild overlay on top of the global `User`.
- `await guild.me.edit(avatar=..., banner=..., bio=..., nick=...)` sends `PATCH /guilds/{guild.id}/members/@me` — the server stores a **per-guild override**. Discord shows it only in that guild.
- `bot.user` is the global `User` (profile seen in DMs / other guilds without override). This code **never** calls `await bot.user.edit(...)`, so global is never written.
- Persistence: per-guild audit copy in Mongo `guild_settings` `{guild_id, bio, last_name, last_avatar_source, ...}` — for display / audit only, NOT global `bot_config`.

## Visual Proof

```
Server A: /botappearance avatar:<cat.png> banner:<x.png> bio:Hello A name:HelperA
  → Bot in Server A shows cat avatar, X banner, "Hello A", nick HelperA
  → Bot in Server B still shows original global avatar/banner/bio/username
  → Bot in DMs still shows original global profile
  → Bot in Server A after leaving Server A → global unchanged

Server B: /botappearance avatar:<dog.png> bio:Hello B
  → Bot in Server B shows dog avatar, "Hello B" (independent of Server A)
  → Server A still shows cat / "Hello A"
```

## Reassurance Messages (in-bot)

- **No-args help** (`/botappearance` with no fields): shows current per-server nick / avatar state / banner state / bio vs global untouched, with table `Fields (all per-guild, global untouched)` and `Guarantee — Avatar / Banner / Bio per-server` embed field.
- **After edit** (with fields): embed `Bot Appearance Updated — PER-SERVER ONLY` lists Applied (this guild only — avatar/banner/bio/nick) + `Isolation Guarantee — Avatar / Banner / Bio` field that enumerates each field's `guild.me.edit` vs global untouched, and footer `Global untouched • Verified`.
- Both reassure that original profile outside this guild is identical — *verify by checking bot profile in another server or DM*.

## Permissions

- Only **premium** (`client.premium == true`, see `/details`) and **owners** (`OWNER_IDS` in `.env`) can run it — checked via `_is_premium_or_owner`.
- Guild-only (DMs rejected with `Guild only — per-server`).
- Bot needs `Change Nickname` (for nick) and member edit permissions; banner may require guild member banner feature — errors are per-guild only, global still untouched.

## Verification (run locally / CI)

```bash
python verify_botappearance_isolation.py
```

Checks:
1. Required: `guild.me.edit(nick=)`, `avatar=`, `banner=`, `bio=` all present.
2. Forbidden: no `await ... bot.user.edit(` anywhere in repo (comments/docs excluded, only code).
3. Docs contain `PER-SERVER ONLY`, `global untouched`, `guild.me.edit`, `edit_my_member`, `avatar`, `banner`, `bio`.
4. Full repo scan for stray global edits.

```
[PASS] — /botappearance is per-server only
  * avatar -> guild.me.edit(avatar=bytes)  per-guild, global avatar untouched
  * banner -> guild.me.edit(banner=bytes)  per-guild, global banner untouched
  * bio    -> guild.me.edit(bio=str 190)   per-guild, global bio untouched
  * name   -> guild.me.edit(nick=str)      per-guild, global username untouched
```

Also: `grep -rn "guild.me.edit" bot/cogs/botappearance.py` shows only per-guild, and `grep -rn "await.*bot.user.edit" --include="*.py"` returns 0 (outside `verify_...`).

## Files

- `bot/cogs/botappearance.py` — cog (PER-SERVER ONLY header, avatar/banner/bio/nick each with inline safety comment, no `bot.user.edit`).
- `config.py:41` — documents global vs per-guild split (BOT_STATUSES = global presence only, per-guild via `/botappearance`).
- `.env.example:26` — clarifies global presence vs per-server avatar/banner/bio isolation.
- `bot/cogs/admin.py:183` — `/help` lists each field's `guild.me.edit` vs global untouched.
- `README.md:234,288,307` — table + hosting paragraph lists avatar/banner/bio per-server with guarantee.
- `verify_botappearance_isolation.py` — proof script.
- This file — human-readable reassurance.

## Summary

> **Avatar, banner, bio and name are all per-server via `guild.me.edit` (`edit_my_member`) — the bot's main / global profile is never edited and stays untouched. Changing appearance in one server never affects another server or DMs.**

