"""
RAFF AUTH — DB Helpers (Mongo 7 primary, SQLite fallback)
All data management via Mongo when MONGODB_URI is set; else fallback to SQLAlchemy SQLite for local offline dev.
Collections/tables mirror EllenAuth concepts + owner->client hierarchy.
"""
import uuid, secrets, string, re
from datetime import datetime, timezone, timedelta
from config import settings, DEFAULT_MAX_APPS, DEFAULT_MAX_KEYS_PER_APP
# Lazy import to avoid circular at top; get_mongo imported inside functions where needed

# ---------- OwnerID generation (EllenAuth: 10 chars) ----------
def generate_ownerid() -> str:
    # EllenAuth checks ownerid.Length == 10, secret.Length == 64
    alphabet = string.ascii_letters + string.digits  # allow both, but typical is hex/alpha
    # Use 10 char uppercase letters + digits for readability
    return "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))

def generate_secret(length: int = 64) -> str:
    return secrets.token_hex(length // 2)

def generate_seller_key() -> str:
    return f"seller_{secrets.token_urlsafe(32)}"

def generate_license_key(segment_len: int = 4, segments: int = 4) -> str:
    alphabet = string.ascii_uppercase + string.digits
    parts = ["".join(secrets.choice(alphabet) for _ in range(segment_len)) for _ in range(segments)]
    return f"RAFF-{'-'.join(parts)}"

def utcnow(): return datetime.now(timezone.utc)

def parse_expires_at(value) -> datetime | None:
    """
    Parse expires_at value per Task 1:
    - None, "0", 0, "", "lifetime" (case-insensitive) => None (lifetime)
    - ISO-8601 string => datetime UTC aware
    - datetime object => ensure UTC aware
    Raises ValueError if format invalid.
    """
    if value is None:
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value
    if isinstance(value, (int, float)):
        if value == 0:
            return None
        raise ValueError("expires_at numeric only 0 allowed for lifetime")
    if isinstance(value, str):
        v = value.strip()
        if v == "" or v == "0" or v.lower() == "lifetime" or v.lower() == "null":
            return None
        # Try ISO-8601
        try:
            # Handle Z suffix
            if v.endswith("Z"):
                v = v[:-1] + "+00:00"
            dt = datetime.fromisoformat(v)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except Exception as e:
            raise ValueError(f"Invalid expires_at ISO-8601: {value} ({e})")
    raise ValueError(f"Invalid expires_at type: {type(value)}")

def is_owner_discord(discord_id: str) -> bool:
    return str(discord_id) in settings.owner_id_list

# ---------- Mongo helpers ----------
async def mongo_find_one(col: str, filt: dict):
    from api.mongo import get_mongo
    return await get_mongo()[col].find_one(filt)

async def mongo_insert_one(col: str, doc: dict):
    from api.mongo import get_mongo
    res = await get_mongo()[col].insert_one(doc)
    return res

async def mongo_count(col: str, filt: dict):
    from api.mongo import get_mongo
    return await get_mongo()[col].count_documents(filt)

async def mongo_find(col: str, filt: dict, limit=0, skip=0, sort=None):
    from api.mongo import get_mongo
    cur = get_mongo()[col].find(filt)
    if sort: cur = cur.sort(sort)
    if skip: cur = cur.skip(skip)
    if limit: cur = cur.limit(limit)
    return await cur.to_list(length=limit or 1000)

async def mongo_update_one(col: str, filt: dict, update: dict):
    from api.mongo import get_mongo
    return await get_mongo()[col].update_one(filt, update)

async def mongo_delete_one(col: str, filt: dict):
    from api.mongo import get_mongo
    return await get_mongo()[col].delete_one(filt)

# ---------- Tier Presets & Limits (per 2026-09-16 pricing image sync: Tester 1/30, Developer 8/10k, Seller Unlimited) ----------
PLAN_TIER_PRESETS = {
    "free": {
        "tier": "free",
        "name": "Tester",
        "max_apps": 1,
        "max_keys_per_app": 30,
        "rate_limit_rpm": 60,
        "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": False, "audit": False},
        "premium": False
    },
    "developer": {
        "tier": "developer",
        "name": "Developer",
        "max_apps": 8,
        "max_keys_per_app": 10000,
        "rate_limit_rpm": 300,
        "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": True, "audit": True},
        "premium": True
    },
    "enterprise": {
        "tier": "enterprise",
        "name": "Seller",
        "max_apps": 9999,
        "max_keys_per_app": 999999,
        "rate_limit_rpm": 2000,
        "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": True, "audit": True},
        "premium": True
    },
    # Aliases for image naming (Tester/Seller)
    "tester": {
        "tier": "free",
        "name": "Tester",
        "max_apps": 1,
        "max_keys_per_app": 30,
        "rate_limit_rpm": 60,
        "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": False, "audit": False},
        "premium": False
    },
    "seller": {
        "tier": "enterprise",
        "name": "Seller",
        "max_apps": 9999,
        "max_keys_per_app": 999999,
        "rate_limit_rpm": 2000,
        "features": {"vars": True, "blacklist": True, "pause": True, "webhooks": True, "audit": True},
        "premium": True
    }
}

def get_tier_preset(tier: str) -> dict:
    t = str(tier or "free").lower().strip()
    return PLAN_TIER_PRESETS.get(t, PLAN_TIER_PRESETS["free"])

# ---------- Client helpers ----------
async def _ensure_client_fields(client: dict) -> dict:
    # Backfill missing secret/version/plan_tier for old clients
    needs_update = {}
    if not client.get("secret"):
        needs_update["secret"] = generate_secret(64)
    if not client.get("version"):
        needs_update["version"] = "1.0"
    if not client.get("plan_tier"):
        needs_update["plan_tier"] = "developer" if client.get("premium") else "free"
    if not client.get("limits") or not isinstance(client.get("limits"), dict):
        preset = get_tier_preset(needs_update.get("plan_tier", client.get("plan_tier", "free")))
        needs_update["limits"] = {
            "max_apps": preset["max_apps"],
            "max_keys_per_app": preset["max_keys_per_app"],
            "rate_limit_rpm": preset["rate_limit_rpm"],
            "features": preset["features"]
        }
    if needs_update and settings.is_mongo:
        await mongo_update_one("clients", {"_id": client["_id"]} if "_id" in client else {"discord_id": client["discord_id"]}, {"$set": needs_update})
        client.update(needs_update)
    return client

async def get_client_by_discord(discord_id: str) -> dict | None:
    if settings.is_mongo:
        c = await mongo_find_one("clients", {"discord_id": str(discord_id)})
        if c:
            return await _ensure_client_fields(c)
        return None
    else:
        if is_owner_discord(discord_id):
            return {"discord_id": str(discord_id), "ownerid": str(discord_id).zfill(10)[-10:], "plan_tier": "enterprise", "premium": True, "limits": {"max_apps": 9999, "max_keys": 999999}}
        return None

async def get_client_by_ownerid(ownerid: str) -> dict | None:
    if settings.is_mongo:
        c = await mongo_find_one("clients", {"ownerid": ownerid})
        if c:
            return await _ensure_client_fields(c)
        return None
    else:
        return None

async def create_client(discord_id: str, ownerid: str | None = None, premium: bool = False, plan_tier: str | None = None) -> dict:
    ownerid = ownerid or generate_ownerid()
    if plan_tier:
        tier_preset = get_tier_preset(plan_tier)
    else:
        tier_preset = get_tier_preset("developer" if premium else "free")

    # Client-level static credentials (per spec: client id, secret, version static & unique, changeable)
    doc = {
        "discord_id": str(discord_id),
        "ownerid": ownerid,  # client id
        "secret": generate_secret(64),  # client secret 64 hex
        "version": "1.0",  # client version default 1.0
        "plan_tier": tier_preset["tier"],
        "premium": tier_preset["premium"],
        "limits": {
            "max_apps": tier_preset["max_apps"],
            "max_keys_per_app": tier_preset["max_keys_per_app"],
            "rate_limit_rpm": tier_preset["rate_limit_rpm"],
            "features": tier_preset["features"]
        },
        "created_at": utcnow(),
        "apps_created": 0,
        "keys_created": 0,
    }
    if settings.is_mongo:
        try:
            await mongo_insert_one("clients", doc)
        except Exception as e:
            err = str(e).lower()
            if "duplicate" in err or "e11000" in err:
                if "discord_id" in err:
                    existing = await get_client_by_discord(discord_id)
                    if existing:
                        return existing
                if "ownerid" in err:
                    for _ in range(3):
                        new_oid = generate_ownerid()
                        if not await get_client_by_ownerid(new_oid):
                            doc["ownerid"] = new_oid
                            try:
                                await mongo_insert_one("clients", doc)
                                break
                            except Exception:
                                continue
                    else:
                        raise RuntimeError(f"Failed to create client after ownerid collision: {e}")
                else:
                    raise
            else:
                raise
        try:
            await ensure_default_subscription(ownerid)
        except Exception:
            pass
        return doc
    else:
        return doc

async def ensure_client(discord_id: str) -> dict:
    """Get or create client via /register logic."""
    c = await get_client_by_discord(discord_id)
    if c:
        try:
            await ensure_default_subscription(c["ownerid"])
        except Exception:
            pass
        return c
    premium = is_owner_discord(discord_id)
    tier = "enterprise" if premium else "free"
    for _ in range(5):
        oid = generate_ownerid()
        if not await get_client_by_ownerid(oid):
            return await create_client(discord_id, oid, premium, plan_tier=tier)
    raise RuntimeError("Failed to generate ownerid")

async def set_client_premium(discord_id: str, premium: bool) -> bool:
    if settings.is_mongo:
        tier = "developer" if premium else "free"
        preset = get_tier_preset(tier)
        res = await mongo_update_one(
            "clients",
            {"$or": [{"discord_id": str(discord_id)}, {"ownerid": str(discord_id)}]},
            {"$set": {
                "premium": premium,
                "plan_tier": tier,
                "limits.max_apps": preset["max_apps"],
                "limits.max_keys_per_app": preset["max_keys_per_app"],
                "limits.rate_limit_rpm": preset["rate_limit_rpm"],
                "limits.features": preset["features"]
            }}
        )
        return res.modified_count > 0 or res.matched_count > 0
    return False

async def set_client_tier(ident: str, tier: str, custom_limits: dict | None = None) -> tuple[bool, str]:
    if settings.is_mongo:
        from api.mongo import get_mongo
        m = get_mongo()
        s_ident = str(ident).strip()
        client = await m.clients.find_one({"$or": [{"ownerid": s_ident}, {"discord_id": s_ident}, {"email": s_ident.lower()}]})
        if not client:
            return False, f"Client `{ident}` not found"
        
        tier_key = str(tier).lower().strip()
        preset = get_tier_preset(tier_key)
        limits = {
            "max_apps": preset["max_apps"],
            "max_keys_per_app": preset["max_keys_per_app"],
            "rate_limit_rpm": preset["rate_limit_rpm"],
            "features": preset["features"]
        }
        if custom_limits and isinstance(custom_limits, dict):
            for k, v in custom_limits.items():
                if k == "features" and isinstance(v, dict):
                    limits["features"].update(v)
                else:
                    limits[k] = v
        
        await m.clients.update_one(
            {"_id": client["_id"]},
            {"$set": {
                "plan_tier": preset["tier"],
                "premium": preset["premium"],
                "limits": limits
            }}
        )
        return True, f"Tier updated to '{preset['tier']}' for {client.get('ownerid')}"
    return False, "Mongo required"

# ---------- Admin helpers ----------
async def get_client_admin(ownerid_or_discord: str) -> bool:
    """Return is_admin status for client identified by discord_id or ownerid or email."""
    if settings.is_mongo:
        c = await mongo_find_one("clients", {"discord_id": str(ownerid_or_discord)})
        if not c:
            c = await mongo_find_one("clients", {"ownerid": str(ownerid_or_discord)})
        if not c and "@" in str(ownerid_or_discord):
            c = await mongo_find_one("clients", {"email": str(ownerid_or_discord).lower()})
        if not c:
            return False
        return bool(c.get("is_admin") or c.get("admin") or False)
    return False

async def is_client_admin_doc(client: dict) -> bool:
    """Check if a client dict has admin flag."""
    if not client:
        return False
    return bool(client.get("is_admin") or client.get("admin") or False)

async def is_admin_by_discord(discord_id: str) -> bool:
    if is_owner_discord(discord_id):
        return True
    return await get_client_admin(str(discord_id))

async def is_admin_by_ownerid(ownerid: str) -> bool:
    # owner check via linked discord
    c = await get_client_by_ownerid(ownerid)
    if not c:
        return False
    if c.get("discord_id") and is_owner_discord(c.get("discord_id")):
        return True
    return bool(c.get("is_admin") or c.get("admin") or False)

async def set_client_admin(ownerid_or_discord: str, is_admin: bool) -> tuple[bool, str]:
    """Set is_admin for a client; accepts discord_id or ownerid. Returns (ok, msg)."""
    if settings.is_mongo:
        from api.mongo import get_mongo
        m = get_mongo()
        ident = str(ownerid_or_discord).strip()
        filt = None
        client = await m.clients.find_one({"discord_id": ident})
        if client:
            filt = {"discord_id": ident}
        else:
            client = await m.clients.find_one({"ownerid": ident})
            if client:
                filt = {"ownerid": ident}
            else:
                # try email lower
                if "@" in ident:
                    client = await m.clients.find_one({"email": ident.lower()})
                    if client:
                        filt = {"email": ident.lower()}
        if not filt or not client:
            return False, f"Client not found for `{ident}` (try ownerid, discord_id, or email)"
        # prevent removing owner admin? allow but warn
        res = await m.clients.update_one(filt, {"$set": {"is_admin": bool(is_admin), "admin": bool(is_admin)}})
        if res.modified_count > 0 or res.matched_count > 0:
            # ensure at least set even if same value (modified_count may be 0)
            if res.modified_count == 0:
                # still ensure field exists
                await m.clients.update_one(filt, {"$set": {"is_admin": bool(is_admin), "admin": bool(is_admin)}})
            return True, f"is_admin -> {bool(is_admin)} for {client.get('email','?')} ownerid {client.get('ownerid')}"
        return False, "Update failed"
    return False, "Mongo required"

async def list_admin_clients(limit: int = 100) -> list[dict]:
    if settings.is_mongo:
        return await mongo_find("clients", {}, limit=limit, sort=[("created_at", -1)])
    return []

async def set_client_limits(discord_id: str, max_apps: int | None = None, max_keys: int | None = None) -> bool:
    if settings.is_mongo:
        upd = {}
        if max_apps is not None: upd["limits.max_apps"] = max_apps
        if max_keys is not None: upd["limits.max_keys_per_app"] = max_keys
        if not upd: return False
        res = await mongo_update_one("clients", {"discord_id": str(discord_id)}, {"$set": upd})
        return res.modified_count > 0
    return False

async def update_client_id(discord_id: str, new_ownerid: str) -> tuple[bool, str]:
    # Validate 10 chars, alphanumeric, uniqueness
    if len(new_ownerid) != 10:
        return False, "client id (ownerid) must be exactly 10 chars"
    if not re.match(r"^[A-Za-z0-9]{10}$", new_ownerid):
        return False, "client id must be alphanumeric 10 chars"
    new_ownerid = new_ownerid.upper()
    if await get_client_by_ownerid(new_ownerid):
        return False, "client id already taken"
    client = await get_client_by_discord(discord_id)
    if not client:
        return False, "Not registered"
    old_ownerid = client["ownerid"]
    if settings.is_mongo:
        from api.mongo import get_mongo
        m = get_mongo()
        # Update client
        await m.clients.update_one({"discord_id": str(discord_id)}, {"$set": {"ownerid": new_ownerid}})
        # Cascade to applications, licenses, sessions, variables, blacklists, users
        await m.applications.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        await m.licenses.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        await m.sessions.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        await m.variables.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        await m.blacklists.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        await m.subscriptions.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        try:
            await m.users.update_many({"ownerid": old_ownerid}, {"$set": {"ownerid": new_ownerid}})
        except Exception:
            pass
        return True, new_ownerid
    return False, "Mongo required"

async def update_client_secret(discord_id: str, new_secret: str | None = None) -> tuple[bool, str]:
    # If no new_secret, generate
    if new_secret is None:
        new_secret = generate_secret(64)
    if len(new_secret) != 64:
        return False, "secret must be 64 hex chars"
    if not re.match(r"^[a-fA-F0-9]{64}$", new_secret):
        return False, "secret must be hex 64 chars"
    if settings.is_mongo:
        await mongo_update_one("clients", {"discord_id": str(discord_id)}, {"$set": {"secret": new_secret}})
        # Optionally cascade to applications secrets as well to keep app-level in sync
        client = await get_client_by_discord(discord_id)
        if client:
            from api.mongo import get_mongo
            await get_mongo()["applications"].update_many({"ownerid": client["ownerid"]}, {"$set": {"secret": new_secret}})
        return True, new_secret
    return False, "Mongo required"

async def update_client_version(discord_id: str, new_version: str) -> tuple[bool, str]:
    if not new_version or len(new_version) > 32:
        return False, "version 1-32 chars"
    if settings.is_mongo:
        await mongo_update_one("clients", {"discord_id": str(discord_id)}, {"$set": {"version": new_version}})
        # Task 6: removed cascade to applications — per-app version is independent now
        return True, new_version
    return False, "Mongo required"

async def update_app_version(app_name: str, ownerid: str, new_version: str) -> tuple[bool, str]:
    """Per-app version update (Task 6) — does not touch clients.version"""
    if not new_version or len(new_version) > 32:
        return False, "version 1-32 chars"
    if settings.is_mongo:
        res = await mongo_update_one("applications", {"name": app_name, "ownerid": ownerid}, {"$set": {"version": new_version}})
        if res.matched_count == 0:
            return False, "App not found"
        return True, new_version
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = res.scalar_one_or_none()
            if not app:
                return False, "App not found"
            app.version = new_version
            await db.commit()
            return True, new_version

# ---------- Subscription helpers (same hierarchy as Application — per ownerid, shared across apps) ----------
async def ensure_default_subscription(ownerid: str) -> dict | None:
    """Ensure 'default' level 0 subscription exists for ownerid (Task 5)."""
    sub = await get_subscription(ownerid, "default")
    if sub:
        return sub
    try:
        return await create_subscription(ownerid, "default", level=0, created_by="system")
    except Exception:
        return await get_subscription(ownerid, "default")

async def create_subscription(ownerid: str, name: str, level: int, created_by: str | None = None) -> dict:
    if not name or len(name) < 1 or len(name) > 64:
        raise ValueError("subscription name 1-64 chars")
    if not 0 <= level <= 9999:
        raise ValueError("level 0-9999")
    name = name.strip()
    # ensure owner exists? allow any
    if settings.is_mongo:
        existing = await mongo_find_one("subscriptions", {"ownerid": ownerid, "name": name})
        if existing:
            raise ValueError(f"Subscription '{name}' already exists for ownerid {ownerid}")
        doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "ownerid": ownerid, "name": name, "level": level, "created_by": created_by, "created_at": utcnow()}
        doc["id"] = doc["_id"]
        await mongo_insert_one("subscriptions", doc)
        return doc
    else:
        from api.database import AsyncSessionLocal
        from api.models import Subscription
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            res = await db.execute(select(Subscription).where(Subscription.owner_id == ownerid, Subscription.name == name))
            if res.scalar_one_or_none():
                raise ValueError("Subscription exists")
            sub = Subscription(id=str(uuid.uuid4()), owner_id=ownerid, name=name, level=level)
            db.add(sub); await db.commit(); await db.refresh(sub)
            return {"id": sub.id, "_id": sub.id, "ownerid": ownerid, "name": name, "level": level, "created_at": sub.created_at}

async def get_subscription(ownerid: str, name: str) -> dict | None:
    if settings.is_mongo:
        return await mongo_find_one("subscriptions", {"ownerid": ownerid, "name": name})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Subscription
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Subscription).where(Subscription.owner_id == ownerid, Subscription.name == name))
            s = res.scalar_one_or_none()
            if not s: return None
            return {"id": s.id, "_id": s.id, "ownerid": ownerid, "name": s.name, "level": s.level, "created_at": s.created_at}

async def list_subscriptions(ownerid: str, skip: int = 0, limit: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    # Pagination support: page/pageSize or skip/limit, default no limit (backward compat)
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    skip = max(0, int(skip) if skip else 0)
    limit = int(limit) if limit else 0
    if settings.is_mongo:
        return await mongo_find("subscriptions", {"ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)] if limit or skip else None)
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Subscription
        async with AsyncSessionLocal() as db:
            q = select(Subscription).where(Subscription.owner_id == ownerid).order_by(Subscription.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"id": s.id, "_id": s.id, "ownerid": ownerid, "name": s.name, "level": s.level, "created_at": s.created_at} for s in res.scalars().all()]

async def delete_subscription(ownerid: str, name: str) -> bool:
    if name == "default":
        raise ValueError("Cannot delete default subscription")
    if settings.is_mongo:
        res = await mongo_delete_one("subscriptions", {"ownerid": ownerid, "name": name})
        return res.deleted_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Subscription
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Subscription).where(Subscription.owner_id == ownerid, Subscription.name == name))
            s = res.scalar_one_or_none()
            if not s: return False
            await db.delete(s); await db.commit()
            return True

async def resolve_subscription(ownerid: str, name: str | None) -> dict:
    """Resolve subscription by name or default. Ensures default exists."""
    if name:
        sub = await get_subscription(ownerid, name.strip())
        if not sub:
            raise ValueError(f"Subscription '{name}' not found for ownerid {ownerid}. Use /sub-create first.")
        return sub
    # default
    sub = await ensure_default_subscription(ownerid)
    if not sub:
        raise ValueError("Default subscription missing")
    return sub

# ---------- Application helpers ----------
async def get_app(name: str, ownerid: str) -> dict | None:
    if settings.is_mongo:
        return await mongo_find_one("applications", {"name": name, "ownerid": ownerid})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == ownerid))
            app = res.scalar_one_or_none()
            if not app: return None
            return {"_id": app.id, "id": app.id, "name": app.name, "ownerid": app.owner_id, "owner_id": app.owner_id, "secret": app.secret, "seller_key": app.seller_key, "version": app.version, "hwid_lock": app.hwid_lock, "enabled": app.enabled, "paused": getattr(app, "paused", False), "pause_message": getattr(app, "pause_message", "Application is currently under maintenance."), "download_link": getattr(app, "download_link", ""), "app_hash": getattr(app, "app_hash", ""), "created_at": app.created_at, "discord_owner_id": app.owner_id}

async def get_app_by_name_global(name: str) -> list[dict]:
    if settings.is_mongo:
        return await mongo_find("applications", {"name": name})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name))
            return [{"name": a.name, "ownerid": a.owner_id, "secret": a.secret, "version": a.version, "hwid_lock": a.hwid_lock, "enabled": a.enabled, "paused": getattr(a, "paused", False), "pause_message": getattr(a, "pause_message", "Application is currently under maintenance."), "download_link": getattr(a, "download_link", ""), "app_hash": getattr(a, "app_hash", ""), "seller_key": a.seller_key, "id": a.id, "_id": a.id, "created_at": a.created_at} for a in res.scalars().all()]

async def list_apps_by_ownerid(ownerid: str, skip: int = 0, limit: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    skip = max(0, int(skip) if skip else 0)
    limit = int(limit) if limit else 0
    if settings.is_mongo:
        return await mongo_find("applications", {"ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)] if limit or skip else None)
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            q = select(Application).where(Application.owner_id == ownerid).order_by(Application.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"name": a.name, "ownerid": a.owner_id, "secret": a.secret, "version": a.version, "hwid_lock": a.hwid_lock, "enabled": a.enabled, "paused": getattr(a, "paused", False), "pause_message": getattr(a, "pause_message", "Application is currently under maintenance."), "download_link": getattr(a, "download_link", ""), "app_hash": getattr(a, "app_hash", ""), "seller_key": a.seller_key, "id": a.id, "_id": a.id} for a in res.scalars().all()]

async def list_apps_by_discord(discord_id: str) -> list[dict]:
    # discord owner -> find client -> list by ownerid
    client = await get_client_by_discord(discord_id)
    if client:
        return await list_apps_by_ownerid(client["ownerid"])
    # Fallback for owner or old sqlite apps where ownerid == discord_id
    if settings.is_mongo:
        return await mongo_find("applications", {"discord_owner_id": str(discord_id)})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.owner_id == str(discord_id)))
            return [{"name": a.name, "ownerid": a.owner_id, "secret": a.secret, "version": a.version, "hwid_lock": a.hwid_lock, "enabled": a.enabled, "seller_key": a.seller_key, "id": a.id} for a in res.scalars().all()]

async def create_app(name: str, ownerid: str, discord_owner_id: str, version: str | None = None, hwid_lock: bool = True) -> dict:
    # Task 6: per-app version independent — do not copy clients.version; default to "1.0" or provided version
    client = await get_client_by_ownerid(ownerid)
    if client and client.get("secret"):
        secret = client["secret"]
    else:
        secret = generate_secret(64)
    version = version or "1.0"
    seller_key = generate_seller_key()
    doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "name": name, "ownerid": ownerid, "discord_owner_id": str(discord_owner_id), "secret": secret, "seller_key": seller_key, "version": version, "hwid_lock": hwid_lock, "enabled": True, "paused": False, "pause_message": "Application is currently under maintenance.", "download_link": "", "app_hash": "", "created_at": utcnow()}
    # Ensure id consistency
    doc["id"] = doc["_id"]
    if settings.is_mongo:
        await mongo_insert_one("applications", doc)
        return doc
    else:
        from api.database import AsyncSessionLocal
        from api.models import Application
        async with AsyncSessionLocal() as db:
            app = Application(id=doc["id"], name=name, owner_id=ownerid, secret=secret, seller_key=seller_key, version=version, hwid_lock=hwid_lock)
            db.add(app); await db.commit(); await db.refresh(app)
            return doc

async def delete_app(name: str, ownerid: str) -> bool:
    if settings.is_mongo:
        from api.mongo import get_mongo
        res = await mongo_delete_one("applications", {"name": name, "ownerid": ownerid})
        # cascade licenses etc (use same db handle, ignore errors) — Task 7: also delete users
        try:
            m = get_mongo()
            await m["licenses"].delete_many({"app_name": name, "ownerid": ownerid})
            await m["users"].delete_many({"app_name": name, "ownerid": ownerid})
            await m["variables"].delete_many({"app_name": name, "ownerid": ownerid})
            await m["sessions"].delete_many({"app_name": name, "ownerid": ownerid})
            await m["blacklists"].delete_many({"app_name": name, "ownerid": ownerid})
        except Exception:
            pass
        return res.deleted_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Application
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Application).where(Application.name == name, Application.owner_id == ownerid))
            app = res.scalar_one_or_none()
            if not app: return False
            await db.delete(app); await db.commit()
            return True

# ---------- License helpers ----------
async def create_licenses(app_name: str, ownerid: str, amount: int, level: int = 0, duration_days: int | None = 30, note: str | None = None, created_by_discord: str | None = None, prefix: str | None = None, hwid_lock: bool = True, subscription: str | None = None) -> list[dict]:
    app = await get_app(app_name, ownerid)
    if not app: raise ValueError("App not found")
    # Resolve subscription -> level (Task5 default 0)
    sub_name = subscription
    sub_id = None
    if subscription:
        sub = await get_subscription(ownerid, subscription.strip())
        if not sub:
            raise ValueError(f"Subscription '{subscription}' not found for ownerid {ownerid}. Use /sub-create.")
        level = sub["level"]
        sub_name = sub["name"]
        sub_id = sub["id"]
    else:
        # No subscription given — use default subscription if exists, else keep level as provided
        try:
            default_sub = await ensure_default_subscription(ownerid)
            if default_sub:
                sub_name = default_sub["name"]
                sub_id = default_sub["id"]
                # If caller didn't specify level explicitly (still default 0), use subscription's level;
                # Otherwise keep provided level but still tag subscription as default (for backward compat)
                if level == 0 and default_sub["level"] != 0:
                    level = default_sub["level"]
        except Exception:
            sub_name = "default"
            sub_id = None
    keys = []
    for _ in range(amount):
        raw = f"{prefix}-{generate_license_key()}" if prefix else generate_license_key()
        # ensure unique
        for _ in range(5):
            exists = await mongo_find_one("licenses", {"key": raw}) if settings.is_mongo else None
            if not exists:
                if not settings.is_mongo:
                    # check sqlite
                    from api.database import AsyncSessionLocal
                    from sqlalchemy import select
                    from api.models import License
                    async with AsyncSessionLocal() as db:
                        exists2 = await db.execute(select(License).where(License.key == raw))
                        if not exists2.scalar_one_or_none():
                            break
                else:
                    break
            raw = f"{prefix}-{generate_license_key()}" if prefix else generate_license_key()
        duration = None if duration_days == 0 else duration_days
        expires = utcnow() + timedelta(days=duration) if duration is not None else None
        doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "key": raw, "app_name": app_name, "ownerid": ownerid, "app_id": app.get("id") or app.get("_id"), "level": level, "subscription": sub_name, "subscription_id": sub_id, "duration_days": duration, "expires_at": expires, "hwid": None, "hwid_lock": hwid_lock, "status": "active", "note": note, "created_by": created_by_discord, "created_at": utcnow(), "last_login": None, "uses": 0}
        doc["id"] = doc["_id"]
        if settings.is_mongo:
            await mongo_insert_one("licenses", doc)
        else:
            from api.database import AsyncSessionLocal
            from api.models import License
            async with AsyncSessionLocal() as db:
                lic = License(id=doc["id"], key=raw, app_id=doc["app_id"], level=level, subscription=sub_name, subscription_id=sub_id, duration_days=duration, expires_at=expires, hwid_lock=hwid_lock, note=note, created_by=created_by_discord)
                db.add(lic); await db.commit()
        keys.append(doc)
    return keys

async def get_license(key: str) -> dict | None:
    if settings.is_mongo:
        return await mongo_find_one("licenses", {"key": key})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import License
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic: return None
            return {"id": lic.id, "_id": lic.id, "key": lic.key, "app_id": lic.app_id, "level": lic.level, "duration_days": lic.duration_days, "expires_at": lic.expires_at, "hwid": lic.hwid, "status": lic.status, "note": lic.note, "created_at": lic.created_at, "uses": lic.uses, "ownerid": None, "app_name": None}  # ownerid not stored in sqlite; need to fetch via app

async def get_license_for_app(key: str, app_name: str, ownerid: str) -> dict | None:
    if settings.is_mongo:
        return await mongo_find_one("licenses", {"key": key, "app_name": app_name, "ownerid": ownerid})
    else:
        # SQLite: need to join via app
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import License, Application
        async with AsyncSessionLocal() as db:
            # find app first
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return None
            res = await db.execute(select(License).where(License.key == key, License.app_id == app.id))
            lic = res.scalar_one_or_none()
            if not lic: return None
            return {"id": lic.id, "key": lic.key, "app_id": lic.app_id, "level": lic.level, "expires_at": lic.expires_at, "hwid": lic.hwid, "status": lic.status, "uses": lic.uses, "app_name": app_name, "ownerid": ownerid}

async def list_licenses(app_name: str, ownerid: str, status: str | None = None, limit: int | None = None, skip: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    # Pagination: page/pageSize overrides skip/limit, default limit 50 for backward compat when no pagination provided
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    else:
        if limit is None:
            limit = 50
        skip = max(0, int(skip) if skip else 0)
        limit = int(limit) if limit else 0
    if settings.is_mongo:
        filt = {"app_name": app_name, "ownerid": ownerid}
        if status: filt["status"] = status
        return await mongo_find("licenses", filt, limit=limit, skip=skip, sort=[("created_at", -1)])
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import License, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return []
            q = select(License).where(License.app_id == app.id)
            if status: q = q.where(License.status == status)
            q = q.order_by(License.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"key": l.key, "status": l.status, "level": l.level, "expires_at": l.expires_at, "hwid": l.hwid, "uses": l.uses, "created_at": l.created_at, "id": l.id} for l in res.scalars().all()]

async def update_license(key: str, ownerid: str | None = None, app_name: str | None = None, **fields) -> bool:
    if settings.is_mongo:
        filt = {"key": key}
        if ownerid: filt["ownerid"] = ownerid
        if app_name: filt["app_name"] = app_name
        res = await mongo_update_one("licenses", filt, {"$set": fields})
        return res.modified_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import License, Application
        async with AsyncSessionLocal() as db:
            if app_name and ownerid:
                a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
                app = a_res.scalar_one_or_none()
                if not app: return False
                res = await db.execute(select(License).where(License.key == key, License.app_id == app.id))
            else:
                res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic: return False
            for k, v in fields.items():
                setattr(lic, k, v)
            await db.commit()
            return True

async def delete_license(key: str, ownerid: str | None = None, app_name: str | None = None) -> bool:
    if settings.is_mongo:
        filt = {"key": key}
        if ownerid: filt["ownerid"] = ownerid
        if app_name: filt["app_name"] = app_name
        res = await mongo_delete_one("licenses", filt)
        return res.deleted_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import License, Application
        async with AsyncSessionLocal() as db:
            if app_name and ownerid:
                a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
                app = a_res.scalar_one_or_none()
                if not app: return False
                res = await db.execute(select(License).where(License.key == key, License.app_id == app.id))
            else:
                res = await db.execute(select(License).where(License.key == key))
            lic = res.scalar_one_or_none()
            if not lic: return False
            await db.delete(lic); await db.commit()
            return True

# ---------- User helpers (per app, with subscription) ----------
async def create_user(app_name: str, ownerid: str, username: str, password: str, subscription: str | None = None, hwid: str | None = None, hwid_lock: bool = True, created_by: str | None = None, expires_at=None) -> dict:
    if not username or len(username) < 3 or len(username) > 32:
        raise ValueError("username 3-32 chars")
    if not password or len(password) < 1 or len(password) > 64:
        raise ValueError("password 1-64 chars")
    if not re.match(r"^[A-Za-z0-9_\-]+$", username):
        raise ValueError("username alphanumeric + _ - only")
    app = await get_app(app_name, ownerid)
    if not app:
        raise ValueError("App not found")
    # Parse expires_at (Task 1): None/lifetime vs ISO8601
    try:
        expires_dt = parse_expires_at(expires_at) if expires_at is not None or "expires_at" in locals() else None
    except ValueError as ve:
        raise ValueError(str(ve))
    # Actually if caller passed expires_at param, parse it; if not passed default None already handled
    # For helper, we need to allow explicit None = lifetime; parse_expires_at(None)=None
    if expires_at is not None:
        try:
            expires_dt = parse_expires_at(expires_at)
        except ValueError as ve:
            raise ValueError(str(ve))
    else:
        # Use helper parse to normalize (None -> None)
        expires_dt = None
        # If expires_at was explicitly passed as string "0", it would have been handled above; here it's None
        # So we keep lifetime
        pass
    # Resolve subscription -> level (Task 5 default 0)
    sub_name = subscription
    sub_id = None
    level = 0
    if subscription:
        sub = await get_subscription(ownerid, subscription.strip())
        if not sub:
            raise ValueError(f"Subscription '{subscription}' not found")
        sub_name = sub["name"]
        sub_id = sub["id"]
        level = sub["level"]
    else:
        try:
            default_sub = await ensure_default_subscription(ownerid)
            if default_sub:
                sub_name = default_sub["name"]
                sub_id = default_sub["id"]
                level = default_sub["level"]
            else:
                sub_name = "default"
                level = 0
        except Exception:
            sub_name = "default"
            level = 0
    # Check existence
    if settings.is_mongo:
        existing = await mongo_find_one("users", {"username": username, "app_name": app_name, "ownerid": ownerid})
        if existing:
            raise ValueError("Username already exists for this app")
        from common.crypto import hash_password
        doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "username": username, "password_hash": hash_password(password), "app_name": app_name, "ownerid": ownerid, "app_id": app.get("id") or app.get("_id"), "subscription": sub_name, "subscription_id": sub_id, "level": level, "hwid": hwid, "hwid_lock": hwid_lock, "banned": False, "status": "active", "expires_at": expires_dt, "created_by": created_by, "created_at": utcnow(), "last_login": None, "ip": None}
        doc["id"] = doc["_id"]
        await mongo_insert_one("users", doc)
        return doc
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import User, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app_obj = a_res.scalar_one_or_none()
            if not app_obj:
                raise ValueError("App not found")
            res = await db.execute(select(User).where(User.app_id == app_obj.id, User.username == username))
            if res.scalar_one_or_none():
                raise ValueError("Username exists")
            from common.crypto import hash_password
            u = User(id=str(uuid.uuid4()), username=username, password_hash=hash_password(password), app_id=app_obj.id, hwid=hwid, subscription=sub_name, subscription_id=sub_id, level=level, expires_at=expires_dt, status="active")
            db.add(u); await db.commit(); await db.refresh(u)
            return {"id": u.id, "_id": u.id, "username": username, "app_name": app_name, "ownerid": ownerid, "subscription": sub_name, "subscription_id": sub_id, "level": level, "hwid": hwid, "created_at": u.created_at, "expires_at": u.expires_at, "status": u.status}

async def get_user(app_name: str, ownerid: str, username: str) -> dict | None:
    if settings.is_mongo:
        return await mongo_find_one("users", {"username": username, "app_name": app_name, "ownerid": ownerid})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import User, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return None
            res = await db.execute(select(User).where(User.app_id == app.id, User.username == username))
            u = res.scalar_one_or_none()
            if not u: return None
            return {"id": u.id, "_id": u.id, "username": u.username, "app_name": app_name, "ownerid": ownerid, "subscription": u.subscription, "subscription_id": u.subscription_id, "level": u.level, "hwid": u.hwid, "banned": u.banned, "status": getattr(u, "status", "active"), "expires_at": getattr(u, "expires_at", None), "created_at": u.created_at, "last_login": u.last_login}

async def list_users(app_name: str, ownerid: str, limit: int | None = None, skip: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    else:
        if limit is None:
            limit = 50
        skip = max(0, int(skip) if skip else 0)
        limit = int(limit) if limit else 0
    if settings.is_mongo:
        return await mongo_find("users", {"app_name": app_name, "ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)])
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import User, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return []
            q = select(User).where(User.app_id == app.id).order_by(User.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"id": u.id, "_id": u.id, "username": u.username, "app_name": app_name, "ownerid": ownerid, "subscription": u.subscription, "level": u.level, "hwid": u.hwid, "banned": u.banned, "status": getattr(u, "status", "active"), "expires_at": getattr(u, "expires_at", None), "created_at": u.created_at} for u in res.scalars().all()]


async def delete_user(app_name: str, ownerid: str, username: str) -> bool:
    if settings.is_mongo:
        res = await mongo_delete_one("users", {"username": username, "app_name": app_name, "ownerid": ownerid})
        return res.deleted_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import User, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return False
            res = await db.execute(select(User).where(User.app_id == app.id, User.username == username))
            u = res.scalar_one_or_none()
            if not u: return False
            await db.delete(u); await db.commit()
            return True

async def update_user(app_name: str, ownerid: str, username: str, **fields) -> bool:
    if settings.is_mongo:
        res = await mongo_update_one("users", {"username": username, "app_name": app_name, "ownerid": ownerid}, {"$set": fields})
        return res.modified_count > 0
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import User, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return False
            res = await db.execute(select(User).where(User.app_id == app.id, User.username == username))
            u = res.scalar_one_or_none()
            if not u: return False
            for k, v in fields.items():
                setattr(u, k, v)
            await db.commit()
            return True

async def register_user_via_key(app_name: str, ownerid: str, username: str, password: str, key: str, hwid: str, ip: str | None = None, expires_at=None) -> dict:
    """Register via license key (3 fields username, password, key) — per spec hwid_lock true by default. Task1: also handles expires_at."""
    if not all([username, password, key, hwid]):
        raise ValueError("username, password, key, hwid required")
    # Task 3: password min 1
    if len(password) < 1 or len(password) > 64:
        raise ValueError("password 1-64 chars")
    # Parse expires_at if provided (Task1); if not provided, user inherits lifetime (None)
    expires_dt = None
    if expires_at is not None:
        try:
            expires_dt = parse_expires_at(expires_at)
        except ValueError as ve:
            raise ValueError(str(ve))
    app = await get_app(app_name, ownerid)
    if not app:
        raise ValueError("App not found")
    lic = await get_license_for_app(key, app_name, ownerid)
    if not lic:
        raise ValueError("License not found for this app/ownerid")
    if lic.get("status") == "banned":
        raise ValueError("License banned")
    if lic.get("status") == "paused":
        raise ValueError("License paused")
    if is_expired(lic.get("expires_at")):
        raise ValueError("License expired")
    if settings.is_mongo:
        from api.mongo import get_mongo
        from common.crypto import hash_password
        if await get_mongo()["users"].find_one({"license_key": key, "app_name": app_name, "ownerid": ownerid}):
            raise ValueError("License already used")
        if await get_mongo()["users"].find_one({"username": username, "app_name": app_name, "ownerid": ownerid}):
            raise ValueError("Username already exists")
        # HWID lock: per-key hwid_lock true by default
        hwid_lock = lic.get("hwid_lock", True)
        if hwid_lock and lic.get("hwid") and lic.get("hwid") != hwid:
            raise ValueError(f"HWID mismatch. Expected {lic.get('hwid')[:12]}...")
        if hwid_lock and not lic.get("hwid"):
            await update_license(key, ownerid=ownerid, app_name=app_name, hwid=hwid)
        # Use license's subscription
        sub_name = lic.get("subscription") or "default"
        sub_id = lic.get("subscription_id")
        level = lic.get("level", 0)
        # Ensure subscription exists, else fallback to default
        if sub_name:
            try:
                sub = await get_subscription(ownerid, sub_name)
                if sub:
                    level = sub["level"]
            except Exception:
                pass
        doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "username": username, "password_hash": hash_password(password), "app_name": app_name, "ownerid": ownerid, "app_id": app.get("id"), "subscription": sub_name, "subscription_id": sub_id, "level": level, "hwid": hwid, "hwid_lock": hwid_lock, "license_key": key, "license_id": lic.get("id"), "banned": False, "status": "active", "expires_at": expires_dt, "created_at": utcnow(), "last_login": None, "ip": ip}
        doc["id"] = doc["_id"]
        await get_mongo()["users"].insert_one(doc)
        await update_license(key, ownerid=ownerid, app_name=app_name, uses=lic.get("uses",0)+1, hwid=hwid if hwid_lock and not lic.get("hwid") else lic.get("hwid"))
        return doc
    else:
        raise ValueError("Mongo required for register via key")

# ---------- Checks for limits ----------
async def can_create_app(discord_id: str) -> tuple[bool, str]:
    if is_owner_discord(discord_id):
        return True, ""
    client = await get_client_by_discord(discord_id)
    if not client:
        return False, "Not registered. Use /register first."
    if client.get("premium"):
        return True, ""
    max_apps = client.get("limits", {}).get("max_apps", DEFAULT_MAX_APPS)
    if max_apps == 9999 or max_apps is None:
        return True, ""
    if settings.is_mongo:
        count = await mongo_count("applications", {"ownerid": client["ownerid"]})
    else:
        count = len(await list_apps_by_ownerid(client["ownerid"]))
    if count >= max_apps:
        return False, f"Limit reached: {max_apps} app(s). Upgrade to premium via owner."
    return True, ""

async def can_create_keys(discord_id: str, app_name: str, amount: int) -> tuple[bool, str]:
    client = await get_client_by_discord(discord_id)
    if not client:
        # Should not happen
        if is_owner_discord(discord_id):
            return True, ""
        return False, "Not registered"
    if client.get("premium"):
        return True, ""
    app = await get_app(app_name, client["ownerid"])
    if not app:
        return False, "App not found"
    max_keys = client.get("limits", {}).get("max_keys_per_app", DEFAULT_MAX_KEYS_PER_APP)
    if max_keys == 999999 or max_keys is None:
        return True, ""
    existing = await mongo_count("licenses", {"app_name": app_name, "ownerid": client["ownerid"]}) if settings.is_mongo else len(await list_licenses(app_name, client["ownerid"], limit=1000))
    if existing + amount > max_keys:
        return False, f"Limit: {max_keys} keys per app (currently {existing}). Upgrade to premium."
    return True, ""

def is_expired(dt):
    if dt is None: return False
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
    return dt < datetime.now(timezone.utc)

# ---------- Session helpers ----------
async def create_session(app_name: str, ownerid: str, app_id: str, license_key: str | None = None, license_id: str | None = None, hwid: str | None = None, ip: str | None = None, token: str | None = None):
    import secrets
    token = token or secrets.token_urlsafe(48)
    doc = {"_id": str(uuid.uuid4()), "id": str(uuid.uuid4()), "token": token, "app_name": app_name, "ownerid": ownerid, "app_id": app_id, "license_id": license_id, "license_key": license_key, "hwid": hwid, "ip": ip, "validated": True, "created_at": utcnow(), "expires_at": utcnow() + timedelta(minutes=settings.jwt_expire_minutes) if False else utcnow() + timedelta(minutes=settings.jwt_expire_minutes)}
    # Actually use settings expiry
    doc["expires_at"] = utcnow() + timedelta(minutes=settings.jwt_expire_minutes)
    doc["id"] = doc["_id"]
    if settings.is_mongo:
        await mongo_insert_one("sessions", doc)
    else:
        from api.database import AsyncSessionLocal
        from api.models import Session
        async with AsyncSessionLocal() as db:
            s = Session(id=doc["id"], token=token, app_id=app_id, license_id=license_id, hwid=hwid, ip=ip, expires_at=doc["expires_at"])
            db.add(s); await db.commit()
    return doc

async def get_session(token: str, app_name: str | None = None, ownerid: str | None = None):
    if settings.is_mongo:
        filt = {"token": token}
        if app_name: filt["app_name"] = app_name
        if ownerid: filt["ownerid"] = ownerid
        return await mongo_find_one("sessions", filt)
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Session
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Session).where(Session.token == token))
            s = res.scalar_one_or_none()
            if not s: return None
            return {"token": s.token, "hwid": s.hwid, "ip": s.ip, "created_at": s.created_at, "expires_at": s.expires_at, "validated": s.validated}

# ---------- Variable helpers ----------
async def set_variable(app_name: str, ownerid: str, var_id: str, value: str, authed: bool = False):
    if settings.is_mongo:
        from api.mongo import get_mongo
        await get_mongo()["variables"].update_one({"app_name": app_name, "ownerid": ownerid, "var_id": var_id}, {"$set": {"value": value, "authed": authed, "updated_at": utcnow()}, "$setOnInsert": {"created_at": utcnow()}}, upsert=True)
        return True
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import AppVariable, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return False
            v_res = await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == var_id))
            var = v_res.scalar_one_or_none()
            if var: var.value = value; var.authed = authed
            else: db.add(AppVariable(app_id=app.id, var_id=var_id, value=value, authed=authed))
            await db.commit()
            return True

async def get_variable(app_name: str, ownerid: str, var_id: str):
    if settings.is_mongo:
        return await mongo_find_one("variables", {"app_name": app_name, "ownerid": ownerid, "var_id": var_id})
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import AppVariable, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return None
            v_res = await db.execute(select(AppVariable).where(AppVariable.app_id == app.id, AppVariable.var_id == var_id))
            var = v_res.scalar_one_or_none()
            if not var: return None
            return {"var_id": var.var_id, "value": var.value, "authed": var.authed}

async def list_variables(app_name: str, ownerid: str, skip: int = 0, limit: int = 0, page: int | None = None, pageSize: int | None = None):
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    skip = max(0, int(skip) if skip else 0)
    limit = int(limit) if limit else 0
    if settings.is_mongo:
        return await mongo_find("variables", {"app_name": app_name, "ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)] if limit or skip else None)
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import AppVariable, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return []
            q = select(AppVariable).where(AppVariable.app_id == app.id)
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"var_id": v.var_id, "value": v.value, "authed": v.authed} for v in res.scalars().all()]

# ---------- Blacklist helpers with pagination ----------
async def list_blacklists(app_name: str, ownerid: str, skip: int = 0, limit: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    skip = max(0, int(skip) if skip else 0)
    limit = int(limit) if limit else 0
    if settings.is_mongo:
        return await mongo_find("blacklists", {"app_name": app_name, "ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)])
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Blacklist, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return []
            from sqlalchemy import select as sel
            q = sel(Blacklist).where(Blacklist.app_id == app.id).order_by(Blacklist.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"hwid": b.hwid, "ip": b.ip, "reason": b.reason, "created_at": b.created_at} for b in res.scalars().all()]

async def list_sessions_paginated(app_name: str, ownerid: str, skip: int = 0, limit: int = 0, page: int | None = None, pageSize: int | None = None) -> list[dict]:
    if page is not None:
        page = max(1, int(page))
        pageSize = int(pageSize) if pageSize else 15
        pageSize = max(1, min(100, pageSize))
        skip = (page - 1) * pageSize
        limit = pageSize
    skip = max(0, int(skip) if skip else 0)
    limit = int(limit) if limit else 0
    # default limit 30 for backward compat when no pagination
    if page is None and limit == 0:
        limit = 30
    if settings.is_mongo:
        return await mongo_find("sessions", {"app_name": app_name, "ownerid": ownerid}, limit=limit, skip=skip, sort=[("created_at", -1)])
    else:
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Session, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return []
            q = select(Session).where(Session.app_id == app.id).order_by(Session.created_at.desc())
            if skip: q = q.offset(skip)
            if limit: q = q.limit(limit)
            res = await db.execute(q)
            return [{"token": s.token[:16]+"...", "hwid": s.hwid, "ip": s.ip, "created_at": s.created_at, "validated": s.validated} for s in res.scalars().all()]

# ---------- Shared Unlink (Bug 3) ----------
from typing import Literal

async def unlink_discord_account(discord_id: str, initiated_by: Literal["web", "discord"] = "discord") -> tuple[bool, str]:
    """
    Single shared unlink logic for both bot /disconnect and website Disconnect.
    - Clears discord_id + linked_at from clients
    - Invalidates any pending unused link_codes for that ownerid
    - Logs via webhook with initiated_by for audit
    - Owner Panel access is dynamic per-request (is_owner_discord), so no cache revoke needed
    Returns (ok, message)
    """
    discord_id = str(discord_id).strip()
    if not discord_id:
        return False, "Missing discord_id"
    from api.mongo import get_mongo
    m = get_mongo()
    client = await m.clients.find_one({"discord_id": discord_id})
    if not client:
        return False, "Not linked — no account found for this Discord"
    ownerid = client.get("ownerid")
    email = client.get("email", "unknown")
    # Clear discord_id
    try:
        res = await m.clients.update_one({"_id": client["_id"]}, {"$unset": {"discord_id": "", "linked_at": ""}})
        if res.modified_count == 0 and not client.get("discord_id"):
            return False, "Already disconnected"
    except Exception as e:
        return False, f"DB error: {e}"
    # Invalidate pending unused link codes for this ownerid
    try:
        await m.link_codes.update_many(
            {"ownerid": ownerid, "used": False},
            {"$set": {"used": True, "used_at": utcnow(), "invalidated_by_unlink": True, "initiated_by": initiated_by}}
        )
    except Exception:
        pass
    # Audit log with initiated_by
    try:
        from common.webhook import log_client
        await log_client(
            f"Disconnect ({initiated_by})",
            discord_id,
            f"unlinked {email} ownerid {ownerid} via {initiated_by} — discord_id {discord_id} cleared, pending codes invalidated"
        )
    except Exception:
        pass
    # Extra console log
    try:
        from common.console import success as _succ
        _succ(f"Unlinked discord {discord_id} ownerid {ownerid} via {initiated_by}")
    except: pass
    return True, f"Unlinked Discord {discord_id} from {email} ownerid {ownerid} (via {initiated_by})"

# ---------- Blacklist ----------
async def is_blacklisted_mongo(app_name: str, ownerid: str, hwid: str | None, ip: str | None) -> bool:
    if settings.is_mongo:
        # check any entry matching hwid or ip
        filt = {"app_name": app_name, "ownerid": ownerid}
        cur = await mongo_find("blacklists", filt)
        for e in cur:
            if e.get("hwid") and hwid and e["hwid"] == hwid: return True
            if e.get("ip") and ip and e["ip"] == ip: return True
        return False
    else:
        # fallback sqlite
        from api.database import AsyncSessionLocal
        from sqlalchemy import select
        from api.models import Blacklist, Application
        async with AsyncSessionLocal() as db:
            a_res = await db.execute(select(Application).where(Application.name == app_name, Application.owner_id == ownerid))
            app = a_res.scalar_one_or_none()
            if not app: return False
            res = await db.execute(select(Blacklist).where(Blacklist.app_id == app.id))
            for e in res.scalars().all():
                if e.hwid and hwid and e.hwid == hwid: return True
                if e.ip and ip and e.ip == ip: return True
            return False

