"""
RAFF AUTH — Python EXE Example (Windows executable via PyInstaller)
Target: WITHIN windows apps and executables: exe
Spec: app name, ownerid, secret, version
Build: pyinstaller --onefile exe_main.py

Flow: init() -> license(RAFF-XXXX) -> if not validated exit, else run main app.
HWID auto-bound on first use (hwid_lock).
"""
from raff_auth import RaffAuth, RaffAuthError
import sys

# From Discord /app-create (shows name, ownerid, secret, version)
NAME = "MyApp"
OWNERID = "123456789012345678"  # your Discord ID
SECRET = "paste_secret_here_64_hex"
VERSION = "1.0"
API_URL = "http://localhost:8000"  # or https://api.yourdomain.com for internet

def main():
    auth = RaffAuth(name=NAME, ownerid=OWNERID, secret=SECRET, version=VERSION, api_url=API_URL)
    print(f"[RAFF] Initializing {NAME} v{VERSION} owner {OWNERID[:6]}...")
    try:
        auth.init()
        print("[RAFF] Init OK")
    except RaffAuthError as e:
        print(f"[RAFF] Init failed (update needed?): {e}")
        input("Press Enter to exit..."); sys.exit(1)

    key = input("Enter license key (RAFF-XXXX-XXXX-XXXX-XXXX): ").strip()
    if not key:
        print("No key provided"); sys.exit(1)

    try:
        data = auth.license(key)
        print(f"[RAFF] License OK: level {data['info']['level']} hwid {data['info']['hwid'][:8]}...")
        print(f"[RAFF] Session {auth.session_token[:12]}... validated={auth.validate()}")
    except RaffAuthError as e:
        print(f"[RAFF] License failed: {e}")
        # EllenAuth-style: block execution
        input("Press Enter to exit..."); sys.exit(1)

    # Optional: fetch remote var (kill-switch, discord link, etc.)
    # try: print("Var:", auth.var("announcement"))
    # except: pass

    print("[RAFF] Access granted — running protected code...")
    # Your EXE logic here
    # if not auth.validate(): sys.exit(1) # re-check periodically

if __name__ == "__main__":
    main()
