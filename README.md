<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=6A0DAD&height=180&section=header&text=ELLEN%20AUTH&fontSize=70&fontColor=ffffff&animation=fadeIn&desc=Project%20Raff%20%E2%80%A2%20Self-Hosted%20Auth%20System&descAlignY=75" />

[![Typing SVG](https://readme-typing-svg.herokuapp.com?font=JetBrains+Mono&size=18&duration=3000&pause=800&color=6A0DAD&center=true&vCenter=true&width=700&lines=Owner+%E2%86%92+Clients+%E2%86%92+Applications+%E2%86%92+Keys;Windows+Identity+HWID+%7C+MongoDB+7+%7C+Sharded;EXE+%7C+DLL+%7C+localhost+%7C+Websites)](https://git.io/typing-svg)]

<p>
  <img src="https://img.shields.io/badge/Project-Raff-6A0DAD?style=for-the-badge&labelColor=0f0f12" />
  <img src="https://img.shields.io/badge/Auth-ELLEN-6A0DAD?style=for-the-badge&labelColor=0f0f12" />
  <img src="https://img.shields.io/badge/MongoDB-7-47A248?style=for-the-badge&logo=mongodb&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Discord-Bot-5865F2?style=for-the-badge&logo=discord&logoColor=white" />
  <img src="https://img.shields.io/badge/Pterodactyl-Hosted-F7B93E?style=for-the-badge&logo=pterodactyl&logoColor=white" />
  <img src="https://custom-icon-badges.demolab.com/badge/license-ELLEN%20Limited-6A0DAD?style=for-the-badge&labelColor=0f0f12" />
</p>

<a href="https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8">
  <img src="https://img.shields.io/badge/Invite-ELLEN%20AUTH-6A0DAD?style=for-the-badge&logo=discord&logoColor=white" />
</a>
<a href="https://github.com/tilaksingha/RAFF_AUTH">
  <img src="https://img.shields.io/github/stars/tilaksingha/RAFF_AUTH?style=for-the-badge&labelColor=0f0f12&color=6A0DAD" />
</a>

</div>

> **ELLEN AUTH** is the authentication core of **Project Raff** — a fully self-hosted, sharded, vibrant auth platform built from scratch. No third-party cloud, no limits you don't control. Your data stays in your MongoDB 7, your bot manages everything from Discord, your keys unlock your apps.

---

<div align="center">

### ⚡ One Auth. Every Surface.

| Windows | Web |
| :---: | :---: |
| `EXE` • `DLL` | `localhost` • `websites` |
| `C#` • `C++` • `Python` | `JS` • `PHP` • `Node` |

*Same `name` + `client id` + `secret` + `version` — everywhere.*

</div>

---

## 🌌 Description

**Project Raff** needed one truth: a single auth that could protect a Windows `exe`, a `dll` library, a local dev page and a public website — with the same flow, same keys, same control.

**ELLEN AUTH** answers that:

* **You own the data.** MongoDB 7 Atlas (`raff_auth`) holds clients, apps, keys, sessions — not a vendor.
* **Discord is the panel.** No website login. `/register` → `/details` → `/app-create` → `/key-create` — all ephemeral, owner-scoped.
* **HWID is real.** `WindowsIdentity.GetCurrent().User.Value` (`S-1-5-21-...`) bound on first `license`, reset via `/key-reset-hwid`.
* **Sharded by design.** `AutoShardedBot` with 7-webhook public logs + vibrant terminal.
* **Hosted where you host.** Designed for Pterodactyl (`pterodactyl/start.sh`), also `docker-compose` or bare `uvicorn`.

---

## 🧠 How It Works

<div align="center">

```mermaid
graph LR
    A[Owner<br/>OWNER_IDS] --> B[Clients<br/>discord_id +<br/>10-char ownerid]
    B --> C[Applications<br/>name + ownerid<br/>secret 64 + version]
    C --> D[Keys<br/>RAFF-XXXX<br/>HWID SID]
    D --> E[Sessions<br/>token + validate]
    C --> F[Variables<br/>global var]
    D --> G[Blacklist<br/>hwid/ip]

    style A fill:#6A0DAD,stroke:#fff,color:#fff
    style B fill:#7d1ac4,stroke:#fff,color:#fff
    style C fill:#9b59b6,stroke:#fff,color:#fff
    style D fill:#3498DB,stroke:#fff,color:#fff
```

**Hierarchy:** `Owner → Clients (1 app 50 keys | Premium ∞) → Applications → Keys`

</div>

**Auth flow (every SDK identical):**
```cpp
// 1. User registers once: /register  →  gets static ownerid/secret/version (see /details)
// 2. Client creates app:  /app-create name  →  app inherits client secret/version
// 3. SDK (any language):
api = new ELLEN_AUTH(name="MyApp", ownerid="AKTL...", secret="b288db52...", version="1.0", api_url="https://api.yourdomain.com")
api.init()              // → POST /api/v1/{name}/init {secret, version} + X-Owner-Id
api.license("RAFF-XXXX-XXXX-XXXX-XXXX") // → POST /license {key, hwid=S-1-5-21-..., version}  — binds HWID on first use
api.validate()          // → check session
api.var("announcement") // → global var
```

`X-Owner-Id` + `X-App-Secret` headers carry the 4 params. Server checks `version` → `blacklist` → `key` (`active`/`banned`/`paused`/`expired`) → `HWID lock`.

---

## 🚀 Quick Start

<details>
<summary><b>1. Clone & Env</b></summary>

```bash
git clone https://github.com/tilaksingha/RAFF_AUTH && cd RAFF_AUTH
pip install -r requirements.txt
cp .env.example .env   # then edit .env
```

</details>

<details>
<summary><b>2. Configure <code>.env</code> (all confidential here)</b></summary>

```env
PROJECT_NAME=Project Raff
AUTH_NAME=ELLEN AUTH
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/?appName=RAFF-AUTH
DISCORD_TOKEN=MTU0...   # bot 1545410426588897401
DISCORD_APP_ID=1545410426588897401
OWNER_IDS=123...,456...
BOT_INVITE_LINK=https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8
SUPPORT_SERVER_LINK=https://discord.gg/raff
OPENAI_API_KEY=...
WEBHOOK_AUTH=https://discord.com/api/webhooks/...  # 7 webhooks
WEBHOOK_SHARD=https://discord.com/api/webhooks/... # 7th = shard logs
```

</details>

<details>
<summary><b>3. Run</b></summary>

```bash
# Both (Pterodactyl style) — vibrant purple banner
python main.py

# Or separate
uvicorn api.main:app --reload --port 8000   # docs http://localhost:8000/docs
python -m bot.main
```

Terminal shows `common/console.py` banner + `● SERVICE STATUS` panel + `✔ ELLEN AUTH READY`.

</details>

---

## 💬 Discord — Your Panel

> Every action → terminal `common/console.py` + webhook `common/webhook.py` (public-safe, redacted).

| For | Commands |
|---|---|
| **Everyone** | `/register` → get `ownerid` 10 + `secret` 64 + `version` 1.0 <br> `/details` → **your `client id`, `secret`, `version` + app names** (the 4 login params) <br> `/my-ownerid` |
| **Your creds (changeable)** | `/update-client-id` `10 A-Z0-9` <br> `/update-client-secret` `64 hex` or auto <br> `/update-client-version` `2.5` |
| **Apps** | `/app-create` `name version` (1 app limit, premium ∞, autocomplete) <br> `/app-list` `/app-info` `/app-delete` `/app-regen-secret` |
| **Keys** | `/key-create app amount duration level` (50 limit) <br> `/key-list` `/key-info` `/key-ban` `/key-unban` `/key-pause` `/key-delete` `/key-reset-hwid` `/key-edit` |
| **Data** | `/var-set` `/var-list` `/var-delete` `/app-stats` `/sessions` `/blacklist-add` |
| **Owner** | `/client-list` `/client-info` `/client-set-premium` `/client-set-limits` <br> `/serverlist` (owner, 10 per msg `1. name | ID: id | Members: count`) |
| **Utility** | `/commands` (auto), `/ping` (`bot/db/api`), `/stats` (servers/users/uptime/cpu/load/shard), `/uptime`, `/servercount`, `/help` |
| **Mention** | `@ELLEN AUTH` → public embed with quick start + invite/support links |

---

## 🔌 API — Sharded & Logged

**Seller** `X-Seller-Key` (+ `X-App-Name`):
```http
POST /api/v1/seller/apps/create-with-owner?owner_id={DISCORD_ID}  {name, version}
POST /api/v1/seller/keys/create  {amount, level, duration_days}
POST /api/v1/seller/keys/ban|unban|pause|delete|reset-hwid  {key}
GET  /api/v1/seller/apps|keys|vars|sessions|stats
```

**Customer** `X-Owner-Id` + `X-App-Secret` (the 4 from `/details`):
```http
POST /api/v1/{name}/init        {secret, version}
POST /api/v1/{name}/license     {key, hwid=S-1-5-21-..., version} -> {session_token}
POST /api/v1/{name}/var         {var_id, session_token}
POST /api/v1/{name}/session/validate {session_token}
```

---

## 🧩 SDKs — One API, Every Surface

<div align="center">

| Lang | EXE | DLL | Web |
|---|---|---|---|
| **Python** | `exe_main.py` `pyinstaller --onefile` | `dll_usage.py` `import` | `Flask` calling SDK |
| **C#** | `ExeProgram.cs` | `DllLibrary.cs` `RaffAuthDll.Authenticate` | `ASP.NET` |
| **C++** | `exe_main.cpp` `g++ -lcurl` | `dll_main.cpp` `Raff_Init` | `curl` |
| **JS** | — | — | `localhost.html` `website_proxy.js` |

</div>

```python
# Python (all langs same 4)
from raff_auth import RaffAuth
auth = RaffAuth(name="MyApp", ownerid="AKTLUCQ0BE", secret="b288db52ddd35b58ff66ecdcb234166273c6060fd7b55fb2aab0124147a9347b", version="1.0", api_url="https://api.yourdomain.com")
auth.init()
auth.license("RAFF-XXXX-XXXX-XXXX-XXXX") # hwid auto SID
auth.validate()
```
```csharp
// C# — HWID = WindowsIdentity.GetCurrent().User.Value (exact)
var auth = new RaffAuth("MyApp","AKTL...","b288...","1.0","https://api...");
await auth.Init(); await auth.License("RAFF-XXXX...");
```
```cpp
// C++ — header-only
RaffAuth::RaffAuth auth("MyApp","AKTL...","b288...","1.0","https://api...");
auth.init(); auth.license("RAFF-XXXX...");
```

Web `localhost` → `web/examples/localhost.html` direct `fetch` (`CORS *` dev)  
Web `website` → `web/examples/website_proxy.js` Express proxy (keep `secret` server-side) — see `web_integration.md`.

---

## 🏔 Hosting — Pterodactyl First

**Pterodactyl:** Panel → Import `pterodactyl/egg.json` → set `DISCORD_TOKEN`, `MONGODB_URI`, `OWNER_IDS`, `WEBHOOK_*` → Start `bash pterodactyl/start.sh` — you see purple `ELLEN AUTH READY` banner.

**Docker:** `docker-compose up --build` ( `Dockerfile` `python:3.12-slim` ).

**Bare:** `uvicorn api.main:app --host 0.0.0.0 --port 8000` + `python -m bot.main` (sharded via `AutoShardedBot`, `SHARD_COUNT` env or auto).

---

## 🛡 Security

- `MONGODB_URI` private Atlas — your `raff_auth` DB, not a vendor.
- `secret` 64 hex never in webhook public logs (`common/webhook.py:_redact()` shows `b288...9347b (redacted)`), never commit `.env`.
- HWID `S-1-5-21-...` bound on first license, reset via `/key-reset-hwid`.
- `CORS_ORIGINS` lock to your domain in prod.
- Shard logs (`WEBHOOK_SHARD`) show `[Shard 0] Shard Ready` green, `Reconnecting` yellow, `Resumed` cyan — like your image — no tokens.

---

## 📁 Structure

```
Project Raff / ELLEN AUTH
├── api/ (FastAPI + motor Mongo 7)
├── bot/ (discord.py AutoSharded, cogs: clients/applications/keys/admin/utility)
├── common/ (console vibrant, webhook 7, emojis, crypto)
├── clients/ (python/csharp/cpp/java + exe/dll/web examples)
├── web/examples/ (localhost.html, website_proxy.js)
├── pterodactyl/ (egg.json, start.sh)
├── config.py (.env single source)
└── LICENSE (ELLEN Limited)
```

---

## 📜 License — ELLEN AUTH Limited

**Open for a limited time, then private.** See [`LICENSE`](./LICENSE) — *personal & fair use only, no commercial/public/other use without prior approval, no loophole exploitation.*

<div align="center">

**Project Raff — ELLEN AUTH** • `1545410426588897401` • `github.com/tilaksingha/RAFF_AUTH`

*Built from scratch, for Project Raff, by Project Raff.*

<img src="https://capsule-render.vercel.app/api?type=waving&color=6A0DAD&height=100&section=footer&text=ELLEN%20AUTH&fontSize=40&fontColor=ffffff&animation=fadeIn" />

</div>
