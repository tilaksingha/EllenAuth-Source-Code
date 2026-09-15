import Link from "next/link";

export const metadata = { title: "Threat Model & Security Architecture — ELLEN AUTH" };

export default function ThreatsPage() {
  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100">
      <nav className="sticky top-0 z-50 bg-[#09090B]/80 backdrop-blur-xl border-b border-zinc-800/80">
        <div className="max-w-[1120px] mx-auto px-6 h-[56px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
            <span className="text-[13.5px] font-[650] tracking-[-0.02em]">ELLEN AUTH</span>
            <span className="hidden sm:inline text-[10.5px] font-medium tracking-[0.06em] uppercase px-2 py-1 rounded-full bg-zinc-900 border border-zinc-800 text-zinc-500">by Project Raff</span>
          </Link>
          <Link href="/" className="text-[13px] text-zinc-500 hover:text-zinc-200">← Back to home</Link>
        </div>
      </nav>

      <div className="max-w-[880px] mx-auto px-6 py-10">
        <div className="inline-flex items-center gap-2 h-7 px-3 rounded-full bg-red-500/10 border border-red-500/20 text-xs font-medium text-red-300">● Security Architecture • Zero-Trust • Last updated 2026-09-16</div>
        <h1 className="text-[32px] font-bold tracking-tight mt-4">Threat Model & Security Architecture</h1>
        <p className="text-sm text-zinc-500 mt-2 leading-relaxed">Deep-dive into how ELLEN AUTH defends against real-world attacks: DLL injection, memory dumping, HWID spoofing, replay, MitM, brute-forcing — plus our hardening on MongoDB 7, FastAPI, Discord native flow, and TOTP/WebAuthn.</p>

        <div className="mt-8 space-y-6">
          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">0. Design Principles</h2>
            <div className="grid md:grid-cols-3 gap-3 mt-3 text-xs">
              {[
                { t:"Defense in Depth", d:"HWID + SID + expiry + ban + session + HMAC — no single point fails." },
                { t:"Zero Trust", d:"Every license/user call verifies ownerid/secret/app, HWID binding, expiry, blacklist, pause." },
                { t:"Least Privilege", d:"Owner > Admin > Client > End-user. Web tokens 7d, link codes 10m single-use, TOTP 30s window." },
              ].map((x)=>(
                <div key={x.t} className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]"><div className="font-semibold text-zinc-200">{x.t}</div><div className="text-zinc-500 mt-1">{x.d}</div></div>
              ))}
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">1. DLL Injection & Memory Dumping</h2>
            <p className="text-sm text-zinc-400 mt-2">Clients load ELLEN AUTH SDK (C# / C++) in-process. Attackers may inject DLLs or dump memory to steal secrets/keys.</p>
            <div className="mt-3 space-y-2 text-sm text-zinc-400">
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]">
                <div className="font-medium text-zinc-200">Attack</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1">
                  <li>Inject DLL to hook <code className="px-1 py-0.5 rounded bg-white/10">LicenseAsync</code> and return success.</li>
                  <li>Dump process memory to extract <code className="px-1 py-0.5 rounded bg-white/10">RAFF-XXXX</code> keys, ownerid/secret, or HWID.</li>
                  <li>Patch SDK binary to skip HWID/expiry checks.</li>
                </ul>
              </div>
              <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                <div className="font-medium text-emerald-300">Mitigations</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1 text-zinc-300">
                  <li><b>Server-side authority:</b> SDK is thin client — all decisions (HWID bind, expiry, ban, blacklist) re-validated server-side on each heartbeat; client success is meaningless without server session token.</li>
                  <li><b>Secret minimization:</b> ownerid/secret never sent for license checks; only app name + key + hwid + time-bound token. Secrets live server-side; SDK holds them ephemeral in secure string where possible.</li>
                  <li><b>Anti-tamper guidance:</b> Docs recommend obfuscation (ConfuserEx, Themida), integrity checks (app_hash), and file streaming via secure encrypted channel (Enterprise).</li>
                  <li><b>Session binding:</b> HMAC-signed session tokens with expiry; replay without valid token fails even if binary patched.</li>
                  <li><b>Audit & blacklist:</b> Anomalous reuse (same key on many HWIDs/IPs) auto-flags; owner can blacklist HWID/IP, ban key.</li>
                </ul>
              </div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">2. HWID Spoofing (SID Forgery)</h2>
            <p className="text-sm text-zinc-400 mt-2">HWID = Windows SID (Security Identifier). Attackers spoof SID to reuse a key on multiple PCs.</p>
            <div className="mt-3 grid md:grid-cols-2 gap-3 text-sm">
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]">
                <div className="font-medium">Attack Vectors</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1 text-zinc-400">
                  <li>Registry SID spoof, VM clone, or hooking <code className="px-1 py-0.5 rounded bg-white/10">GetSid</code> APIs.</li>
                  <li>Sharing RAFF-XXXX key with spoofed HWID to bypass per-key HWID lock.</li>
                </ul>
              </div>
              <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20">
                <div className="font-medium text-amber-300">Defenses</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1 text-zinc-300">
                  <li>First-use binding: <code className="px-1 py-0.5 rounded bg-white/10">hwid</code> set on first valid license call; subsequent calls must match or explicitly reset via dashboard/bot.</li>
                  <li>SID verification helper checks SID format (S-1-5-...) and cross-checks against session IP/behavior heuristics.</li>
                  <li>Reset HWID is audit-logged + webhook-mirrored; rate-limited to prevent mass sharing.</li>
                  <li>Option: per-app <code className="px-1 py-0.5 rounded bg-white/10">hwid_lock=false</code> for non-bound trials, else enforced.</li>
                </ul>
              </div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">3. Replay Attacks</h2>
            <div className="mt-3 space-y-2 text-sm text-zinc-400">
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]"><b className="text-zinc-200">Attack:</b> Capture a valid license validation POST and replay it to get “valid” without owning key, or replay Discord link codes.</div>
              <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-zinc-300 text-xs">
                <b className="text-emerald-300">Defenses:</b>
                <ul className="list-disc list-inside mt-1 space-y-1">
                  <li>All link codes: 10-min TTL, single-use, ownerid-tied, consumed on success (link_codes collection, delete after use, used flag).</li>
                  <li>License sessions: time-boxed JWT-like tokens with expiry (7d web, shorter for app sessions), nonce + timestamp validation; server checks expires_at and status on every call.</li>
                  <li>MongoDB write concern + unique indexes prevent double-use race; we test duplicate key handling (E11000) and fallback.</li>
                  <li>TOTP: 30s window, 1-step tolerance, single-use window per code (not re-accepted within same step without new code).</li>
                </ul>
              </div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">4. Man-in-the-Middle (MitM)</h2>
            <div className="mt-3 text-sm text-zinc-400">
              <p>Attacker intercepts SDK → API traffic to steal keys/secrets or inject false “valid”.</p>
              <div className="mt-2 p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-zinc-300">
                <b className="text-emerald-300">Mitigations:</b> TLS 1.2+ enforced (HSTS), HMAC-SHA1/SHA256 for TOTP, server-side HMAC for session integrity where applicable, no secret in URL query (POST JSON + Bearer), webhook signatures, and docs recommend certificate pinning for high-sensitivity C++ clients. Self-host option lets you terminate TLS on your own domain.
              </div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">5. Brute-Forcing (Keys, Passwords, Codes)</h2>
            <div className="mt-3 grid md:grid-cols-2 gap-3 text-sm">
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]">
                <div className="font-medium">Attack</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1 text-zinc-400">
                  <li>Enumerate RAFF-XXXX keys (16 chars A-Z0-9, huge keyspace but still per-app).</li>
                  <li>Brute-force email/password, security_code, TOTP (6-digit), or link codes (6-12 A-Z0-9).</li>
                </ul>
              </div>
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20">
                <div className="font-medium text-red-300">Rate Limits & Hashing</div>
                <ul className="list-disc list-inside text-xs mt-1 space-y-1 text-zinc-300">
                  <li><b>Rate limiting:</b> /connect 5/min + 10/10min per Discord ID; link codes 3 per 10min per account; TOTP ±1 window only (not unlimited); web auth 60 req/min (free) to 2000 (enterprise) via limits.rate_limit_rpm.</li>
                  <li><b>Hashing:</b> passwords & security_code via bcrypt (passlib), answers via SHA-256 lowercased, TOTP via HMAC-SHA1 RFC 6238, backup codes SHA-256 hashed (single-use pulled).</li>
                  <li><b>Lockout:</b> Blacklist auto-add for fraud; owner/admin can ban key/user, pause app, purge sessions.</li>
                  <li><b>Keyspace:</b> RAFF-XXXX = 36^16 ≈ 7.9e24 combos; plus per-ownerid/app scoping prevents global enumeration.</li>
                </ul>
              </div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">6. Additional Hardening</h2>
            <ul className="text-sm text-zinc-400 mt-2 space-y-1.5 list-disc list-inside">
              <li><b className="text-zinc-200">MongoDB 7 & FastAPI:</b> Indexed ownerid/app_name/key, sparse unique for discord_id (allows null), write concern majority, pagination (15–100) to prevent DoS via large scans.</li>
              <li><b className="text-zinc-200">Passkeys / WebAuthn:</b> Browser’s <code className="px-1 py-0.5 rounded bg-white/10">navigator.credentials.create()</code> — only public key + credential_id stored, private key never leaves device.</li>
              <li><b className="text-zinc-200">Security Words:</b> 12-word BIP39-like phrase, two random positions for verification, hashed per-word (SHA-256) + full phrase hash; locked after set (contact support to rotate).</li>
              <li><b className="text-zinc-200">2FA TOTP:</b> RFC 6238 pure Python HMAC-SHA1, 30s step, 1-window tolerance, fallback to pyotp if installed, backup codes (10×8 chars, hashed, single-use).</li>
              <li><b className="text-zinc-200">Webhooks & Audit:</b> 7 webhook channels (auth, client, application, license, admin, owner, shard) + owner_audit_logs indexed by created_at, dual-post to Discord.</li>
              <li><b className="text-zinc-200">Supply Chain:</b> No secret in frontend bundle; Next.js rewrites proxy to API; CORS configurable; .env for all tokens.</li>
            </ul>
            <div className="mt-3 p-3 rounded-xl bg-white/[0.04] border border-white/[0.06] text-xs text-zinc-500">
              <b className="text-zinc-300">Responsible Disclosure:</b> Found a bypass? Contact owner via Discord or <code className="px-1 py-0.5 rounded bg-white/10">security@ellen-auth.raff</code>. We acknowledge within 72h and fix with credit. No bug bounty yet, but enterprise priority.
            </div>
          </section>

          <div className="flex gap-2 text-xs">
            <Link href="/gdpr" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">GDPR</Link>
            <Link href="/privacy" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">Privacy</Link>
            <Link href="/docs" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">Docs</Link>
            <a href="https://dsc.gg/rafff" className="ml-auto px-3 py-2 rounded-xl bg-[#BE123C] hover:bg-[#9F1239] text-white">Report Issue</a>
          </div>
        </div>
      </div>

      <footer className="border-t border-zinc-800 mt-10">
        <div className="max-w-[880px] mx-auto px-6 py-6 text-xs text-zinc-600">© 2026 - EllenAuth LLC. All Rights Reserved. • ELLEN AUTH • Zero-Trust • AES-256 • bcrypt • HMAC-SHA1 • WebAuthn • MongoDB 7</div>
      </footer>
    </main>
  );
}
