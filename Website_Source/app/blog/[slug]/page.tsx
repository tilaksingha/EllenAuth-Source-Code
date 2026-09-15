import Link from "next/link";
import { notFound } from "next/navigation";

const posts: Record<string, any> = {
  "securing-csharp-cpp-binaries-2026": {
    title: "Securing C# & C++ Binaries in 2026: Beyond Basic HWID Locking",
    date: "2026-09-10",
    read: "9 min",
    tags: ["Security", "C#", "C++", "HWID"],
    content: `
## The naive HWID trap

Most licensing tutorials stop at "get HWID, compare to bound value". In 2026, that's not enough. Attackers:

- **Inject a DLL** that hooks \`LicenseAsync\` and always returns \`success: true\`.
- **Dump RAM** to extract \`RAFF-XXXX\` keys or \`ownerid/secret\` from the managed heap.
- **Patch the binary** (nop the HWID check) and distribute a cracked build.

If your SDK does the check *client-side only*, you've already lost. ELLEN AUTH treats the SDK as **untrusted thin client** — the server re-validates every field on every heartbeat.

## Server-side authority: the only truth

\`\`\`cs
var auth = new EllenAuth("myApp", "OWNERID10", "SECRET64", "1.0");
await auth.InitAsync();
var res = await auth.LicenseAsync("RAFF-XXXX");
// res.success is just a hint — server session is source of truth
if (!res.success) deny();
\`\`\`

Behind \`LicenseAsync\`, the API checks:

1. **Owner & app scope** — does this key exist for this ownerid/app?
2. **Expiry** — \`expires_at\` vs \`utcnow()\`, with "0"/lifetime handling.
3. **Status** — banned / paused / expired?
4. **HWID binding** — first use binds SID, later calls must match or go through audited reset.
5. **Blacklist** — HWID/IP in \`blacklists\`?
6. **Pause** — app paused for maintenance?
7. **Session** — signed token with expiry, HMAC-checked.

If an attacker patches the binary to skip step 3 locally, the server still returns \`banned\` and no valid session token is issued. No token = no access to variables/files/chat.

## SID binding done right

We bind Windows SID (S-1-5-21-...), not volume serial (trivial to spoof). Flow:

- First license validation with \`hwid = GetSid()\` → stored as \`licenses.hwid\`.
- Next validation: if stored HWID exists and \`hwid_lock=true\`, require exact match.
- Reset: dashboard/bot \`Reset HWID\` — audit logged + webhook, optional cooldown.

We also store \`users.hwid\` separately, so license vs user HWID drift is visible.

## Hardening the binary (what docs recommend)

- **Obfuscation:** ConfuserEx / Themida for .NET, OLLVM for C++. Not bulletproof, but raises bar.
- **Integrity hash:** Enterprise file streaming serves \`app_hash\` — SDK can compare local binary hash before Init (tamper detection).
- **Secure strings:** Hold \`secret\` ephemeral, zero after use where runtime allows.
- **Anti-debug tips:** Check \`IsDebuggerPresent\`, timing checks — we document but don't enforce (too many false positives).

## Session tokens + HMAC

We issue a time-boxed token after successful license check:

\`\`\`json
POST /api/v1/myApp/license { "key": "RAFF-XXXX", "hwid": "S-1-5-21-...", "app_version": "1.0" }
=> { "success": true, "subscription": "Premium", "level": 5, "session": "eyJ..." }
\`\`\`

Variables/files require that session. Even if an attacker replays a captured "success" JSON, without a fresh signed session for *that* HWID/time, subsequent calls fail.

## Monitoring

Owner Panel shows license reuse heatmap: same key on many HWIDs/IPs → auto-flag. One click bans the key and blacklists offending HWIDs.

**Bottom line:** HWID is a *hint*; server is the *enforcer*. Bind SID, verify server-side, issue signed sessions, monitor reuse, and make reset a deliberate audited action. That's how you survive 2026.

`,
  },
  "high-throughput-licensing-mongodb-fastapi": {
    title: "Architecting High-Throughput Licensing Infrastructure on MongoDB 7 & FastAPI",
    date: "2026-08-28",
    read: "11 min",
    tags: ["MongoDB", "FastAPI", "Architecture"],
    content: `
## Why MongoDB 7 + Motor + FastAPI?

Licensing is read-heavy, bursty, and must be global. We needed:

- **Async everywhere** — FastAPI + Motor (async Mongo) to handle 10k validations/day without blocking.
- **Shard-ready** — collections keyed by \`ownerid\` + \`app_name\` for natural sharding.
- **Flexible schema** — clients, apps, licenses, users, vars, blacklists, sessions — all evolving without migrations.

Postgres would work, but Mongo's document model maps 1:1 to our SDK concepts (no joins for hot path). And with WiredTiger + Atlas, 23ms p95 is routine.

## Collections & Indexes (the hot path)

\`\`\`
clients: { ownerid (unique), discord_id (sparse unique), email (unique), plan_tier, premium, limits }
applications: { name + ownerid (unique), secret, version, hwid_lock, paused }
licenses: { key (unique), app_name + ownerid (index), status, expires_at, hwid, level, subscription }
users: { username + app_name + ownerid (unique), hwid, level, expires_at }
sessions: { token, app_name + ownerid (TTL index on expires_at) }
\`\`\`

Hot query: \`licenses.findOne({ key, app_name, ownerid })\` — covered by compound index, <5ms.

## Pagination that doesn't DoS

Dashboard lists are large. We paginate 15–25 per page (cap 100), with \`skip/limit\` + \`countDocuments\`. No unbounded \`to_list(1000)\` on hot paths.

\`\`\`py
page, pageSize, skip = _parse_pagination(request, 15)
total = await m.licenses.count_documents({"app_name": app, "ownerid": ownerid})
docs = await mongo_find("licenses", filt, limit=pageSize, skip=skip)
\`\`\`

Rate limits per tier: free 60 rpm, developer 300, enterprise 2000 — stored in \`clients.limits.rate_limit_rpm\`.

## Sharding & Replication

Atlas M10+ with \`ownerid\` as shard key (high cardinality). Writes fan out, reads stay local to shard. Sessions use TTL to auto-expire (no cron).

## FastAPI tips

- **Motor** not PyMongo sync — every route is \`async def\`.
- **Pydantic v2** for web_auth payloads (4 security Qs + code validated).
- **Next.js rewrites** proxy \`/api/web/*\` to FastAPI to avoid CORS.
- **Health check** \`/health\` for /ping latency — we report bot, DB, and API in one embed.

## Benchmark

Synthetic 10k validations/day, 200 concurrent:

- Median 14ms, p95 23ms, p99 58ms (Atlas eu-west-1, FastAPI on Hetzner).
- Dashboard listing 1k licenses: 110ms (paginated 15 → 12ms).

**Takeaway:** Index on ownerid/app/key, paginate everything, async all the way, and keep the hot path to one findOne. That's how licensing stays fast at scale.

`,
  },
  "zero-trust-passkeys-totp-hwid": {
    title: "Zero-Trust Client Authentication: Passkeys, TOTP, and Hardware Identity in Modern App Distribution",
    date: "2026-08-15",
    read: "10 min",
    tags: ["Zero-Trust", "Passkeys", "TOTP"],
    content: `
## The old world: password + HWID

Password alone is phishable. HWID alone is spoofable. Together they're better, but still not zero-trust. We wanted:

- **Phishing-resistant** login (passkeys)
- **Time-bound second factor** (TOTP)
- **Hardware binding** (SID HWID) with recovery
- **No single point of failure**

## Passkeys (WebAuthn)

Flow in Settings → Security → "Add Security Key":

\`\`\`js
const cred = await navigator.credentials.create({
  publicKey: { challenge, rp: { name: "ELLEN AUTH" }, user: { id, name: email }, pubKeyCredParams: [{ type: "public-key", alg: -7 }] }
});
// store credential_id + public_key server-side (private key never leaves device)
\`\`\`

Server stores \`{ id, name, credential_id, public_key, created_at }\` in \`clients.passkeys\`. Future logins challenge with that public key — no password to phish.

## TOTP: RFC 6238, pure Python

We ship a zero-external TOTP engine (HMAC-SHA1, 30s step, ±1 window) so even without \`pyotp\`, verification is cryptographic:

\`\`\`py
def generate_totp_code(secret_b32, for_time=None):
    counter = int((for_time or time.time()) // 30)
    key = base64.b32decode(secret_b32)
    msg = struct.pack(">Q", counter)
    h = hmac.new(key, msg, hashlib.sha1).digest()
    o = h[19] & 15
    code = struct.unpack(">I", h[o:o+4])[0] & 0x7fffffff
    return str(code % 1000000).zfill(6)
\`\`\`

Setup: \`POST /2fa/setup\` → \`otpauth://totp/...\` + QR (SVG, crisp). Verify: \`POST /2fa/verify\` with 6-digit code → backup codes (10×8 chars, SHA-256, single-use). Disable also requires code or backup code (consumed).

Backup codes are shown once, downloadable, then only hashes remain.

## Security Words (12-word recovery)

BIP39-like 700+ word list, 12 random words. User must confirm 2 random positions to activate. Stored as per-word SHA-256 + full hash, plaintext discarded. Recovery asks for 2 positions again (challenge).

Locked after set — prevents attacker rotating phrase. Support can rotate if needed with audit.

## Sessions: where zero-trust meets UX

After license/user validation with correct HWID + optional TOTP/passkey, we issue a session token. Variables/files require it. If TOTP was used, token is short-lived; if passkey, longer. Blacklist checks HWID/IP on every call.

## Recovery: multi-factor choice

Forgot password? \`/api/web/security/recovery/lookup\` detects what's set (words/2fa/passkey/security_code + questions), issues challenge_id with word positions, then \`verify\` → \`reset_ticket\` (15m single-use) → \`reset\`. No factor = no reset.

**Result:** Even if password leaks, attacker still needs TOTP *or* words *or* passkey *plus* correct HWID to get a valid session. That's zero-trust for app distribution.

`,
  },
};

export default function BlogPost({ params }: { params: { slug: string } }) {
  const post = posts[params.slug];
  if (!post) return notFound();
  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100">
      <nav className="sticky top-0 z-50 bg-[#09090B]/80 backdrop-blur-xl border-b border-zinc-800/80">
        <div className="max-w-[880px] mx-auto px-6 h-[56px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
            <span className="text-[13.5px] font-[650] tracking-[-0.02em]">ELLEN AUTH</span>
          </Link>
          <Link href="/blog" className="text-[13px] text-zinc-500 hover:text-zinc-200">← All posts</Link>
        </div>
      </nav>

      <article className="max-w-[720px] mx-auto px-6 py-10">
        <div className="flex flex-wrap gap-1.5">
          {post.tags.map((t: string) => (
            <span key={t} className="text-[11px] px-2 py-1 rounded-full bg-white/[0.06] border border-white/[0.06]">{t}</span>
          ))}
        </div>
        <h1 className="text-[28px] font-bold tracking-tight leading-tight mt-3">{post.title}</h1>
        <div className="text-xs text-zinc-500 mt-2">{post.date} • {post.read} • by Project Raff • ELLEN AUTH Engineering</div>
        <div className="mt-6 prose prose-invert prose-zinc max-w-none prose-sm prose-headings:font-semibold prose-a:text-[#FB7185] prose-code:text-zinc-200 prose-code:bg-white/[0.06] prose-code:px-1 prose-code:py-0.5 prose-code:rounded prose-pre:bg-[#0F0F11] prose-pre:border prose-pre:border-white/[0.06]">
          {post.content.split("\n").map((line: string, i: number) => {
            if (line.startsWith("## ")) return <h2 key={i} className="text-[18px] font-bold mt-6 mb-2">{line.slice(3)}</h2>;
            if (line.startsWith("### ")) return <h3 key={i} className="text-[14px] font-semibold mt-4 mb-1">{line.slice(4)}</h3>;
            if (line.startsWith("```")) return null;
            if (line.trim().startsWith("- ")) return <li key={i} className="ml-4 list-disc text-zinc-300">{line.trim().slice(2)}</li>;
            if (line.trim().startsWith("1. ")) return <li key={i} className="ml-4 list-decimal text-zinc-300">{line.trim().slice(3)}</li>;
            if (line.includes("`") && !line.trim().startsWith("```")) {
              const parts = line.split(/(`[^`]+`)/g);
              return <p key={i} className="leading-6 text-zinc-400 my-2">{parts.map((p, j) => p.startsWith("`") ? <code key={j}>{p.slice(1,-1)}</code> : p)}</p>;
            }
            if (line.trim() === "") return <div key={i} className="h-2" />;
            if (line.trim().startsWith("=>")) return <p key={i} className="font-mono text-xs bg-[#0F0F11] border border-white/[0.06] p-2 rounded-lg my-2">{line}</p>;
            return <p key={i} className="leading-6 text-zinc-400 my-2">{line}</p>;
          })}
        </div>

        <div className="mt-8 p-4 rounded-[14px] bg-[#111113] border border-zinc-800 flex flex-wrap gap-2 items-center">
          <span className="text-sm font-medium">Enjoyed?</span>
          <Link href="/signup" className="px-3 py-1.5 rounded-full bg-[#BE123C] hover:bg-[#9F1239] text-white text-xs font-semibold">Start free</Link>
          <Link href="/docs" className="px-3 py-1.5 rounded-full bg-white/[0.06] border border-white/[0.06] text-xs">Docs</Link>
          <Link href="/blog" className="ml-auto text-xs text-zinc-500 hover:text-white">More posts →</Link>
        </div>
      </article>

      <footer className="border-t border-zinc-800 mt-8">
        <div className="max-w-[720px] mx-auto px-6 py-6 text-xs text-zinc-600">© 2026 - EllenAuth LLC. All Rights Reserved. • ELLEN AUTH • {post.title}</div>
      </footer>
    </main>
  );
}
