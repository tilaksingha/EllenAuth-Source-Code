"""
Project Raff — ELLEN AUTH — Admin Cog (webhook+console, public-safe)
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, get_app, is_owner_discord
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed
from common.webhook import log_admin, log_owner
from common.console import info as clog_info, success as clog_success

class AdminCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="app-stats", description="Stats for app (sessions, keys, users) — use /stats for bot stats")
    async def app_stats(self, interaction: discord.Interaction, app_name: str):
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
            vars_c = await m.variables.count_documents({"app_name": app_name, "ownerid": ownerid})
        else:
            from api.helpers import list_licenses
            licenses = await list_licenses(app_name, ownerid, limit=1000)
            total = len(licenses); active = sum(1 for l in licenses if l["status"]=="active"); banned=sum(1 for l in licenses if l["status"]=="banned"); paused=0; sessions=0; vars_c=0
        e = brand_embed(f"Stats {app_name} — FULL — ownerid `{ownerid}` v`{app['version']}`")
        e.add_field(name="Keys — FULL", value=f"`Total` `{total}`\n`Active` `{active}`\n`Banned` `{banned}`\n`Paused` `{paused}`\n`Expired` `{total-active-banned-paused}`", inline=True)
        e.add_field(name="Sessions/Vars — FULL", value=f"`Sessions` `{sessions}`\n`Vars` `{vars_c}`", inline=True)
        e.add_field(name="App — FULL", value=f"`name` `{app['name']}`\n`ownerid` `{ownerid}`\n`secret` ```{app['secret']}```\n`seller_key` ```{app['seller_key']}```\n`id` ```{app['id']}```", inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_admin("Stats", str(interaction.user.id), app_name, f"total {total} active {active}")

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
            e = brand_embed(f"Users {app_name} ({len(users)}) — FULL")
            for u in users:
                hwid_full = u.get('hwid') or 'not bound'
                hwid_disp = f"```{hwid_full}```" if u.get('hwid') else "`not bound`"
                val = (
                    f"`username` `{u.get('username','?')}` • `banned` `{u.get('banned')}`\n"
                    f"`HWID` {hwid_disp}\n"
                    f"`IP` `{u.get('ip','?')}` • `license_id` `{u.get('license_id','?')}`\n"
                    f"`id` ```{u.get('id')}```"
                )
                if u.get("created_at"):
                    try: val += f"\n`created` <t:{int(u['created_at'].timestamp())}:R>"
                    except: pass
                e.add_field(name=f"{u.get('username','?')} — FULL", value=val[:1024], inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            await log_admin("User List", str(interaction.user.id), app_name, f"{len(users)} users")

    @app_commands.command(name="var-set", description="Create/edit variable (global var for app, like EllenAuth var)")
    @app_commands.describe(app_name="app name", var_id="var id", value="value", authed="require session to fetch")
    async def var_set(self, interaction: discord.Interaction, app_name: str, var_id: str, value: str, authed: bool = False):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        app = await get_app(app_name, client["ownerid"])
        if not app: await interaction.followup.send(embed=error_embed("Not found",""), ephemeral=True); return
        from api.helpers import set_variable
        await set_variable(app_name, client["ownerid"], var_id, value, authed)
        await interaction.followup.send(embed=success_embed("Var Set", f"`{var_id}` authed={authed} for `{app_name}`"), ephemeral=True)
        await log_admin("Var Set", str(interaction.user.id), app_name, f"var `{var_id}` authed {authed}")

    @app_commands.command(name="var-list", description="List variables")
    async def var_list(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        from api.helpers import list_variables
        vars_ = await list_variables(app_name, client["ownerid"])
        if not vars_: await interaction.followup.send(embed=brand_embed("No vars",""), ephemeral=True); return
        e = brand_embed(f"Vars {app_name} — FULL ({len(vars_)})")
        for v in vars_:
            # Full value in code block
            val = f"```{v['value']}```\n`authed` `{v.get('authed')}` • `var_id` `{v['var_id']}`"
            if v.get("created_at"):
                try: val += f"\n`created` <t:{int(v['created_at'].timestamp())}:R>"
                except: pass
            if len(val) > 1024:
                # split large var values across fields (Discord limit)
                val = f"```{v['value'][:900]}... (truncated {len(v['value'])} chars)```\n`authed` `{v.get('authed')}`"
            e.add_field(name=f"{v['var_id']} — FULL", value=val[:1024], inline=False)
        await interaction.followup.send(embed=e, ephemeral=True)
        await log_admin("Var List", str(interaction.user.id), app_name, f"{len(vars_)} vars")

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
            await log_admin("Var Delete", str(interaction.user.id), app_name, f"var `{var_id}` deleted")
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
            import datetime
            # Store FULL hwid (no truncation) — was truncated before
            await get_mongo()["blacklists"].insert_one({"app_name": app_name, "ownerid": client["ownerid"], "hwid": hwid, "ip": ip, "created_at": datetime.datetime.now(datetime.timezone.utc)})
            e = success_embed("Blacklisted — FULL", f"For `{app_name}`")
            if hwid: e.add_field(name="HWID — FULL", value=f"```{hwid}```", inline=False)
            if ip: e.add_field(name="IP — FULL", value=f"```{ip}```", inline=False)
            e.add_field(name="App", value=f"`{app_name}` `ownerid` `{client['ownerid']}`", inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            await log_admin("Blacklist Add", str(interaction.user.id), app_name, f"hwid {hwid} ip {ip}")

    @app_commands.command(name="sessions", description="List recent sessions (data)")
    async def sessions(self, interaction: discord.Interaction, app_name: str):
        await interaction.response.defer(ephemeral=True); await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        if settings.is_mongo:
            from api.mongo import get_mongo
            sess = await get_mongo()["sessions"].find({"app_name": app_name, "ownerid": client["ownerid"]}).sort("created_at", -1).to_list(length=10)
            if not sess: await interaction.followup.send(embed=brand_embed("No sessions",""), ephemeral=True); return
            e = brand_embed(f"Sessions {app_name} — FULL ({len(sess)})")
            for s in sess:
                token_full = s.get("token") or s.get("id") or "?"
                hwid_full = s.get("hwid") or "?"
                val = (
                    f"`token` ```{token_full}```\n"
                    f"`hwid` ```{hwid_full}```\n"
                    f"`IP` `{s.get('ip','?')}` • `validated` `{s.get('validated')}`\n"
                    f"`app` `{s.get('app_name')}` `ownerid` `{s.get('ownerid')}`"
                )
                if s.get("created_at"):
                    try: val += f"\n`created` <t:{int(s['created_at'].timestamp())}:R>"
                    except: pass
                e.add_field(name=f"{token_full[:12]}... — FULL", value=val[:1024], inline=False)
            await interaction.followup.send(embed=e, ephemeral=True)
            await log_admin("Sessions", str(interaction.user.id), app_name, f"{len(sess)} sessions")

    @app_commands.command(name="help", description="Show help — grouped commands, with owner filtering")
    async def help_cmd(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        tree_cmds = self.bot.tree.get_commands()
        is_owner = is_owner_discord(str(interaction.user.id))
        owner_only = {"client-list","client-info","client-set-premium","client-set-limits","premiumlist","serverlist","admin","owner","client-admin","admin-access","app-stats"}
        if not is_owner:
            tree_cmds = [c for c in tree_cmds if c.name not in owner_only]
        groups = {
            "Account / Linking": ["register","connect","disconnect","details","my-ownerid","update-client-id","update-client-secret","update-client-version","update-app-version"],
            "Applications": ["app-create","app-list","app-info","app-delete","app-regen-secret"],
            "Keys": ["key-create","key-list","key-info","key-ban","key-unban","key-pause","key-delete","key-reset-hwid","key-edit"],
            "Users": ["user-create","user-list-full","user-info","user-delete","user-ban","user-unban","user-reset-hwid","user-edit"],
            "Subscriptions": ["sub-create","sub-list","sub-info","sub-delete"],
            "Variables / Misc": ["var-set","var-list","var-delete","blacklist-add","sessions","app-stats","user-list"],
            "Voice": ["join","247","leave","botappearance"],
            "Utility": ["commands","help","ping","stats","uptime","servercount","usercount","serverlist"],
        }
        cmd_by_name = {c.name: c for c in tree_cmds}
        e = brand_embed(f"{settings.auth_name} Help — {settings.project_name}{' • Owner' if is_owner else ''}", f"**{settings.project_name}** • Grouped • `{len(cmd_by_name)}` commands" + (" • Owner view" if is_owner else ""))
        for group_name, names in groups.items():
            lines=[]
            for n in names:
                c = cmd_by_name.get(n)
                if not c: continue
                desc=(c.description or "")[:70]
                if n=="connect":
                    # Updated: /connect now supports code:<code> and deprecated legacy
                    if "code" not in desc.lower():
                        desc = desc + " — use code:<code> (10-min, Recommended) or legacy email/password (deprecated)"
                    lines.append(f"`/{c.name}` — {desc}")
                else:
                    lines.append(f"`/{c.name}` — {desc}")
            if lines:
                e.add_field(name=f"{group_name} ({len(lines)})", value="\n".join(lines)[:1024], inline=False)
        remaining=[c for n,c in cmd_by_name.items() if not any(n in v for v in groups.values())]
        if remaining:
            lines=[f"`/{c.name}` — {(c.description or '')[:70]}" for c in sorted(remaining, key=lambda x: x.name)]
            e.add_field(name=f"Other ({len(lines)})", value="\n".join(lines)[:1024], inline=False)
        e.add_field(name="Invite / Support", value=f"[Invite]({settings.bot_invite_link}) | [Support]({settings.support_server_link})", inline=False)
        e.set_footer(text=f"{settings.auth_name} • {settings.project_name} • /connect code:<code> recommended • Invite: {settings.bot_invite_link[:40]}...")
        await interaction.followup.send(embed=e, ephemeral=True)

async def setup(bot): await bot.add_cog(AdminCog(bot))
