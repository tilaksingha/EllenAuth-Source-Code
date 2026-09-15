"""
RAFF AUTH — MongoDB 7 layer (motor)
All data management via Mongo. Collections: clients, applications, licenses, sessions, variables, blacklists, users (optional)
Fallback to in-memory dict if MONGODB_URI empty and offline test? But spec says mongo; we still support fallback via mongomock if needed.
Pterodactyl: env MONGODB_URI=mongodb+srv://e4ln:orQQ8mcYrQlkxpy1@raff-auth.dulopav.mongodb.net/?appName=RAFF-AUTH
"""
from datetime import datetime, timezone
from typing import Any
from config import settings

try:
    from motor.motor_asyncio import AsyncIOMotorClient
except ImportError:
    AsyncIOMotorClient = None

_initialized = False

def get_mongo():
    # Always create client tied to current running loop — avoids "Event loop is closed" when reusing global across loops (TestClient, bot, etc.)
    if not settings.is_mongo:
        raise RuntimeError("MONGODB_URI not set — cannot use mongo layer")
    if AsyncIOMotorClient is None:
        raise RuntimeError("motor not installed: pip install motor")
    c = AsyncIOMotorClient(settings.mongodb_uri)
    try:
        db = c.get_default_database()
        if db is None or getattr(db, "name", "") == "":
            db = c["raff_auth"]
    except Exception:
        db = c["raff_auth"]
    return db

async def _ensure_index(col, keys, **kwargs):
    """Helper to ensure index exists with desired options, handling sparse conflict."""
    try:
        await col.create_index(keys, **kwargs)
    except Exception as e:
        # If IndexOptionsConflict (code 85), drop and recreate
        msg = str(e).lower()
        if "already exists" in msg or "indexoptionsconflict" in msg or "85" in msg:
            # Try to drop by name and recreate
            try:
                # Determine index name from keys
                if isinstance(keys, str):
                    name = f"{keys}_1"
                elif isinstance(keys, list):
                    name = "_".join([f"{k}_{v}" for k, v in keys])
                else:
                    name = None
                # Try to list existing indexes to find conflicting one
                async for idx in col.list_indexes():
                    # If keys match, drop it
                    idx_keys = list(idx["key"].items()) if hasattr(idx["key"], "items") else []
                    # simple: if name matches or keys similar, drop
                    if idx["name"] == name or (isinstance(keys, str) and keys in idx["key"]):
                        try:
                            await col.drop_index(idx["name"])
                            print(f"[RAFF AUTH] Dropped conflicting index {idx['name']}")
                            break
                        except Exception:
                            pass
                await col.create_index(keys, **kwargs)
            except Exception as e2:
                print(f"[RAFF AUTH] Index ensure failed for {keys}: {e2}")
        else:
            print(f"[RAFF AUTH] Index warning for {keys}: {e}")

async def init_mongo():
    """Ensure indexes. Called on startup (lifespan). Idempotent. Fixes discord_id sparse issue."""
    global _initialized
    if _initialized:
        return
    if not settings.is_mongo:
        print("[RAFF AUTH] MONGODB_URI empty — SQLite fallback (set MONGODB_URI for prod)")
        from api.database import init_db as init_sqlite
        await init_sqlite()
        _initialized = True
        return
    m = get_mongo()
    try:
        # --- FIX: clients.discord_id must be sparse unique to allow multiple web users without discord_id ---
        # Detect existing index and ensure sparse
        try:
            idx_info = []
            async for idx in m.clients.list_indexes():
                idx_info.append(idx)
            discord_idx = next((i for i in idx_info if "discord_id" in i.get("key", {})), None)
            if discord_idx:
                is_sparse = discord_idx.get("sparse", False)
                # Also check partialFilterExpression
                has_partial = "partialFilterExpression" in discord_idx
                if not is_sparse and not has_partial:
                    print(f"[RAFF AUTH] Fixing discord_id index: was not sparse, recreating as sparse...")
                    try:
                        await m.clients.drop_index(discord_idx["name"])
                    except Exception as de:
                        print(f"[RAFF AUTH] Drop old discord_id index failed: {de}")
                    await m.clients.create_index("discord_id", unique=True, sparse=True)
                    print("[RAFF AUTH] Fixed discord_id index -> sparse unique")
                elif discord_idx["name"] != "discord_id_1":
                    # Normalize name if it's discord_id_1_sparse etc but sparse
                    # Keep one sparse index with standard name
                    count_sparse = sum(1 for i in idx_info if "discord_id" in i.get("key", {}) and i.get("sparse"))
                    if count_sparse > 1:
                        # Deduplicate: keep one
                        for dup in [i for i in idx_info if i["name"] != "discord_id_1" and "discord_id" in i.get("key", {})]:
                            try:
                                await m.clients.drop_index(dup["name"])
                                print(f"[RAFF AUTH] Dropped duplicate discord_id index {dup['name']}")
                            except: pass
                # Ensure ownerid unique exists
            else:
                await m.clients.create_index("discord_id", unique=True, sparse=True)
        except Exception as e:
            print(f"[RAFF AUTH] discord_id index check failed: {e}")
            # Fallback ensure
            await _ensure_index(m.clients, "discord_id", unique=True, sparse=True)

        await _ensure_index(m.clients, "ownerid", unique=True)
        # Cleanup any docs with explicit null discord_id (should be unset for sparse to work cleanly)
        try:
            # Only unset where discord_id is explicitly null (type 10)
            res = await m.clients.update_many({"discord_id": {"$type": "null"}}, {"$unset": {"discord_id": ""}})
            if res.modified_count:
                print(f"[RAFF AUTH] Cleaned {res.modified_count} docs with discord_id=null")
        except Exception:
            pass
        await _ensure_index(m.applications, [("name", 1), ("ownerid", 1)], unique=True)
        await _ensure_index(m.applications, "ownerid")
        await _ensure_index(m.applications, "discord_owner_id")
        await _ensure_index(m.licenses, "key", unique=True)
        await _ensure_index(m.licenses, [("app_name", 1), ("ownerid", 1)])
        await _ensure_index(m.licenses, "ownerid")
        await _ensure_index(m.sessions, "token", unique=True)
        await _ensure_index(m.variables, [("app_name", 1), ("ownerid", 1), ("var_id", 1)], unique=True)
        await _ensure_index(m.blacklists, [("app_name", 1), ("ownerid", 1)])
        # Phase 1: Chat collection indexes
        await _ensure_index(m.chats, [("app_name", 1), ("ownerid", 1), ("channel", 1)])
        await _ensure_index(m.chats, "created_at")
        print(f"[RAFF AUTH] MongoDB 7 connected: {m.name} @ {settings.mongodb_uri[:32]}...")
    except Exception as e:
        print(f"[RAFF AUTH] Mongo init warning: {e}")
        import traceback; traceback.print_exc()
    _initialized = True

def utcnow():
    return datetime.now(timezone.utc)

# Helpers to hide async
async def find_one(col: str, filt: dict) -> dict | None:
    if settings.is_mongo:
        return await get_mongo()[col].find_one(filt)
    # fallback SQLite? For local offline test without mongo, use in-memory dict fallback
    # But we actually still use SQLAlchemy for fallback; this path should not be called if is_mongo False and API uses SQLAlchemy branch.
    # To keep API code simple, we will have two implementations: mongo vs sqlalchemy. For now raise.
    raise RuntimeError("Mongo layer called but MONGODB_URI not set")
