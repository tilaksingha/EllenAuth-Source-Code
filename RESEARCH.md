# RAFF AUTH — EllenAuth Research & Discord-Bot Adaptation

## Why EllenAuth?
- Costs: EllenAuth charges per app/key, limits, vendor lock-in.
- Data: keys/users stored on third-party, no full DB access.
- Control: no privileged access to source, cannot self-host confidential client lists.

RAFF AUTH goal: **own EllenAuth** — same dev experience, self-hosted, Discord-managed, full DB/file ownership, zero fees.

## EllenAuth Core Analysed
Typical EllenAuth client (C#/C++/Python) does:
```cpp
EllenAuthApp api(name, ownerid, secret, version);
api.init(); // POST https://ellenauth.win/api/1.2/?type=init
api.license("KEY-XXX", hwid); // type=license
api.login(user, pass, hwid); // type=login (optional)
api.register(user, pass, key, hwid); // type=register
api.var("varid"); // type=var
```
Params per request: `name`, `ownerid`, `secret`, `version`, `key`, `hwid`, `type`. Server checks:
1. App exists & `secret` matches & `version == app.version` else `Version mismatched`.
2. For `license`: key exists & not banned & not expired, HWID lock.
3. Creates session token, returns `success:true`.

Seller panel (website) offers: create app, create keys (amount, level, expiry), ban/unban, reset HWID, view users, set vars, blacklist, stats — all behind `sellerKey`.

## Discord-Bot Adaptation
Instead of website panel, Discord bot **RAFF AUTH** (ID 1545410426588897401) is the seller panel:
- `ownerid` = Discord user ID of app creator (auto-filled from `interaction.user.id`, not manual)
- `secret` = 64-hex per app (shown once, stored server-side, used by SDK)
- `seller_key` = `seller_<token>` per app for `X-Seller-Key` API (bot uses DB directly, no HTTP)
- Commands mirror seller website: slash commands only, ephemeral replies, owner-scoped (you only see your apps/keys).

## Two Entities (Spec Requirement)
1. **Application** — `app name`, `ownerid`, `secret`, `app version` (exact spec, plus internal `id`, `created_at`, `enabled`, `hwid_lock` for usability). Unique per `(name, ownerid)`.
2. **Login Credential (Key)** — `RAFF-XXXX-XXXX-XXXX-XXXX`, linked to `app_id`, with `expires_at`, `hwid`, `status` (`active|banned|expired`), `level`, `uses`. One key = one login; HWID binds on first use if `hwid_lock`.

Optional `User` (username/pass linked to a key) and `Session` kept for completeness but not required by spec — Key-only flow is primary.

## API Mapping (EllenAuth-inspired, REST-clean)
Seller (Discord or HTTP with `X-Seller-Key`):
- `POST /api/v1/seller/apps/create-with-owner?owner_id=` — bot calls this internally
- `POST /api/v1/seller/keys/create` — `amount, level, duration_days`

Customer (SDKs, Web):
- `POST /api/v1/{app_name}/init` — `{secret, version}` + header `X-Owner-Id` (optional, required if name collision)
- `POST /api/v1/{app_name}/license` — `{key, hwid, version}` + `X-App-Secret` + `X-Owner-Id`

Verification steps identical to EllenAuth: version → blacklist → key exists/banned/expired → HWID → session.

## Language & Target Matrix (Spec)
| Lang | EXE | DLL | Localhost | Website |
|---|---:|---:|---:|---:|
| Python | `clients/python/examples/exe_main.py` (PyInstaller) | `clients/python/examples/dll_usage.py` (`import raff_auth`) | `web/examples/localhost.html` + Flask proxy | `web/examples/website_proxy.js` |
| C# | `clients/csharp/examples/ExeProgram.cs` | `clients/csharp/examples/DllLibrary.cs` | ASP.NET `HttpClient` | Blazor `fetch` via backend |
| C++ | `clients/cpp/examples/exe_main.cpp` | `clients/cpp/examples/dll_main.cpp` (`__declspec(dllexport)`) | `curl` to `localhost:8000` | same via `https://api…` |
| Web (JS) | — | — | `localhost.html` `fetch` | `website_no_proxy.html` + server proxy |

All SDKs share identical constructor: `(name, ownerid, secret, version, api_url)` — exact 4 spec params + host.

## Security & Self-Hosting
- DB: `sqlite+aiosqlite` file `raff_auth.db` (easy backup, private), optional Postgres via `DATABASE_URL`.
- Secrets: never committed; `.env` holds `DISCORD_TOKEN`, `SECRET_KEY`; `seller_key` shown once via ephemeral embed.
- Pterodactyl: single `pterodactyl/start.sh` runs `uvicorn` + `bot` concurrently; `egg.json` imports directly.

This file is the research artefact for the full source that follows.
