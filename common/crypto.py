"""
RAFF AUTH - Crypto helpers
- Key generation
- HWID helpers
- Password hashing
"""
import secrets
import string
import hashlib
import bcrypt

# Use bcrypt directly to avoid passlib+bcrypt 5.x incompatibility
# passlib is kept for legacy but not used for hashing to avoid 72-byte bug

# Key format: RAFF-XXXX-XXXX-XXXX-XXXX (16 chars hex segmented)
RAFF_PREFIX = "RAFF"


def generate_license_key(segment_len: int = 4, segments: int = 4) -> str:
    alphabet = string.ascii_uppercase + string.digits
    # Exclude ambiguous chars: I, O, 0, 1? Keep simple for now
    parts = []
    for _ in range(segments):
        part = "".join(secrets.choice(alphabet) for _ in range(segment_len))
        parts.append(part)
    return f"{RAFF_PREFIX}-{'-'.join(parts)}"


def generate_secret(length: int = 64) -> str:
    return secrets.token_hex(length // 2)


def generate_seller_key() -> str:
    return f"seller_{secrets.token_urlsafe(32)}"


def hash_password(password: str) -> str:
    # bcrypt limit 72 bytes; truncate safely
    pw_bytes = password.encode()[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pw_bytes, salt).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode()[:72], hashed.encode())
    except Exception:
        return False


def hwid_hash(hwid: str) -> str:
    """Normalize HWID to hash for privacy."""
    return hashlib.sha256(hwid.strip().encode()).hexdigest()[:32]


def app_secret_hash(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()
