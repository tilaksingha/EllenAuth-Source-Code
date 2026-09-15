"""
Project Raff — ELLEN AUTH — Keys Cog (dual logging, public-safe)
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, get_app, create_licenses, list_licenses, get_license, update_license, delete_license, can_create_keys, is_owner_discord, list_subscriptions, get_subscription
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_license
from common.console import success as clog_success, warn as clog_warn, info as clog_info

async def subscription_autocomplete(interaction: discord.Interaction, current: str):
    try:
        from api.helpers import get_client_by_discord as _getc, list_subscriptions as _lists
        client = await _getc(str(interaction.user.id))
        if not client:
            return []
        subs = await _lists(client["ownerid"])
        current = current.lower()
        choices = []
        for s in subs[:25]:
            if current in s["name"].lower() or current in str(s["level"]):
                choices.append(app_commands.Choice(name=f"{s['name']} (level {s['level']})", value=s["name"]))
        if not choices and not current:
            for s in subs[:10]:
                choices.append(app_commands.Choice(name=f"{s['name']} (level {s['level']})", value=s["name"]))
        return choices[:25]
    except Exception:
        return []

class KeysCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="key-create", description="Create license keys (login credential) for app — optional subscription (default 'default' level 0)")
    @app_commands.describe(app_name="app name", amount="1-99990", duration_days="0=lifetime", level="0-9999 (ignored if subscription given)", note="note", hwid_lock="lock to HWID (WindowsIdentity SID) — per key", subscription="subscription name (optional, default 'default')")
    @app_commands.choices(hwid_lock=[app_commands.Choice(name="True (lock to HWID)", value="True"), app_commands.Choice(name="False (no lock)", value="False")])
    @app_commands.autocomplete(subscription=subscription_autocomplete)
    async def key_create(self, interaction: discord.Interaction, app_name: str, hwid_lock: str, amount: int = 1, duration_days: int = 30, level: int = 0, note: str | None = None, subscription: str | None = None):
        await interaction.response.defer(ephemeral=True)
        if not 1 <= amount <= 100:
            await interaction.followup.send(embed=error_embed("Invalid", "1-99990"), ephemeral=True); return
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register`"), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app:
            await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}`"), ephemeral=True); return
        ok, msg = await can_create_keys(str(interaction.user.id), app_name, amount)
        if not ok:
            await interaction.followup.send(embed=error_embed("Limit", msg), ephemeral=True)
            await log_license("Key Create Failed", str(interaction.user.id), app_name, None, msg, success_flag=False)
            return
        hwid_lock_bool = (hwid_lock == "True")
        # Resolve subscription param (optional) — will raise if not found, fallback to default
        try:
            keys = await create_licenses(app_name, client["ownerid"], amount, level, duration_days, note, created_by_discord=str(interaction.user.id), hwid_lock=hwid_lock_bool, subscription=subscription)
        except ValueError as ve:
            await interaction.followup.send(embed=error_embed("Subscription error", str(ve)), ephemeral=True); return
        # Determine effective subscription/level from created keys
        eff_sub = keys[0].get("subscription","default") if keys else (subscription or "default")
        eff_level = keys[0].get("level", level) if keys else level
        e = success_embed("Keys Created — FULL", f"{len(keys)} key(s) for `{app_name}` — HWID Lock `{hwid_lock_bool}` — Sub `{eff_sub}` level `{eff_level}`")
        # Show FULL keys (ephemeral, only user sees — needed to share)
        full_list = "\n".join(f"`{k['key']}`" for k in keys[:15])
        if len(keys) > 15:
            full_list += f"\n*+{len(keys)-15} more — use `/key-list` to see all*"
        e.add_field(name=f"Keys ({len(keys)}) — full, copy to share", value=full_list, inline=False)
        e.add_field(name="HWID Lock (per-key)", value=f"`{hwid_lock_bool}` — each key {'locked to SID' if hwid_lock_bool else 'no HWID check'}", inline=False)
        e.add_field(name="Subscription — FULL", value=f"`{eff_sub}` (level `{eff_level}`) {'— via arg' if subscription else '— default'}", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"Keys {len(keys)} for {app_name} hwid_lock {hwid_lock_bool} sub {eff_sub} by {interaction.user.id}")
        await log_license("Key Create", str(interaction.user.id), app_name, f"{len(keys)} keys hwid_lock {hwid_lock_bool} sub {eff_sub} level {eff_level}", f"amount {amount} level {eff_level} subscription {eff_sub} duration {duration_days} hwid_lock {hwid_lock_bool}")

    @app_commands.command(name="key-list", description="List keys for app")
    @app_commands.describe(app_name="app name", status_filter="filter")
    @app_commands.choices(status_filter=[app_commands.Choice(name="active", value="active"), app_commands.Choice(name="banned", value="banned"), app_commands.Choice(name="expired", value="expired"), app_commands.Choice(name="paused", value="paused")])
    async def key_list(self, interaction: discord.Interaction, app_name: str, status_filter: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("App not found",""), ephemeral=True); return
        licenses = await list_licenses(app_name, client["ownerid"], status=status_filter, limit=20)
        if not licenses: await interaction.followup.send(embed=brand_embed("No keys", f"No keys {status_filter or ''}"), ephemeral=True); return
        e = brand_embed(f"Keys {app_name} ({len(licenses)}) — FULL DATA", f"All keys for app `{app_name}` ownerid `{client['ownerid']}` — full keys/HWIDs shown (ephemeral)")
        for lic in licenses:
            hwid_full = lic.get('hwid') or 'not bound'
            hwid_disp = f"```{hwid_full}```" if lic.get('hwid') else "`not bound`"
            exp = lic.get('expires_at')
            try:
                exp_str = f"<t:{int(exp.timestamp())}:F> (<t:{int(exp.timestamp())}:R>)" if exp else "`Lifetime`"
            except:
                exp_str = str(exp) if exp else "`Lifetime`"
            dur = lic.get('duration_days')
            dur_str = f"`{dur} days`" if dur is not None else "`Lifetime`"
            note = lic.get('note')
            note_str = f"\n`note` ```{note}```" if note else ""
            sub_name = lic.get('subscription','default')
            sub_str = f"`sub` `{sub_name}` • `level` `{lic.get('level')}`"
            val = (
                f"`key` ```{lic['key']}```\n"
                f"`status` `{lic.get('status')}` • {sub_str} • `uses` `{lic.get('uses',0)}` • `hwid_lock` `{lic.get('hwid_lock')}`\n"
                f"`expires` {exp_str} • `duration` {dur_str}\n"
                f"`HWID` {hwid_disp}{note_str}\n"
                f"`id` ```{lic.get('id')}```"
            )
            # Discord field value limit 1024 — truncate note if needed
            if len(val) > 1024:
                val = val[:1021] + "..."
            e.add_field(name=f"{lic['key']}", value=val, inline=False)
        e.set_footer(text=f"{settings.auth_name} • {len(licenses)} key(s) • Full data • /key-info <key> for single")
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key List", str(interaction.user.id), app_name, None, f"listed {len(licenses)} status {status_filter} — full data")

    @app_commands.command(name="key-info", description="Info + sessions + data for key")
    async def key_info(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        lic = await get_license(key)
        if not lic:
            await interaction.followup.send(embed=error_embed("Not found", f"Key ```{key}``` not found"), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden", "Not your app's key"), ephemeral=True); return
        from bot.embeds import license_embed
        # FULL data — single command shows everything (no truncation)
        e = license_embed(lic, app_name=lic.get("app_name",""))
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Info", str(interaction.user.id), lic.get("app_name",""), key, "viewed — full data")

    @app_commands.command(name="key-ban", description="Ban key (block license)")
    async def key_ban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="banned")
        from bot.embeds import license_embed
        # Show full key + full updated embed
        updated = await get_license(key)
        e = license_embed(updated, app_name=updated.get("app_name",""))
        e.title = f"✓ Banned — {key}"
        e.color = 0xFF2856
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_warn(f"Key banned {key} by {interaction.user.id}")
        await log_license("Key Ban", str(interaction.user.id), lic.get("app_name",""), key, "banned — full")

    @app_commands.command(name="key-unban", description="Unban key")
    async def key_unban(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="active")
        from bot.embeds import license_embed
        updated = await get_license(key)
        e = license_embed(updated, app_name=updated.get("app_name",""))
        e.title = f"✓ Unbanned — {key}"
        e.color = 0x00FF7F
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Unban", str(interaction.user.id), lic.get("app_name",""), key, "unbanned — full")

    @app_commands.command(name="key-pause", description="Pause key (temp disable)")
    async def key_pause(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, status="paused")
        from bot.embeds import license_embed
        updated = await get_license(key)
        e = license_embed(updated, app_name=updated.get("app_name",""))
        e.title = f"⏸ Paused — {key}"
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Pause", str(interaction.user.id), lic.get("app_name",""), key, "paused — full")

    @app_commands.command(name="key-delete", description="Delete key")
    async def key_delete(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        app_name = lic.get("app_name","")
        full_key = lic.get("key") or key
        await delete_license(key)
        await interaction.followup.send(embed=success_embed("Deleted — FULL", f"Key ```{full_key}```\nApp `{app_name}` deleted"), ephemeral=True)
        await log_license("Key Delete", str(interaction.user.id), app_name, full_key, "deleted — full")

    @app_commands.command(name="key-reset-hwid", description="Reset HWID (WindowsIdentity SID) so key can be used on new PC")
    async def key_reset_hwid(self, interaction: discord.Interaction, key: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        await update_license(key, hwid=None)
        if settings.is_mongo:
            from api.mongo import get_mongo
            await get_mongo()["users"].update_many({"license_key": key}, {"$set": {"hwid": None}})
        # Show full after
        from bot.embeds import license_embed
        updated = await get_license(key)
        e = license_embed(updated, app_name=updated.get("app_name",""))
        e.title = f"✓ HWID Reset — {key}"
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Reset HWID", str(interaction.user.id), lic.get("app_name",""), key, "HWID reset — full")

    @app_commands.command(name="key-edit", description="Edit key note/level/expiry/subscription")
    @app_commands.describe(key="key", note="new note", level="new level 0-9999", extend_days="extend expiry by days (0=lifetime)", subscription="new subscription (optional)")
    @app_commands.autocomplete(subscription=subscription_autocomplete)
    async def key_edit(self, interaction: discord.Interaction, key: str, note: str | None = None, level: int | None = None, extend_days: int | None = None, subscription: str | None = None):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        lic = await get_license(key)
        if not lic: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client or (lic.get("ownerid") != client["ownerid"] and not is_owner_discord(str(interaction.user.id))):
            await interaction.followup.send(embed=error_embed("Forbidden",""), ephemeral=True); return
        upd = {}
        if note is not None: upd["note"] = note
        if subscription is not None:
            try:
                from api.helpers import get_subscription as _gets
                client2 = await get_client_by_discord(str(interaction.user.id))
                if not client2:
                    await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
                sub = await _gets(client2["ownerid"], subscription.strip())
                if not sub:
                    await interaction.followup.send(embed=error_embed("Not found", f"Subscription '{subscription}' not found"), ephemeral=True); return
                upd["subscription"] = sub["name"]
                upd["subscription_id"] = sub["id"]
                upd["level"] = sub["level"]
            except Exception as ex:
                await interaction.followup.send(embed=error_embed("Subscription error", str(ex)), ephemeral=True); return
        elif level is not None:
            if not 0 <= level <= 9999: await interaction.followup.send(embed=error_embed("Invalid level","0-9999"), ephemeral=True); return
            upd["level"] = level
        if extend_days is not None:
            from datetime import datetime, timezone, timedelta
            if extend_days == 0: upd["expires_at"] = None; upd["duration_days"] = None
            else:
                base = lic.get("expires_at")
                if base and base.tzinfo is None: base = base.replace(tzinfo=timezone.utc)
                base = base or datetime.now(timezone.utc)
                upd["expires_at"] = base + timedelta(days=extend_days)
                upd["duration_days"] = extend_days
        if not upd:
            await interaction.followup.send(embed=error_embed("Nothing to edit","Provide note/level/extend_days"), ephemeral=True); return
        await update_license(key, **upd)
        from bot.embeds import license_embed
        updated = await get_license(key)
        e = license_embed(updated, app_name=updated.get("app_name",""))
        e.add_field(name="Updated Fields", value=f"`{', '.join(upd.keys())}`", inline=False)
        e.title = f"✓ Edited — {key}"
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_license("Key Edit", str(interaction.user.id), lic.get("app_name",""), key, f"updated {list(upd.keys())} — full")

async def setup(bot): await bot.add_cog(KeysCog(bot))
