# RAFF AUTH 🔐 — Self-Hosted KeyAuth via Discord (MongoDB 7)

**Own your KeyAuth.** Discord-managed, Pterodactyl-hosted, MongoDB 7. Hierarchy: **Owner → Clients → Applications → Keys**. HWID via `WindowsIdentity.GetCurrent().User.Value` (KeyAuth.cs).

Bot **RAFF AUTH** `1545410426588897401` • Python • `MONGODB_URI=mongodb+srv://e4ln:orQQ8mcYrQlkxpy1@raff-auth.dulopav.mongodb.net/?appName=RAFF-AUTH` • Repo `tilaksingha/RAFF_AUTH`.

## Hierarchy (you asked)
1. **Owner** `OWNER_IDS` (you) — full privilege, sets limits/access
2. **Clients** `discord_id` + static `ownerid` 10char (via `/register`) — each client gets `ownerid` for `new api(name, ownerid, secret, version)`
3. **Applications** — created by owner or clients, each: `name`, `ownerid` (client's static), `secret` 64hex, `version`
4. **Keys** `RAFF-XXXX-XXXX-XXXX-XXXX` — login credential, with `level`, `expiry`, `hwid` (SID), `status` (`active`/`banned`/`paused`), `uses`, `sessions`, `variables`

**Limits (owner sets):** default every client `1 app, 50 keys` fully managed. Premium `True` → unlimited apps/keys. `access` = premium flag, `limits` = max apps/keys/features.
**Register:** anyone `/register` → static `ownerid` for that Discord; apps use that `ownerid`.

## KeyAuth vs RAFF
| | KeyAuth | RAFF AUTH |
|---|---|---|
| Panel | website | Discord `/` (ephemeral) |
| `api(name,ownerid,secret,version)` `ownerid` 10char | `https://keyauth.win/api/1.2/?type=init` | `POST /api/v1/{name}/init {secret,version}` + `X-Owner-Id` |
| `license(key)` HWID | `WindowsIdentity.GetCurrent().User.Value` | same SID stored, `hwid_lock` |
| DB | KeyAuth cloud | MongoDB 7 `raff_auth` (your Atlas) + `sqlite` fallback dev |
| Hosting | KeyAuth | your Pterodactyl `pterodactyl/start.sh` |

Research: `RESEARCH.md`.

## Quick Start (Pterodactyl)
```bash
git clone https://github.com/tilaksingha/RAFF_AUTH && cd RAFF_AUTH
pip install -r requirements.txt # includes motor, pymongo
cp .env.example .env # set DISCORD_TOKEN (test MTU0NTQx...) + MONGODB_URI + OWNER_IDS
python main.py # API (0.0.0.0:8000) + Bot together
# or: uvicorn api.main:app --reload & python -m bot.main
```
Docs: `http://localhost:8000/docs`

## Discord Setup
1. Invite `1545410426588897401` with `bot` + `applications.commands` + `Message Content`.
2. `.env` `DISCORD_TOKEN=`, `MONGODB_URI=`, `OWNER_IDS=123...` (your Discord IDs comma).
3. Restart → `/help` shows hierarchy.

**Commands you see:**
- **Client** (all): `/register` (get static `ownerid` 10char + `secret` 64 + `version` 1.0) `/my-ownerid` `/details` (**new: shows your `client id`, `secret`, `version` + app names list — these 4 `app name + client id/secret/version` are what end-users use to login**)
- **Client changeable (your static creds):** `/update-client-id new_id` (10 A-Z0-9, unique) `/update-client-secret [new_secret]` (64 hex or auto) `/update-client-version new_version` (cascades to all your apps)
- **Owner only:** `/client-list` `/client-info user` `/client-set-premium user true/false` `/client-set-limits user max_apps max_keys`
- **Apps** (`name` + your static `ownerid/secret/version`): `/app-create name version` (checks 1 app limit unless premium; secret/version auto from your client details) `/app-list` `/app-info` `/app-delete` `/app-regen-secret`
- **Keys** (with HWID SID pauses/bans): `/key-create app amount duration level` (checks 50 keys limit) `/key-list` `/key-info` (sessions) `/key-ban` `/key-unban` `/key-pause` `/key-delete` `/key-reset-hwid` (clears `WindowsIdentity` SID) `/key-edit` (note/level/extend)
- **Vars/Sessions/Data:** `/var-set|list|delete` `/stats` `/sessions` `/user-list` `/blacklist-add`

## API (KeyAuth-style)
Seller `X-Seller-Key` (+`X-App-Name`):
```
POST /api/v1/seller/apps/create-with-owner?owner_id={DISCORD_ID} {name, version}
POST /api/v1/seller/keys/create {amount, level, duration_days}
POST /api/v1/seller/keys/ban|unban|pause|delete|reset-hwid {key}
GET  /api/v1/seller/apps|keys|vars|sessions|stats
```
Customer `X-Owner-Id` + `X-App-Secret` (spec 4):
```
POST /api/v1/{name}/init        {secret, version} + ownerid
POST /api/v1/{name}/license     {key, hwid=S-1-5-21-..., version} -> {session_token} (HWID SID bound on first use if hwid_lock)
POST /api/v1/{name}/var         {var_id, session_token}
POST /api/v1/{name}/session/validate {session_token}
```

## SDKs (exe, dll, localhost, websites) — all `RaffAuth(name, ownerid, secret, version, api_url)`

**Python** `clients/python/examples/exe_main.py` `pyinstaller --onefile`; **DLL** `dll_usage.py` `import dll_usage` / `pythonnet`.
**C#** `clients/csharp/examples/ExeProgram.cs` `new RaffAuth(...)` `await Init()` `await License(key)` with `GetHWID()` = `WindowsIdentity.GetCurrent().User.Value` (exact KeyAuth.cs, fallback hash); **DLL** `DllLibrary.cs` `RaffAuthDll.Authenticate`.
**C++** `clients/cpp/examples/exe_main.cpp` `RaffAuth` `init()` `license(key)`; **DLL** `dll_main.cpp` `Raff_Init` `Raff_Authenticate` (`__declspec(dllexport)`).
**Web** `web/examples/localhost.html` direct `fetch` (CORS * dev) + `web/examples/website_proxy.js` Express proxy (keep secret server-side) — see `web_integration.md`.

```python
from raff_auth import RaffAuth # now spec 4
auth = RaffAuth(name="MyApp", ownerid="AKTLUCQ0BE", secret="64hex...", version="1.0", api_url="https://api.yourdomain.com")
auth.init()
auth.license("RAFF-ABCD-EFGH-IJKL-MNOP") # hwid auto = SID
```

## Pterodactyl
Panel → Import `pterodactyl/egg.json` → env `DISCORD_TOKEN`, `MONGODB_URI`, `OWNER_IDS`, `API_PORT` → Startup `bash pterodactyl/start.sh`. `docker-compose up` for local.

## Security
- `MONGODB_URI` private Atlas; `seller_key` never in client.
- `secret` 64hex obfuscate (ConfuserEx/C++ strip/PyArmor), HTTPS prod, `CORS_ORIGINS`.
- HWID SID `S-1-5-21-...` bound on first `license`, reset via `/key-reset-hwid`.

---
Owner → Client (1 app 50 keys) → Premium unlimited → App (`name/ownerid/secret/version`) → Key (`RAFF-XXXX`) → HWID SID → Session/Var/Blacklist — all on MongoDB 7.
