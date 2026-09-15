"use client";
import { useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { BookOpen, Search, Shield, Key, Users, Layers, Terminal, Copy, Check, ChevronRight, ExternalLink, Zap, Lock, Globe, Timer, Boxes, Rocket, Github, MessageCircle, Code2, Settings, Ban, Activity, Server, Database, Sparkles, ArrowRight, Play, Hash, Crown } from "lucide-react";

const sections = [
  { id: "getting-started", label: "Getting Started", items: [
    { id: "introduction", label: "Introduction", active: true },
  ]},
  { id: "overview", label: "Overview", items: [
    { id: "security", label: "Security Practices" },
    { id: "sdk", label: "Premade Examples - SDKs" },
    { id: "qna", label: "QnA" },
    { id: "ratelimit", label: "Rate Limiting" },
  ]},
  { id: "dashboard", label: "Dashboard", items: [
    { id: "manage-apps", label: "Manage Applications" },
    { id: "app", label: "App" },
    { id: "seller", label: "Seller" },
    { id: "settings", label: "Settings" },
  ]},
  { id: "api", label: "API", items: [
    { id: "seller-api", label: "Seller API" },
    { id: "customer-api", label: "Customer API" },
    { id: "custom-domain", label: "Custom Domain Setup" },
  ]},
  { id: "bot", label: "Discord Bot", items: [
    { id: "connect", label: "/connect & /disconnect" },
    { id: "app-commands", label: "App Commands" },
    { id: "key-commands", label: "Key Commands" },
    { id: "user-commands", label: "User Commands" },
    { id: "admin-access", label: "/admin-access (Owner)" },
  ]},
];

const codeExample = `// 1) Initialize — use your dashboard credentials
var auth = new EllenAuth(
    name: "myApp",
    ownerId: "TOUPPMTMC6",
    secret: "a3f7c9d1...9c2e (64 hex)",
    version: "1.0"
);
await auth.InitAsync();

// 2) Validate license (RAFF-XXXX)
var res = await auth.LicenseAsync("RAFF-XXXX-XXXX-XXXX-XXXX");
if (!res.Success) {
    Console.WriteLine(res.Message); // expired / banned / hwid mismatch
    return;
}
if (res.Level < 5) {
    Console.WriteLine("Premium required");
    return;
}
grantAccess(res.Subscription, res.Level, res.Expiry);

// 3) Optional: fetch remote var
var announcement = await auth.VarAsync("announcement");
Console.WriteLine(announcement);
`;

const pythonExample = `from ellen_auth import EllenAuth

auth = EllenAuth("myApp", "TOUPPMTMC6", "a3f7...9c2e", "1.0")
await auth.init_async()

res = await auth.license_async("RAFF-XXXX-XXXX-XXXX-XXXX")
if res["success"]:
    print(f"Level {res['level']} sub {res['subscription']}")
    # grant access
else:
    print(res["message"])
`;

export default function DocsPage() {
  const [search, setSearch] = useState("");
  const [copied, setCopied] = useState<string | null>(null);
  const [lang, setLang] = useState<"csharp" | "python" | "cpp">("csharp");

  const copy = async (txt: string, id: string) => {
    try { await navigator.clipboard.writeText(txt); setCopied(id); setTimeout(() => setCopied(null), 1500); } catch {}
  };

  return (
    <div className="min-h-screen bg-[#050508] text-white selection:bg-brand/30" style={{ fontFamily: "var(--font-outfit), var(--font-inter), system-ui, sans-serif" }}>
      {/* Top nav — docs style */}
      <header className="sticky top-0 z-40 backdrop-blur-xl bg-black/40 border-b border-white/[0.06]">
        <div className="max-w-[1440px] mx-auto px-6 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <Link href="/" className="flex items-center gap-2.5 font-bold text-sm">
              <span className="w-7 h-7 rounded-lg bg-gradient-to-br from-brand to-[#7f0f28] flex items-center justify-center text-xs shadow-md">◈</span>
              <span className="tracking-tight">ELLEN AUTH</span>
              <span className="hidden sm:inline text-[11px] font-medium px-2 py-0.5 rounded-full bg-white/[0.06] border border-white/10 text-white/50">by Project Raff</span>
            </Link>
            <a href="https://yourdomain.com" target="_blank" className="hidden md:flex items-center gap-1 text-xs text-white/40 hover:text-white/80 transition">
              Visit Our Website <ExternalLink size={10} />
            </a>
          </div>
          <div className="hidden lg:flex items-center gap-2 text-xs text-white/50">
            <a href="https://github.com/tilaksingha/RAFF_AUTH" target="_blank" className="p-2 rounded-lg hover:bg-white/5 border border-transparent hover:border-white/5"><Github size={16} /></a>
            <a href="https://discord.gg/e3zhyKnE24" target="_blank" className="p-2 rounded-lg hover:bg-white/5"><MessageCircle size={16} /></a>
          </div>
          <Link href="/dashboard" className="px-4 py-1.5 rounded-full bg-gradient-to-r from-brand to-[#7f0f28] text-xs font-semibold hover:brightness-110 shadow-md">Dashboard →</Link>
        </div>
      </header>

      <div className="max-w-[1440px] mx-auto flex">
        {/* Left sidebar */}
        <aside className="hidden lg:block w-[280px] shrink-0 sticky top-[57px] h-[calc(100vh-57px)] overflow-y-auto border-r border-white/[0.06] p-4 space-y-4 bg-[#07070a]/50 backdrop-blur">
          <div className="relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search" className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm placeholder:text-white/25 outline-none focus:border-brand/30 focus:bg-white/[0.06] transition" />
            <span className="absolute right-2 top-1/2 -translate-y-1/2 text-[11px] px-1.5 py-0.5 rounded bg-white/5 border border-white/10 text-white/30 hidden xl:block">Ctrl+K</span>
          </div>

          <nav className="space-y-5 pt-2">
            {sections.map(g => (
              <div key={g.id}>
                <div className="px-2 py-1 text-xs font-semibold tracking-wide text-white/45 uppercase flex items-center justify-between">
                  {g.label} <ChevronRight size={12} className="opacity-30" />
                </div>
                <div className="mt-1 space-y-0.5">
                  {g.items.filter(i => !search || i.label.toLowerCase().includes(search.toLowerCase())).map((item: any) => (
                    <a
                      key={item.id}
                      href={`#${item.id}`}
                      className={`flex items-center gap-2 px-2.5 py-1.5 rounded-lg text-sm transition ${item.active ? "bg-brand/15 text-white border border-brand/20 font-medium" : "text-white/50 hover:text-white hover:bg-white/[0.04]"}`}
                    >
                      {item.label === "Introduction" && <BookOpen size={14} className={item.active ? "text-brand-light" : "opacity-40"} />}
                      {item.label === "Security Practices" && <Shield size={14} className="opacity-40" />}
                      {item.label.includes("SDKs") && <Code2 size={14} className="opacity-40" />}
                      {item.label === "QnA" && <span className="text-xs opacity-40">?</span>}
                      {item.label === "Rate Limiting" && <Timer size={14} className="opacity-40" />}
                      {item.label === "Manage Applications" && <Boxes size={14} className="opacity-40" />}
                      {item.label === "App" && <Layers size={14} className="opacity-40" />}
                      {item.label === "Seller" && <Users size={14} className="opacity-40" />}
                      {item.label === "Settings" && <Settings size={14} className="opacity-40" />}
                      {item.label === "Seller API" && <Server size={14} className="opacity-40" />}
                      {item.label === "Customer API" && <Globe size={14} className="opacity-40" />}
                      {item.label === "Custom Domain Setup" && <ExternalLink size={14} className="opacity-40" />}
                      {item.label.includes("/connect") && <Zap size={14} className="opacity-40" />}
                      {item.label.includes("App Commands") && <Boxes size={14} className="opacity-40" />}
                      {item.label.includes("Key Commands") && <Key size={14} className="opacity-40" />}
                      {item.label.includes("User") && <Users size={14} className="opacity-40" />}
                      {item.label.includes("admin-access") && <Crown size={14} className="text-amber-400/60" />}
                      <span className="flex-1 truncate">{item.label}</span>
                      {item.id === "seller" || item.id === "app" || item.id === "settings" || item.id.includes("api") ? <ChevronRight size={10} className="opacity-20" /> : null}
                    </a>
                  ))}
                </div>
              </div>
            ))}
          </nav>

          <div className="pt-4 border-t border-white/5">
            <Link href="/signup" className="block w-full py-2.5 rounded-xl bg-gradient-to-r from-brand to-[#7f0f28] text-center text-sm font-semibold hover:brightness-110">Get started →</Link>
            <p className="text-[11px] text-white/25 text-center mt-2">Crimson • AMOLED • 2026</p>
          </div>
        </aside>

        {/* Main content */}
        <main className="flex-1 min-w-0">
          <div className="max-w-4xl mx-auto px-6 lg:px-10 py-8">
            {/* Breadcrumb */}
            <div className="flex items-center gap-2 text-xs text-white/30">
              <span className="text-white/50">Getting Started</span>
            </div>

            <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="mt-4">
              <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
                <span className="opacity-60">⌂</span> Introduction
              </h1>

              <div className="mt-6">
                <h2 id="introduction" className="text-2xl font-bold">Authentication made for everyone!</h2>
                <p className="text-sm text-white/60 leading-relaxed mt-3">
                  Secure, scalable, and game-changing authentication for your applications. Get started in minutes with our powerful APIs and SDKs.
                  <br />
                  <span className="text-white/40">Built on MongoDB 7, sharded, glassmorphic dashboard — Discord & web in sync.</span>
                </p>
              </div>

              <div className="mt-10 scroll-mt-20">
                <h2 className="text-xl font-bold flex items-center gap-2">ⓘ What is EllenAuth?</h2>
                <p className="text-sm text-white/60 leading-relaxed mt-3">
                  <b className="text-white">EllenAuth</b> is an authentication & licensing platform for applications that require a user to log in.
                  <span className="text-white/40"> Project Raff’s unified auth — seller-controlled, HWID-locked, subscription-tiered.</span>
                </p>
                <div className="mt-4 p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] text-sm leading-relaxed text-white/60">
                  <p><b className="text-white">Applications</b> are the backbone of the service. Applications store each user registered to your service — one app per product, one credential set (ownerid + 64 hex secret + version).</p>
                  <p className="mt-3">
                    <span className="inline-flex items-center gap-1.5 px-2 py-1 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-200 text-xs"><Lock size={12} /> Note</span>
                    <span className="ml-2">EllenAuth is <b className="text-white">solely an authentication service</b> and <b className="text-white">not</b> an obfuscation service. Clients are still responsible for securing their overall application.</span>
                  </p>
                </div>
                <div className="mt-4 grid md:grid-cols-3 gap-3">
                  {[
                    { icon: Key, title: "RAFF-XXXX keys", desc: "Per-key HWID, expiry, note. Generate 1–100 at once." },
                    { icon: Users, title: "Username logins", desc: "Username + password with same HWID + level flow." },
                    { icon: Layers, title: "Subscriptions", desc: "Shared across apps. Levels 1–9999 gate features." },
                  ].map(f => (
                    <div key={f.title} className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] hover:bg-white/[0.05] transition">
                      <f.icon size={16} className="text-brand-light" />
                      <div className="font-semibold text-sm mt-2">{f.title}</div>
                      <div className="text-xs text-white/40 mt-1">{f.desc}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="mt-10">
                <h2 className="text-xl font-bold">What can EllenAuth be used for?</h2>
                <p className="text-sm text-white/60 mt-3">Regardless of the service, EllenAuth can be used for just about anything, including, but not limited to:</p>
                <div className="mt-4 grid md:grid-cols-3 gap-3">
                  {[
                    { icon: Zap, t: "Games & Cheats", d: "HWID-locked trials, VIP subs. Handle thousands without spreadsheets." },
                    { icon: Globe, t: "SaaS & Tools", d: "Free / paid tiers via levels. Remote kill via blacklist." },
                    { icon: Lock, t: "Internal / Enterprise", d: "Self-host option, audit logs & 7 webhooks. Keep data where you want." },
                  ].map(c => (
                    <div key={c.t} className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                      <c.icon size={14} className="text-brand" />
                      <div className="font-semibold text-sm mt-2">{c.t}</div>
                      <div className="text-xs text-white/40 mt-1">{c.d}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Quick start code */}
              <div id="quickstart" className="mt-10 scroll-mt-20">
                <div className="flex items-center justify-between">
                  <h2 className="text-xl font-bold flex items-center gap-2"><Rocket size={18} className="text-brand" /> Quick Start — 3 lines</h2>
                  <div className="flex items-center gap-1 p-1 rounded-lg bg-white/[0.06] border border-white/10 text-xs">
                    {[
                      { id: "csharp", label: "C#" },
                      { id: "python", label: "Python" },
                      { id: "cpp", label: "C++" },
                    ].map(l => (
                      <button key={l.id} onClick={() => setLang(l.id as any)} className={`px-3 py-1 rounded-md transition ${lang === l.id ? "bg-white text-black font-semibold" : "text-white/50 hover:text-white"}`}>{l.label}</button>
                    ))}
                  </div>
                </div>
                <p className="text-sm text-white/40 mt-2">Drop the SDK in, call init, validate. No backend to configure.</p>

                <div className="mt-4 relative rounded-xl overflow-hidden border border-white/[0.06] bg-[#0a0a0f]">
                  <div className="flex items-center justify-between px-4 py-2.5 border-b border-white/5 bg-white/[0.02]">
                    <span className="text-xs font-mono text-white/40 flex items-center gap-2"><Terminal size={12} /> {lang === "python" ? "app.py" : lang === "cpp" ? "main.cpp" : "Program.cs"}</span>
                    <button onClick={() => copy(lang === "python" ? pythonExample : codeExample, "code")} className="px-2.5 py-1 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-xs flex items-center gap-1.5">
                      {copied === "code" ? <><Check size={12} className="text-emerald-400" /> Copied</> : <><Copy size={12} /> Copy</>}
                    </button>
                  </div>
                  <pre className="p-4 text-xs leading-relaxed overflow-x-auto text-white/70 font-mono">
{lang === "python" ? pythonExample : codeExample}
                  </pre>
                </div>

                <div className="mt-4 grid sm:grid-cols-3 gap-3">
                  {[
                    { n: "1", t: "Create app", d: "Name + version → instant credentials." },
                    { n: "2", t: "Generate keys", d: "Choose sub & amount → share RAFF-XXXX." },
                    { n: "3", t: "Validate", d: "One call. HWID, expiry & bans handled." },
                  ].map(s => (
                    <div key={s.n} className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] flex gap-3">
                      <div className="w-7 h-7 rounded-full bg-brand text-white text-xs flex items-center justify-center font-bold shrink-0">{s.n}</div>
                      <div><div className="font-medium text-sm">{s.t}</div><div className="text-xs text-white/40">{s.d}</div></div>
                    </div>
                  ))}
                </div>
              </div>

              {/* API routes */}
              <div id="seller-api" className="mt-12 scroll-mt-20">
                <h2 className="text-xl font-bold flex items-center gap-2"><Server size={18} className="text-violet-400" /> Seller vs Customer API</h2>
                <div className="mt-4 grid md:grid-cols-2 gap-4">
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <div className="font-semibold text-sm flex items-center gap-2"><Shield size={14} className="text-emerald-400" /> Seller (owner)</div>
                    <p className="text-xs text-white/40 mt-1">Authenticated with <code className="px-1 py-0.5 rounded bg-white/5 border border-white/10">seller_key</code>. Manage apps, keys, users, vars, blacklist, subs.</p>
                    <div className="mt-3 space-y-1.5 font-mono text-xs">
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-emerald-300">POST</span> <span className="text-white/60">/seller/create-app</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-emerald-300">POST</span> <span className="text-white/60">/seller/create-key</span> <span className="text-white/20">— amount + sub</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-emerald-300">POST</span> <span className="text-white/60">/seller/ban-key</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-emerald-300">GET</span> <span className="text-white/60">/seller/users?app=...</span></div>
                    </div>
                  </div>
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <div className="font-semibold text-sm flex items-center gap-2"><Globe size={14} className="text-blue-400" /> Customer (end-user)</div>
                    <p className="text-xs text-white/40 mt-1">Unauthenticated. Used by your app to init & validate logins/licenses.</p>
                    <div className="mt-3 space-y-1.5 font-mono text-xs">
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-blue-300">POST</span> <span className="text-white/60">/customer/init</span> <span className="text-white/20">— ownerid, app, version</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-blue-300">POST</span> <span className="text-white/60">/customer/license</span> <span className="text-white/20">— key + hwid</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-blue-300">POST</span> <span className="text-white/60">/customer/login</span> <span className="text-white/20">— username + pass + hwid</span></div>
                      <div className="p-2 rounded-lg bg-black/40 border border-white/5"><span className="text-blue-300">POST</span> <span className="text-white/60">/customer/var</span> <span className="text-white/20">— var_id + session</span></div>
                    </div>
                  </div>
                </div>
                <div className="mt-4 p-3 rounded-xl bg-brand/10 border border-brand/20 text-xs flex gap-2">
                  <Sparkles size={14} className="text-brand-light mt-0.5" />
                  <span className="text-white/60">Web dashboard uses <code className="px-1 py-0.5 rounded bg-white/10">/api/web/*</code> (next rewrites → RAFF API). Same logic, plus 7 webhooks for audit. Every create/ban/delete also appears in Discord webhooks.</span>
                </div>
              </div>

              {/* Discord bot */}
              <div id="connect" className="mt-12 scroll-mt-20">
                <h2 className="text-xl font-bold flex items-center gap-2"><Zap size={18} className="text-amber-400" /> Discord Bot — Website & Discord sync</h2>
                <p className="text-sm text-white/50 mt-2">Sign up via <Link href="/signup" className="text-brand-light hover:underline">website</Link>, then link with <code className="px-1.5 py-0.5 rounded bg-white/5 border border-white/10">/connect email password security_code</code>. Unlink with <code className="px-1.5 py-0.5 rounded bg-white/5 border border-white/10">/disconnect</code> (confirm buttons).</p>

                <div className="mt-4 p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                  <div className="text-xs font-bold tracking-widest text-white/30 uppercase">Registration is website-only</div>
                  <p className="text-sm text-white/60 mt-2"><code className="px-1.5 py-0.5 rounded bg-red-500/10 border border-red-500/20 text-red-300">/register</code> is <b className="text-white">disabled</b> and redirects to <Link href="/signup" className="text-blue-400 hover:underline">https://yourdomain.com/signup</Link>. Discord management uses <code className="px-1 py-0.5 rounded bg-white/5 border border-white/10">/connect</code> / <code className="px-1 py-0.5 rounded bg-white/5 border border-white/10">/disconnect</code> only.</p>
                </div>

                <div className="mt-4 grid md:grid-cols-2 gap-3">
                  <div className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <div className="font-semibold text-sm">Discord commands</div>
                    <div className="mt-3 space-y-1.5 font-mono text-xs">
                      <div className="flex justify-between p-2 rounded-lg bg-black/30 border border-white/5"><span>/connect</span><span className="text-white/30">link web ↔ discord</span></div>
                      <div className="flex justify-between p-2 rounded-lg bg-black/30 border border-white/5"><span>/disconnect</span><span className="text-white/30">unlink (with confirm)</span></div>
                      <div className="flex justify-between p-2 rounded-lg bg-black/30 border border-white/5"><span>/details</span><span className="text-white/30">ownerid • secret • version • apps</span></div>
                      <div className="flex justify-between p-2 rounded-lg bg-black/30 border border-white/5"><span>/app-create</span><span className="text-white/30">create app</span></div>
                      <div className="flex justify-between p-2 rounded-lg bg-black/30 border border-white/5"><span>/key-create</span><span className="text-white/30">RAFF-XXXX</span></div>
                    </div>
                  </div>
                  <div className="p-4 rounded-xl bg-gradient-to-br from-amber-500/10 to-transparent border border-amber-500/20">
                    <div className="font-semibold text-sm flex items-center gap-2"><Crown size={14} className="text-amber-400" /> /admin-access (Owner only)</div>
                    <p className="text-xs text-white/50 mt-1">Grant/revoke admin panel. Also available via <code className="px-1 py-0.5 rounded bg-black/20">POST /api/web/admin-access</code>.</p>
                    <div className="mt-3 p-2.5 rounded-lg bg-black/50 border border-white/10 font-mono text-xs">
                      <div>/admin-access ownerid: TOUPPMTMC6 enabled: true</div>
                      <div className="text-white/30 mt-1">// or false to revoke</div>
                      <div className="text-white/30">→ user sees /dashboard/admin</div>
                    </div>
                    <p className="text-[11px] text-white/30 mt-2">Requires <code>OWNER_IDS</code> in <code>.env</code>. Logs to owner webhook (yellow).</p>
                  </div>
                </div>
              </div>

              {/* Vars, blacklist, sessions */}
              <div className="mt-12">
                <h2 className="text-xl font-bold">Advanced Features</h2>
                <div className="mt-4 grid md:grid-cols-2 gap-4">
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <div className="font-semibold text-sm flex items-center gap-2"><Settings size={14} className="text-violet-400" /> Variables</div>
                    <p className="text-xs text-white/40 mt-1">Remote config & feature flags. Public (authed=false) or private (authed=true → needs session_token).</p>
                    <div className="mt-3 p-2.5 rounded-lg bg-black/40 border border-white/5 font-mono text-xs">
                      <div><span className="text-white/30">set:</span> POST /seller/set-var {"{"}var_id, value, authed{"}"}</div>
                      <div className="mt-1"><span className="text-white/30">get:</span> await auth.VarAsync("announcement")</div>
                    </div>
                  </div>
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <div className="font-semibold text-sm flex items-center gap-2"><Ban size={14} className="text-red-400" /> Blacklist & Sessions</div>
                    <p className="text-xs text-white/40 mt-1">Block HWID/IP per app. Sessions are created on license/login success; view in dashboard.</p>
                    <div className="mt-3 flex gap-2 text-xs">
                      <span className="px-2 py-1 rounded-full bg-white/5 border border-white/10">HWID: S-1-5-21-...</span>
                      <span className="px-2 py-1 rounded-full bg-white/5 border border-white/10">IP: 1.2.3.4</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Rate limiting */}
              <div id="ratelimit" className="mt-12 scroll-mt-20 p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <h3 className="font-semibold flex items-center gap-2"><Timer size={16} className="text-blue-400" /> Rate Limiting & Security</h3>
                <ul className="mt-3 space-y-1.5 text-sm text-white/50 list-disc pl-5">
                  <li>Hardware ID (HWID) binds key/user to one Windows SID. Reset via dashboard or <code className="px-1 py-0.5 rounded bg-white/5 border border-white/10">/key-reset-hwid</code>.</li>
                  <li>Levels (1–9999) gate features without duplicating keys. Subscription “default lvl 1” auto-created.</li>
                  <li>Seller endpoints require <code className="px-1 py-0.5 rounded bg-white/5 border border-white/10">seller_key</code> or web token. Customer endpoints are public but HWID-checked.</li>
                  <li>All write operations fire 7 webhooks (auth, client, app, license, admin, owner, shard) — searchable in Discord.</li>
                </ul>
              </div>

              <div className="mt-12 p-6 rounded-xl bg-gradient-to-br from-brand/15 via-transparent to-transparent border border-brand/20 text-center">
                <h3 className="text-lg font-bold">Ready to ship?</h3>
                <p className="text-sm text-white/50 mt-1">Create your first app in 30 seconds. No credit card. Discord & web stay in sync.</p>
                <div className="mt-4 flex justify-center gap-3">
                  <Link href="/signup" className="px-6 py-2.5 rounded-full bg-gradient-to-r from-brand to-[#7f0f28] font-semibold text-sm hover:brightness-110 flex items-center gap-2">Get started <ArrowRight size={14} /></Link>
                  <Link href="/dashboard" className="px-6 py-2.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-sm">Open Dashboard</Link>
                </div>
              </div>

              <div className="mt-10 pt-6 border-t border-white/5 flex items-center justify-between text-xs text-white/30">
                <span>© 2026 - EllenAuth LLC. All Rights Reserved. — ELLEN AUTH • Crimson • AMOLED</span>
                <a href="https://dsc.gg/rafff" target="_blank" className="hover:text-white flex items-center gap-1">Support <ExternalLink size={10} /></a>
              </div>
            </motion.div>
          </div>
        </main>

        {/* Right TOC */}
        <aside className="hidden xl:block w-[240px] shrink-0 sticky top-[57px] h-[calc(100vh-57px)] overflow-y-auto p-6 border-l border-white/[0.06] bg-[#07070a]/30">
          <div className="text-xs font-semibold tracking-wide text-white/30 uppercase">On this page</div>
          <div className="mt-3 space-y-1.5 text-sm">
            <a href="#introduction" className="block text-white hover:text-white font-medium">Authentication made for everyone!</a>
            <a href="#" className="block text-white/60 hover:text-white flex items-center gap-1.5">ⓘ What is EllenAuth?</a>
            <a href="#" className="block text-white/60 hover:text-white">What can EllenAuth be used for?</a>
            <a href="#quickstart" className="block text-white/60 hover:text-white">Quick Start — 3 lines</a>
            <a href="#seller-api" className="block text-white/60 hover:text-white">Seller vs Customer API</a>
            <a href="#connect" className="block text-white/60 hover:text-white">Discord Bot — /connect</a>
            <a href="#ratelimit" className="block text-white/60 hover:text-white">Rate Limiting & Security</a>
          </div>
          <div className="mt-6 p-3 rounded-xl bg-brand/10 border border-brand/20 text-xs">
            <div className="font-semibold text-white/80 flex items-center gap-1"><Sparkles size={12} className="text-brand-light" /> Need help?</div>
            <p className="text-white/50 mt-1">Join Discord or open <Link href="/dashboard" className="text-brand-light hover:underline">Dashboard → Support</Link></p>
          </div>
        </aside>
      </div>
    </div>
  );
}
