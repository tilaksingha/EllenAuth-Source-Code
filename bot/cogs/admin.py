"""
RAFF AUTH — Admin Cog (variables, blacklist, sessions, stats) — Mongo 7
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, get_app, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed

class AdminCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="stats", description="Stats for app (sessions, keys, users)")
    async def stats(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app and is_owner_discord(str(interaction.user.id)):
            from api.helpers import get_app_by_name_global
            cand = await get_app_by_name_global(app_name)
            if cand: app = cand[0]
        if not app: await interaction.followup.send(embed=error_embed("Not found", f"`{app_name}`"), ephemeral=True); return
        ownerid = app.get("ownerid")
        if settings.is_mongo:
            from api.mongo import get_mongo
            m = get_mongo()
            total = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid})
            active = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "active"})
            banned = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "banned"})
            paused = await m.licenses.count_documents({"app_name": app_name, "ownerid": ownerid, "status": "paused"})
            sessions = await m.sessions.count_documents({"app_name": app_name, "ownerid": ownerid})
            users = await m.users.count_documents({"app_name": app_name, "ownerid": ownerid}) if "users" in await m.list_collection_names() else 0
            vars_c = await m.variables.count_documents({"app_name": app_name, "ownerid": ownerid})
        else:
            # fallback sqlite counts via helpers?
            from api.helpers import list_licenses
            licenses = await list_licenses(app_name, ownerid, limit=1000)
            total = len(licenses); active = sum(1 for l in licenses if l["status"]=="active"); banned=sum(1 for l in licenses if l["status"]=="banned"); paused=0; sessions=0; users=0; vars_c=0
        e = brand_embed(f"📊 {app_name} — ownerid `{ownerid}` v`{app['version']}`")
        e.add_field(name="Keys", value=f"Total {total}\nActive {active}\nBanned {banned}\nPaused {paused}", inline=True)
        e.add_field(name="Sessions", value=str(sessions), inline=True)
        e.add_field(name="Users/Vars", value=f"{users}/{vars_c}", inline=True)
        e.add_field(name="HWID", value="WindowsIdentity SID" if app.get("hwid_lock") else "disabled", inline=True)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="user-list", description="List users for app")
    async def user_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        if settings.is_mongo:
            from api.mongo import get_mongo
            users = await get_mongo()["users"].find({"app_name": app_name, "ownerid": client["ownerid"]}).to_list(length=15)
            if not users: await interaction.followup.send(embed=brand_embed("No users",""), ephemeral=True); return
            e = brand_embed(f"👥 {app_name} ({len(users)})")
            for u in users: e.add_field(name=u.get("username","?"), value=f"banned:{u.get('banned')} hwid:`{u.get('hwid','')[:8] if u.get('hwid') else 'none'}`", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
        else:
            await interaction.followup.send(embed=brand_embed("No users (SQLite fallback, users in licenses)",""), ephemeral=True)

    @app_commands.command(name="var-set", description="Create/edit variable (global var for app, like KeyAuth var)")
    @app_commands.describe(app_name="app name", var_id="var id", value="value", authed="require session to fetch")
    async def var_set(self, interaction: discord.Interaction, app_name: str, var_id: str, value: str, authed: bool = False):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        from api.helpers import set_variable
        await set_variable(app_name, client["ownerid"], var_id, value, authed)
        await interaction.followup.send(embed=success_embed("Var Set", f"`{var_id}`=`{value}` authed={authed} for `{app_name}`"), ephemeral=True)

    @app_commands.command(name="var-list", description="List variables")
    async def var_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        from api.helpers import list_variables
        vars_ = await list_variables(app_name, client["ownerid"])
        if not vars_: await interaction.followup.send(embed=brand_embed("No vars",""), ephemeral=True); return
        e = brand_embed(f"🔧 {app_name} vars")
        for v in vars_: e.add_field(name=v["var_id"], value=f"`{v['value'][:100]}` authed={v.get('authed')}", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="var-delete", description="Delete variable")
    async def var_delete(self, interaction: discord.Interaction, app_name: str, var_id: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        from api.mongo import get_mongo
        if settings.is_mongo:
            res = await get_mongo()["variables"].delete_one({"app_name": app_name, "ownerid": client["ownerid"], "var_id": var_id})
            if not res.deleted_count: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
            await interaction.followup.send(embed=success_embed("Deleted", f"`{var_id}`"), ephemeral=True)
        else:
            await interaction.followup.send(embed=error_embed("Mongo only",""), ephemeral=True)

    @app_commands.command(name="blacklist-add", description="Blacklist hwid or ip for app")
    @app_commands.describe(app_name="app name", hwid="HWID SID to block (or leave empty)", ip="IP to block")
    async def blacklist_add(self, interaction: discord.Interaction, app_name: str, hwid: str | None = None, ip: str | None = None):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        if not hwid and not ip: await interaction.followup.send(embed=error_embed("Need hwid or ip",""), ephemeral=True); return
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        if settings.is_mongo:
            from api.mongo import get_mongo
            await get_mongo()["blacklists"].insert_one({"app_name": app_name, "ownerid": client["ownerid"], "hwid": hwid, "ip": ip, "created_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc)})
            await interaction.followup.send(embed=success_embed("Blacklisted", f"hwid `{hwid}` ip `{ip}` for `{app_name}`"), ephemeral=True)
        else:
            await interaction.followup.send(embed=error_embed("Mongo only",""), ephemeral=True)

    @app_commands.command(name="sessions", description="List recent sessions (data)")
    async def sessions(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        if settings.is_mongo:
            from api.mongo import get_mongo
            sess = await get_mongo()["sessions"].find({"app_name": app_name, "ownerid": client["ownerid"]}).sort("created_at", -1).to_list(length=10)
            if not sess: await interaction.followup.send(embed=brand_embed("No sessions",""), ephemeral=True); return
            e = brand_embed(f"📡 Sessions {app_name}")
            for s in sess: e.add_field(name=s["token"][:12]+"...", value=f"hwid `{s.get('hwid','')[:10]}` ip `{s.get('ip')}` <t:{int(s['created_at'].timestamp())}:R>", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
        else:
            await interaction.followup.send(embed=brand_embed("Sessions require Mongo",""), ephemeral=True)

    @app_commands.command(name="help", description="Help - owner->client->app->key hierarchy")
    async def help_cmd(self, interaction: discord.Interaction):
        e = brand_embed("📖 RAFF AUTH Help — owner → client → app → key", "MongoDB 7, Pterodactyl-hosted, KeyAuth-style HWID = WindowsIdentity SID")
        e.add_field(name="① Register (all)", value="`/register` → get static `ownerid` 10char (use as `ownerid` in `new api(name, ownerid, secret, version)`)\n`/my-ownerid`", inline=False)
        e.add_field(name="② Owner controls clients", value="`/client-list` `/client-info` `/client-set-premium true/false` `/client-set-limits` (limits = max_apps/max_keys, access = premium) — owner only, default 1 app 50 keys, premium unlimited", inline=False)
        e.add_field(name="③ Apps (owner/client)", value="`/app-create` `/app-list` `/app-info` `/app-delete` `/app-regen-secret` — uses your static ownerid, hwid_lock via SID", inline=False)
        e.add_field(name="④ Keys (login credential)", value="`/key-create` `/key-list` `/key-info` `/key-ban` `/key-unban` `/key-pause` `/key-delete` `/key-reset-hwid` `/key-edit` — pause/ban/reset SID etc", inline=False)
        e.add_field(name="⑤ Vars/Sessions/Data", value="`/var-set|list|delete` `/stats` `/sessions` `/user-list` `/blacklist-add`", inline=False)
        e.add_field(name="SDK 4 params", value="`api(name, ownerid, secret, version)` then `api.init(); api.license(key)` — HWID auto = `WindowsIdentity.GetCurrent().User.Value` (see KeyAuth.cs) for C#, hash for Python/C++", inline=False)
        await interaction.response.send_message(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(AdminCog(bot))
