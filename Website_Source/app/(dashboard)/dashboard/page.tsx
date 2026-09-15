"use client";
import { useEffect, useState, useRef } from "react";
import { motion, AnimatePresence, useInView } from "framer-motion";
import { AppWindow, Key, Users, Layers, ExternalLink, Copy, Check, Shield, Zap, BookOpen, ArrowRight, AlertCircle, Loader2, Eye, EyeOff, Unlink, Sliders, Sparkles } from "lucide-react";
import Link from "next/link";
import { useToast } from "../../../components/Toast";
import { ConfirmModal } from "../../../components/ConfirmModal";
import { OriginError } from "../../../components/OriginError";
import { isApiDownError } from "../../../lib/api";

// Count-up hook for stat values
function CountUp({ value, duration = 900 }: { value: number | string; duration?: number }) {
  const [display, setDisplay] = useState(0);
  const rafRef = useRef<number | null>(null);
  useEffect(() => {
    if (typeof value !== "number") return;
    const start = performance.now();
    const from = 0;
    const to = value as number;
    const tick = (now: number) => {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
      setDisplay(Math.round(from + (to - from) * eased));
      if (p < 1) rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
    return () => { if (rafRef.current) cancelAnimationFrame(rafRef.current); };
  }, [value, duration]);
  if (typeof value !== "number") return <>{value}</>;
  return <>{display}</>;
}

// Skeleton with shimmer sweep
function SkeletonCard() {
  return (
    <div className="relative overflow-hidden rounded-[14px] bg-[#111113] border border-white/[0.06] p-4 h-[128px] shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]">
      <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
      <div className="relative space-y-3 animate-pulse">
        <div className="flex justify-between">
          <div className="w-7 h-7 rounded-[8px] bg-white/[0.04] border border-white/[0.06]" />
          <div className="w-10 h-4 rounded-full bg-white/[0.04]" />
        </div>
        <div className="space-y-2">
          <div className="w-20 h-2.5 rounded bg-white/[0.04]" />
          <div className="w-14 h-6 rounded bg-white/[0.06]" />
          <div className="w-24 h-2 rounded bg-white/[0.03]" />
        </div>
      </div>
      {/* shimmer sweep */}
      <div className="absolute inset-0 -translate-x-full animate-[shimmer_1.8s_infinite] bg-gradient-to-r from-transparent via-white/[0.05] to-transparent" style={{ backgroundSize: "200% 100%" }} />
    </div>
  );
}

// Empty illustration — small monochrome line-art shield instead of generic icon
function EmptyWorkspaceIllustration() {
  return (
    <div className="relative mx-auto w-14 h-14">
      <div className="absolute inset-0 rounded-full bg-[#BE123C]/10 blur-[14px]" />
      <div className="relative w-14 h-14 rounded-full bg-white/[0.04] border border-white/[0.06] flex items-center justify-center shadow-[0_4px_16px_rgba(0,0,0,0.35)]">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" className="text-zinc-500">
          <path d="M12 3L4.5 7.5V12.5C4.5 16.2 7.1 19.7 12 21C16.9 19.7 19.5 16.2 19.5 12.5V7.5L12 3Z" stroke="currentColor" strokeWidth="1.35" strokeLinejoin="round" />
          <path d="M12 11V15" stroke="currentColor" strokeWidth="1.35" strokeLinecap="round" />
          <circle cx="12" cy="8.5" r="1.2" fill="currentColor" />
        </svg>
      </div>
    </div>
  );
}

export default function Overview() {
  const [stats,setStats]=useState<any>(null);
  const [me,setMe]=useState<any>(null);
  const [loading,setLoading]=useState(true);
  const [apiDown,setApiDown]=useState(false);
  const [copied,setCopied]=useState<string|null>(null);
  const [showSecret,setShowSecret]=useState(false);
  const [disconnecting,setDisconnecting]=useState(false);
  const [confirmOpen,setConfirmOpen]=useState(false);
  const { showToast } = useToast();

  useEffect(()=>{
    let cancelled=false;
    async function load(){
      try {
        const hCtrl = new AbortController();
        const hT = setTimeout(()=> hCtrl.abort(), 6000);
        const hRes = await fetch(`/api/health`, {cache: "no-store" as any, signal: hCtrl.signal as any}).catch(()=> null);
        clearTimeout(hT);
        if (hRes && [521,522,523,502,503,504].includes(hRes.status)) { if(!cancelled) { setApiDown(true); setLoading(false); } return; }
        if (!hRes) { if(!cancelled) { setApiDown(true); setLoading(false); } return; }
      } catch {}
      let hadNetworkError = false;
      try{
        const token = typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
        try{
          const headers:any = token ? {Authorization:`Bearer ${token}`} : {};
          const res = await fetch(`/api/web/stats`, {headers, cache: "no-store"} as any);
          if ([521,522,523,502,503,504].includes(res.status)) hadNetworkError = true;
          else if (res.ok) { const s = await res.json().catch(()=>null); if (s && typeof s === "object" && !Array.isArray(s)) { if(!cancelled) setStats(s); } }
        }catch(e:any){ if (isApiDownError(e) || String(e).toLowerCase().includes("failed to fetch")) hadNetworkError = true; }
        if(token){
          try{
            const r = await fetch(`/api/web/me`, {headers:{Authorization:`Bearer ${token}`}, cache: "no-store"} as any);
            if ([521,522,523,502,503,504].includes(r.status)) hadNetworkError = true;
            else if(r.ok){ const d = await r.json(); if(!cancelled) setMe(d); }
          }catch(e:any){ if (isApiDownError(e) || String(e).toLowerCase().includes("failed to fetch")) hadNetworkError = true; }
        }
        if (hadNetworkError) {
          try {
            const hRes = await fetch(`/api/health`, {cache: "no-store"} as any).catch(()=> null);
            if (hRes && [521,522,523,502,503,504].includes(hRes.status)) hadNetworkError = true;
            else if (hRes && hRes.ok) hadNetworkError = false;
            else if (hRes && !hRes.ok) hadNetworkError = false;
            else if (!hRes) hadNetworkError = true;
          } catch {}
        }
      }catch(e:any){
        if (isApiDownError(e)) {
          try { const h = await fetch(`/api/health`, {cache: "no-store"} as any).then(r=>r.status).catch(()=> 521); if ([521,522,523,502,503,504].includes(h) || h === 521) hadNetworkError = true; else hadNetworkError = false; } catch { hadNetworkError = true; }
        }
      }
      if(!cancelled){ if (hadNetworkError) setApiDown(true); setLoading(false); }
    }
    load(); return ()=>{ cancelled=true; }
  },[]);

  const copy = async (text:string, key:string)=>{
    try{ await navigator.clipboard.writeText(text); setCopied(key); setTimeout(()=>setCopied(null), 1400); showToast("success","Copied"); }catch{ showToast("error","Copy failed"); }
  };

  const disconnect = async ()=>{
    setDisconnecting(true);
    try{
      const token=localStorage.getItem("raff_token");
      const r=await fetch(`/api/web/disconnect`, {method:"POST", headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      showToast("success","Disconnected! You can relink with /connect");
      setMe((m:any)=> ({...m, discord_id:null, discord_linked:false}));
    }catch(e:any){ showToast("error", e.message); } finally{ setDisconnecting(false); setConfirmOpen(false); }
  };

  const statCards = [
    {k:"Applications", v: stats?.apps ?? "—", icon: AppWindow, href:"/dashboard/apps", desc:"Per workspace"},
    {k:"Licenses", v: stats?.keys ?? "—", icon: Key, href:"/dashboard/keys", desc:"Active licenses"},
    {k:"Users", v: stats?.users ?? "—", icon: Users, href:"/dashboard/users", desc:"End-users"},
    {k:"Subscriptions", v: stats?.subs ?? "—", icon: Layers, href:"/dashboard/subs", desc:"Shared plans"},
  ];

  const container = {
    hidden: {},
    show: { transition: { staggerChildren: 0.07, delayChildren: 0.08 } }
  };
  const item = {
    hidden: { opacity: 0, y: 8 },
    show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.16,1,0.3,1] as any } }
  };

  if(loading){
    return (
      <div className="space-y-6 max-w-[1120px]">
        <div className="h-6 w-36 rounded bg-white/[0.04] animate-pulse" />
        <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[1,2,3,4].map(i=> <motion.div key={i} variants={item}><SkeletonCard /></motion.div>)}
        </motion.div>
        <div className="grid lg:grid-cols-[360px_1fr] gap-6">
          <div className="h-[380px] rounded-[14px] bg-[#111113] border border-white/[0.06] animate-pulse" />
          <div className="space-y-4">
            <div className="h-[172px] rounded-[14px] bg-[#111113] border border-white/[0.06] animate-pulse" />
            <div className="h-[200px] rounded-[14px] bg-[#111113] border border-white/[0.06] animate-pulse" />
          </div>
        </div>
      </div>
    );
  }

  if(apiDown){
    return (
      <div className="fixed inset-0 z-[100] bg-[#09090B] overflow-auto">
        <OriginError onRetry={()=> window.location.reload()} />
      </div>
    );
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.28 }} className="space-y-6 max-w-[1120px] mx-auto">
      <ConfirmModal open={confirmOpen} title="Unlink Discord?" message="Unlink your Discord? You can relink anytime with /connect in Discord. Your apps and settings will remain." confirmText="Unlink" onConfirm={disconnect} onCancel={()=>setConfirmOpen(false)} />

      {/* Header — display font, tighter tracking */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[26px] font-bold tracking-tight leading-none text-zinc-100">Welcome back</h1>
          <p className="text-[13px] leading-5 text-zinc-500 mt-2 tracking-[-0.01em]">Here’s what’s happening with your workspace.</p>
        </div>
        <div className="flex items-center gap-2">
          <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} transition={{ duration: 0.15 }}>
            <Link href="/dashboard/apps" className="h-8 px-3.5 rounded-[10px] bg-white text-zinc-900 text-[13px] font-semibold tracking-[-0.01em] hover:bg-zinc-100 transition flex items-center gap-1.5 shadow-[0_1px_2px_rgba(0,0,0,0.2)]">
              <AppWindow size={13}/> New app
            </Link>
          </motion.div>
          <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} transition={{ duration: 0.15 }}>
            <Link href="/dashboard/keys" className="h-8 px-3.5 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] text-white text-[13px] font-semibold tracking-[-0.01em] transition flex items-center gap-1.5 shadow-[0_1px_2px_rgba(0,0,0,0.2),0_0_20px_rgba(220,38,38,0.15)] hover:shadow-[0_4px_16px_rgba(220,38,38,0.22),0_0_20px_rgba(220,38,38,0.18)]">
              Create keys <ArrowRight size={13}/>
            </Link>
          </motion.div>
        </div>
      </div>

      {/* Stats — staggered, depth: border white/6 + shadow + gradient */}
      <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((c)=> (
          <motion.div key={c.k} variants={item}
            whileHover={{ y: -2, transition: { duration: 0.15 } }}
            className="group relative overflow-hidden rounded-[14px] bg-[#111113] border border-white/[0.06] p-4 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] hover:border-white/[0.09] hover:shadow-[0_8px_28px_rgba(0,0,0,0.5)] transition-all">
            <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
            <div className="relative flex items-start justify-between">
              <span className="w-8 h-8 rounded-[9px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center shadow-[0_1px_2px_rgba(0,0,0,0.2)] group-hover:bg-white/[0.06] group-hover:border-white/[0.08] group-hover:shadow-[0_0_12px_rgba(255,255,255,0.04)] transition-all">
                <c.icon size={14} className="text-zinc-400 group-hover:text-zinc-200" strokeWidth={1.75}/>
              </span>
              <Link href={c.href} className="text-[11px] font-medium tracking-wide text-zinc-500 hover:text-zinc-300 flex items-center gap-1 transition">
                View <ArrowRight size={11} className="opacity-60 group-hover:translate-x-0.5 transition-transform" />
              </Link>
            </div>
            <div className="relative mt-4">
              <div className="text-[11px] font-medium tracking-wide uppercase text-zinc-500">{c.k}</div>
              <div className="text-[26px] font-bold tracking-tight leading-none text-zinc-100 mt-1.5 tabular-nums font-sans">
                {typeof c.v === "number" ? <CountUp value={c.v as number} /> : c.v}
              </div>
              <div className="text-[11px] tracking-wide text-zinc-500 mt-1.5">{c.desc}</div>
            </div>
          </motion.div>
        ))}
      </motion.div>

      {/* Workspace + Quick start — standardized spacing 4/6 */}
      <div className="grid lg:grid-cols-[360px_1fr] gap-6 items-start">
        {/* Workspace */}
        <motion.div initial={{ opacity: 0, y: 8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.4, ease: [0.16,1,0.3,1] }}
          className="rounded-[14px] bg-[#111113] border border-white/[0.06] overflow-hidden shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]">
          <div className="relative px-4 h-[48px] flex items-center justify-between border-b border-white/[0.06]">
            <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
            <div className="relative flex items-center gap-2.5 text-[13px] font-semibold tracking-[-0.01em] text-zinc-100">
              <span className="w-7 h-7 rounded-[8px] bg-red-500/10 border border-red-500/15 flex items-center justify-center shadow-[0_0_16px_rgba(220,38,38,0.18)]"><Shield size={12} className="text-[#FB7185]"/></span>
              <span className="font-display tracking-tight">Workspace</span>
            </div>
            {me?.premium && <span className="relative text-[10px] font-semibold tracking-[0.07em] uppercase px-2 py-1 rounded-full bg-amber-500/10 text-amber-300 border border-amber-500/15">Premium</span>}
          </div>

          {me ? (
            <div className="p-6 space-y-4">
              <div className="rounded-[10px] bg-[#0F0F11] border border-white/[0.06] p-4 shadow-[0_1px_2px_rgba(0,0,0,0.2)]">
                <div className="text-[10.5px] font-medium tracking-wide uppercase text-zinc-500">Signed in as</div>
                <div className="text-[13px] font-medium tracking-[-0.01em] text-zinc-100 truncate mt-1.5">{me.email}</div>
                <div className="text-[11px] font-mono tracking-[-0.02em] text-zinc-500 mt-2 flex items-center gap-1.5">
                  <motion.span animate={{ boxShadow: ["0 0 0px rgba(16,185,129,0)", "0 0 8px rgba(16,185,129,0.35)", "0 0 0px rgba(16,185,129,0)"] }} transition={{ duration: 2, repeat: Infinity }} className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> {me.ownerid}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-[10px] bg-[#0F0F11] border border-white/[0.06] p-4">
                  <div className="text-[10.5px] font-medium tracking-wide uppercase text-zinc-500">OwnerID</div>
                  <div className="text-[12px] font-mono font-medium tracking-[-0.02em] text-zinc-200 flex items-center gap-1.5 mt-2">
                    <span className="truncate">{me.ownerid}</span>
                    <button onClick={()=>copy(me.ownerid,"oid")} className="w-6 h-6 rounded-[7px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center hover:bg-white/[0.06] shrink-0 transition">
                      {copied==="oid" ? <Check size={11} className="text-emerald-400"/> : <Copy size={11} className="text-zinc-500"/>}
                    </button>
                  </div>
                </div>
                <div className="rounded-[10px] bg-[#0F0F11] border border-white/[0.06] p-4">
                  <div className="text-[10.5px] font-medium tracking-wide uppercase text-zinc-500">Version</div>
                  <div className="text-[12px] font-mono text-zinc-300 mt-2">{me.version}</div>
                  <Link href="/dashboard/settings" className="text-[11px] font-medium text-[#FB7185] hover:text-[#FDA4AF] mt-2 inline-flex items-center gap-1 transition"><Sliders size={11}/> Manage</Link>
                </div>
              </div>

              <div className="rounded-[10px] bg-[#0F0F11] border border-white/[0.06] p-4">
                <div className="flex items-center justify-between">
                  <span className="text-[10.5px] font-medium tracking-wide uppercase text-zinc-500">Secret</span>
                  <span className="flex items-center gap-1.5">
                    <motion.button whileTap={{ scale: 0.92 }} onClick={()=> setShowSecret(!showSecret)} className="w-7 h-7 rounded-[7px] bg-white/[0.04] border border-white/[0.06] hover:bg-white/[0.06] flex items-center justify-center transition">
                      {showSecret ? <EyeOff size={12} className="text-zinc-500"/> : <Eye size={12} className="text-zinc-500"/>}
                    </motion.button>
                    <motion.button whileTap={{ scale: 0.95 }} onClick={()=>copy(me.secret,"sec")} className="h-7 px-2 rounded-[7px] bg-white/[0.04] border border-white/[0.06] hover:bg-white/[0.06] text-[11px] font-medium text-zinc-400 hover:text-zinc-200 flex items-center gap-1 transition">
                      {copied==="sec"?<Check size={11} className="text-emerald-400"/>:<Copy size={11}/>} {copied==="sec"?"Copied":"Copy"}
                    </motion.button>
                  </span>
                </div>
                <div className="mt-3 h-8 rounded-[8px] bg-[#09090B] border border-white/[0.06] flex items-center px-3 font-mono text-[11px] tracking-[-0.02em] overflow-hidden">
                  <span className={`truncate ${showSecret ? "text-zinc-300" : "text-zinc-600 tracking-[0.18em]"}`}>{showSecret ? me.secret : "••••••••••••••••••••••••••••••••"}</span>
                </div>
                <p className="text-[11px] leading-4 text-zinc-500 mt-2">Hidden by default. Reveal only when needed.</p>
              </div>

              <div className="flex items-center gap-2">
                <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-medium border ${me.discord_linked ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/15 shadow-[0_0_10px_rgba(16,185,129,0.12)]":"bg-white/[0.04] text-zinc-500 border-white/[0.06]"}`}>
                  <motion.span animate={me.discord_linked ? { boxShadow: ["0 0 0px rgba(16,185,129,0)", "0 0 8px rgba(16,185,129,0.45)", "0 0 0px rgba(16,185,129,0)"] } : undefined} transition={{ duration: 2, repeat: Infinity }} className={`w-1.5 h-1.5 rounded-full ${me.discord_linked ? "bg-emerald-400" : "bg-zinc-600"}`} /> {me.discord_linked ? "Discord linked" : "Discord not linked"}
                </span>
                {me.discord_linked ? (
                  <motion.button whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} onClick={()=>setConfirmOpen(true)} disabled={disconnecting} className="text-[11px] font-medium px-2.5 py-1 rounded-full bg-red-500/10 hover:bg-red-500/15 text-[#FB7185] border border-red-500/15 flex items-center gap-1">
                    {disconnecting ? <Loader2 size={11} className="animate-spin"/> : <Unlink size={11}/>} Disconnect
                  </motion.button>
                ) : (
                  <span className="text-[11px] text-zinc-500">Link via <code className="px-1.5 py-0.5 rounded-[6px] bg-white/[0.04] border border-white/[0.06] font-mono text-[11px]">/connect</code></span>
                )}
              </div>

              <motion.div whileHover={{ scale: 1.01 }} whileTap={{ scale: 0.99 }}>
                <Link href="/dashboard/settings" className="flex items-center justify-center h-8 rounded-[10px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[12.5px] font-medium text-zinc-300 hover:text-zinc-100 transition shadow-[0_1px_2px_rgba(0,0,0,0.2)]">
                  Manage account <ArrowRight size={12} className="ml-1 opacity-60" />
                </Link>
              </motion.div>
            </div>
          ) : (
            <div className="p-8 text-center space-y-4">
              <EmptyWorkspaceIllustration />
              <div className="space-y-1.5">
                <p className="text-[13px] font-medium tracking-tight text-zinc-300">Not signed in</p>
                <p className="text-[12px] leading-4 text-zinc-500 max-w-[220px] mx-auto">Sign in to view your workspace, apps and credentials.</p>
              </div>
              <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }}>
                <Link href="/signin" className="inline-flex h-8 px-4 rounded-[10px] bg-[#DC2626] text-white text-[13px] font-semibold items-center shadow-[0_0_20px_rgba(220,38,38,0.15)] hover:shadow-[0_0_24px_rgba(220,38,38,0.22)]">Sign in</Link>
              </motion.div>
            </div>
          )}
        </motion.div>

        {/* Right column */}
        <div className="space-y-6">
          {/* Get started */}
          <motion.div initial={{ opacity: 0, y: 8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.4, delay: 0.1 }}
            className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-6 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]">
            <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none rounded-[14px]" />
            <div className="relative flex items-center gap-2">
              <span className="w-7 h-7 rounded-[8px] bg-amber-500/10 border border-amber-500/15 flex items-center justify-center shadow-[0_0_12px_rgba(245,158,11,0.12)]"><Zap size={13} className="text-amber-400"/></span>
              <span className="text-[13px] font-semibold tracking-tight text-zinc-100 font-display">Get started</span>
              <span className="ml-auto text-[11px] tracking-wide text-zinc-500">3 steps • ~30 seconds</span>
            </div>
            <motion.div variants={container} initial="hidden" whileInView="show" viewport={{ once: true }} className="relative mt-4 grid sm:grid-cols-3 gap-4">
              {[
                {n:"1", t:"Create app", d:"One per product", href:"/dashboard/apps"},
                {n:"2", t:"Add plan", d:"Free / Pro • levels", href:"/dashboard/subs"},
                {n:"3", t:"Issue license", d:"In one click", href:"/dashboard/keys"},
              ].map((s, idx)=>(
                <motion.div key={s.n} variants={item}>
                  <Link href={s.href} className="group flex flex-col gap-3 rounded-[10px] bg-[#0F0F11] hover:bg-white/[0.03] border border-white/[0.06] hover:border-white/[0.09] p-4 transition shadow-[0_1px_2px_rgba(0,0,0,0.2)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.3)]">
                    <motion.div
                      initial={{ scale: 0.6, opacity: 0 }}
                      whileInView={{ scale: 1, opacity: 1 }}
                      viewport={{ once: true }}
                      transition={{ delay: 0.2 + idx * 0.08, type: "spring", stiffness: 300, damping: 18 }}
                      className="w-7 h-7 rounded-full bg-[#DC2626] text-white text-[11px] font-bold flex items-center justify-center shadow-[0_0_12px_rgba(220,38,38,0.22)]"
                    >
                      {s.n}
                    </motion.div>
                    <div>
                      <div className="text-[13px] font-semibold tracking-tight text-zinc-100 group-hover:text-white transition">{s.t}</div>
                      <div className="text-[11px] tracking-wide text-zinc-500 mt-1">{s.d}</div>
                    </div>
                  </Link>
                </motion.div>
              ))}
            </motion.div>
            <div className="relative mt-4 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] px-4 py-3 flex items-start gap-3">
              <BookOpen size={14} className="text-zinc-600 mt-0.5 shrink-0"/>
              <span className="text-[12px] leading-5 text-zinc-500">
                Tip: All Discord commands are also here. Try <b className="font-medium text-zinc-300">Keys → Ban / Reset HWID</b> or <b className="font-medium text-zinc-300">Settings → Update secret</b> without touching Discord.
              </span>
            </div>
          </motion.div>

          {/* What you can do */}
          <motion.div initial={{ opacity: 0, y: 8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.4, delay: 0.15 }}
            className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-6 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]">
            <div className="absolute inset-0 bg-gradient-to-b from-white/[0.015] to-transparent pointer-events-none rounded-[14px]" />
            <div className="relative text-[13px] font-semibold tracking-tight text-zinc-100 font-display">What you can do here</div>
            <motion.div variants={container} initial="hidden" whileInView="show" viewport={{ once: true }} className="relative mt-4 grid sm:grid-cols-2 gap-4">
              {[
                {icon: Shield, title:"Licenses & HWID", desc:"Per-key lock, reset, ban, extend", color:"text-[#FB7185]"},
                {icon: Layers, title:"Plans", desc:"Shared levels, default auto", color:"text-zinc-400"},
                {icon: Key, title:"Variables", desc:"Remote config, no redeploy", color:"text-zinc-400"},
                {icon: Users, title:"Users", desc:"Username logins, same flow", color:"text-zinc-400"},
              ].map(f=>(
                <motion.div key={f.title} variants={item} className="flex gap-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] p-4 hover:border-white/[0.08] transition">
                  <span className="w-8 h-8 rounded-[9px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center shrink-0 shadow-[0_1px_2px_rgba(0,0,0,0.2)]">
                    <f.icon size={14} className={f.color}/>
                  </span>
                  <div className="min-w-0">
                    <div className="text-[12.5px] font-semibold tracking-tight text-zinc-100 leading-none">{f.title}</div>
                    <div className="text-[11px] leading-4 text-zinc-500 mt-1.5">{f.desc}</div>
                  </div>
                </motion.div>
              ))}
            </motion.div>
            <div className="relative mt-4 flex items-center gap-2">
              <motion.a whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} href="https://discord.gg/raff" target="_blank" className="h-8 px-3 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[12px] font-medium text-zinc-400 hover:text-zinc-200 flex items-center gap-1.5"><ExternalLink size={12}/> Support</motion.a>
              <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }}>
                <Link href="/dashboard/apps" className="h-8 px-3 rounded-full bg-red-500/10 hover:bg-red-500/15 border border-red-500/15 text-[12px] font-medium text-[#FB7185] flex items-center gap-1.5 shadow-[0_0_12px_rgba(220,38,38,0.12)]">Explore <ArrowRight size={12}/></Link>
              </motion.div>
            </div>
          </motion.div>
        </div>
      </div>

      <motion.div initial={{ opacity: 0 }} whileInView={{ opacity: 1 }} viewport={{ once: true }} className="rounded-[10px] bg-[#111113] border border-white/[0.06] px-4 py-3 flex items-center justify-center gap-2 text-[11px] text-zinc-500 shadow-[0_1px_2px_rgba(0,0,0,0.2)]">
        <Sparkles size={12} className="text-zinc-600" />
        Updates sync instantly between Discord and web. Prefer Discord? All features work there too: <code className="px-1.5 py-0.5 rounded-[6px] bg-white/[0.04] border border-white/[0.06] font-mono text-[11px] text-zinc-400">/help</code>
      </motion.div>
    </motion.div>
  );
}
