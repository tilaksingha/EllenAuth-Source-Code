"""
RAFF AUTH - Python Example (Works for EXE, DLL import, Web backend)
"""
from raff_auth import RaffAuth

# Config - replace with your app details from Discord /app-create
APP_NAME = "MyApp"
SECRET = "paste_secret_from_bot_here"
VERSION = "1.0"
API_URL = "http://localhost:8000"

auth = RaffAuth(app_name=APP_NAME, secret=SECRET, version=VERSION, api_url=API_URL)

try:
    auth.init()
    print("[+] App initialized")
except Exception as e:
    print(f"[-] Init failed: {e}")
    exit(1)

# Option 1: License key auth (most common for sold software)
try:
    result = auth.license("RAFF-XXXX-XXXX-XXXX-XXXX")
    print(f"[+] License valid: {result}")
    print(f"    Session: {auth.session_token[:16]}...")
    print(f"    Validated: {auth.validate_session()}")
except Exception as e:
    print(f"[-] License failed: {e}")

# Option 2: Username/Password after register
# auth.register("testuser", "password123", "RAFF-XXXX-...")
# auth.login("testuser", "password123")

# Option 3: Fetch remote variable (e.g., kill-switch, config)
# print(auth.var("discord_invite"))

# For EXE: block execution if not validated
# if not auth.session_token:
#     print("Authentication required"); exit(1)
# For DLL: expose auth.validate_session() to host app
# For Web: store session_token in session/cookie and validate per request
