"""
RAFF AUTH — Crypto helpers (rewritten, EllenAuth-style)
- Key format RAFF-XXXX-XXXX-XXXX-XXXX
- bcrypt via `bcrypt` lib directly (avoids passlib+bcrypt 5.0 wrap bug)
"""
import secrets, string, hashlib, bcrypt

RAFF_PREFIX = "RAFF"

def generate_license_key(segment_len: int = 4, segments: int = 4) -> str:
    alphabet = string.ascii_uppercase + string.digits
    parts = ["".join(secrets.choice(alphabet) for _ in range(segment_len)) for _ in range(segments)]
    return f"{RAFF_PREFIX}-{'-'.join(parts)}"

def generate_secret(length: int = 64) -> str:
    return secrets.token_hex(length // 2)

def generate_seller_key() -> str:
    return f"seller_{secrets.token_urlsafe(32)}"

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode()[:72], hashed.encode())
    except Exception:
        return False

def hwid_hash(hwid: str) -> str:
    return hashlib.sha256(hwid.strip().encode()).hexdigest()[:32]
