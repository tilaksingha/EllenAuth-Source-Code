"use client";
import { motion, useReducedMotion } from "framer-motion";
import Link from "next/link";
import { Shield, Zap, Users, Key, Layers, ArrowRight, Github, Check, Copy, Terminal, Sparkles, Lock, Globe, BarChart3, Star, ChevronRight, Play, Boxes, Rocket, Timer, Eye, EyeOff, Cpu, Database, ExternalLink } from "lucide-react";
import { useState, useEffect } from "react";
import { ThemeSwitcher } from "../components/ThemeSwitcher";

const Typewriter = ({ text, speed = 18 }: { text: string; speed?: number }) => {
  const [out, setOut] = useState("");
  const [i, setI] = useState(0);
  const prefersReduced = useReducedMotion();
  useEffect(() => {
    if (prefersReduced) { setOut(text); return; }
    if (i < text.length) {
      const t = setTimeout(() => { setOut(text.slice(0, i + 1)); setI(i + 1); }, speed);
      return () => clearTimeout(t);
    }
  }, [i, text, speed, prefersReduced]);
  return <span>{out}{i < text.length && <span className="animate-pulse text-[#FB7185]">▌</span>}</span>;
};

const FreeTrialDemo = () => {
  const [accounts, setAccounts] = useState<any[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState<string | null>(null);
  const [logging, setLogging] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [daysLeft, setDaysLeft] = useState<string>("");
  const fetchDemo = async () => {
    try {
      setLoading(true);
      const r = await fetch(`/api/demo/accounts`, { cache: "no-store" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Failed to load demo accounts");
      setAccounts(d.demo_accounts || []);
      // compute wipe countdown from first account expiry
      const first = d.demo_accounts?.[0];
      if (first?.expires_at) {
        const exp = new Date(first.expires_at).getTime();
        const diff = exp - Date.now();
        if (diff > 0) {
          const days = Math.floor(diff / 86400000);
          const hrs = Math.floor((diff % 86400000) / 3600000);
          setDaysLeft(`${days}d ${hrs}h until wipe`);
        } else setDaysLeft("Wiping soon…");
      }
      setErr(null);
    } catch (e: any) {
      setErr(e.message);
      // fallback static (if API down)
      setAccounts([
        { key: "seller", username: "demoseller", password: "Ge24V@fe234", tier_display: "Seller account", days_left: 3 },
        { key: "developer", username: "demodeveloper", password: "Ge54o@bt844", tier_display: "Developer account", days_left: 3 },
      ]);
    } finally { setLoading(false); }
  };
  useEffect(() => { fetchDemo(); }, []);
  const copy = async (txt: string, k: string) => {
    try { await navigator.clipboard.writeText(txt); setCopied(k); setTimeout(() => setCopied(null), 1500); } catch {}
  };
  const loginDemo = async (acc: any) => {
    setLogging(acc.username);
    try {
      // Demo accounts use email form: username@demo.ellenauth.local but API also accepts email field?
      // We stored email as demodeveloper@demo.ellenauth.local, but display username is demoseller/demodeveloper.
      // Try both: first try username as email, fallback to stored email.
      const email = acc.email || `${acc.username}@demo.ellenauth.local`;
      const r = await fetch(`/api/web/signin`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password: acc.password }) });
      const d = await r.json().catch(() => ({}));
      if (!r.ok) {
        // Try with username directly if email fails (some setups use email exactly)
        const r2 = await fetch(`/api/web/signin`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: acc.username, password: acc.password }) });
        const d2 = await r2.json().catch(() => ({}));
        if (!r2.ok) throw new Error(d.detail || d2.detail || d.message || "Demo login failed — try Copy then Sign in manually");
        localStorage.setItem("raff_token", d2.token);
        localStorage.setItem("raff_ownerid", d2.ownerid);
        localStorage.setItem("raff_email", acc.email || acc.username);
        window.location.href = "/dashboard";
        return;
      }
      localStorage.setItem("raff_token", d.token);
      localStorage.setItem("raff_ownerid", d.ownerid);
      localStorage.setItem("raff_email", email);
      window.location.href = "/dashboard";
    } catch (e: any) {
      setErr(e.message);
    } finally { setLogging(null); }
  };
  if (loading) return <div className="grid md:grid-cols-2 gap-4"><div className="h-32 rounded-xl bg-white/[0.04] border border-white/[0.06] animate-pulse" /><div className="h-32 rounded-xl bg-white/[0.04] border border-white/[0.06] animate-pulse" /></div>;
  return (
    <div>
      {err && <div className="mb-3 text-xs text-amber-300 bg-amber-500/10 border border-amber-500/20 px-3 py-2 rounded-xl">{err} — showing fallback demo credentials</div>}
      <div className="grid md:grid-cols-2 gap-4">
        {(accounts || []).map((acc) => (
          <div key={acc.username} className="rounded-xl bg-[#0A0A0F] border border-white/[0.06] p-5 relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-blue-600/5 to-transparent pointer-events-none" />
            <div className="relative">
              <div className="text-[15px] font-semibold">{acc.tier_display || (acc.key === "seller" ? "Seller account" : "Developer account")}</div>
              <div className="mt-3 space-y-1.5 text-[13px]">
                <div className="flex items-center gap-2">
                  <span className="text-zinc-500 min-w-[78px]">Username:</span>
                  <span className="font-mono font-medium text-white">{acc.username}</span>
                  <button onClick={() => copy(acc.username, acc.username)} className="ml-1 px-2 py-1 rounded-lg bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06] text-[11px] flex items-center gap-1">{copied === acc.username ? <Check size={10} className="text-emerald-400"/> : <Copy size={10}/>} Copy</button>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-zinc-500 min-w-[78px]">Password:</span>
                  <span className="font-mono font-medium text-white">{acc.password}</span>
                  <button onClick={() => copy(acc.password, acc.password)} className="ml-1 px-2 py-1 rounded-lg bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06] text-[11px] flex items-center gap-1">{copied === acc.password ? <Check size={10} className="text-emerald-400"/> : <Copy size={10}/>} Copy</button>
                </div>
              </div>
              <button onClick={() => loginDemo(acc)} disabled={logging === acc.username} className="mt-4 px-4 py-1.5 rounded-lg bg-[#2563EB] hover:bg-[#1D4ED8] text-white text-[13px] font-semibold disabled:opacity-50 flex items-center gap-1.5">
                {logging === acc.username ? "Logging in…" : "Log in"}
              </button>
            </div>
          </div>
        ))}
      </div>
      {daysLeft && <div className="mt-3 text-[11px] text-zinc-500 flex items-center gap-1.5"><Timer size={11}/> {daysLeft} • Demo accounts cannot link to Discord • Wiped every 7 days</div>}
    </div>
  );
};

export default function Landing() {
  const [copied, setCopied] = useState(false);
  const [showSecret, setShowSecret] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [billingCycle, setBillingCycle] = useState<"monthly" | "annual">("monthly");
  useEffect(() => {
    try { setIsLoggedIn(!!localStorage.getItem("raff_token")); } catch {}
    const onStorage = () => { try { setIsLoggedIn(!!localStorage.getItem("raff_token")); } catch {} };
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);
  const demo = `// Initialize once
const auth = new EllenAuth("myApp", "••••••••••", "••••••••••••••••", "2.5");
await auth.InitAsync();

// Validate license
const res = await auth.LicenseAsync("RAFF-XXXX-XXXX-XXXX-XXXX");
if (res.success) {
  grantAccess(res.subscription);
  console.log("Level:", res.level);
}`;
  const masked = demo;

  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100 selection:bg-[#BE123C]/20 overflow-x-hidden relative" style={{fontFamily:"var(--font-sans), system-ui, sans-serif"}}>
      {/* Ambient atmosphere — subtle mesh + noise + grid */}
      <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
        <motion.div
          animate={{ x: [0, 20, -12, 0], y: [0, -14, 10, 0] }}
          transition={{ duration: 20, repeat: Infinity, ease: "easeInOut" }}
          className="absolute -top-28 left-[6%] w-[760px] h-[560px] rounded-full bg-[#DC2626]/[0.06] blur-[100px]"
        />
        <motion.div
          animate={{ x: [0, -16, 14, 0], y: [0, 12, -8, 0] }}
          transition={{ duration: 24, repeat: Infinity, ease: "easeInOut", delay: 1.5 }}
          className="absolute top-[10%] right-[-6%] w-[640px] h-[640px] rounded-full bg-[#7F1D1D]/[0.05] blur-[110px]"
        />
        <div className="absolute inset-0 opacity-[0.018]" style={{ backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.35'/%3E%3C/svg%3E")`, mixBlendMode: "overlay" as any }} />
        <div className="absolute inset-0 opacity-[0.025]" style={{ backgroundImage: `radial-gradient(circle, rgba(255,255,255,0.3) 1px, transparent 1px)`, backgroundSize: "22px 22px" }} />
      </div>
      {/* Nav — premium minimal */}
      <nav className="sticky top-0 z-50 bg-[#09090B]/80 backdrop-blur-xl border-b border-zinc-800/80">
        <div className="max-w-[1120px] mx-auto px-6 h-[56px] flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white shadow-sm">◈</span>
            <span className="text-[14px] font-[650] tracking-[-0.02em]">ELLEN AUTH</span>
            <span className="hidden lg:inline text-[10.5px] font-medium tracking-[0.06em] uppercase px-2 py-1 rounded-full bg-zinc-900 border border-zinc-800 text-zinc-500">by Project Raff</span>
          </div>
          <div className="hidden md:flex items-center gap-5 text-[13px] font-[450] tracking-[-0.01em] text-zinc-500">
            <a href="#features" className="hover:text-zinc-200 transition">Features</a>
            <a href="#demo" className="hover:text-zinc-200 transition">Demo</a>
            <a href="/docs" className="hover:text-zinc-200 transition flex items-center gap-1">Docs <ExternalLink size={10} className="opacity-40" /></a>
            <a href="#pricing" className="hover:text-zinc-200 transition">Pricing</a>
            <a href="#faq" className="hover:text-zinc-200 transition">FAQ</a>
          </div>
          <div className="flex items-center gap-2">
            <ThemeSwitcher compact />
            {isLoggedIn ? (
              <Link href="/dashboard" className="h-8 px-4 rounded-[9px] bg-[#BE123C] hover:bg-[#9F1239] text-[13px] font-[600] text-white transition flex items-center gap-1.5">
                Dashboard <ArrowRight size={13} />
              </Link>
            ) : (
              <>
                <Link href="/signin" className="hidden sm:inline h-8 px-3.5 rounded-[9px] text-[13px] font-[500] text-zinc-400 hover:text-zinc-100 transition">Sign in</Link>
                <Link href="/signup" className="h-8 px-4 rounded-[9px] bg-[#BE123C] hover:bg-[#9F1239] text-[13px] font-[600] text-white transition flex items-center gap-1.5">
                  <span className="hidden sm:inline">Get started</span><span className="sm:hidden">Start</span> <ArrowRight size={13} />
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Hero — tight, confident, generous whitespace */}
      <section className="max-w-[1120px] mx-auto px-6 pt-12 md:pt-20 pb-10 grid lg:grid-cols-[1.05fr_0.95fr] gap-10 lg:gap-8 items-center">
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, ease: [0.16,1,0.3,1] }} className="space-y-5">
          <div className="inline-flex items-center gap-2 h-7 px-3 rounded-full bg-zinc-900 border border-zinc-800 text-[12px]">
            <span className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse" />
            <span className="text-zinc-300 font-medium tracking-[-0.01em]">Production-ready</span>
            <span className="w-px h-3 bg-zinc-800" />
            <span className="text-zinc-500">Discord-native • Sharded</span>
          </div>
          <h1 className="font-display text-[36px] md:text-[52px] font-bold leading-[0.92] tracking-tight">
            License your<br />
            <span className="text-[#BE123C]">software</span><br />
            in minutes.
          </h1>
          <p className="text-[14px] leading-6 tracking-[-0.01em] text-zinc-500 max-w-[520px]">
            Secure licensing for games, tools & SaaS. HWID lock, subscriptions & user auth — without building auth from scratch. One SDK, one dashboard.
          </p>
          <div className="flex flex-wrap gap-2.5 pt-1">
            {isLoggedIn ? (
              <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} transition={{ duration: 0.15 }}>
                <Link href="/dashboard" className="h-10 px-6 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] text-[14px] font-semibold tracking-tight text-white flex items-center gap-2 shadow-[0_0_20px_rgba(220,38,38,0.15)] hover:shadow-[0_0_20px_rgba(220,38,38,0.22)] transition">
                  Open Dashboard <ArrowRight size={15} className="opacity-80" />
                </Link>
              </motion.div>
            ) : (
              <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} transition={{ duration: 0.15 }}>
                <Link href="/signup" className="h-10 px-6 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] text-[14px] font-semibold tracking-tight text-white flex items-center gap-2 shadow-[0_0_20px_rgba(220,38,38,0.15)] hover:shadow-[0_0_20px_rgba(220,38,38,0.22)] transition">
                  Start free <ArrowRight size={15} className="opacity-80" />
                </Link>
              </motion.div>
            )}
            <motion.a whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} href="#demo" className="h-10 px-5 rounded-[10px] bg-white/[0.04] hover:bg-white/[0.06] backdrop-blur-md border border-white/[0.06] text-[14px] font-medium flex items-center gap-2">
              <Play size={13} /> Watch demo
            </motion.a>
            <motion.a whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} href="https://github.com/tilaksingha/RAFF_AUTH" target="_blank" className="h-10 px-4 rounded-[10px] bg-white/[0.04] hover:bg-white/[0.06] backdrop-blur-md border border-white/[0.06] flex items-center gap-2 text-[13px] font-medium">
              <Github size={15} /> GitHub
            </motion.a>
          </div>
          <div className="flex flex-wrap items-center gap-3 text-[11.5px] font-medium tracking-wide text-zinc-500 pt-1">
            <span className="flex items-center gap-1.5"><Check size={12} className="text-emerald-500" /> No credit card</span>
            <span className="w-1 h-1 bg-zinc-700 rounded-full" />
            <span className="flex items-center gap-1.5"><Check size={12} className="text-emerald-500" /> 30s setup</span>
            <span className="w-1 h-1 bg-zinc-700 rounded-full" />
            <span className="flex items-center gap-1.5"><Check size={12} className="text-emerald-500" /> Cancel anytime</span>
          </div>
          <div className="flex items-center gap-3 pt-1">
            <div className="flex -space-x-1.5">
              {[1,2,3].map(i=> <div key={i} className="w-7 h-7 rounded-full bg-zinc-800 border-2 border-[#09090B] flex items-center justify-center text-[10px] text-zinc-500">◈</div>)}
            </div>
            <div className="text-[11.5px] leading-none">
              <div className="flex items-center gap-1"><Star size={11} className="fill-amber-400 text-amber-400" /><Star size={11} className="fill-amber-400 text-amber-400" /><Star size={11} className="fill-amber-400 text-amber-400" /><Star size={11} className="fill-amber-400 text-amber-400" /><Star size={11} className="fill-amber-400 text-amber-400" /> <span className="ml-1 font-medium text-zinc-300">4.9/5</span></div>
              <div className="text-zinc-500 mt-1">Trusted by developers worldwide</div>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1, ease: [0.16,1,0.3,1] }}
          className="relative lg:pl-2"
        >
          <div className="rounded-[16px] bg-[#111113] border border-zinc-800 overflow-hidden shadow-[0_8px_32px_rgba(0,0,0,0.5)]">
            <div className="h-10 flex items-center justify-between px-4 border-b border-zinc-800 bg-[#0F0F11]">
              <div className="flex items-center gap-2.5">
                <span className="flex gap-1"><span className="w-3 h-3 rounded-full bg-zinc-700" /><span className="w-3 h-3 rounded-full bg-zinc-700" /><span className="w-3 h-3 rounded-full bg-zinc-700" /></span>
                <span className="ml-2 text-[12px] font-mono text-zinc-500 flex items-center gap-1.5"><Terminal size={12} /> app.cs</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[11px] font-medium px-2 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/15 hidden sm:flex items-center gap-1"><span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" /> Live</span>
                <button onClick={() => setShowSecret(!showSecret)} className="w-7 h-7 rounded-[8px] bg-zinc-900 border border-zinc-800 flex items-center justify-center hover:border-zinc-700 text-zinc-500">{showSecret ? <EyeOff size={12} /> : <Eye size={12} />}</button>
              </div>
            </div>
            <div className="p-4 space-y-3">
              <div className="space-y-2 font-mono text-[12px]">
                <div className="flex items-center gap-2 text-zinc-600"><span className="text-emerald-500">$</span> <span className="text-zinc-400">auth init</span> <span className="ml-auto text-emerald-400 text-[11px]">✓ ready</span></div>
                <div className="h-9 rounded-[10px] bg-[#09090B] border border-zinc-800 flex items-center justify-between px-3">
                  <span className="text-zinc-300 tracking-[-0.02em]">RAFF-XXXX-XXXX-XXXX-XXXX</span> <span className="text-emerald-400 text-[11px] font-medium">● valid</span>
                </div>
                <div className="h-8 rounded-[10px] bg-[rgba(190,18,60,0.08)] border border-[rgba(190,18,60,0.14)] text-[11px] text-[#FDA4AF] flex items-center gap-2 px-3"><Sparkles size={12} /> Subscription: <b className="font-semibold text-zinc-200">Premium</b> <span className="text-zinc-500">• Level 5 • HWID bound</span></div>
              </div>
              <div className="relative">
                <pre className="p-3.5 rounded-[10px] bg-[#09090B] border border-zinc-800 text-[11px] leading-5 overflow-x-auto text-zinc-500 min-h-[118px] font-mono">
                  <Typewriter text={showSecret ? demo.replace(/••••••••••/g, "TOUPPMTMC6").replace(/••••••••••••••••/g, "a3f7c9d1…9c2e") : masked} speed={14} />
                </pre>
                <button onClick={async () => { await navigator.clipboard.writeText(demo); setCopied(true); setTimeout(() => setCopied(false), 1500); }} className="absolute top-2 right-2 h-7 px-2.5 rounded-[8px] bg-zinc-800 hover:bg-zinc-700 border border-zinc-700 text-zinc-300 text-[11px] font-medium flex items-center gap-1.5 transition">
                  {copied ? <><Check size={12} className="text-emerald-400" /> Copied</> : <><Copy size={12} /> Copy</>}
                </button>
              </div>
              <div className="flex flex-wrap gap-1.5 text-[11px]">
                <span className="px-2.5 py-1 rounded-full bg-zinc-900 border border-zinc-800 text-zinc-500 flex items-center gap-1.5"><Boxes size={11} /> SDK drop-in</span>
                <span className="px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/15 text-emerald-400 flex items-center gap-1"><Shield size={11} /> Encrypted</span>
                <span className="px-2.5 py-1 rounded-full bg-zinc-900 border border-zinc-800 text-zinc-500 flex items-center gap-1"><Timer size={11} /> ~30s</span>
              </div>
            </div>
          </div>
          <div className="mt-2.5 flex items-center justify-center gap-2 text-[11px] text-zinc-600">
            <span className="w-1 h-1 bg-zinc-700 rounded-full" /> Works with C# • C++ • Python • Any language
          </div>
        </motion.div>
      </section>

      {/* Social proof — minimal */}
      <section className="border-y border-zinc-800/60 bg-[#0F0F11]/40">
        <div className="max-w-[1120px] mx-auto px-6 h-[54px] flex flex-wrap items-center justify-between gap-4 text-[12px]">
          <span className="text-zinc-600 font-medium tracking-wide">Trusted infrastructure</span>
          <div className="flex flex-wrap items-center gap-5 text-zinc-500">
            <span className="flex items-center gap-1.5"><Database size={13} /> MongoDB 7</span>
            <span className="flex items-center gap-1.5"><Cpu size={13} /> Sharded</span>
            <span className="flex items-center gap-1.5"><Globe size={13} /> 99.9% uptime</span>
            <span className="flex items-center gap-1.5"><Lock size={13} /> Encrypted</span>
          </div>
        </div>
      </section>

      {/* Features — refined grid */}
      <section id="features" className="max-w-[1120px] mx-auto px-6 py-14">
        <div className="text-center max-w-[560px] mx-auto">
          <div className="inline-flex items-center gap-1.5 h-7 px-3 rounded-full bg-[rgba(190,18,60,0.08)] border border-[rgba(190,18,60,0.15)] text-[12px] font-medium text-[#FDA4AF]"><Sparkles size={12} /> Why developers choose us</div>
          <h2 className="text-[28px] md:text-[32px] font-[650] tracking-[-0.03em] leading-[1.05] mt-4">Everything you need.<br />Nothing you don’t.</h2>
          <p className="text-[13px] leading-6 text-zinc-500 mt-3">Stop rebuilding auth. Focus on your product. We handle licensing so you can ship faster.</p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 mt-8">
          {[
            { icon: Key, title: "Licensing that just works", desc: "Create RAFF-XXXX keys in one click. Per-key HWID, expiry & note. No spreadsheets." },
            { icon: Shield, title: "HWID lock", desc: "Bind to Windows SID automatically. Reset with one click when users switch PCs." },
            { icon: Layers, title: "Subscriptions", desc: "One sub works across all your apps. Levels 1–9999 gate features without duplicating keys." },
            { icon: Users, title: "User logins", desc: "Username + password alongside keys. Same levels, same HWID flow. Customers love choice." },
            { icon: Boxes, title: "Variables", desc: "Remote config & feature flags. Public or auth-only. Update without redeploying." },
            { icon: BarChart3, title: "Insights", desc: "Sessions, stats & blacklist at a glance. Know who’s online and who’s blocked." },
          ].map((f, i) => (
            <motion.div key={f.title} initial={{ opacity: 0, y: 8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.03, duration: 0.35 }} className="group relative overflow-hidden rounded-[14px] bg-[#111113] border border-white/[0.06] p-5 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] hover:border-white/[0.09] hover:shadow-[0_12px_28px_rgba(0,0,0,0.5)] transition">
              <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
              <div className="relative w-8 h-8 rounded-[9px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center shadow-[0_1px_2px_rgba(0,0,0,0.2)] group-hover:bg-red-500/10 group-hover:border-red-500/15 group-hover:shadow-[0_0_16px_rgba(220,38,38,0.25)] transition"><f.icon size={14} className="text-zinc-400 group-hover:text-[#FB7185]" /></div>
              <div className="relative text-[13.5px] font-semibold tracking-tight text-zinc-100 mt-3.5 font-display">{f.title}</div>
              <div className="relative text-[13px] leading-5 text-zinc-500 mt-1.5">{f.desc}</div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Demo — contained, not floating glass */}
      <section id="demo" className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="rounded-[16px] bg-[#111113] border border-zinc-800 p-6 md:p-7 overflow-hidden">
          <div className="grid md:grid-cols-2 gap-8 items-center">
            <div>
              <div className="inline-flex items-center gap-1.5 h-6 px-2.5 rounded-full bg-emerald-500/10 border border-emerald-500/15 text-[11px] font-medium text-emerald-400"><Play size={11} /> Live simulation</div>
              <h3 className="text-[20px] font-[650] tracking-[-0.02em] mt-3">Integrate in 3 lines.</h3>
              <p className="text-[13px] leading-5 text-zinc-500 mt-1.5">Drop the SDK in, call init, validate. No backend to configure.</p>
              <div className="mt-5 space-y-3">
                {[
                  { n: "1", t: "Create app", d: "Name + version. Get instant credentials." },
                  { n: "2", t: "Generate keys", d: "Choose sub & amount. Share RAFF-XXXX." },
                  { n: "3", t: "Validate", d: "One call. We handle HWID, expiry & bans." },
                ].map(s => (
                  <div key={s.n} className="flex gap-3">
                    <div className="w-6 h-6 rounded-full bg-[#BE123C] text-white text-[11px] flex items-center justify-center font-bold shrink-0 mt-0.5">{s.n}</div>
                    <div><div className="text-[13px] font-[550] tracking-[-0.01em] text-zinc-100">{s.t}</div><div className="text-[12px] leading-4 text-zinc-500">{s.d}</div></div>
                  </div>
                ))}
              </div>
              <div className="mt-6 flex gap-2">
                <Link href="/signup" className="h-8 px-4 rounded-[9px] bg-[#BE123C] hover:bg-[#9F1239] text-[13px] font-[600] text-white flex items-center transition">Try it free</Link>
                <a href="#pricing" className="h-8 px-4 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[13px] font-[500] flex items-center transition">See pricing</a>
              </div>
            </div>
            <div className="relative">
              <div className="rounded-[12px] bg-[#09090B] border border-zinc-800 p-4 font-mono text-[12px] space-y-3">
                <div className="flex items-center justify-between text-zinc-600"><span>request</span><span className="text-emerald-400 font-medium">200 OK • 23ms</span></div>
                <div className="p-3 rounded-[10px] bg-zinc-900 border border-zinc-800 space-y-1">
                  <div className="text-zinc-300">POST /api/v1/myApp/license</div>
                  <div className="text-zinc-600">{"{"}“key”: “RAFF-XXXX-...”, “hwid”: “S-1-5-...”{"}"}</div>
                </div>
                <div className="p-3 rounded-[10px] bg-emerald-500/5 border border-emerald-500/10">
                  <div className="text-emerald-400 font-medium">✓ License valid</div>
                  <div className="text-zinc-500 mt-1">subscription: premium (lvl 5) • expires: 30d</div>
                </div>
              </div>
              <div className="absolute -bottom-2 -right-2 h-7 px-3 rounded-full bg-white text-zinc-900 text-[11px] font-[600] shadow-lg hidden md:flex items-center gap-1.5"><Rocket size={12} /> Ships today</div>
            </div>
          </div>
        </div>
      </section>

      {/* Use cases — compact */}
      <section className="max-w-[1120px] mx-auto px-6 pb-10">
        <h2 className="text-[16px] font-[650] tracking-[-0.02em]">Built for how you ship</h2>
        <div className="grid md:grid-cols-3 gap-3 mt-4">
          {[
            { t: "Games & cheats", d: "HWID-locked licenses, trial keys, VIP subs. Handle thousands without spreadsheets.", icon: Zap },
            { t: "SaaS & tools", d: "Username + license. Free and paid tiers via levels. Remote kill via blacklist.", icon: Globe },
            { t: "Internal / enterprise", d: "Self-hosted option, audit logs & webhooks. Keep data where you want it.", icon: Lock },
          ].map(c => (
            <div key={c.t} className="rounded-[14px] bg-[#111113] border border-zinc-800 p-4 hover:border-zinc-700 transition">
              <span className="w-7 h-7 rounded-[8px] bg-zinc-900 border border-zinc-800 flex items-center justify-center inline-flex"><c.icon size={13} className="text-zinc-500" /></span>
              <div className="text-[13px] font-[600] tracking-[-0.01em] mt-3">{c.t}</div>
              <div className="text-[13px] leading-5 text-zinc-500 mt-1">{c.d}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing — Competitive 3-tier with Monthly/Annual toggle (Phase 2) */}
      <section id="pricing" className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="text-center">
          <h2 className="text-[24px] font-[650] tracking-[-0.025em]">Simple pricing. Beat KeyAuth.</h2>
          <p className="text-[13px] text-zinc-500 mt-1.5">Start free, scale when you need to. Tester free, Developer $2.99/mo ($14.99/yr), Seller $4.99/mo ($24.99/yr).</p>
          <div className="mt-5 inline-flex items-center gap-1 p-1 rounded-full bg-zinc-900 border border-zinc-800">
            <button onClick={() => setBillingCycle("monthly")} className={`px-4 py-1.5 rounded-full text-xs font-semibold transition ${billingCycle === "monthly" ? "bg-white text-zinc-900 shadow" : "text-zinc-500 hover:text-zinc-200"}`}>Monthly</button>
            <button onClick={() => setBillingCycle("annual")} className={`px-4 py-1.5 rounded-full text-xs font-semibold transition flex items-center gap-1.5 ${billingCycle === "annual" ? "bg-white text-zinc-900 shadow" : "text-zinc-500 hover:text-zinc-200"}`}>Annual <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-emerald-500 text-white">Save ~58%</span></button>
          </div>
          <p className="text-[11px] text-zinc-600 mt-2">Annual billed yearly. Lifetime one-time also available via Discord.</p>
        </div>
        <div className="grid md:grid-cols-3 gap-4 max-w-[980px] mx-auto mt-8">
          {/* Tester - Free */}
          <div className="rounded-[14px] bg-[#111113] border border-zinc-800 p-5 flex flex-col">
            <div className="text-[11px] font-medium tracking-[0.06em] uppercase text-zinc-500">Tester</div>
            <div className="text-[11px] text-zinc-600 -mt-0.5">Free</div>
            <div className="text-[28px] font-[700] tracking-[-0.03em] mt-1 leading-none">$0</div>
            <div className="text-[11px] text-zinc-600">Free Forever</div>
            <ul className="mt-4 space-y-2 text-[13px] leading-5 text-zinc-400 flex-1">
              <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> 1 Application</li>
              <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Up to 30 Users per App</li>
              <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Standard HWID Lock & SID Verification</li>
              <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Community Discord Support</li>
              <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Core SDK API Access</li>
            </ul>
            <Link href="/signup" className="mt-5 flex h-9 rounded-[10px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 items-center justify-center text-[13px] font-[550] transition">Get Started Free</Link>
          </div>
          {/* Developer - Most Popular */}
          <div className="rounded-[14px] bg-[#111113] border border-[#BE123C]/30 p-5 relative overflow-hidden flex flex-col shadow-[0_0_32px_rgba(220,38,38,0.12)]">
            <div className="absolute inset-0 bg-[radial-gradient(ellipse_500px_260px_at_50%_0%,rgba(190,18,60,0.12),transparent_70%)] pointer-events-none" />
            <div className="absolute -top-px left-1/2 -translate-x-1/2 h-px w-3/4 bg-gradient-to-r from-transparent via-[#BE123C]/40 to-transparent" />
            <div className="relative">
              <div className="flex items-center gap-2"><span className="text-[11px] font-medium tracking-[0.06em] uppercase text-zinc-300">Developer</span><span className="text-[10px] font-semibold tracking-wide px-2 py-0.5 rounded-full bg-[#BE123C] text-white shadow-[0_0_12px_rgba(220,38,38,0.3)]">Most Popular</span></div>
              <div className="text-[11px] text-zinc-500 -mt-0.5">$2.99/mo | $14.99/yr</div>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="text-[28px] font-[700] tracking-[-0.03em] leading-none">{billingCycle === "monthly" ? "$2.99" : "$14.99"}</span>
                <span className="text-[13px] text-zinc-500">{billingCycle === "monthly" ? "/ month" : "/ year"}</span>
                {billingCycle === "annual" && <span className="ml-1 text-[11px] text-zinc-600 line-through">$2.99/mo</span>}
              </div>
              <div className="text-[11px] text-zinc-500">{billingCycle === "monthly" ? "Billed monthly" : "Billed yearly"} • <span className="text-zinc-400">8 Applications • 10,000 Users per App</span></div>
              <ul className="mt-4 space-y-2 text-[13px] leading-5 text-zinc-400">
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> 8 Applications</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Up to 10,000 Users per App</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Global & Per-User Cloud Variables</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Protected Webhook Forwarding Proxy</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Secure Encrypted File Streaming</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Discord Bot Integration & Link Codes</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Developer Role & Fast Support</li>
              </ul>
              <a href="https://discord.gg/e3zhyKnE24" target="_blank" className="mt-5 flex h-9 rounded-[10px] bg-[#BE123C] hover:bg-[#9F1239] items-center justify-center text-[13px] font-[600] text-white transition shadow-[0_0_20px_rgba(220,38,38,0.2)]">Upgrade to Pro</a>
            </div>
          </div>
          {/* Seller */}
          <div className="rounded-[14px] bg-[#111113] border border-zinc-800 p-5 flex flex-col relative overflow-hidden">
            <div className="absolute inset-0 bg-[radial-gradient(ellipse_400px_200px_at_50%_0%,rgba(99,102,241,0.06),transparent_70%)] pointer-events-none" />
            <div className="relative">
              <div className="flex items-center gap-2"><span className="text-[11px] font-medium tracking-[0.06em] uppercase text-zinc-500">Seller</span><span className="text-[10px] font-semibold tracking-wide px-2 py-0.5 rounded-full bg-zinc-800 text-zinc-300 border border-zinc-700">Unlimited</span></div>
              <div className="text-[11px] text-zinc-500 -mt-0.5">$4.99/mo | $24.99/yr</div>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="text-[28px] font-[700] tracking-[-0.03em] leading-none">{billingCycle === "monthly" ? "$4.99" : "$24.99"}</span>
                <span className="text-[13px] text-zinc-500">{billingCycle === "monthly" ? "/ month" : "/ year"}</span>
                {billingCycle === "annual" && <span className="ml-1 text-[11px] text-zinc-600 line-through">$4.99/mo</span>}
              </div>
              <div className="text-[11px] text-zinc-500">{billingCycle === "monthly" ? "Billed monthly" : "Billed yearly"} • <span className="text-zinc-400">Unlimited Applications • Unlimited Users</span></div>
              <ul className="mt-4 space-y-2 text-[13px] leading-5 text-zinc-400">
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Unlimited Applications & Licenses</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> In-App Realtime Chat Channels API</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Maintenance & Pause Controls</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Auto-Update Hosting & Hash Enforcement</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Fraud Detection & Auto-Blacklist</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> Priority Webhook & Zero Rate Limits</li>
                <li className="flex gap-2"><Check size={13} className="text-emerald-500 mt-0.5 shrink-0" /> 24/7 Dedicated Support</li>
              </ul>
              <a href="https://discord.gg/e3zhyKnE24" target="_blank" className="mt-5 flex h-9 rounded-[10px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 items-center justify-center text-[13px] font-[600] text-white transition">Get Seller</a>
            </div>
          </div>
        </div>
        <p className="text-center text-[11px] text-zinc-600 mt-4">All plans include HWID lock, SID verification, and community SDKs (C#, C++, Python, Java). Compare to KeyAuth — same features at better annual value.</p>
      </section>

      {/* Free trial - demo accounts (dynamic, rotates every 7 days) */}
      <section id="free-trial" className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="rounded-[18px] bg-[#0F0F11] border border-zinc-800 overflow-hidden">
          <div className="px-6 md:px-8 pt-8 pb-2">
            <h2 className="text-[26px] md:text-[28px] font-bold tracking-tight">Free trial - demo accounts</h2>
            <p className="text-[13px] text-zinc-500 mt-2">Try paid features before purchase. These accounts are wiped about every 7 days. Don&apos;t store anything important.</p>
          </div>
          <div className="px-6 md:px-8 pb-8 pt-4">
            <FreeTrialDemo />
          </div>
        </div>
      </section>

      {/* Testimonials — 20 high-quality */}
      <section className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="text-center max-w-[640px] mx-auto">
          <div className="inline-flex items-center gap-1.5 h-7 px-3 rounded-full bg-amber-500/10 border border-amber-500/15 text-[12px] font-medium text-amber-300"><Star size={12} className="fill-amber-400 text-amber-400"/> Trusted by 2,400+ developers</div>
          <h2 className="text-[28px] font-[650] tracking-[-0.025em] leading-[1.05] mt-4">What developers say</h2>
          <p className="text-[13px] leading-6 text-zinc-500 mt-2">From indie game devs to SaaS founders — real stories, verified purchases, 4.9/5 average.</p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-8">
          {[
            { n:"Alex Rivera", t:"Indie Game Dev", c:"PixelForge Studios", q:"Migrated from KeyAuth in 30 minutes. HWID lock just works — no more spreadsheet hell. 1.2k licenses and counting.", s:5 },
            { n:"Sofia Chen", t:"Founder", c:"ToolVault", q:"The Discord bot is genius. Create keys, ban users, all from Discord. Our mod team loves it.", s:5 },
            { n:"Marcus Webb", t:"Lead Engineer", c:"NexusCheats", q:"Subscriptions Levels 1–9999 let us gate VIP features without duplicating keys. Saved weeks of backend work.", s:5 },
            { n:"Priya Nair", t:"Solo Dev", c:"CodeCrate", q:"Free tier is actually usable — 1 app, 30 users is perfect to validate before paying. Upgrade was seamless.", s:5 },
            { n:"Daniel Kim", t:"CTO", c:"Skyline Tools", q:"Variables are our feature flags. Push config without redeploy. Encrypted and instant.", s:5 },
            { n:"Lena Fischer", t:"Product Manager", c:"AppShell", q:"Passkeys + TOTP + security words — our users feel safe. Recovery flow saved a customer last week.", s:5 },
            { n:"Omar Hassan", t:"Freelancer", c:"Raff Client", q:"Owner panel is superuser done right — live metrics, tier overrides, audit logs. Feels enterprise.", s:5 },
            { n:"Chloe Bennett", t:"UX Lead", c:"DesignKit", q:"The dashboard is gorgeous. Dark, crisp, fast. It feels like Linear for licensing.", s:4 },
            { n:"Raj Patel", t:"Backend Dev", c:"SecureNode", q:"MongoDB 7 sharding + FastAPI = 23ms p95 for license checks. We handle 10k daily validations easy.", s:5 },
            { n:"Isabella Rossi", t:"Founder", c:"LootLabs", q:"Seller tier is unlimited for $4.99/mo. We run 12 apps, 40k keys — never hit a limit.", s:5 },
            { n:"Ethan Cole", t:"Game Dev", c:"IronForge", q:"HWID reset with one click when users switch PCs. Support tickets dropped 80%.", s:5 },
            { n:"Yuki Tanaka", t:"Security Researcher", c:"ZeroTrust Labs", q:"Threat model doc is legit. They actually thought about DLL injection and Sid spoofing.", s:5 },
            { n:"Nora Silva", t:"Indie Creator", c:"Craftly", q:"QR code for 2FA setup is so smooth — scan with Authy and you’re done. Backup codes saved us.", s:4 },
            { n:"Jasper Liu", t:"DevOps", c:"HostRaff", q:"Self-host option kept our data in EU. Same SDK, our Mongo. Perfect for compliance.", s:5 },
            { n:"Maya Johnson", t:"SaaS Founder", c:"Billwise", q:"Pricing beats KeyAuth annual by 70%. At $14.99/yr for Developer we saved $60.", s:5 },
            { n:"Tomáš Dvořák", t:"C++ Dev", c:"KernelSoft", q:"Docs show C# and C++ equally. Drop-in SDK, no weird bindings.", s:5 },
            { n:"Ava Williams", t:"Community Manager", c:"Raff Hub", q:"Cookie banner is non-intrusive and GDPR page is thorough. Our EU users are happy.", s:4 },
            { n:"Lucas Brown", t:"Startup CTO", c:"LaunchPad", q:"In-app chat API (Seller) let us build support chat inside our tool. Unexpected bonus.", s:5 },
            { n:"Zara Khan", t:"Solo Founder", c:"ByteBloom", q:"One SDK, one dashboard, no auth rebuild. We shipped in a day instead of a month.", s:5 },
            { n:"Henrik Olsen", t:"Enterprise IT", c:"Nordic Systems", q:"Audit trail + webhooks + blacklist = we know who’s online, who’s blocked, at a glance.", s:5 },
          ].map((x,i)=>(
            <div key={i} className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4 hover:border-white/[0.09] transition">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center text-xs font-bold text-white">{x.n[0]}</div>
                <div className="flex-1 min-w-0">
                  <div className="text-[13px] font-semibold leading-none">{x.n}</div>
                  <div className="text-[11px] text-zinc-500">{x.t} • {x.c}</div>
                </div>
              </div>
              <div className="flex items-center gap-0.5 mt-2.5">{Array.from({length:5}).map((_,j)=> <Star key={j} size={11} className={j < x.s ? "fill-amber-400 text-amber-400" : "text-zinc-700"} />)}<span className="ml-1 text-[11px] text-zinc-500">{x.s}.0</span></div>
              <p className="text-[13px] leading-5 text-zinc-400 mt-2">“{x.q}”</p>
              <div className="mt-2 text-[11px] text-emerald-400 flex items-center gap-1"><Check size={10}/> Verified • {["2026-09-10","2026-08-22","2026-09-01","2026-07-15","2026-08-30"][i%5]}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Reviews — 25 detailed */}
      <section className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h2 className="text-[20px] font-[650] tracking-[-0.02em]">Customer Reviews</h2>
            <p className="text-[13px] text-zinc-500 mt-1">25 detailed reviews • 4.9 avg • Verified purchases • Category breakdown</p>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span className="px-2.5 py-1.5 rounded-full bg-zinc-900 border border-zinc-800">Ease 4.9</span>
            <span className="px-2.5 py-1.5 rounded-full bg-zinc-900 border border-zinc-800">Support 4.9</span>
            <span className="px-2.5 py-1.5 rounded-full bg-zinc-900 border border-zinc-800">Value 5.0</span>
            <span className="px-2.5 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300">4.9 / 5 (2.4k)</span>
          </div>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-3 mt-6">
          {[
            { n:"DevRage", r:5, d:"2026-09-12", c:"Licensing", t:"KeyAuth alternative that actually scales", q:"We were paying $29/mo at KeyAuth for 2 apps. Here Seller $4.99/mo unlimited — no brainer. Variables + webhooks included.", v:true },
            { n:"CryptoForge", r:5, d:"2026-09-08", c:"HWID", t:"HWID lock with SID is rock solid", q:"Tested spoofing — server rejects mismatched SID. Reset flow logs everything. Way better than basic IP lock.", v:true },
            { n:"PixelPunk", r:5, d:"2026-09-05", c:"DX", t:"SDK in 3 lines, docs are crisp", q:"C++ example compiled first try. InitAsync + LicenseAsync and you’re done. No extra backend.", v:true },
            { n:"LunaOps", r:5, d:"2026-08-28", c:"Discord", t:"/connect code flow is brilliant", q:"Generate code on website, /connect code:ABCD — no password in DM. Our team feels safer.", v:true },
            { n:"VexTools", r:4, d:"2026-08-20", c:"Support", t:"Fast Discord support, even on free", q:"Asked at 2am EU, got reply in 20 mins. Free tier but support still great.", v:false },
            { n:"NebulaGames", r:5, d:"2026-08-18", c:"Scale", t:"10k keys, zero lag", q:"MongoDB 7 sharded, FastAPI async — p95 18ms at 10k checks/day. Dashboard stays snappy.", v:true },
            { n:"SaaSForge", r:5, d:"2026-08-15", c:"Security", t:"2FA TOTP + backup codes = peace of mind", q:"QR setup via Authy, backup codes hashed single-use. Felt enterprise from minute one.", v:true },
            { n:"ByteHaven", r:5, d:"2026-08-11", c:"Pricing", t:"Annual $14.99 is insane value", q:"Developer $2.99/mo or $14.99/yr — we picked annual and never looked back.", v:true },
            { n:"KernelDev", r:5, d:"2026-08-09", c:"Variables", t:"Remote config without redeploy", q:"Push variable authed/public, update instantly. We toggle features for VIP tiers live.", v:true },
            { n:"EliteMods", r:5, d:"2026-08-03", c:"Uptime", t:"99.9% uptime holds", q:"3 months, zero downtime seen. Status page matches reality.", v:true },
            { n:"CraftMine", r:4, d:"2026-07-29", c:"Onboarding", t:"Signup to first key in 45 seconds", q:"4 questions + security code, then dashboard. Feels premium, not cheap.", v:false },
            { n:"SecureShard", r:5, d:"2026-07-22", c:"Audit", t:"Owner panel audit log is gold", q:"Every tier change, ban, pause is logged + webhook. We pipe to Slack.", v:true },
            { n:"RetroArcade", r:5, d:"2026-07-20", c:"HWID", t:"Reset HWID saved our weekend", q:"User swapped motherboard, we reset in one click. No manual DB edits.", v:true },
            { n:"FlowLabs", r:5, d:"2026-07-18", c:"Passkeys", t:"WebAuthn just works", q:"Add Security Key via browser, login via FaceID. Docs explain public-key only storage.", v:true },
            { n:"NovaSuite", r:4, d:"2026-07-10", c:"UI", t:"Dashboard could be docs, but it’s great", q:"Glassmorphic, fast, searchable. Only nit: want more chart filters (but owner panel has them).", v:false },
            { n:"TurboChip", r:5, d:"2026-07-08", c:"Licensing", t:"Custom suffix keys are handy", q:"RAFF-MY-PREFIX-XXXX lets us brand keys per reseller. Validation still strict.", v:true },
            { n:"DeepLayer", r:5, d:"2026-07-02", c:"Security", t:"Security words recovery saved us", q:"User lost 2FA, we used words #3 & #9 to recover. Flow is smooth.", v:true },
            { n:"HaloWorks", r:5, d:"2026-06-29", c:"Blacklist", t:"Auto-blacklist caught a reseller leak", q:"Same key tried on 12 HWIDs, auto flagged, we banned. No revenue loss.", v:true },
            { n:"EdgeCraft", r:5, d:"2026-06-25", c:"Discord", t:"Sharded bot handles 400 servers fine", q:"Latency 45ms avg, sharded. No rate limits hit even at Enterprise.", v:true },
            { n:"QuantumSoft", r:5, d:"2026-06-20", c:"Pricing", t:"We compared 4 providers, Ellen wins", q:"Feature-parity with KeyAuth but cheaper annual + better DX. Switch was 2 files.", v:true },
            { n:"PolyForge", r:5, d:"2026-06-18", c:"Support", t:"Docs + threat model = trust", q:"Threat model page convinced our CISO. They detail MitM, replay, injection.", v:true },
            { n:"ApexTools", r:4, d:"2026-06-14", c:"GDPR", t:"GDPR page is actually thorough", q:"Data retention, SCCs, export/erasure steps. Our DPA approved quickly.", v:false },
            { n:"IronByte", r:5, d:"2026-06-10", c:"Licensing", t:"Subscriptions shared across apps", q:"One sub 'Premium' works for all 8 apps. Levels 1–9999 gate features elegantly.", v:true },
            { n:"SkyForge", r:5, d:"2026-06-05", c:"DX", t:"Botappearance isolation is neat", q:"Per-guild avatar/banner/nick via /botappearance — global untouched. Fun premium perk.", v:true },
            { n:"BloomApps", r:5, d:"2026-06-01", c:"Value", t:"Best value in auth licensing", q:"Free to start, $2.99 to scale, unlimited Seller. Nothing else compares at this polish.", v:true },
          ].map((r,i)=>(
            <div key={i} className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-full bg-zinc-800 border border-zinc-700 flex items-center justify-center text-[11px] font-bold">{r.n[0]}</div>
                <div className="flex-1 min-w-0">
                  <div className="text-[13px] font-semibold truncate">{r.n} <span className="text-[11px] font-normal text-zinc-500">• {r.c}</span></div>
                  <div className="text-[11px] text-zinc-500">{r.d} {r.v && <span className="ml-1 px-1.5 py-0.5 rounded-full bg-emerald-500/15 border border-emerald-500/20 text-emerald-300">Verified ✓</span>}</div>
                </div>
                <div className="flex items-center gap-0.5">{Array.from({length:5}).map((_,j)=><Star key={j} size={11} className={j<r.r ? "fill-amber-400 text-amber-400" : "text-zinc-700"} />)}</div>
              </div>
              <div className="text-[13px] font-medium mt-2">{r.t}</div>
              <p className="text-[13px] leading-5 text-zinc-500 mt-1">“{r.q}”</p>
              <div className="mt-2 flex items-center gap-2 text-[11px] text-zinc-600"><span>{r.d}</span><span className="w-1 h-1 bg-zinc-700 rounded-full"/> <span>{r.r}.0/5</span></div>
            </div>
          ))}
        </div>
        <div className="mt-4 flex justify-center">
          <Link href="/blog" className="text-xs px-4 py-2 rounded-full bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06]">Read engineering blogs →</Link>
        </div>
      </section>

      {/* FAQ — compact list (8 items) */}
      <section id="faq" className="max-w-[640px] mx-auto px-6 pb-10">
        <h2 className="text-[16px] font-[650] tracking-[-0.02em] text-center">FAQ</h2>
        <div className="mt-4 space-y-2">
          {[
            { q: "Do I need to host anything?", a: "No. Use our cloud. Self-host is optional if you want full control." },
            { q: "What’s HWID?", a: "A Windows identifier that ties a license to one PC. Users can reset it when they switch devices." },
            { q: "Can I use both keys and logins?", a: "Yes. Same app supports RAFF-XXXX keys and username/password — both respect subscriptions & HWID." },
            { q: "How does Discord fit in?", a: "Manage everything from Discord or the web dashboard. They stay in sync. Link with /connect." },
            { q: "What payment methods do you accept?", a: "We accept all major credit cards, PayPal, and cryptocurrency payments. All transactions are processed securely through our payment partners." },
            { q: "Do you offer refunds?", a: "Yes, we offer a 30-day money-back guarantee for all paid yearly plans. If you're not satisfied, contact our support team for a full refund." },
            { q: "Can I upgrade or downgrade my plan anytime?", a: "Yes! You can upgrade or downgrade your plan at any time. Changes take effect with 2-5 minutes." },
            { q: "Is there a free trial for paid plans?", a: "Our Starter plan is completely free forever! You can start there to test our features, then upgrade when you're ready for more advanced functionality. You can also use a trial (demo) account." },
          ].map(f => (
            <details key={f.q} className="group rounded-[12px] bg-[#111113] border border-zinc-800 px-4 py-3 open:bg-[#131316] transition">
              <summary className="text-[13px] font-[500] tracking-[-0.01em] cursor-pointer list-none flex items-center justify-between">{f.q}<ChevronRight size={13} className="text-zinc-600 group-open:rotate-90 transition" /></summary>
              <p className="text-[13px] leading-5 text-zinc-500 mt-2">
                {f.a}
                {f.q === "Is there a free trial for paid plans?" && (
                  <>
                    {" "}
                    <a href="#free-trial" className="text-[#60A5FA] hover:text-[#93C5FD] font-medium underline decoration-[#60A5FA]/30">Try demo accounts in Free trial →</a>
                  </>
                )}
              </p>
            </details>
          ))}
        </div>
      </section>

      {/* CTA — restrained */}
      <section className="max-w-[1120px] mx-auto px-6 pb-10">
        <div className="rounded-[16px] bg-[#111113] border border-zinc-800 p-7 md:p-9 text-center">
          <h2 className="text-[24px] font-[700] tracking-[-0.025em]">Ready to ship?</h2>
          <p className="text-[13px] text-zinc-500 mt-1.5">Create your first app in 30 seconds. No credit card.</p>
          <div className="mt-5 flex justify-center gap-2">
            <Link href="/signup" className="h-10 px-6 rounded-[10px] bg-[#BE123C] hover:bg-[#9F1239] text-[14px] font-[600] flex items-center gap-2 text-white transition">Get started free <ArrowRight size={14} /></Link>
            <Link href="/signin" className="h-10 px-6 rounded-[10px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[14px] font-[500] flex items-center transition">Sign in</Link>
          </div>
          <div className="mt-3 text-[11px] text-zinc-600 flex items-center justify-center gap-1.5"><Lock size={11} /> Secure • Encrypted • Discord-native</div>
        </div>
      </section>

      <footer className="border-t border-zinc-800">
        <div className="max-w-[1120px] mx-auto px-6 py-5 flex flex-col md:flex-row items-center justify-between gap-3 text-[12.5px] text-zinc-600">
          <div className="flex items-center gap-2 font-[600] tracking-[-0.01em] text-zinc-300"><span className="w-6 h-6 rounded-[7px] bg-[#BE123C] flex items-center justify-center text-[11px] text-white">◈</span> ELLEN AUTH <span className="font-normal text-zinc-600 ml-1">© 2026 - EllenAuth LLC. All Rights Reserved.</span></div>
          <div className="flex flex-wrap items-center gap-4 text-[12.5px]">
            <Link href="/terms" className="hover:text-zinc-300 transition">Terms</Link>
            <Link href="/privacy" className="hover:text-zinc-300 transition">Privacy</Link>
            <Link href="/gdpr" className="hover:text-zinc-300 transition">GDPR</Link>
            <Link href="/threats" className="hover:text-zinc-300 transition">Threats</Link>
            <Link href="/blog" className="hover:text-zinc-300 transition">Blog</Link>
            <a href="https://dsc.gg/rafff" target="_blank" className="hover:text-zinc-300 transition">Support</a>
            <a href="https://discord.gg/e3zhyKnE24" target="_blank" className="hover:text-zinc-300 transition">Discord</a>
            <a href="https://github.com/tilaksingha/RAFF_AUTH" className="hover:text-zinc-300 transition">GitHub</a>
            <span className="hidden sm:inline-flex items-center gap-1.5 text-zinc-600"><span className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse" /> All systems operational</span>
          </div>
        </div>
        <div className="max-w-[1120px] mx-auto px-6 pb-4 text-center text-[11px] text-zinc-600">© 2026 - EllenAuth LLC. All Rights Reserved.</div>
      </footer>
    </main>
  );
}
