# RAFF AUTH 🔐

**Brand-grade custom authentication system** — inspired by **KeyAuth** — for one brand to create, manage, and validate auth keys across all their clients via API.

> Bot: **RAFF AUTH** | Target: **Python** | Hosting: **Pterodactyl** | Repo: [tilaksingha/RAFF_AUTH](https://github.com/tilaksingha/RAFF_AUTH)

---

## ✨ Features

- **Multi-language SDKs**: `C#`, `C++`, `Python`, `Java`, `Web (JS/fetch)` → same API
- **Multi-target**: `Windows EXE`, `Class Library (DLL)`, `Web (internet + localhost)`
- **Discord Bot Management**: Create apps, generate keys, ban/reset HWID, manage users/vars — no dashboard needed
- **Seller vs Customer API** separation (like KeyAuth)
- **HWID lock**, **IP blacklist**, **sessions**, **expiry**, **levels**, **remote variables** (kill-switch)
- **Pterodactyl-ready**: Dockerfile + `egg.json` + `start.sh`

## 🏗️ Architecture

```
Discord Bot (discord.py) ─┐
                           ├─► SQLite (aiosqlite) / Postgres ◄─┐
FastAPI (seller+customer) ─┘                                     │
                                                                 │
Clients: C# / C++ / Python / Java / Web ──► FastAPI Customer API ─┘
```

- `api/` — FastAPI + SQLAlchemy async
- `bot/` — discord.py slash commands
- `clients/` — SDKs per language
- `common/` — crypto helpers
- `pterodactyl/` — hosting

## 🚀 Quick Start (Local)

```bash
git clone https://github.com/tilaksingha/RAFF_AUTH
cd RAFF_AUTH
python -m venv .venv && .venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env  # edit DISCORD_TOKEN, SECRET_KEY
# Run API + Bot together:
python main.py
# Or separately:
uvicorn api.main:app --reload --port 8000
python -m bot.main
```

API docs: `http://localhost:8000/docs`

## 🤖 Discord Bot Setup

1. https://discord.com/developers → New Application → Bot → Enable **Message Content Intent** + **Server Members**
2. OAuth2 → URL Generator: `bot` + `applications.commands` → invite
3. Copy token → `.env` → `DISCORD_TOKEN=...`
4. Restart → slash commands auto-sync (`/help` to see all)

### Bot Commands

| Category | Commands |
|---|---|
| Apps | `/app-create` `/app-list` `/app-info` `/app-delete` `/app-regen-secret` |
| Keys | `/key-create` `/key-list` `/key-info` `/key-ban` `/key-unban` `/key-delete` `/key-reset-hwid` |
| Users | `/user-list` `/user-ban` `/user-unban` `/stats` |
| Vars | `/var-set` `/var-list` |
| Help | `/help` |

Each app gets: `secret` (SDK) + `seller_key` (seller API header `X-Seller-Key`)

## 🔌 API Overview

### Customer (SDK) — `X-App-Secret` header optional but recommended

```
POST /api/v1/{app_name}/init       {version, secret}
POST /api/v1/{app_name}/license    {key, hwid, version} → session_token
POST /api/v1/{app_name}/register   {username, password, key, hwid}
POST /api/v1/{app_name}/login      {username, password, hwid}
POST /api/v1/{app_name}/var        {var_id, session_token}
POST /api/v1/{app_name}/session/validate {session_token}
```

### Seller (Discord / private) — header `X-Seller-Key` + `X-App-Name`

```
POST /api/v1/seller/apps/create-with-owner?owner_id=...
GET  /api/v1/seller/apps
POST /api/v1/seller/keys/create    {amount, level, duration_days}
GET  /api/v1/seller/keys
POST /api/v1/seller/keys/ban|unban|delete|reset-hwid
GET  /api/v1/seller/users
POST /api/v1/seller/vars/set       {var_id, value, authed}
```

## 💻 SDK Usage

### Python (EXE / DLL via import / Web backend)
```python
from clients.python.raff_auth import RaffAuth
auth = RaffAuth("MyApp", secret="...", version="1.0", api_url="http://localhost:8000")
auth.init()
auth.license("RAFF-XXXX-XXXX-XXXX-XXXX")
print(auth.validate_session())
```

### C# (EXE / DLL)
```csharp
var auth = new RaffAuth("MyApp", "secret", "1.0", "http://localhost:8000");
await auth.Init();
await auth.License("RAFF-XXXX-XXXX-XXXX-XXXX");
```

### C++ (EXE / DLL)
```cpp
RaffAuth::RaffAuth auth("MyApp", "secret", "1.0", "http://localhost:8000");
auth.init();
auth.license("RAFF-XXXX-XXXX-XXXX-XXXX");
```

### Java (JAR / Desktop / Spring)
```java
RaffAuth auth = new RaffAuth("MyApp", "secret", "1.0", "http://localhost:8000");
auth.init();
auth.license("RAFF-XXXX-XXXX-XXXX-XXXX");
```

### Web (Internet & Localhost)
See `web/examples/localhost.html` — `fetch` to Customer API. For **internet** production, proxy via backend to hide `secret`.

## 🦖 Pterodactyl Hosting

1. Panel → Create Egg → Import `pterodactyl/egg.json`
2. Set `DISCORD_TOKEN`, `SECRET_KEY`, `API_PORT`
3. Startup: `bash pterodactyl/start.sh` (egg default)
4. Or Docker: `docker-compose up --build`

## 🔒 Security Notes

- HTTPS in production (reverse proxy / Cloudflare)
- Keep `seller_key` server-side only; `secret` can be in client but obfuscate in EXE (use obfuscator)
- HWID is SHA256 hashed; for stronger, bind `CPU ID + Disk Serial` (see `GetHWID()` per SDK)
- Vars with `authed=true` require valid `session_token`

## 📄 License

Private brand auth — adapt as needed. Inspired by KeyAuth.

---
**RAFF AUTH** — One auth to rule them all.
