"use client";
import Link from "next/link";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Shield, FileText, ArrowLeft, Sparkles, ExternalLink } from "lucide-react";

const sections = [
  { id: "overview", title: "1. Overview", short: "Overview" },
  { id: "eligibility", title: "2. Eligibility & Accounts", short: "Eligibility" },
  { id: "acceptable-use", title: "3. Acceptable Use", short: "Acceptable Use" },
  { id: "billing", title: "4. Subscriptions, Billing & Refunds", short: "Billing" },
  { id: "suspension", title: "5. Suspension, Bans & Reinstatement", short: "Suspension" },
  { id: "content", title: "6. Your Content & End-User Data", short: "Your Content" },
  { id: "availability", title: "7. Service Availability", short: "Availability" },
  { id: "ip", title: "8. Intellectual Property", short: "IP" },
  { id: "liability", title: "9. Limitation of Liability", short: "Liability" },
  { id: "changes", title: "10. Changes to These Terms", short: "Changes" },
  { id: "governing", title: "11. Governing Law & Contact", short: "Contact" },
];

export default function TermsPage() {
  const [active, setActive] = useState("overview");
  useEffect(() => {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) setActive(e.target.id); });
    }, { rootMargin: "-20% 0px -60% 0px", threshold: 0 });
    sections.forEach((s) => { const el = document.getElementById(s.id); if (el) obs.observe(el); });
    return () => obs.disconnect();
  }, []);
  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100 selection:bg-[#BE123C]/20">
      {/* Ambient */}
      <div className="pointer-events-none fixed inset-0 -z-0 overflow-hidden">
        <motion.div animate={{ x: [0, 14, -8, 0], y: [0, -10, 6, 0] }} transition={{ duration: 18, repeat: Infinity, ease: "easeInOut" }} className="absolute -top-28 left-[8%] w-[720px] h-[540px] rounded-full bg-[#DC2626]/[0.05] blur-[100px]" />
        <div className="absolute inset-0 opacity-[0.018]" style={{ backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.35'/%3E%3C/svg%3E")` }} />
      </div>

      <nav className="sticky top-0 z-40 backdrop-blur-xl bg-[#09090B]/70 border-b border-white/[0.06]">
        <div className="max-w-[1280px] mx-auto px-6 h-[56px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
            <span className="text-[13.5px] font-semibold tracking-[-0.02em] font-display">ELLEN AUTH</span>
          </Link>
          <div className="flex items-center gap-3 text-[13px]">
            <Link href="/privacy" className="hidden sm:inline text-zinc-500 hover:text-zinc-200 transition">Privacy</Link>
            <Link href="/dashboard" className="h-8 px-3.5 rounded-[9px] bg-white text-zinc-900 font-semibold flex items-center gap-1.5">Dashboard <ExternalLink size={12} /></Link>
          </div>
        </div>
      </nav>

      <div className="max-w-[1280px] mx-auto px-6 py-8 md:py-10 grid lg:grid-cols-[220px_1fr_220px] gap-8">
        {/* Left TOC */}
        <aside className="hidden lg:block sticky top-[80px] self-start">
          <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4 shadow-[0_8px_24px_rgba(0,0,0,0.35)]">
            <div className="text-[11px] font-medium tracking-[0.08em] uppercase text-zinc-500 flex items-center gap-1.5"><FileText size={11} /> Contents</div>
            <nav className="mt-3 space-y-1">
              {sections.map((s) => (
                <a key={s.id} href={`#${s.id}`} className={`block px-2.5 py-1.5 rounded-[8px] text-[12.5px] leading-4 transition ${active === s.id ? "bg-white/[0.06] border border-white/[0.06] text-zinc-100 font-medium" : "text-zinc-500 hover:text-zinc-200 hover:bg-white/[0.03] border border-transparent"}`}>{s.title}</a>
              ))}
            </nav>
            <div className="mt-4 pt-3 border-t border-white/[0.06] text-[11px] text-zinc-600 leading-4">Last updated: Sep 15, 2026 • <span className="text-zinc-500">Project Raff</span></div>
          </div>
        </aside>

        {/* Main */}
        <article className="min-w-0">
          <Link href="/" className="inline-flex items-center gap-1.5 text-[12.5px] text-zinc-500 hover:text-zinc-200 mb-4"><ArrowLeft size={13} /> Back to home</Link>
          <div className="rounded-[16px] bg-[#111113] border border-white/[0.06] shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_16px_40px_rgba(0,0,0,0.45)] overflow-hidden">
            <div className="h-1 bg-gradient-to-r from-[#BE123C] via-[#FB7185] to-transparent" />
            <div className="p-6 md:p-8 lg:p-10">
              <div className="inline-flex items-center gap-1.5 h-6 px-2.5 rounded-full bg-white/[0.04] border border-white/[0.06] text-[11px] font-medium tracking-wide text-zinc-400"><Shield size={11} className="text-[#FB7185]" /> Legal • Terms</div>
              <h1 className="font-display text-[28px] md:text-[34px] font-bold tracking-tight leading-[0.95] mt-3">Terms of Service</h1>
              <p className="text-[13px] leading-5 text-zinc-500 mt-2"><b className="text-zinc-300 font-semibold">Ellen Auth</b> (a Project Raff product) — Last updated: September 15, 2026</p>
              <div className="mt-4 p-3 rounded-[10px] bg-amber-500/10 border border-amber-500/15 text-[12px] leading-5 text-amber-200/90 flex gap-2"><Sparkles size={14} className="text-amber-400 mt-0.5 shrink-0" /><span><b>Placeholder notice:</b> replace bracketed items (company name, jurisdiction, support email, fee amounts) with your real details before publishing. This is drafted content, not legal advice — have it reviewed before going live.</span></div>
              <p className="text-[13px] leading-6 text-zinc-400 mt-6">These Terms of Service (&quot;Terms&quot;) govern your access to and use of Ellen Auth, including our dashboard, APIs, SDKs, and related services (collectively, the &quot;Service&quot;). By creating an account or using the Service, you agree to be bound by these Terms.</p>

              <div className="mt-8 space-y-10 text-[13px] leading-6">
                <section id="overview" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">1. Overview</h2>
                  <p className="text-zinc-400 mt-2">Ellen Auth provides software licensing and end-user authentication infrastructure — license key issuance and validation, HWID locking, subscription/plan management, user session handling, and related tooling — so that developers can add licensing and login to their own applications without building it from scratch.</p>
                </section>

                <section id="eligibility" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">2. Eligibility & Accounts</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>You must be at least 13 years old (or the minimum age of consent in your jurisdiction, if higher) to create an account.</li>
                    <li>You are responsible for maintaining the confidentiality of your account credentials, application secrets, and API keys. Any activity performed using your credentials is treated as authorized by you unless you notify us of unauthorized access.</li>
                    <li>One account is intended for one individual or organization. Sharing account access across unrelated parties may result in suspension.</li>
                    <li>You are responsible for keeping your contact details (especially your account email) accurate so we can reach you about your account, billing, or security matters.</li>
                  </ul>
                </section>

                <section id="acceptable-use" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">3. Acceptable Use</h2>
                  <p className="text-zinc-400 mt-2">You agree not to use Ellen Auth to:</p>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>License, distribute, or authenticate software that is illegal, infringes third-party intellectual property, or facilitates fraud, malware distribution, or unauthorized access to other systems.</li>
                    <li>Attempt to bypass, disable, reverse-engineer, or circumvent the licensing/HWID/authentication mechanisms of the Service itself, or assist others in doing so.</li>
                    <li>Resell, sublicense, or operate the Service (or a derivative of it) as a competing hosted licensing/authentication platform without our prior written permission.</li>
                    <li>Abuse, overload, scrape, or attempt unauthorized access to our infrastructure, including automated key generation outside normal API usage patterns.</li>
                    <li>Use the Service to collect end-user data in violation of applicable privacy law, or without a lawful basis and appropriate disclosure to those end-users.</li>
                  </ul>
                  <p className="text-zinc-500 mt-3 text-[12px]">Violations may result in a warning, suspension, or permanent termination depending on severity. Severe violations may result in immediate termination without prior warning.</p>
                </section>

                <section id="billing" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">4. Subscriptions, Billing & Refunds</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>Paid plans are billed on the cycle selected at signup (monthly or annual) and renew automatically unless canceled before the renewal date.</li>
                    <li>You may cancel at any time from your account billing settings; cancellation stops future renewals but does not retroactively refund the current billing period unless stated otherwise.</li>
                    <li><b className="text-zinc-300">Refund window:</b> [Define your policy — e.g., refunds available within 7 days of initial purchase for first-time subscribers; renewals are non-refundable].</li>
                    <li>If you believe you were billed in error, contact support <b className="text-zinc-300">before</b> opening a dispute or chargeback. Disputes filed without first attempting resolution may result in suspension.</li>
                    <li>Fraudulent, high-risk, or disputed payments may result in a temporary hold on the associated account and licenses.</li>
                  </ul>
                </section>

                <section id="suspension" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">5. Suspension, Bans & Reinstatement</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>We may suspend or ban accounts that violate these Terms, abuse the platform, or pose a security or fraud risk.</li>
                    <li>Where reinstatement is offered for a policy (non-fraud) violation, we may charge an administrative reinstatement fee of <b className="text-zinc-300">[$X]</b> for a first reinstatement.</li>
                    <li>Banned accounts are not entitled to refunds for the remaining, unused portion unless required by law.</li>
                  </ul>
                </section>

                <section id="content" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">6. Your Content & End-User Data</h2>
                  <ul className="mt-3 space-y-2 text-zinc-400 list-disc pl-5">
                    <li>You retain ownership of the applications, license data, and end-user information you manage through Ellen Auth (&quot;Your Content&quot;).</li>
                    <li>You are solely responsible for ensuring Your Content complies with applicable law, including obtaining consent from your own end-users.</li>
                    <li>We act as a data processor for the end-user data that your application submits to Ellen Auth. See our <Link href="/privacy" className="text-[#FB7185] hover:text-[#FDA4AF] underline decoration-[#BE123C]/30 underline-offset-4">Privacy Policy</Link>.</li>
                    <li>We do not proactively monitor Your Content, but we may remove or restrict access to content that violates these Terms.</li>
                  </ul>
                </section>

                <section id="availability" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">7. Service Availability</h2>
                  <p className="text-zinc-400 mt-2">We aim for high uptime but do not guarantee uninterrupted operation. Scheduled maintenance, third-party issues, or force majeure may cause downtime. We are not liable for losses arising from unavailability, except where required by law.</p>
                </section>

                <section id="ip" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">8. Intellectual Property</h2>
                  <p className="text-zinc-400 mt-2">Ellen Auth&apos;s software, branding, dashboard, and documentation are our property or licensed to us. These Terms do not grant you any rights to our trademarks, source code, or proprietary systems beyond what&apos;s necessary to use the Service (e.g., via our SDKs and APIs).</p>
                </section>

                <section id="liability" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">9. Limitation of Liability</h2>
                  <p className="text-zinc-400 mt-2">To the maximum extent permitted by law, Ellen Auth and Project Raff are not liable for indirect, incidental, special, or consequential damages, including loss of revenue, data, or business opportunity. Our total liability is limited to the amount you paid us in the 12 months preceding the claim.</p>
                </section>

                <section id="changes" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">10. Changes to These Terms</h2>
                  <p className="text-zinc-400 mt-2">We may update these Terms from time to time. Material changes will be posted here with an updated &quot;Last updated&quot; date, and where required, we&apos;ll notify account holders directly. Continued use after changes constitutes acceptance.</p>
                </section>

                <section id="governing" className="scroll-mt-24">
                  <h2 className="font-display text-[18px] font-semibold tracking-tight text-zinc-100">11. Governing Law & Contact</h2>
                  <p className="text-zinc-400 mt-2">These Terms are governed by the laws of <b className="text-zinc-300">[Your jurisdiction]</b>. Questions can be sent to <a href="mailto:support@ellenauth.example" className="text-[#FB7185] hover:underline">[support@ellenauth.example]</a>.</p>
                </section>
              </div>

              <div className="mt-10 flex flex-wrap gap-2">
                <Link href="/privacy" className="h-9 px-4 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[13px] flex items-center">Privacy Policy →</Link>
                <Link href="/docs" className="h-9 px-4 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[13px] flex items-center">Docs</Link>
              </div>
            </div>
          </div>
          <p className="text-center text-[11px] text-zinc-600 mt-6">© 2026 - EllenAuth LLC. All Rights Reserved. — ELLEN AUTH • <Link href="/privacy" className="hover:text-zinc-400">Privacy</Link> • <span className="text-zinc-500">Terms</span></p>
        </article>

        {/* Right meta */}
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
            <p className="text-[12px] leading-5 text-zinc-500 mt-1">Questions about these terms? Reach us on Discord or via your dashboard.</p>
            <a href="https://dsc.gg/rafff" target="_blank" className="mt-3 inline-flex h-7 px-3 rounded-full bg-[#BE123C] hover:bg-[#9F1239] text-white text-[12px] font-medium items-center">Support</a>
          </div>
        </aside>
      </div>
    </main>
  );
}
