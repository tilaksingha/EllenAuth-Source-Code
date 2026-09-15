"use client";
import Link from "next/link";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Shield, Lock, ArrowLeft, Sparkles, ExternalLink } from "lucide-react";

const sections = [
  { id: "who", title: "1. Who This Applies To", short: "Who Applies" },
  { id: "collect", title: "2. Information We Collect", short: "Information" },
  { id: "use", title: "3. How We Use Information", short: "How We Use" },
  { id: "share", title: "4. How We Share Information", short: "Sharing" },
  { id: "retention", title: "5. Data Retention", short: "Retention" },
  { id: "security", title: "6. Security", short: "Security" },
  { id: "rights", title: "7. Your Rights & Choices", short: "Your Rights" },
  { id: "cookies", title: "8. Cookies & Similar Technologies", short: "Cookies" },
  { id: "children", title: "9. Children's Privacy", short: "Children" },
  { id: "transfers", title: "10. International Data Transfers", short: "Transfers" },
  { id: "changes", title: "11. Changes to This Policy", short: "Changes" },
  { id: "contact", title: "12. Contact Us", short: "Contact" },
];

export default function PrivacyPage() {
  const [active, setActive] = useState("who");
  useEffect(() => {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) setActive(e.target.id); });
    }, { rootMargin: "-20% 0px -60% 0px", threshold: 0 });
    sections.forEach((s) => { const el = document.getElementById(s.id); if (el) obs.observe(el); });
    return () => obs.disconnect();
  }, []);
  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100 selection:bg-[#BE123C]/20">
      <div className="pointer-events-none fixed inset-0 -z-0 overflow-hidden">
        <motion.div animate={{ x: [0, 14, -8, 0], y: [0, -10, 6, 0] }} transition={{ duration: 18, repeat: Infinity, ease: "easeInOut" }} className="absolute -top-28 right-[10%] w-[680px] h-[520px] rounded-full bg-[#DC2626]/[0.05] blur-[100px]" />
        <div className="absolute inset-0 opacity-[0.018]" style={{ backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.35'/%3E%3C/svg%3E")` }} />
      </div>

      <nav className="sticky top-0 z-40 backdrop-blur-xl bg-[#09090B]/70 border-b border-white/[0.06]">
        <div className="max-w-[1280px] mx-auto px-6 h-[56px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
            <span className="text-[13.5px] font-semibold tracking-[-0.02em] font-display">ELLEN AUTH</span>
          </Link>
          <div className="flex items-center gap-3 text-[13px]">
            <Link href="/terms" className="hidden sm:inline text-zinc-500 hover:text-zinc-200 transition">Terms</Link>
            <Link href="/dashboard" className="h-8 px-3.5 rounded-[9px] bg-white text-zinc-900 font-semibold flex items-center gap-1.5">Dashboard <ExternalLink size={12} /></Link>
          </div>
        </div>
      </nav>

      <div className="max-w-[1280px] mx-auto px-6 py-8 md:py-10 grid lg:grid-cols-[220px_1fr_220px] gap-8">
        <aside className="hidden lg:block sticky top-[80px] self-start">
          <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4 shadow-[0_8px_24px_rgba(0,0,0,0.35)]">
            <div className="text-[11px] font-medium tracking-[0.08em] uppercase text-zinc-500 flex items-center gap-1.5"><Lock size={11} /> Contents</div>
            <nav className="mt-3 space-y-1">
              {sections.map((s) => (
                <a key={s.id} href={`#${s.id}`} className={`block px-2.5 py-1.5 rounded-[8px] text-[12.5px] leading-4 transition ${active === s.id ? "bg-white/[0.06] border border-white/[0.06] text-zinc-100 font-medium" : "text-zinc-500 hover:text-zinc-200 hover:bg-white/[0.03] border border-transparent"}`}>{s.title}</a>
              ))}
            </nav>
            <div className="mt-4 pt-3 border-t border-white/[0.06] text-[11px] text-zinc-600 leading-4">Last updated: Sep 15, 2026</div>
          </div>
        </aside>

        <article className="min-w-0">
          <Link href="/" className="inline-flex items-center gap-1.5 text-[12.5px] text-zinc-500 hover:text-zinc-200 mb-4"><ArrowLeft size={13} /> Back to home</Link>
          <div className="rounded-[16px] bg-[#111113] border border-white/[0.06] shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_16px_40px_rgba(0,0,0,0.45)] overflow-hidden">
            <div className="h-1 bg-gradient-to-r from-[#BE123C] via-[#FB7185] to-transparent" />
            <div className="p-6 md:p-8 lg:p-10">
              <div className="inline-flex items-center gap-1.5 h-6 px-2.5 rounded-full bg-white/[0.04] border border-white/[0.06] text-[11px] font-medium tracking-wide text-zinc-400"><Lock size={11} className="text-[#FB7185]" /> Legal • Privacy</div>
              <h1 className="font-display text-[28px] md:text-[34px] font-bold tracking-tight leading-[0.95] mt-3">Privacy Policy</h1>
              <p className="text-[13px] leading-5 text-zinc-500 mt-2"><b className="text-zinc-300 font-semibold">Ellen Auth</b> (a Project Raff product) — Last updated: September 15, 2026</p>
              <div className="mt-4 p-3 rounded-[10px] bg-amber-500/10 border border-amber-500/15 text-[12px] leading-5 text-amber-200/90 flex gap-2"><Sparkles size={14} className="text-amber-400 mt-0.5 shrink-0" /><span><b>Placeholder notice:</b> replace bracketed items (company/entity name, jurisdiction, contact email, data retention periods) with your real details, and have this reviewed before publishing — this is drafted content, not legal advice.</span></div>
              <p className="text-[13px] leading-6 text-zinc-400 mt-6">This Privacy Policy explains how we collect, use, store, and share information when you use Ellen Auth — as a developer managing an account with us, or as an end-user whose license/login is processed through a developer&apos;s application built on Ellen Auth.</p>

              <div className="mt-8 space-y-10 text-[13px] leading-6">
                <section id="who" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">1. Who This Applies To</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li><b className="text-zinc-300">Developers / account holders</b>: individuals or organizations who sign up for Ellen Auth to license and authenticate their own software.</li>
                    <li><b className="text-zinc-300">End-users</b>: people who log into or activate a license within a developer&apos;s application that is powered by Ellen Auth. We process limited data about end-users on behalf of the developer.</li>
                  </ul>
                </section>

                <section id="collect" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">2. Information We Collect</h2>
                  <p className="text-zinc-400 mt-3 font-medium">From developers (account holders):</p>
                  <ul className="mt-2 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>Account information: email address, username, password (hashed, never stored in plain text), and optional profile details.</li>
                    <li>Billing information: processed by our third-party payment provider — we do not store full payment card numbers.</li>
                    <li>Usage data: API requests, application configuration (app names, subscription plans, key masks), and dashboard activity, including IP address and session/device metadata for security purposes (e.g., the &quot;Active Sessions&quot; list).</li>
                  </ul>
                  <p className="text-zinc-400 mt-4 font-medium">From end-users (via a developer&apos;s application):</p>
                  <ul className="mt-2 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>License/authentication data: license key, HWID (hardware identifier used for device-locking), username (if the developer&apos;s app uses username-based login), subscription/plan level, and timestamps of login/validation events.</li>
                    <li>Technical metadata: IP address at time of login, session tokens, and basic device/session information needed to enforce licensing rules.</li>
                    <li>We do <b className="text-zinc-300">not</b> collect end-user data beyond what&apos;s necessary to operate the licensing/authentication functionality a developer has configured.</li>
                  </ul>
                </section>

                <section id="use" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">3. How We Use Information</h2>
                  <p className="text-zinc-400 mt-2">We use collected information to:</p>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>Operate core functionality: issuing and validating licenses, enforcing HWID/session limits, authenticating logins, and managing subscriptions.</li>
                    <li>Secure accounts: detecting suspicious login activity, enabling session management, and preventing fraud or abuse.</li>
                    <li>Communicate with developers about their account, billing, security notices, or material policy changes.</li>
                    <li>Improve the Service: aggregated, de-identified usage analytics — never sold to third parties.</li>
                    <li>Comply with legal obligations and enforce our <Link href="/terms" className="text-[#FB7185] hover:underline">Terms of Service</Link>.</li>
                  </ul>
                  <p className="text-zinc-300 mt-3 font-medium">We do not sell personal information to third parties.</p>
                </section>

                <section id="share" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">4. How We Share Information</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li><b className="text-zinc-300">With your own application&apos;s operator (for end-user data):</b> if you&apos;re an end-user, the developer whose application you&apos;re using has access to your license/authentication data.</li>
                    <li><b className="text-zinc-300">Service providers:</b> infrastructure hosting, payment processing, and email delivery vendors, bound by confidentiality agreements.</li>
                    <li><b className="text-zinc-300">Legal requirements:</b> where required to comply with valid legal process or to protect rights, safety, or property.</li>
                    <li><b className="text-zinc-300">Business transfers:</b> if Ellen Auth is involved in a merger, acquisition, or asset sale.</li>
                  </ul>
                </section>

                <section id="retention" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">5. Data Retention</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>Account data is retained for as long as your account is active, plus a limited period afterward for legal/security purposes.</li>
                    <li>End-user license/session data is retained according to the developer&apos;s configuration and our operational needs — typically <b className="text-zinc-300">[X days/months]</b> — after which it may be anonymized or deleted.</li>
                    <li>You can request deletion of your account and associated data at any time (see Section 7), subject to data we&apos;re required to retain by law.</li>
                  </ul>
                </section>

                <section id="security" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">6. Security</h2>
                  <p className="text-zinc-400 mt-2">We use industry-standard measures to protect data in transit and at rest, including encryption, access controls, and monitoring. No system is 100% secure, and we cannot guarantee absolute security — you&apos;re responsible for keeping your own credentials and application secrets confidential.</p>
                </section>

                <section id="rights" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">7. Your Rights & Choices</h2>
                  <p className="text-zinc-400 mt-2">Depending on your location, you may have the right to:</p>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>Access the personal information we hold about you.</li>
                    <li>Correct inaccurate information.</li>
                    <li>Request deletion of your data (subject to retention needs).</li>
                    <li>Withdraw consent where processing is based on consent.</li>
                    <li>Export your data in a portable format.</li>
                  </ul>
                  <p className="text-zinc-400 mt-3">To exercise these rights, contact us at <a href="mailto:support@ellenauth.example" className="text-[#FB7185] hover:underline">[support@ellenauth.example]</a>, or manage/delete your account directly from your dashboard&apos;s Account settings.</p>
                </section>

                <section id="cookies" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">8. Cookies & Similar Technologies</h2>
                  <p className="text-zinc-400 mt-2">We use essential cookies/local storage to keep you logged in and remember basic preferences. We may use limited analytics cookies to understand aggregate usage — you can control non-essential cookies via your browser settings or any cookie-consent banner.</p>
                </section>

                <section id="children" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">9. Children&apos;s Privacy</h2>
                  <p className="text-zinc-400 mt-2">Ellen Auth is not directed at children under 13 (or the applicable minimum age in your region), and we do not knowingly collect personal information from them. If you believe a child has provided us with personal information, contact us so we can remove it.</p>
                </section>

                <section id="transfers" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">10. International Data Transfers</h2>
                  <p className="text-zinc-400 mt-2">Your information may be processed in countries other than your own, including <b className="text-zinc-300">[hosting region/country]</b>, which may have different data protection laws. Where required, we rely on appropriate safeguards (such as standard contractual clauses).</p>
                </section>

                <section id="changes" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">11. Changes to This Policy</h2>
                  <p className="text-zinc-400 mt-2">We may update this Privacy Policy periodically. Material changes will be reflected by an updated &quot;Last updated&quot; date above, and where required by law, we will notify account holders directly.</p>
                </section>

                <section id="contact" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">12. Contact Us</h2>
                  <p className="text-zinc-400 mt-2">Questions about this Privacy Policy or your data can be directed to <a href="mailto:support@ellenauth.example" className="text-[#FB7185] hover:underline">[support@ellenauth.example]</a>.</p>
                </section>
              </div>

              <div className="mt-10 flex flex-wrap gap-2">
                <Link href="/terms" className="h-9 px-4 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[13px] flex items-center">Terms of Service →</Link>
                <Link href="/docs" className="h-9 px-4 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[13px] flex items-center">Docs</Link>
              </div>
            </div>
          </div>
          <p className="text-center text-[11px] text-zinc-600 mt-6">© 2026 - EllenAuth LLC. All Rights Reserved. — ELLEN AUTH • <span className="text-zinc-500">Privacy</span> • <Link href="/terms" className="hover:text-zinc-400">Terms</Link></p>
        </article>

        <aside className="hidden lg:block sticky top-[80px] self-start space-y-3">
          <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
            <div className="text-[11px] font-medium tracking-[0.08em] uppercase text-zinc-500">On this page</div>
            <div className="mt-2 space-y-1 text-[12px]">
              {sections.map((s) => (
                <a key={s.id} href={`#${s.id}`} className={`block py-1 ${active === s.id ? "text-zinc-100 font-medium" : "text-zinc-500 hover:text-zinc-300"}`}>{s.short}</a>
              ))}
            </div>
          </div>
          <div className="rounded-[14px] bg-[#BE123C]/10 border border-[#BE123C]/15 p-4">
            <div className="text-[12px] font-semibold text-zinc-100 flex items-center gap-1.5"><Sparkles size={12} className="text-[#FB7185]" /> Need help?</div>
            <p className="text-[12px] leading-5 text-zinc-500 mt-1">Questions about your data? Contact support via Discord.</p>
            <a href="https://dsc.gg/rafff" target="_blank" className="mt-3 inline-flex h-7 px-3 rounded-full bg-[#BE123C] hover:bg-[#9F1239] text-white text-[12px] font-medium items-center">Support</a>
          </div>
        </aside>
      </div>
    </main>
  );
}
