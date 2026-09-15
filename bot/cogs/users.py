"""
Project Raff — ELLEN AUTH — Users Cog (per app, with subscription, full data)
Users have username/password, subscription (default 'default' level 1 if not given).
Keys via /key-create are used to register via 3 fields username/password/key (hwid_lock true by default) — see customer /register.
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, get_app, create_user, list_users, get_user, delete_user, update_user, list_subscriptions, get_subscription, ensure_default_subscription, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed, user_embed
from common.webhook import log_admin
from common.console import success as clog_success, warn as clog_warn, info as clog_info

async def app_autocomplete(interaction: discord.Interaction, current: str):
    try:
        from api.helpers import get_client_by_discord as _getc, list_apps_by_ownerid
        client = await _getc(str(interaction.user.id))
        if not client: return []
        apps = await list_apps_by_ownerid(client["ownerid"])
        current = current.lower()
        choices = []
        for a in apps[:25]:
            if current in a["name"].lower():
                choices.append(app_commands.Choice(name=f"{a['name']} v{a['version']}", value=a["name"]))
        if not choices and not current:
            for a in apps[:5]:
                choices.append(app_commands.Choice(name=a["name"], value=a["name"]))
        return choices[:25]
    except: return []

async def sub_autocomplete(interaction: discord.Interaction, current: str):
    try:
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: return []
        subs = await list_subscriptions(client["ownerid"])
        current = current.lower()
        choices = []
        for s in subs[:25]:
            if current in s["name"].lower():
                choices.append(app_commands.Choice(name=f"{s['name']} (level {s['level']})", value=s["name"]))
        if not choices and not current:
            for s in subs[:10]:
                choices.append(app_commands.Choice(name=f"{s['name']} (level {s['level']})", value=s["name"]))
        return choices[:25]
    except: return []

async def user_autocomplete(interaction: discord.Interaction, current: str):
    # Try to list users for current app? We don't know app_name here for generic user param.
    # Fallback: return empty, user types manually.
    return []

class UsersCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="user-create", description="Create user (username/password) for app — optional subscription (default 'default') + expiry")
    @app_commands.describe(app_name="app name", username="username 3-32 alnum _ -", password="password 1-64", subscription="subscription name (optional, default 'default')", expires_at="Expiry: 'lifetime'/'0' or ISO-8601 date (e.g. 2026-12-31T23:59:59Z)")
    # Task 3: password min 1 (was 4)
    @app_commands.autocomplete(app_name=app_autocomplete, subscription=sub_autocomplete)
    async def user_create(self, interaction: discord.Interaction, app_name: str, username: str, password: str, subscription: str | None = None, expires_at: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered","Use `/register`"), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("App not found", f"`{app_name}`"), ephemeral=True); return
        # Task1: pass expires_at through to helper (single source of truth, don't duplicate logic)
        exp_val = expires_at if expires_at is not None else None  # None => lifetime
        try:
            user = await create_user(app_name, client["ownerid"], username.strip(), password, subscription=subscription, created_by=str(interaction.user.id), expires_at=exp_val)
        except ValueError as ve:
            await interaction.followup.send(embed=error_embed("Failed", str(ve)), ephemeral=True); return
        except Exception as ex:
            await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True); return
        e = user_embed(user, app_name=app_name)
        e.title = f"✓ User Created — {username}"
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"User created {username} app {app_name} sub {user.get('subscription')} by {interaction.user.id}")
        try: await log_admin("User Create", str(interaction.user.id), app_name, f"user {username} sub {user.get('subscription')} level {user.get('level')}")
        except: pass

    @app_commands.command(name="user-info", description="View user full details (per app)")
    @app_commands.describe(app_name="app name", username="username")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_info(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("App not found",""), ephemeral=True); return
        user = await get_user(app_name, client["ownerid"], username.strip())
        if not user:
            await interaction.followup.send(embed=error_embed("Not found", f"No user '{username}' in {app_name}"), ephemeral=True); return
        e = user_embed(user, app_name=app_name)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="user-list-full", description="List users for app — FULL data (username/subscription/hwid)")
    @app_commands.describe(app_name="app name")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_list_full(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("App not found",""), ephemeral=True); return
        users = await list_users(app_name, client["ownerid"], limit=20)
        if not users:
            await interaction.followup.send(embed=brand_embed("No users", f"No users in `{app_name}` — create via `/user-create` or register via key"), ephemeral=True); return
        e = brand_embed(f"Users {app_name} ({len(users)}) — FULL", f"All users for app `{app_name}` ownerid `{client['ownerid']}` — full data (ephemeral)")
        for u in users:
            hwid_disp = f"```{u.get('hwid')}```" if u.get('hwid') else "`not bound`"
            sub = u.get('subscription','default')
            lvl = u.get('level',1)
            val = (
                f"`username` ```{u['username']}```\n"
                f"`sub` `{sub}` `level` `{lvl}` • `banned` `{u.get('banned')}`\n"
                f"`hwid` {hwid_disp}\n"
                f"`id` ```{u.get('id')}```"
            )
            if u.get('created_at'):
                try: val += f"\n`created` <t:{int(u['created_at'].timestamp())}:R>"
                except: pass
            if u.get('license_key'):
                val += f"\n`license_key` ```{u.get('license_key')}```"
            e.add_field(name=f"{u['username']} — FULL", value=val[:1024], inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_info(f"User list full {app_name} by {interaction.user.id} count {len(users)}")

    @app_commands.command(name="user-delete", description="Delete user from app")
    @app_commands.describe(app_name="app name", username="username to delete")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_delete(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        ok = await delete_user(app_name, client["ownerid"], username.strip())
        if not ok:
            await interaction.followup.send(embed=error_embed("Not found", f"No user '{username}'"), ephemeral=True); return
        await interaction.followup.send(embed=success_embed("Deleted — FULL", f"User ```{username}``` in `{app_name}` deleted"), ephemeral=True)
        clog_warn(f"User deleted {username} app {app_name} by {interaction.user.id}")

    @app_commands.command(name="user-ban", description="Ban user (block login)")
    @app_commands.describe(app_name="app name", username="username")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_ban(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        user = await get_user(app_name, client["ownerid"], username.strip())
        if not user: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        await update_user(app_name, client["ownerid"], username.strip(), banned=True)
        updated = await get_user(app_name, client["ownerid"], username.strip())
        e = user_embed(updated, app_name=app_name)
        e.title = f"✓ Banned — {username}"
        e.color = 0xFF2856
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="user-unban", description="Unban user")
    @app_commands.describe(app_name="app name", username="username")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_unban(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        user = await get_user(app_name, client["ownerid"], username.strip())
        if not user: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        await update_user(app_name, client["ownerid"], username.strip(), banned=False)
        updated = await get_user(app_name, client["ownerid"], username.strip())
        e = user_embed(updated, app_name=app_name)
        e.title = f"✓ Unbanned — {username}"
        e.color = 0x00FF7F
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="user-reset-hwid", description="Reset HWID for user (allow new PC)")
    @app_commands.describe(app_name="app name", username="username")
    @app_commands.autocomplete(app_name=app_autocomplete)
    async def user_reset_hwid(self, interaction: discord.Interaction, app_name: str, username: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        user = await get_user(app_name, client["ownerid"], username.strip())
        if not user: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        await update_user(app_name, client["ownerid"], username.strip(), hwid=None)
        updated = await get_user(app_name, client["ownerid"], username.strip())
        e = user_embed(updated, app_name=app_name)
        e.title = f"✓ HWID Reset — {username}"
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="user-edit", description="Edit user password / subscription")
    @app_commands.describe(app_name="app name", username="username", new_password="new password 1-64", subscription="new subscription (optional)")
    @app_commands.autocomplete(app_name=app_autocomplete, subscription=sub_autocomplete)
    async def user_edit(self, interaction: discord.Interaction, app_name: str, username: str, new_password: str | None = None, subscription: str | None = None):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        user = await get_user(app_name, client["ownerid"], username.strip())
        if not user: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        upd = {}
        if new_password is not None:
            if len(new_password) < 1 or len(new_password) > 64:
                await interaction.followup.send(embed=error_embed("Invalid password","1-64"), ephemeral=True); return
            from common.crypto import hash_password
            upd["password_hash"] = hash_password(new_password)
        if subscription is not None:
            sub = await get_subscription(client["ownerid"], subscription.strip())
            if not sub:
                await interaction.followup.send(embed=error_embed("Not found", f"Subscription '{subscription}'"), ephemeral=True); return
            upd["subscription"] = sub["name"]
            upd["subscription_id"] = sub["id"]
            upd["level"] = sub["level"]
        if not upd:
            await interaction.followup.send(embed=error_embed("Nothing to edit","Provide new_password or subscription"), ephemeral=True); return
        await update_user(app_name, client["ownerid"], username.strip(), **upd)
        updated = await get_user(app_name, client["ownerid"], username.strip())
        e = user_embed(updated, app_name=app_name)
        e.title = f"✓ Edited — {username}"
        e.add_field(name="Updated", value=f"`{', '.join(upd.keys())}`", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(UsersCog(bot))
