"""
RAFF AUTH — Python DLL/Class Library Example
Target: WITHIN windows apps: dll (used as library imported by host EXE, C# via pythonnet, or other Python app)
Expose simple functions for host to call.

Host EXE (C#) via pythonnet:
  dynamic auth = Py.Import("dll_usage");
  bool ok = auth.authenticate("RAFF-XXXX-...");

Or pure Python host:
  import dll_usage
  dll_usage.authenticate("RAFF-XXXX-...")
"""
from raff_auth import RaffAuth, RaffAuthError

# Config (could be passed by host at runtime to avoid hard-coding)
_NAME = "MyApp"
_OWNERID = "123456789012345678"
_SECRET = "paste_secret_here"
_VERSION = "1.0"
_API_URL = "http://localhost:8000"

_auth_instance: RaffAuth | None = None

def _get_auth() -> RaffAuth:
    global _auth_instance
    if _auth_instance is None:
        _auth_instance = RaffAuth(name=_NAME, ownerid=_OWNERID, secret=_SECRET, version=_VERSION, api_url=_API_URL)
        _auth_instance.init()
    return _auth_instance

def authenticate(key: str, hwid: str | None = None) -> bool:
    """Called by host EXE/DLL loader. Returns True if license valid and HWID matches."""
    try:
        auth = _get_auth()
        auth.license(key, hwid=hwid)
        return auth.validate()
    except RaffAuthError as e:
        print(f"[RAFF DLL] Auth failed: {e}")
        return False

def validate_session() -> bool:
    """Host can poll this to check session still valid."""
    if _auth_instance is None: return False
    return _auth_instance.validate()

def get_var(var_id: str) -> str | None:
    try: return _get_auth().var(var_id)
    except: return None

# For testing as standalone
if __name__ == "__main__":
    k = input("Key: ").strip()
    print("authenticate:", authenticate(k))
    print("validate:", validate_session())
