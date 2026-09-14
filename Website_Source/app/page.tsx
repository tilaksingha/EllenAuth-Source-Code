"use client";
import { motion, useReducedMotion } from "framer-motion";
import Link from "next/link";
import { Shield, Zap, Users, Key, Layers, ArrowRight, Github, MessageCircle, Check, Copy, Terminal, Sparkles, Lock, Globe, BarChart3, Star, ChevronRight, Play, Boxes, Rocket, Timer, Eye, EyeOff, Cpu, Database, ExternalLink } from "lucide-react";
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
  return <span>{out}{i < text.length && <span className="animate-pulse">▌</span>}</span>;
};

export default function Landing() {
  const [copied, setCopied] = useState(false);
  const [showSecret, setShowSecret] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  useEffect(() => {
    try { setIsLoggedIn(!!localStorage.getItem("raff_token")); } catch {}
    const onStorage = () => { try { setIsLoggedIn(!!localStorage.getItem("raff_token")); } catch {} };
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);
  const demo = `// Initialize once\nconst auth = new EllenAuth("myApp", "••••••••••", "••••••••••••••••", "2.5");\nawait auth.InitAsync();\n\n// Validate license\nconst res = await auth.LicenseAsync("RAFF-XXXX-XXXX-XXXX-XXXX");\nif (res.success) {\n  grantAccess(res.subscription);\n  console.log("Level:", res.level);\n}`;
  const masked = demo;

  return (
    <main className="min-h-screen overflow-x-hidden">
      {/* Nav */}
      <nav className="sticky top-0 z-50 glass border-b border-white/5 backdrop-blur-xl">
        <div className="max-w-6xl mx-auto px-6 py-3.5 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 font-bold text-lg">
            <span className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center shadow-md shadow-brand/20 text-white">◈</span>
            <span className="tracking-tight">ELLEN AUTH</span>
            <span className="hidden lg:inline text-xs font-medium px-2 py-1 rounded-full bg-white/[0.06] border border-white/10 text-white/50">by Project Raff</span>
          </div>
          <div className="hidden md:flex items-center gap-6 text-sm text-white/60">
            <a href="#features" className="hover:text-white transition">Features</a>
            <a href="#demo" className="hover:text-white transition">Demo</a>
            <a href="/docs" className="hover:text-white transition flex items-center gap-1">Docs <ExternalLink size={10} className="opacity-40" /></a>
            <a href="#pricing" className="hover:text-white transition">Pricing</a>
            <a href="#faq" className="hover:text-white transition">FAQ</a>
          </div>
          <div className="flex items-center gap-2">
            <ThemeSwitcher compact />
            {isLoggedIn ? (
              <Link href="/dashboard" className="px-4 sm:px-5 py-2 sm:py-2.5 rounded-full bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 text-sm font-semibold shadow-md shadow-brand/20 transition flex items-center gap-1.5">
                Open Dashboard <ArrowRight size={14} />
              </Link>
            ) : (
              <>
                <Link href="/signin" className="hidden sm:inline px-4 py-2 text-sm text-white/70 hover:text-white transition">Sign in</Link>
                <Link href="/signup" className="px-4 sm:px-5 py-2 sm:py-2.5 rounded-full bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 text-sm font-semibold shadow-md shadow-brand/20 transition flex items-center gap-1.5">
                  <span className="hidden sm:inline">Get started</span><span className="sm:hidden">Start</span> <ArrowRight size={14} />
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 pt-10 md:pt-16 pb-12 grid lg:grid-cols-2 gap-10 items-center">
        <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6, ease: "easeOut" }} className="space-y-6">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/[0.04] border border-white/10 text-xs backdrop-blur">
            <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
            <span className="text-white/70">Production-ready</span>
            <span className="w-px h-3 bg-white/10" />
            <span className="text-white/40">Discord-native • Sharded</span>
          </div>
          <h1 className="text-4xl md:text-[52px] font-black leading-[0.9] tracking-[-0.03em]">
            License your<br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand via-brand-neon to-violet-400">software</span><br />
            in minutes.
          </h1>
          <p className="text-white/55 leading-relaxed max-w-xl text-[15px]">
            Secure licensing for games, tools & SaaS. HWID lock, subscriptions & user auth — without building auth from scratch. One SDK, one dashboard.
          </p>
          <div className="flex flex-wrap gap-3">
            {isLoggedIn ? (
              <Link href="/dashboard" className="px-7 py-3.5 rounded-full bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 font-semibold flex items-center gap-2 shadow-lg shadow-brand/20 transition group">
                Open Dashboard <ArrowRight size={16} className="group-hover:translate-x-0.5 transition" />
              </Link>
            ) : (
              <Link href="/signup" className="px-7 py-3.5 rounded-full bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 font-semibold flex items-center gap-2 shadow-lg shadow-brand/20 transition group">
                Start free <ArrowRight size={16} className="group-hover:translate-x-0.5 transition" />
              </Link>
            )}
            <a href="#demo" className="px-7 py-3.5 rounded-full glass hover:bg-white/5 flex items-center gap-2 transition">
              <Play size={14} /> Watch demo
            </a>
            <a href="https://github.com/tilaksingha/RAFF_AUTH" target="_blank" className="px-5 py-3.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 flex items-center gap-2 transition">
              <Github size={16} /> GitHub
            </a>
          </div>
          <div className="flex flex-wrap items-center gap-3 pt-1 text-xs">
            <span className="flex items-center gap-1.5 text-white/50"><Check size={12} className="text-emerald-400" /> No credit card</span>
            <span className="w-1 h-1 bg-white/20 rounded-full" />
            <span className="flex items-center gap-1.5 text-white/50"><Check size={12} className="text-emerald-400" /> 30s setup</span>
            <span className="w-1 h-1 bg-white/20 rounded-full" />
            <span className="flex items-center gap-1.5 text-white/50"><Check size={12} className="text-emerald-400" /> Cancel anytime</span>
          </div>
          <div className="flex items-center gap-4 pt-2">
            <div className="flex -space-x-2">
              {[1, 2, 3].map(i => <div key={i} className="w-7 h-7 rounded-full bg-gradient-to-br from-white/20 to-white/5 border-2 border-[#0a0a0f] flex items-center justify-center text-[10px]">◈</div>)}
            </div>
            <div className="text-xs leading-none">
              <div className="flex items-center gap-1"><Star size={10} className="fill-amber-400 text-amber-400" /><Star size={10} className="fill-amber-400 text-amber-400" /><Star size={10} className="fill-amber-400 text-amber-400" /><Star size={10} className="fill-amber-400 text-amber-400" /><Star size={10} className="fill-amber-400 text-amber-400" /> <span className="ml-1 text-white/70">4.9/5</span></div>
              <div className="text-white/35 mt-1">Trusted by developers worldwide</div>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.12, ease: "easeOut" }}
          whileHover={{ rotateY: -2, rotateX: 1, scale: 1.01 }}
          style={{ perspective: 1000, transformStyle: "preserve-3d" }}
          className="relative lg:pl-4"
        >
          <div className="absolute -inset-4 bg-gradient-to-br from-brand/20 via-transparent to-brand-neon/10 blur-2xl rounded-[28px] pointer-events-none" />
          <div className="relative glass-strong rounded-[20px] overflow-hidden shadow-2xl" style={{ transform: "translateZ(20px)" }}>
            <div className="flex items-center justify-between px-5 py-3 border-b border-white/5 bg-white/[0.02]">
              <div className="flex items-center gap-2">
                <span className="flex gap-1"><span className="w-3 h-3 rounded-full bg-red-500/80" /><span className="w-3 h-3 rounded-full bg-amber-500/80" /><span className="w-3 h-3 rounded-full bg-emerald-500/80" /></span>
                <span className="ml-2 text-xs font-mono text-white/40 flex items-center gap-1.5"><Terminal size={12} /> app.cs</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[11px] px-2 py-1 rounded-full bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 hidden sm:flex items-center gap-1"><span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" /> Live</span>
                <button onClick={() => setShowSecret(!showSecret)} className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-white/40">{showSecret ? <EyeOff size={12} /> : <Eye size={12} />}</button>
              </div>
            </div>
            <div className="p-5 space-y-4">
              {/* Terminal simulation */}
              <div className="space-y-2 font-mono text-xs">
                <div className="flex items-center gap-2 text-white/35"><span className="text-emerald-400">$</span> <span className="text-white/70">auth init</span> <span className="ml-auto text-emerald-400">✓ ready</span></div>
                <div className="p-3 rounded-xl bg-black/40 border border-white/5 flex items-center justify-between">
                  <span className="text-white/80">RAFF-XXXX-XXXX-XXXX-XXXX</span> <span className="text-emerald-400 text-[11px]">● valid</span>
                </div>
                <div className="p-2.5 rounded-xl bg-brand/10 border border-brand/15 text-[11px] text-brand-light flex items-center gap-2"><Sparkles size={12} /> Subscription: <b>Premium</b> • Level 5 • HWID bound</div>
              </div>
              <div className="relative">
                <pre className="p-4 rounded-xl bg-[#0a0a0f] border border-white/5 text-[11px] leading-relaxed overflow-x-auto text-white/70 min-h-[120px]">
                  <Typewriter text={showSecret ? demo.replace(/••••••••••/g, "TOUPPMTMC6").replace(/••••••••••••••••/g, "a3f7c9d1…9c2e") : masked} speed={14} />
                </pre>
                <button onClick={async () => { await navigator.clipboard.writeText(demo); setCopied(true); setTimeout(() => setCopied(false), 1500); }} className="absolute top-2 right-2 p-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-white/60 text-[11px] flex items-center gap-1">
                  {copied ? <><Check size={12} className="text-emerald-400" /> Copied</> : <><Copy size={12} /> Copy</>}
                </button>
              </div>
              <div className="flex flex-wrap gap-2 text-[11px]">
                <span className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-white/50 flex items-center gap-1.5"><Boxes size={11} /> SDK drop-in</span>
                <span className="px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 flex items-center gap-1"><Shield size={11} /> Encrypted</span>
                <span className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-white/50"><Timer size={11} className="inline -mt-px" /> ~30s</span>
              </div>
            </div>
          </div>
          <div className="mt-3 flex items-center justify-center gap-2 text-[11px] text-white/25">
            <span className="w-1 h-1 bg-white/20 rounded-full" /> Works with C# • C++ • Python • Any language
          </div>
        </motion.div>
      </section>

      {/* Social proof */}
      <section className="border-y border-white/5 bg-white/[0.01] backdrop-blur">
        <div className="max-w-6xl mx-auto px-6 py-6 flex flex-wrap items-center justify-between gap-6 text-xs">
          <span className="text-white/30">Trusted infrastructure</span>
          <div className="flex flex-wrap items-center gap-6 text-white/40">
            <span className="flex items-center gap-2"><Database size={14} /> MongoDB 7</span>
            <span className="flex items-center gap-2"><Cpu size={14} /> Sharded</span>
            <span className="flex items-center gap-2"><Globe size={14} /> 99.9% uptime</span>
            <span className="flex items-center gap-2"><Lock size={14} /> End-to-end encrypted</span>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="max-w-6xl mx-auto px-6 py-12">
        <div className="text-center max-w-2xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand/10 border border-brand/20 text-xs text-brand-light"><Sparkles size={12} /> Why developers choose us</div>
          <h2 className="text-3xl md:text-4xl font-bold tracking-tight mt-4">Everything you need.<br />Nothing you don’t.</h2>
          <p className="text-white/45 mt-3">Stop rebuilding auth. Focus on your product. We handle licensing so you can ship faster.</p>
        </div>
        <div className="grid md:grid-cols-3 gap-4 mt-10">
          {[
            { icon: Key, title: "Licensing that just works", desc: "Create RAFF-XXXX keys in one click. Per-key HWID, expiry & note. No spreadsheets.", grad: "from-violet-500/10 to-purple-500/10" },
            { icon: Shield, title: "HWID lock", desc: "Bind to Windows SID automatically. Reset with one click when users switch PCs.", grad: "from-emerald-500/10 to-teal-500/10" },
            { icon: Layers, title: "Subscriptions", desc: "One sub works across all your apps. Levels 1–9999 gate features without duplicating keys.", grad: "from-amber-500/10 to-orange-500/10" },
            { icon: Users, title: "User logins", desc: "Username + password alongside keys. Same levels, same HWID flow. Customers love choice.", grad: "from-blue-500/10 to-cyan-500/10" },
            { icon: Boxes, title: "Variables", desc: "Remote config & feature flags. Public or auth-only. Update without redeploying.", grad: "from-pink-500/10 to-rose-500/10" },
            { icon: BarChart3, title: "Insights", desc: "Sessions, stats & blacklist at a glance. Know who’s online and who’s blocked.", grad: "from-indigo-500/10 to-violet-500/10" },
          ].map((f, i) => (
            <motion.div key={f.title} initial={{ opacity: 0, y: 10 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.04 }} className="glass rounded-2xl p-6 hover:bg-white/[0.04] transition group relative overflow-hidden">
              <div className={`absolute inset-0 bg-gradient-to-br ${f.grad} opacity-60`} />
              <div className="relative">
                <div className="w-9 h-9 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center group-hover:bg-brand/15 group-hover:border-brand/20 transition"><f.icon size={16} className="text-white" /></div>
                <div className="font-semibold mt-4">{f.title}</div>
                <div className="text-sm text-white/50 mt-1.5 leading-relaxed">{f.desc}</div>
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Demo */}
      <section id="demo" className="max-w-6xl mx-auto px-6 py-10">
        <div className="glass rounded-[20px] p-6 md:p-8 overflow-hidden relative">
          <div className="absolute inset-0 bg-gradient-to-br from-brand/5 via-transparent to-transparent pointer-events-none" />
          <div className="relative grid md:grid-cols-2 gap-8 items-center">
            <div>
              <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-300"><Play size={12} /> Live simulation</div>
              <h3 className="text-2xl font-bold mt-4">Integrate in 3 lines.</h3>
              <p className="text-white/45 mt-2">Drop the SDK in, call init, validate. No backend to configure.</p>
              <div className="mt-6 space-y-3">
                {[
                  { n: "1", t: "Create app", d: "Name + version. Get instant credentials." },
                  { n: "2", t: "Generate keys", d: "Choose sub & amount. Share RAFF-XXXX." },
                  { n: "3", t: "Validate", d: "One call. We handle HWID, expiry & bans." },
                ].map(s => (
                  <div key={s.n} className="flex gap-3">
                    <div className="w-7 h-7 rounded-full bg-brand text-white text-xs flex items-center justify-center font-bold shrink-0">{s.n}</div>
                    <div><div className="font-medium text-sm">{s.t}</div><div className="text-xs text-white/40">{s.d}</div></div>
                  </div>
                ))}
              </div>
              <div className="mt-6 flex gap-3">
                <Link href="/signup" className="px-5 py-2.5 rounded-full bg-brand hover:bg-brand-dark text-sm font-semibold">Try it free</Link>
                <a href="#pricing" className="px-5 py-2.5 rounded-full glass hover:bg-white/5 text-sm">See pricing</a>
              </div>
            </div>
            <div className="relative">
              <div className="glass rounded-xl p-4 font-mono text-xs space-y-3">
                <div className="flex items-center justify-between text-white/30"><span>request</span><span className="text-emerald-400">200 OK • 23ms</span></div>
                <div className="p-3 rounded-lg bg-black/40 border border-white/5 space-y-1">
                  <div className="text-white/60">POST /api/v1/myApp/license</div>
                  <div className="text-white/30">{"{"}“key”: “RAFF-XXXX-...”, “hwid”: “S-1-5-...”{"}"}</div>
                </div>
                <div className="p-3 rounded-lg bg-emerald-500/5 border border-emerald-500/10">
                  <div className="text-emerald-300">✓ License valid</div>
                  <div className="text-white/40 mt-1">subscription: premium (lvl 5) • expires: 30d</div>
                </div>
                <div className="h-1 bg-white/5 rounded-full overflow-hidden"><motion.div initial={{ width: 0 }} whileInView={{ width: "100%" }} transition={{ duration: 1.2 }} className="h-full bg-brand" /></div>
              </div>
              <div className="absolute -bottom-3 -right-3 px-3 py-1.5 rounded-full bg-white text-black text-xs font-semibold shadow-lg hidden md:flex items-center gap-1.5"><Rocket size={12} /> Ships today</div>
            </div>
          </div>
        </div>
      </section>

      {/* Use cases */}
      <section className="max-w-6xl mx-auto px-6 py-10">
        <h2 className="text-xl font-bold">Built for how you ship</h2>
        <div className="grid md:grid-cols-3 gap-4 mt-6">
          {[
            { t: "Games & cheats", d: "HWID-locked licenses, trial keys, VIP subs. Handle thousands of users without spreadsheets.", icon: Zap },
            { t: "SaaS & tools", d: "Username + license. Free and paid tiers via levels. Remote kill via blacklist.", icon: Globe },
            { t: "Internal / enterprise", d: "Self-hosted option, audit logs & webhooks. Keep data where you want it.", icon: Lock },
          ].map(c => (
            <div key={c.t} className="glass rounded-xl p-5">
              <c.icon size={16} className="text-brand" />
              <div className="font-semibold mt-3">{c.t}</div>
              <div className="text-sm text-white/50 mt-1">{c.d}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="max-w-6xl mx-auto px-6 py-10">
        <div className="text-center">
          <h2 className="text-3xl font-bold">Simple pricing.</h2>
          <p className="text-white/40 mt-2">Start free, scale when you need to.</p>
        </div>
        <div className="grid md:grid-cols-2 gap-4 max-w-3xl mx-auto mt-8">
          <div className="glass rounded-2xl p-6 border border-white/5">
            <div className="text-sm text-white/60">Starter</div>
            <div className="text-3xl font-black mt-1">Free</div>
            <div className="text-xs text-white/30">Forever</div>
            <ul className="mt-5 space-y-2 text-sm text-white/70">
              <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> 1 app • 50 keys / app</li>
              <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> All features • Discord + web</li>
              <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> Community support</li>
            </ul>
            <Link href="/signup" className="mt-6 block w-full py-2.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-center text-sm font-semibold">Start free</Link>
          </div>
          <div className="glass rounded-2xl p-6 border border-brand/20 relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-brand/10 to-transparent pointer-events-none" />
            <div className="relative">
              <div className="flex items-center gap-2"><span className="text-sm text-white/60">Premium</span><span className="text-xs px-2 py-0.5 rounded-full bg-brand text-white">Popular</span></div>
              <div className="text-3xl font-black mt-1">Unlimited</div>
              <div className="text-xs text-white/30">via Discord • Contact owner</div>
              <ul className="mt-5 space-y-2 text-sm text-white/70">
                <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> Unlimited apps & keys</li>
                <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> Priority support • Custom limits</li>
                <li className="flex gap-2"><Check size={14} className="text-emerald-400 mt-0.5" /> Early features & webhooks</li>
              </ul>
              <a href="https://discord.gg/raff" target="_blank" className="mt-6 block w-full py-2.5 rounded-full bg-gradient-to-r from-brand to-brand-neon text-center text-sm font-semibold hover:brightness-110">Contact on Discord</a>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="max-w-3xl mx-auto px-6 py-10">
        <h2 className="text-xl font-bold text-center">FAQ</h2>
        <div className="mt-6 space-y-3">
          {[
            { q: "Do I need to host anything?", a: "No. Use our cloud. Self-host is optional if you want full control." },
            { q: "What’s HWID?", a: "A Windows identifier that ties a license to one PC. Users can reset it when they switch devices." },
            { q: "Can I use both keys and logins?", a: "Yes. Same app supports RAFF-XXXX keys and username/password — both respect subscriptions & HWID." },
            { q: "How does Discord fit in?", a: "Manage everything from Discord or the web dashboard. They stay in sync. Link with /connect." },
          ].map(f => (
            <details key={f.q} className="glass rounded-xl p-4 group">
              <summary className="font-medium text-sm cursor-pointer list-none flex items-center justify-between">{f.q}<ChevronRight size={14} className="group-open:rotate-90 transition" /></summary>
              <p className="text-sm text-white/50 mt-2 leading-relaxed">{f.a}</p>
            </details>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-6xl mx-auto px-6 pb-12">
        <div className="glass-strong rounded-[20px] p-8 md:p-10 text-center relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-brand/10 via-transparent to-brand-neon/10 pointer-events-none" />
          <div className="relative">
            <h2 className="text-3xl font-black tracking-tight">Ready to ship?</h2>
            <p className="text-white/50 mt-2">Create your first app in 30 seconds. No credit card.</p>
            <div className="mt-6 flex justify-center gap-3">
              <Link href="/signup" className="px-8 py-3.5 rounded-full bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 font-semibold flex items-center gap-2 shadow-lg shadow-brand/20">Get started free <ArrowRight size={16} /></Link>
              <Link href="/signin" className="px-8 py-3.5 rounded-full glass hover:bg-white/5">Sign in</Link>
            </div>
            <div className="mt-4 text-xs text-white/30 flex items-center justify-center gap-2"><Lock size={12} /> Secure • Encrypted • Discord-native</div>
          </div>
        </div>
      </section>

      <footer className="border-t border-white/5">
        <div className="max-w-6xl mx-auto px-6 py-8 flex flex-col md:flex-row items-center justify-between gap-4 text-sm text-white/30">
          <div className="flex items-center gap-2 font-bold text-white"><span className="w-7 h-7 rounded-lg bg-brand flex items-center justify-center text-xs">◈</span> ELLEN AUTH <span className="font-normal text-white/30 ml-2">© 2026 Project Raff</span></div>
          <div className="flex items-center gap-4">
            <a href="https://discord.gg/raff" className="hover:text-white">Support</a>
            <a href="https://github.com/tilaksingha/RAFF_AUTH" className="hover:text-white">GitHub</a>
            <span className="hidden sm:inline flex items-center gap-1.5"><span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" /> All systems operational</span>
          </div>
        </div>
      </footer>
    </main>
  );
}
