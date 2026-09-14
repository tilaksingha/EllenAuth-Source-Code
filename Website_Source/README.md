# ELLEN AUTH — Website (Phase 2)

Next.js 14 + Tailwind + Framer Motion — aesthetic, modern, premium, perf-first.

## Structure

- `app/page.tsx` — landing (hero, features, RAFF-XXXX demo)
- `app/(auth)/signup` — 3-step: email/pass → 4 security Qs → security_code (for Discord `/connect`)
- `app/(auth)/signin` — email/pass + GitHub/Discord/Google (NextAuth)
- `app/(dashboard)/dashboard/*` — overview, apps, subs, keys, users, vars — all via `RAFF_API` (`api/routes/web_auth.py`)
- `lib/api.ts` — `RAFF_API` client, `webApi` helpers
- `components/` — glass, shimmer, premium transitions

## Run locally

```bash
cd Website_Source
cp .env.example .env  # fill NEXTAUTH_SECRET + OAuth + RAFF_API
npm install
npm run dev  # http://localhost:3000
# API must run: cd .. && python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

## Auth flow

1. **Web signup** `POST http://localhost:8000/api/web/signup {email,password,questions[4],answers[4],security_code}` → `ownerid` + `security_code` returned. Frontend stores `security_code` for user to copy.
2. **Discord link** `POST http://localhost:8000/api/web/connect {username (email), password, security_code, discord_id}` via bot `/connect` `bot/cogs/connect.py` — sets `clients.discord_id`.
3. **Web signin** `POST /api/web/signin` → `token` (7d) stored `localStorage raff_token` + `raff_ownerid`, used as `Authorization: Bearer <token>` for dashboard (`/api/web/me`, `/apps`, `/subs`, `/keys/create`, `/users/create`, `/vars/set`, `/stats`).
4. **Social** NextAuth `app/api/auth/[...nextauth]/route.ts` — on first OAuth, auto-create `clients` with email from provider, then prompt for 4 Qs + security_code (same as signup) before dashboard.

## API (FastAPI) — web is frontend only

- `POST /api/web/signup` — creates `clients` + `security_questions` + `security_code_hash` + `default` sub
- `POST /api/web/signin` — returns `token`
- `POST /api/web/connect` — Discord `/connect`
- `GET /api/web/me` / `/apps` / `/subs` / `POST /apps/create` / `/subs/create` / `/keys/create` / `/users/create` — all `Authorization: Bearer`
- Existing seller/customer `POST /api/v1/{app}/license` etc. unchanged — C# `EllenAuth.cs` uses `X-App-Secret`/`X-Owner-Id`.

## Bot

- `/connect username password security_code` `bot/cogs/connect.py` — links Discord to web `ownerid`, then `/details`/`/app-create` etc. show same data as web dashboard.

## Theme

`tailwind.config.js` brand `6A0DAD`, `glass` + `shimmer`, `Sora`/`JetBrains Mono`, `framer-motion` 150ms, `prefers-reduced-motion` respected, `next/font` optimized.

## Deploy

- API: `docker-compose.yml` (FastAPI + Mongo) → `https://api.yourdomain.com`
- Web: `vercel` / `docker` → `https://yourdomain.com`, set `NEXT_PUBLIC_RAFF_API=https://api.yourdomain.com`, `CORS_ORIGINS=https://yourdomain.com` in `.env`.

Performance first, premium second — all dashboard lists are `limit 50`, skeletons, no secret in browser (proxy via `RAFF_API` for seller calls).
