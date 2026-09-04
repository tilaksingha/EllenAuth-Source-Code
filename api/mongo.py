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

async def init_mongo():
    """Ensure indexes. Called on startup (lifespan). Idempotent."""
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
        await m.clients.create_index("discord_id", unique=True)
        await m.clients.create_index("ownerid", unique=True)
        await m.applications.create_index([("name", 1), ("ownerid", 1)], unique=True)
        await m.applications.create_index("ownerid")
        await m.applications.create_index("discord_owner_id")
        await m.licenses.create_index("key", unique=True)
        await m.licenses.create_index([("app_name", 1), ("ownerid", 1)])
        await m.licenses.create_index("ownerid")
        await m.sessions.create_index("token", unique=True)
        await m.variables.create_index([("app_name", 1), ("ownerid", 1), ("var_id", 1)], unique=True)
        await m.blacklists.create_index([("app_name", 1), ("ownerid", 1)])
        print(f"[RAFF AUTH] MongoDB 7 connected: {m.name} @ {settings.mongodb_uri[:32]}...")
    except Exception as e:
        print(f"[RAFF AUTH] Mongo init warning: {e}")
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
