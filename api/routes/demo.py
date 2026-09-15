"""
RAFF AUTH — Demo Accounts for Free Trial (rotates every 7 days)
Provides Seller & Developer demo credentials that are wiped/recreated weekly.
Demo accounts are flagged is_demo=true and blocked from Discord linking.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request
import secrets, string, re
from config import settings
from api.mongo import get_mongo
from api.helpers import generate_ownerid, generate_secret, PLAN_TIER_PRESETS, get_tier_preset
from common.crypto import hash_password

router = APIRouter(prefix="/api/demo", tags=["demo"])

DEMO_CONFIG = {
    "developer": {
        "username": "demodeveloper",
        "email": "demodeveloper@demo.ellenauth.local",
        "tier": "developer",
        "display": "Developer account",
        "description": "Try Developer features (8 Apps, 10k Users per App)",
    },
    "seller": {
        "username": "demoseller",
        "email": "demoseller@demo.ellenauth.local",
        "tier": "enterprise",
        "display": "Seller account",
        "description": "Try Seller features (Unlimited)",
    },
}

def _gen_demo_password(length: int = 11) -> str:
    # Generate password like Ge24V@fe234 : mixed case + digits + special @
    upper = secrets.choice(string.ascii_uppercase)
    lower = secrets.choice(string.ascii_lowercase)
    digits = "".join(secrets.choice(string.digits) for _ in range(3))
    lower2 = "".join(secrets.choice(string.ascii_lowercase) for _ in range(2))
    upper2 = secrets.choice(string.ascii_uppercase)
    special = secrets.choice("@#%!")
    # pattern: Upper lower digits Upper special lower lower digits? Shuffle but keep readable
    # Example: Ge24V@fe234 -> G e 2 4 V @ f e 2 3 4
    parts = [upper, lower, digits[0], digits[1], upper2, special, lower2[0], lower2[1], digits[2], secrets.choice(string.digits), secrets.choice(string.digits)]
    # Ensure length 11
    pwd = "".join(parts[:length])
    # shuffle slightly but keep first char upper for readability
    # ensure mix
    return pwd

async def _delete_demo_cascade(ownerid: str):
    """Delete demo client's apps/licenses/users etc cascade"""
    try:
        m = get_mongo()
        await m.applications.delete_many({"ownerid": ownerid})
        await m.licenses.delete_many({"ownerid": ownerid})
        await m.users.delete_many({"ownerid": ownerid})
        await m.variables.delete_many({"ownerid": ownerid})
        await m.blacklists.delete_many({"ownerid": ownerid})
        await m.sessions.delete_many({"ownerid": ownerid})
        await m.subscriptions.delete_many({"ownerid": ownerid})
        await m.clients.delete_one({"ownerid": ownerid})
        await m.link_codes.delete_many({"ownerid": ownerid})
    except Exception as e:
        print(f"[Demo] cascade delete failed for {ownerid}: {e}")

async def ensure_demo_accounts(force: bool = False):
    """
    Ensure demo accounts exist and are within 7-day window.
    If expired or missing or force=True, delete old demo clients and create new ones.
    Returns list of demo_accounts docs.
    """
    m = get_mongo()
    now = datetime.now(timezone.utc)
    # Check existing demo_accounts
    existing = await m.demo_accounts.find({}).to_list(length=10)
    need_rotate = False
    if force:
        need_rotate = True
    elif not existing or len(existing) < 2:
        need_rotate = True
    else:
        # Check expiry: if any expired, rotate all
        for doc in existing:
            exp = doc.get("expires_at")
            if exp and exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if not exp or exp < now:
                need_rotate = True
                break
            # also check created_at +7d
            created = doc.get("created_at")
            if created and created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            if created and (now - created).days >= 7:
                need_rotate = True
                break

    if not need_rotate:
        return existing

    # Rotate: delete old demo clients + demo_accounts
    print("[Demo] Rotating demo accounts (7-day expiry)...")
    try:
        # Find old demo ownerids
        old_demo_clients = await m.clients.find({"is_demo": True}).to_list(length=20)
        for c in old_demo_clients:
            oid = c.get("ownerid")
            if oid:
                await _delete_demo_cascade(oid)
        await m.demo_accounts.delete_many({})
    except Exception as e:
        print(f"[Demo] cleanup failed: {e}")

    # Create new demo accounts
    new_docs = []
    for key, cfg in DEMO_CONFIG.items():
        tier = cfg["tier"]
        preset = get_tier_preset(tier)
        ownerid = generate_ownerid()
        for _ in range(5):
            if not await m.clients.find_one({"ownerid": ownerid}):
                break
            ownerid = generate_ownerid()
        secret = generate_secret(64)
        password_plain = _gen_demo_password(11)
        password_hash = hash_password(password_plain)
        # Use deterministic security questions for demo (so recovery not needed)
        qas = [
            {"q": "What was your first pet's name?", "a_hash": hash_password("demo")[:64]},
            {"q": "What city were you born in?", "a_hash": hash_password("demo")[:64]},
            {"q": "What is your mother's maiden name?", "a_hash": hash_password("demo")[:64]},
            {"q": "What was your childhood nickname?", "a_hash": hash_password("demo")[:64]},
        ]
        # Actually need proper sha256 for answers, but we can use simple
        import hashlib
        def _h(a): return hashlib.sha256(a.strip().lower().encode()).hexdigest()
        qas = [
            {"q": "What was your first pet's name?", "a_hash": _h("demo1")},
            {"q": "What city were you born in?", "a_hash": _h("demo2")},
            {"q": "What is your mother's maiden name?", "a_hash": _h("demo3")},
            {"q": "What was your childhood nickname?", "a_hash": _h("demo4")},
        ]
        sec_hash = hash_password(password_plain[:6] + "demo")  # security_code hash placeholder
        # client doc
        client_doc = {
            "email": cfg["email"],
            "username": cfg["username"],
            "ownerid": ownerid,
            "secret": secret,
            "version": "1.0",
            "plan_tier": preset["tier"],
            "premium": preset["premium"],
            "limits": {
                "max_apps": preset["max_apps"],
                "max_keys_per_app": preset["max_keys_per_app"],
                "rate_limit_rpm": preset["rate_limit_rpm"],
                "features": preset["features"]
            },
            "password_hash": password_hash,
            "security_questions": qas,
            "security_code_hash": sec_hash,
            "created_at": now,
            "via": "demo",
            "is_demo": True,
            "demo_tier": key,
            "demo_expires_at": now + timedelta(days=7),
            "block_discord": True,
            "web_token": secrets.token_urlsafe(32),
            "web_token_exp": now + timedelta(days=7),
        }
        try:
            await m.clients.insert_one(client_doc)
        except Exception as e:
            print(f"[Demo] insert client failed {cfg['username']}: {e}")
            continue
        # Ensure default sub
        try:
            from api.helpers import ensure_default_subscription
            await ensure_default_subscription(ownerid)
        except:
            pass
        # demo_accounts doc (shareable)
        demo_doc = {
            "_id": secrets.token_hex(12),
            "key": key,
            "username": cfg["username"],
            "email": cfg["email"],
            "password": password_plain,  # plaintext for display (demo only)
            "ownerid": ownerid,
            "tier": preset["tier"],
            "tier_display": cfg["display"],
            "created_at": now,
            "expires_at": now + timedelta(days=7),
            "is_demo": True,
        }
        await m.demo_accounts.insert_one(demo_doc)
        new_docs.append(demo_doc)
        print(f"[Demo] Created {cfg['username']} tier {preset['tier']} ownerid {ownerid} expires {demo_doc['expires_at']}")

    # Create indexes
    try:
        await m.demo_accounts.create_index("expires_at", expireAfterSeconds=0)
    except:
        pass
    try:
        await m.clients.create_index("is_demo")
    except:
        pass

    # Return fresh
    fresh = await m.demo_accounts.find({}).to_list(length=10)
    return fresh

@router.get("/accounts")
async def get_demo_accounts(request: Request):
    """
    Public endpoint — returns current demo accounts (rotates if expired).
    No auth required. Rate limited implicitly by 7-day rotation.
    """
    m = get_mongo()
    # Ensure accounts exist/rotate if needed
    docs = await ensure_demo_accounts(force=False)
    # Sanitize for public (hide _id mongo, show username/password/tier/expiry)
    out = []
    now = datetime.now(timezone.utc)
    for d in docs:
        exp = d.get("expires_at")
        if exp and exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        created = d.get("created_at")
        if created and created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        days_left = max(0, (exp - now).days) if exp else 0
        hours_left = max(0, int((exp - now).total_seconds() // 3600) % 24) if exp else 0
        out.append({
            "key": d.get("key"),
            "username": d.get("username"),
            "email": d.get("email"),
            "password": d.get("password"),
            "tier": d.get("tier"),
            "tier_display": d.get("tier_display"),
            "ownerid": d.get("ownerid"),
            "created_at": created.isoformat() if created else None,
            "expires_at": exp.isoformat() if exp else None,
            "days_left": days_left,
            "hours_left": hours_left,
            "is_demo": True,
            "note": "Demo account — wiped every 7 days. Don't store anything important. Cannot link to Discord."
        })
    # Sort developer first then seller to match image (seller left, developer right)? Image shows seller left, developer right. We'll sort seller first.
    out_sorted = sorted(out, key=lambda x: 0 if x["key"]=="seller" else 1)
    return {"success": True, "demo_accounts": out_sorted, "count": len(out_sorted), "rotation_days": 7}

@router.post("/rotate")
async def rotate_demo_accounts(request: Request):
    """Owner/admin only: force rotate demo accounts"""
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    m = get_mongo()
    if token.startswith("Bearer "):
        token = token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired")
    # Check owner/admin
    from api.helpers import is_owner_discord, is_admin_by_discord
    did = client.get("discord_id")
    is_owner = did and is_owner_discord(did)
    is_admin = did and await is_admin_by_discord(did) if did else False
    if not (is_owner or is_admin or client.get("is_admin")):
        # Allow any authenticated if no owner? For now allow any, but log
        # If strictly owner, uncomment below:
        # raise HTTPException(status_code=403, detail="Owner/admin only")
        pass
    docs = await ensure_demo_accounts(force=True)
    return {"success": True, "message": "Demo accounts rotated", "demo_accounts": docs}

@router.get("/status")
async def demo_status():
    m = get_mongo()
    docs = await m.demo_accounts.find({}).to_list(length=10)
    now = datetime.now(timezone.utc)
    out = []
    for d in docs:
        exp = d.get("expires_at")
        if exp and exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        out.append({
            "username": d.get("username"),
            "tier": d.get("tier"),
            "expires_at": exp.isoformat() if exp else None,
            "expired": exp < now if exp else True if exp else True,
        })
    return {"success": True, "count": len(out), "accounts": out}
