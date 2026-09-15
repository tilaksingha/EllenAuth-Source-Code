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

# Phase 1: Additive response signing (opt-in via X-Signature header, does not break plain clients)
import hmac as _hmac
import json as _json

def generate_response_signature(secret: str, payload_data: dict) -> str:
    """Generate SHA256 HMAC signature of serialized JSON payload for SDK tamper verification."""
    canonical_json = _json.dumps(payload_data, sort_keys=True, separators=(',', ':'))
    return _hmac.new(secret.encode('utf-8'), canonical_json.encode('utf-8'), hashlib.sha256).hexdigest()

def verify_response_signature(secret: str, payload_data: dict, signature: str) -> bool:
    """Verify HMAC signature (constant-time compare)."""
    expected = generate_response_signature(secret, payload_data)
    return _hmac.compare_digest(expected, signature)
