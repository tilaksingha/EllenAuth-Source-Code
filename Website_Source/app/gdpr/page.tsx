import Link from "next/link";

export const metadata = { title: "GDPR Compliance — ELLEN AUTH" };

export default function GDPRPage() {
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

      <div className="max-w-[840px] mx-auto px-6 py-10">
        <div className="inline-flex items-center gap-2 h-7 px-3 rounded-full bg-emerald-500/10 border border-emerald-500/15 text-xs font-medium text-emerald-300">● GDPR Compliant • EU 2016/679 • Last updated 2026-09-16</div>
        <h1 className="text-[32px] font-bold tracking-tight mt-4">GDPR Compliance — Your Data, Your Rights</h1>
        <p className="text-sm text-zinc-500 mt-2 leading-relaxed">ELLEN AUTH (Project Raff) is committed to full GDPR compliance. This page documents our data processing, lawful bases, retention, your rights (Art. 12–23), sub-processors, and how to exercise export & erasure.</p>

        <div className="mt-8 space-y-6">
          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">1. Data Controller & Processor</h2>
            <p className="text-sm text-zinc-400 mt-2 leading-relaxed"><b className="text-zinc-200">Data Controller:</b> Project Raff — ELLEN AUTH. Contact: dpo@ellen-auth.raff / support via <a href="https://discord.gg/e3zhyKnE24" className="underline">Discord</a>. For licensing infrastructure, we act as <b>Controller</b> for account data (email, Discord ID, ownerid) and as <b>Processor</b> for end-user data you collect via licenses/users (HWID, IP) on your behalf.</p>
            <div className="mt-3 grid md:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]"><div className="text-zinc-500">Controller</div><div className="font-medium mt-1">Project Raff, ELLEN AUTH — decisions on purposes/means</div></div>
              <div className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]"><div className="text-zinc-500">Processor</div><div className="font-medium mt-1">Acting on your instructions for end-user licensing data</div></div>
            </div>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">2. Lawful Basis (Art. 6)</h2>
            <ul className="mt-3 space-y-2 text-sm text-zinc-400 list-disc list-inside">
              <li><b className="text-zinc-200">Contract (Art. 6(1)(b)):</b> Provide licensing service after signup (ownerid, secret, app creation).</li>
              <li><b className="text-zinc-200">Legitimate Interest (Art. 6(1)(f)):</b> Fraud prevention, HWID lock, blacklist, security logs.</li>
              <li><b className="text-zinc-200">Consent (Art. 6(1)(a)):</b> Optional analytics cookies, marketing — opt-in via banner.</li>
              <li><b className="text-zinc-200">Legal Obligation (Art. 6(1)(c)):</b> Tax/invoicing, abuse reports if required by law.</li>
            </ul>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">3. Data We Collect & Retention Schedule</h2>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead><tr className="text-zinc-500 border-b border-white/[0.06]"><th className="text-left py-2 px-2">Category</th><th className="text-left py-2 px-2">Examples</th><th className="text-left py-2 px-2">Retention</th></tr></thead>
                <tbody className="text-zinc-400">
                  <tr className="border-b border-white/[0.04]"><td className="py-2 px-2 font-medium text-zinc-300">Account</td><td className="py-2 px-2">email, ownerid (10), secret (64), version, Discord ID, password_hash, security Q hashes, 2FA secret, passkeys</td><td className="py-2 px-2">Until deletion — erasure within 30d of request</td></tr>
                  <tr className="border-b border-white/[0.04]"><td className="py-2 px-2 font-medium text-zinc-300">Licensing</td><td className="py-2 px-2">keys (RAFF-...), level, expires_at, hwid, notes</td><td className="py-2 px-2">Until you delete or expiry + 30d</td></tr>
                  <tr className="border-b border-white/[0.04]"><td className="py-2 px-2 font-medium text-zinc-300">End-users</td><td className="py-2 px-2">username, password_hash, hwid, IP, app_name</td><td className="py-2 px-2">Until you delete via dashboard/bot; cascade on app delete</td></tr>
                  <tr className="border-b border-white/[0.04]"><td className="py-2 px-2 font-medium text-zinc-300">Sessions & Logs</td><td className="py-2 px-2">sessions, audit logs, webhook logs, IP</td><td className="py-2 px-2">Sessions: expiry or 7d; Audit: 90d then rollup</td></tr>
                  <tr><td className="py-2 px-2 font-medium text-zinc-300">Analytics</td><td className="py-2 px-2">cookie_consent, page views (if consented)</td><td className="py-2 px-2">13 months max or until consent withdrawn</td></tr>
                </tbody>
              </table>
            </div>
            <p className="text-[11px] text-zinc-500 mt-2">All hashes: bcrypt for passwords/security_code, SHA-256 for answers/words (lowercased trim). Secrets never logged in plaintext except ephemeral bot embeds.</p>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">4. Your Rights (GDPR Art. 12–23)</h2>
            <div className="grid md:grid-cols-2 gap-3 mt-3 text-sm">
              {[
                { t:"Right to be Informed (Art. 13/14)", d:"This page + Privacy + Terms explain all processing at collection." },
                { t:"Right of Access (Art. 15)", d:"Request full export: Dashboard → Settings → Export or email DPO." },
                { t:"Right to Rectification (Art. 16)", d:"Edit email/limits/version via dashboard; Discord linking via /connect." },
                { t:"Right to Erasure (Art. 17)", d:"Delete Account in Settings (Danger Zone) — hard deletes all apps/keys/users/sessions, unlink Discord." },
                { t:"Right to Restriction (Art. 18)", d:"Ask to freeze processing while dispute is reviewed." },
                { t:"Right to Data Portability (Art. 20)", d:"Export JSON/CSV via Owner Panel /api/owner/export or dashboard export." },
                { t:"Right to Object (Art. 21)", d:"Object to legitimate-interest processing (fraud detection) — we assess and reply within 30d." },
                { t:"Rights re Automated Decision-Making (Art. 22)", d:"No automated decisions with legal effect; HWID lock is contractual with human override (reset HWID)." },
              ].map((r)=>(
                <div key={r.t} className="p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06]">
                  <div className="font-medium text-zinc-200">{r.t}</div>
                  <div className="text-zinc-500 mt-1 text-xs leading-relaxed">{r.d}</div>
                </div>
              ))}
            </div>
            <p className="text-xs text-zinc-500 mt-3">To exercise rights: email <b className="text-zinc-300">dpo@ellen-auth.raff</b> or DM owner on Discord. Response within 30 days (extendable to 90 if complex). No fee unless manifestly unfounded/excessive.</p>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">5. Sub-processors</h2>
            <p className="text-sm text-zinc-400 mt-2">We use minimal sub-processors; all under DPA and SCCs where outside EEA:</p>
            <ul className="mt-2 text-xs text-zinc-400 list-disc list-inside space-y-1">
              <li><b className="text-zinc-300">MongoDB Atlas (MongoDB 7)</b> — primary DB, EU region preferred, encryption at rest (AES-256) & TLS in transit. DPA: mongodb.com/dpa.</li>
              <li><b className="text-zinc-300">Discord</b> — bot transport for /connect, slash commands, webhooks (7 channels). DPA: discord.com/privacy. No message content stored beyond webhook redacted logs.</li>
              <li><b className="text-zinc-300">Hosting (Hetzner / Pterodactyl / Self-host)</b> — FastAPI + Next.js runtime. Data residency EU if you choose EU host; self-host option keeps data where you want.</li>
              <li><b className="text-zinc-300">hCaptcha / optional</b> — if enabled for signup abuse, only challenge token, no tracking.</li>
            </ul>
            <p className="text-[11px] text-zinc-500 mt-2">We notify 14 days before adding a new sub-processor (changelog + email). You may object within 30 days.</p>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">6. Data Protection, Transfers & Security</h2>
            <ul className="text-sm text-zinc-400 mt-2 space-y-1 list-disc list-inside">
              <li>Encryption: TLS 1.2+ in transit, bcrypt/SHA-256 hashing, AES-256 for sensitive fields at rest (where available), secure link codes (10-min single-use, ownerid-tied).</li>
              <li>Pseudonymization: ownerid (10-char) as primary key; Discord ID separate; HWID is Windows SID, not directly identifying without OS context.</li>
              <li>Transfers outside EEA: SCCs + TIA; MongoDB EU cluster option; Discord US — SCCs + DPA. You can request EU-only deployment.</li>
              <li>Breach notification: Within 72h to supervisory authority, without undue delay to you if high risk (Art. 33/34).</li>
              <li>DPO contact & Supervisory Authority: You may lodge complaint with your local DPA (e.g., CNIL, BfDI, AP).</li>
            </ul>
          </section>

          <section className="rounded-[14px] bg-[#111113] border border-zinc-800 p-6">
            <h2 className="text-[16px] font-semibold">7. Export & Erasure Instructions</h2>
            <div className="mt-3 grid md:grid-cols-2 gap-3 text-sm">
              <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                <div className="font-medium text-emerald-300">Export (Portability)</div>
                <ol className="mt-1 list-decimal list-inside text-zinc-400 text-xs space-y-1">
                  <li>Dashboard → Settings → “Export JSON” or Owner Panel → Export (platform-wide for owner).</li>
                  <li>API: <code className="px-1 py-0.5 rounded bg-black/30 border border-white/10">GET /api/owner/export</code> (Bearer web_token).</li>
                  <li>Receive sanitized JSON (no password_hash, security_code_hash, full secrets redacted).</li>
                </ol>
              </div>
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20">
                <div className="font-medium text-red-300">Erasure (Right to be Forgotten)</div>
                <ol className="mt-1 list-decimal list-inside text-zinc-400 text-xs space-y-1">
                  <li>Dashboard → Settings → Danger Zone → Delete Account (requires password + security_code + email confirm).</li>
                  <li>API: <code className="px-1 py-0.5 rounded bg-black/30 border border-white/10">DELETE /api/web/account</code>.</li>
                  <li>Cascade: apps, keys, users, subs, vars, blacklists, sessions, Discord link — all hard-deleted. Backups purged within 30 days.</li>
                </ol>
              </div>
            </div>
            <p className="text-[11px] text-zinc-500 mt-3">Cookies: banner stores <code className="px-1 py-0.5 rounded bg-white/10">ellen_cookie_consent</code> in localStorage; clear via browser storage or “Necessary only”. No consent = no analytics.</p>
          </section>

          <div className="flex gap-2 text-xs">
            <Link href="/privacy" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">Privacy Policy</Link>
            <Link href="/terms" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">Terms</Link>
            <Link href="/threats" className="px-3 py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] hover:bg-white/[0.08]">Threat Model</Link>
            <a href="https://dsc.gg/rafff" className="ml-auto px-3 py-2 rounded-xl bg-[#BE123C] hover:bg-[#9F1239] text-white">Contact DPO on Discord</a>
          </div>
        </div>
      </div>

      <footer className="border-t border-zinc-800 mt-10">
        <div className="max-w-[840px] mx-auto px-6 py-6 text-xs text-zinc-600">© 2026 - EllenAuth LLC. All Rights Reserved. • ELLEN AUTH • GDPR Art. 12–23 • DPA available on request • EU representative via DPO</div>
      </footer>
    </main>
  );
}
