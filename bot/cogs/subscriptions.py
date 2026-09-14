"""
Project Raff — ELLEN AUTH — Subscriptions Cog (shared across apps, per ownerid)
Default 'default' level 1 auto-created. Used in /key-create and /user-create.
"""
import discord
from discord import app_commands
from discord.ext import commands
from config import settings
from api.helpers import get_client_by_discord, create_subscription, list_subscriptions, get_subscription, delete_subscription, ensure_default_subscription
from api.mongo import init_mongo
from bot.embeds import brand_embed, success_embed, error_embed, subscription_embed
from common.webhook import log_admin
from common.console import success as clog_success, info as clog_info, warn as clog_warn

async def sub_autocomplete(interaction: discord.Interaction, current: str):
    try:
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            return []
        subs = await list_subscriptions(client["ownerid"])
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

class SubscriptionsCog(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @app_commands.command(name="sub-create", description="Create subscription (shared across your apps) — level 1-9999")
    @app_commands.describe(name="subscription name (unique per ownerid)", level="level 1-9999")
    async def sub_create(self, interaction: discord.Interaction, name: str, level: int):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered", "Use `/register` first"), ephemeral=True); return
        if not 1 <= level <= 9999:
            await interaction.followup.send(embed=error_embed("Invalid level", "1-9999"), ephemeral=True); return
        try:
            sub = await create_subscription(client["ownerid"], name.strip(), level, created_by=str(interaction.user.id))
        except ValueError as ve:
            await interaction.followup.send(embed=error_embed("Failed", str(ve)), ephemeral=True); return
        except Exception as ex:
            await interaction.followup.send(embed=error_embed("Error", str(ex)[:100]), ephemeral=True); return
        e = subscription_embed(sub, ownerid=client["ownerid"])
        e.title = f"✓ Subscription Created — {name}"
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_success(f"Sub created {name} level {level} ownerid {client['ownerid']} by {interaction.user.id}")
        try: await log_admin("Sub Create", str(interaction.user.id), name, f"level {level} ownerid {client['ownerid']}")
        except: pass

    @app_commands.command(name="sub-list", description="List your subscriptions (shared across apps)")
    async def sub_list(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client:
            await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        # Ensure default exists before listing
        await ensure_default_subscription(client["ownerid"])
        subs = await list_subscriptions(client["ownerid"])
        if not subs:
            await interaction.followup.send(embed=brand_embed("No subscriptions", "No subscriptions yet — default 'default' level 1 will be auto-created"), ephemeral=True); return
        e = brand_embed(f"Subscriptions ({len(subs)}) — FULL — ownerid {client['ownerid']}", f"Shared across all your apps — same hierarchy as applications")
        for s in subs:
            created = s.get("created_at")
            try:
                cstr = f"<t:{int(created.timestamp())}:F>" if created else "?"
            except: cstr = str(created)
            val = f"`level` `{s['level']}`\n`ownerid` `{s['ownerid']}`\n`id` ```{s['id']}```\n`created` {cstr}"
            e.add_field(name=f"{s['name']} — FULL", value=val[:1024], inline=False)
        e.set_footer(text=f"{settings.auth_name} • {len(subs)} sub(s) • Use in /key-create subscription: /user-create subscription:")
        await interaction.followup.send(embed=e, ephemeral=True)
        clog_info(f"Sub list {interaction.user.id} count {len(subs)}")

    @app_commands.command(name="sub-info", description="View subscription full details")
    @app_commands.describe(name="subscription name")
    @app_commands.autocomplete(name=sub_autocomplete)
    async def sub_info(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        sub = await get_subscription(client["ownerid"], name.strip())
        if not sub:
            await interaction.followup.send(embed=error_embed("Not found", f"No subscription '{name}' for ownerid {client['ownerid']}"), ephemeral=True); return
        e = subscription_embed(sub, ownerid=client["ownerid"])
        await interaction.followup.send(embed=e, ephemeral=True)

    @app_commands.command(name="sub-delete", description="Delete subscription (cannot delete 'default')")
    @app_commands.describe(name="subscription name to delete")
    @app_commands.autocomplete(name=sub_autocomplete)
    async def sub_delete(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer(ephemeral=True)
        await init_mongo()
        client = await get_client_by_discord(str(interaction.user.id))
        if not client: await interaction.followup.send(embed=error_embed("Not registered",""), ephemeral=True); return
        if name.strip().lower() == "default":
            await interaction.followup.send(embed=error_embed("Protected", "Cannot delete 'default' subscription (level 1)"), ephemeral=True); return
        try:
            ok = await delete_subscription(client["ownerid"], name.strip())
        except ValueError as ve:
            await interaction.followup.send(embed=error_embed("Failed", str(ve)), ephemeral=True); return
        if not ok:
            await interaction.followup.send(embed=error_embed("Not found", f"No '{name}'"), ephemeral=True); return
        await interaction.followup.send(embed=success_embed("Deleted", f"Subscription `{name}` deleted (ownerid `{client['ownerid']}`)"), ephemeral=True)
        clog_warn(f"Sub deleted {name} by {interaction.user.id}")

async def setup(bot): await bot.add_cog(SubscriptionsCog(bot))
