# RAFF AUTH 🔐 — Self-Hosted KeyAuth via Discord

**Own your KeyAuth.** Discord bot–managed auth for one brand to mint keys and auth clients via API. No fees, full DB access, private data.

Bot **RAFF AUTH** `1545410426588897401` • Python • Pterodactyl • Repo `tilaksingha/RAFF_AUTH` — built from scratch, KeyAuth-inspired.

## Spec (you asked)
Two things only per spec:
1. **Application** — `app name`, `ownerid` (Discord ID), `secret` (64-hex), `app version`
2. **Login Credential (Key)** — `RAFF-XXXX-XXXX-XXXX-XXXX` (level, expiry, HWID, status)

Optional but included: `User` (user/pass linked to a Key), `Session`, `Var`, `Blacklist`.

## KeyAuth vs RAFF
| | KeyAuth | RAFF AUTH |
|---|---:|---|
| Seller panel | website | Discord slash commands (ephemeral) |
| `KeyAuthApp(name, ownerid, secret, version)` | `https://keyauth.win/api/1.2/?type=init` | `POST /api/v1/{name}/init {secret,version}` + `X-Owner-Id`/`X-App-Secret` |
| `license(key)` | `type=license` | `POST /api/v1/{name}/license {key,hwid,version}` |
| Hosting | third-party | your Pterodactyl/Docker, `sqlite` file `raff_auth.db` |

Research detail: `RESEARCH.md`.

## Quick Start
```bash
git clone https://github.com/tilaksingha/RAFF_AUTH && cd RAFF_AUTH
pip install -r requirements.txt
cp .env.example .env  # set DISCORD_TOKEN (test: MTU0NTQxMDQyNjU4ODg5NzQwMQ.GwZsZE...) + SECRET_KEY
python main.py          # API + Bot together
# or
uvicorn api.main:app --reload --port 8000
python -m bot.main
```
Docs: `http://localhost:8000/docs`

## Discord Bot Setup
1. Invite bot 1545410426588897401 with `bot` + `applications.commands` + `Message Content`.
2. Token in `.env` `DISCORD_TOKEN=` (never commit test token; `.env` is gitignored).
3. Restart → `/help`

**Commands**
- Apps (spec 4): `/app-create name version` → shows `secret` + `ownerid` once, `/app-list`, `/app-info`, `/app-delete`, `/app-regen-secret`
- Keys (login credential): `/key-create app_name amount duration_days level note`, `/key-list`, `/key-info`, `/key-ban`, `/key-unban`, `/key-delete`, `/key-reset-hwid`
- Ops: `/stats`, `/user-list|ban|unban`, `/var-set|list` (vars = remote kill-switch)

Each app: `name`, `ownerid`=your Discord ID, `secret`, `version` — exactly spec.

## API (KeyAuth-style)

**Seller** `X-Seller-Key` (per app) [+ `X-App-Name` if multi-app]
```
POST /api/v1/seller/apps/create-with-owner?owner_id={discordId} {name, version}
POST /api/v1/seller/keys/create {amount, level, duration_days}
GET  /api/v1/seller/keys  POST /api/v1/seller/keys/ban|unban|delete|reset-hwid
```

**Customer** `X-App-Secret` + `X-Owner-Id`
```
POST /api/v1/{name}/init        {secret, version}
POST /api/v1/{name}/license     {key, hwid, version} -> {session_token}
POST /api/v1/{name}/var         {var_id, session_token}
POST /api/v1/{name}/session/validate {session_token}
```

All SDKs use: `RaffAuth(name, ownerid, secret, version, api_url)` — spec 4 + host.

## SDK Matrix (examples for each target)

### Python
- **EXE** `clients/python/examples/exe_main.py` — `RaffAuth(name, ownerid, secret, version)` → `init()` → `license(key)` → block if fail. Build `pyinstaller --onefile exe_main.py`.
- **DLL** `clients/python/examples/dll_usage.py` — `import dll_usage; dll_usage.authenticate(key)` — host C# via `pythonnet`.
- **Web** see `web/examples/localhost.html` (direct) or Flask/Django calling SDK server-side.

### C#
- **EXE** `clients/csharp/examples/ExeProgram.cs` — `new RaffAuth(name, ownerid, secret, version, apiUrl)` → `await Init()` → `await License(key)`.
- **DLL** `clients/csharp/examples/DllLibrary.cs` — `Class Library` exposing `RaffAuthDll.Authenticate(key)` via `[DllImport]`.
- **Web** ASP.NET `HttpClient` same SDK or Blazor via backend.

### C++
- **EXE** `clients/cpp/examples/exe_main.cpp` — `RaffAuth(name,ownerid,secret,version,url)` → `init()` → `license(key)`.
- **DLL** `clients/cpp/examples/dll_main.cpp` — `g++ -shared` → `Raff_Init` + `Raff_Authenticate` + `Raff_Validate` (`__declspec(dllexport)`).
- Header-only `clients/cpp/raff_auth.hpp` (libcurl + nlohmann/json).

### Web (localhost & websites)
- **localhost** `web/examples/localhost.html` — `fetch` with `X-App-Secret`/`X-Owner-Id` (CORS `*` dev).
- **websites** `web/examples/website_proxy.js` (Express) + `web_integration.md` (PHP/cURL) — proxy to keep `secret` server-side.

```python
# Python one-liner (all langs same idea)
from raff_auth import RaffAuth
auth = RaffAuth(name="MyApp", ownerid="123...", secret="64hex...", version="1.0", api_url="http://localhost:8000")
auth.init()
auth.license("RAFF-ABCD-EFGH-IJKL-MNOP")
```

## Pterodactyl
Panel → Import `pterodactyl/egg.json` → set `DISCORD_TOKEN`, `SECRET_KEY`, `API_PORT` → Startup `bash pterodactyl/start.sh` (egg default). Or `docker-compose up --build`.

## Security
- HTTPS in prod, `CORS_ORIGINS=https://yourdomain.com`
- `seller_key` never in client; `secret` obfuscate in EXE (C# ConfuserEx, C++ strip, Python PyArmor)
- HWID = SHA256 bound on first use if `hwid_lock`
- `raff_auth.db` is your private data — backup it, not KeyAuth's cloud.

---
Built from scratch per your spec — one brand, full privilege, zero KeyAuth bill.
