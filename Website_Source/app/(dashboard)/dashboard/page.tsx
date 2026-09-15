"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { AppWindow, Key, Users, Layers, ExternalLink, Copy, Check, Shield, Zap, BookOpen, ArrowRight, AlertCircle, Loader2, Eye, EyeOff, Unlink, Sliders } from "lucide-react";
import Link from "next/link";
import { useToast } from "../../../components/Toast";
import { ConfirmModal } from "../../../components/ConfirmModal";
import { OriginError } from "../../../components/OriginError";
import { isApiDownError } from "../../../lib/api";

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
      // 1) Health-first gate: check /api/health before loading dashboard. If down → show full error page only.
      //    This ensures dashboard opens only when API is live, else error page is shown (no abnormal "—" data).
      try {
        const hCtrl = new AbortController();
        const hT = setTimeout(()=> hCtrl.abort(), 6000);
        const hRes = await fetch(`/api/health`, {cache: "no-store" as any, signal: hCtrl.signal as any}).catch(()=> null);
        clearTimeout(hT);
        if (hRes && [521,522,523,502,503,504].includes(hRes.status)) {
          if(!cancelled) { setApiDown(true); setLoading(false); }
          return;
        }
        if (!hRes) {
          // Network failure on health — API down
          if(!cancelled) { setApiDown(true); setLoading(false); }
          return;
        }
        // Health 200/401/404 etc. means API process is up — proceed to dashboard.
        // Any non-gateway status (even 500) is not origin down, so continue.
      } catch {
        // Health threw (abort etc.) — treat as not down, let stats/me decide, but don't block dashboard yet
        // We'll do secondary health confirm later if stats fails
      }
      let hadNetworkError = false;
      let statsOk = false;
      let meOk = false;
      try{
        const token = typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
        // Fetch per-user stats (scoped to ownerid) — backend filters by token, not global totals
        // Only network failure or 521/522/523/502/503/504 means origin down. 401/404/500 are NOT down (API still up).
        try{
          const headers:any = token ? {Authorization:`Bearer ${token}`} : {};
          const res = await fetch(`/api/web/stats`, {headers, cache: "no-store"} as any);
          if ([521,522,523,502,503,504].includes(res.status)) {
            hadNetworkError = true;
          } else if (res.ok) {
            const s = await res.json().catch(()=>null);
            if (s && typeof s === "object" && !Array.isArray(s)) {
              if(!cancelled) setStats(s);
              statsOk = true;
            }
          } else {
            // 401 (no token), 404, even 500 — API is still up, just auth/server error. Don't mark down.
            // Only gateway errors above are treated as down.
          }
        }catch(e:any){
          // Network failure (Failed to fetch, ECONNREFUSED) → possible down, need health confirm
          if (isApiDownError(e) || String(e).toLowerCase().includes("failed to fetch") || String(e).toLowerCase().includes("networkerror") || String(e).toLowerCase().includes("load failed")) hadNetworkError = true;
        }
        if(token){
          try{
            const r = await fetch(`/api/web/me`, {headers:{Authorization:`Bearer ${token}`}, cache: "no-store"} as any);
            if ([521,522,523,502,503,504].includes(r.status)) {
              hadNetworkError = true;
            } else if(r.ok){
              const d = await r.json();
              if(!cancelled) setMe(d);
              meOk = true;
            } else {
              // 401 etc → not down
            }
          }catch(e:any){
            if (isApiDownError(e) || String(e).toLowerCase().includes("failed to fetch")) hadNetworkError = true;
          }
        }
        // Confirm with dedicated health endpoint before showing full-page CDN error.
        // /api/health proxies to FastAPI /health and always returns 200 when API process is up.
        // This prevents false positive when /api/web/stats returns 401/500 but health is OK.
        if (hadNetworkError) {
          try {
            const hRes = await fetch(`/api/health`, {cache: "no-store"} as any).catch(()=> null);
            if (hRes && [521,522,523,502,503,504].includes(hRes.status)) {
              hadNetworkError = true; // gateway down confirmed
            } else if (hRes && hRes.ok) {
              // Health returned 200 → API is actually up, the earlier error was not origin down
              hadNetworkError = false;
            } else if (hRes && !hRes.ok) {
              // Health returned 401/404/500 but API still responded → not origin down
              hadNetworkError = false;
            } else if (!hRes) {
              // No response = network failure = still down
              hadNetworkError = true;
            }
          } catch { /* keep hadNetworkError true */ }
        }
      }catch(e:any){
        if (isApiDownError(e)) {
          // Double-check health before marking down
          try {
            const h = await fetch(`/api/health`, {cache: "no-store"} as any).then(r=>r.status).catch(()=> 521);
            if ([521,522,523,502,503,504].includes(h) || h === 521) hadNetworkError = true;
            else hadNetworkError = false;
          } catch { hadNetworkError = true; }
        }
      }
      if(!cancelled){
        // Only show full-page CDN error when we have confirmed network/gateway failure AND health also down.
        // If API is online (health 200 or 401), never show error — show dashboard as intended.
        if (hadNetworkError) setApiDown(true);
        setLoading(false);
      }
    }
    load();
    return ()=>{ cancelled=true; }
  },[]);

  const copy = async (text:string, key:string)=>{
    try{ await navigator.clipboard.writeText(text); setCopied(key); setTimeout(()=>setCopied(null), 1400); showToast("success","Copied"); }catch{ showToast("error","Copy failed"); }
  };

  const disconnect = async ()=>{
    setDisconnecting(true);
    try{
      const token=localStorage.getItem("raff_token");
      const r=await fetch(`/api/web/disconnect`, {method:"POST", headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      showToast("success","Disconnected! You can relink with /connect");
      setMe((m:any)=> ({...m, discord_id:null, discord_linked:false}));
    }catch(e:any){ showToast("error", e.message); } finally{ setDisconnecting(false); setConfirmOpen(false); }
  };

  const statCards = [
    {k:"Applications", v: stats?.apps ?? "—", icon: AppWindow, href:"/dashboard/apps", color:"from-violet-500/20 to-purple-500/20", desc:"Per workspace"},
    {k:"Licenses", v: stats?.keys ?? "—", icon: Key, href:"/dashboard/keys", color:"from-emerald-500/20 to-teal-500/20", desc:"Active licenses"},
    {k:"Users", v: stats?.users ?? "—", icon: Users, href:"/dashboard/users", color:"from-blue-500/20 to-cyan-500/20", desc:"End-users"},
    {k:"Subscriptions", v: stats?.subs ?? "—", icon: Layers, href:"/dashboard/subs", color:"from-amber-500/20 to-orange-500/20", desc:"Plans"},
  ];

  if(loading){
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-8 w-48 bg-white/5 rounded" />
        <div className="grid md:grid-cols-4 gap-4">
          {[1,2,3,4].map(i=> <div key={i} className="h-24 bg-white/5 rounded-xl" />)}
        </div>
        <div className="h-64 bg-white/5 rounded-xl" />
      </div>
    );
  }

  // --- Origin / CDN error: full-page only, no dashboard chrome (matches KeyAuth screenshot) ---
  // Layout also does full-page when apiLive===false, but this is a fallback for immediate detection
  // inside the dashboard page itself — use fixed overlay to cover sidebar/top-bar too.
  if(apiDown){
    return (
      <div className="fixed inset-0 z-[100] bg-black overflow-auto">
        <OriginError onRetry={()=> window.location.reload()} />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl">
      <ConfirmModal open={confirmOpen} title="Unlink Discord?" message="Unlink your Discord? You can relink anytime with /connect in Discord. Your apps and settings will remain." confirmText="Unlink" onConfirm={disconnect} onCancel={()=>setConfirmOpen(false)} />
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Welcome back</h1>
          <p className="text-sm text-[var(--text)]/60 mt-1">Here’s what’s happening with your workspace.</p>
        </div>
        <div className="flex items-center gap-2">
          <Link href="/dashboard/apps" className="px-4 py-2 rounded-xl bg-white text-black text-sm font-semibold hover:bg-white/90 transition flex items-center gap-1.5">
            <AppWindow size={14}/> New app
          </Link>
          <Link href="/dashboard/keys" className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-sm font-semibold transition flex items-center gap-1.5">
            Create keys <ArrowRight size={14}/>
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="grid md:grid-cols-4 gap-4">
        {statCards.map((c,i)=> (
          <motion.div key={c.k} initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} transition={{delay:i*0.04}} className="glass rounded-xl p-5 relative overflow-hidden group hover:bg-[var(--bg-soft)]/50 transition">
            <div className={`absolute inset-0 bg-gradient-to-br ${c.color} opacity-0 group-hover:opacity-100 transition`} />
            <div className="relative">
              <div className="flex items-center justify-between">
                <span className="w-8 h-8 rounded-lg bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center"><c.icon size={14} className="text-[var(--text)]/80"/></span>
                <Link href={c.href} className="text-[11px] text-[var(--text)]/40 hover:text-[var(--text)] flex items-center gap-1">View <ArrowRight size={10}/></Link>
              </div>
              <div className="text-xs text-[var(--text)]/40 mt-3">{c.k}</div>
              <div className="text-2xl font-bold mt-0.5">{c.v}</div>
              <div className="text-[11px] text-[var(--text)]/30">{c.desc}</div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Me card + Quick start */}
      <div className="grid lg:grid-cols-3 gap-4">
        {/* Me - masked */}
        <div className="lg:col-span-1 glass rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2 font-semibold text-sm">
            <Shield size={14} className="text-brand"/> Workspace
            {me?.premium && <span className="ml-auto text-[11px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 border border-amber-500/20">PREMIUM</span>}
          </div>
          {me ? (
            <div className="space-y-3">
              <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                <div className="text-[11px] text-[var(--text)]/40">Signed in as</div>
                <div className="text-sm font-medium truncate mt-1">{me.email}</div>
                <div className="text-[11px] font-mono text-[var(--text)]/30 mt-1">ID: {me.ownerid}</div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                  <div className="text-[11px] text-[var(--text)]/40">OwnerID</div>
                  <div className="text-xs font-mono font-bold flex items-center gap-1.5 mt-1">
                    <span className="truncate">{me.ownerid}</span>
                    <button onClick={()=>copy(me.ownerid,"oid")} className="p-1 rounded hover:bg-[var(--glass)] shrink-0">{copied==="oid" ? <Check size={10} className="text-emerald-500"/> : <Copy size={10}/>}</button>
                  </div>
                </div>
                <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                  <div className="text-[11px] text-[var(--text)]/40">Version</div>
                  <div className="text-xs font-mono mt-1">{me.version}</div>
                  <Link href="/dashboard/settings" className="text-[11px] text-brand hover:underline mt-1 inline-flex items-center gap-1"><Sliders size={10}/> Manage</Link>
                </div>
              </div>
              <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                <div className="text-[11px] text-[var(--text)]/40 flex items-center justify-between">
                  <span>Secret</span>
                  <span className="flex items-center gap-1">
                    <button onClick={()=> setShowSecret(!showSecret)} className="p-1 rounded hover:bg-[var(--glass)]">{showSecret ? <EyeOff size={12}/> : <Eye size={12}/>}</button>
                    <button onClick={()=>copy(me.secret,"sec")} className="text-[11px] px-1.5 py-0.5 rounded bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] flex items-center gap-1">{copied==="sec"?<Check size={10}/>:<Copy size={10}/>} copy</button>
                  </span>
                </div>
                <div className="font-mono text-xs break-all mt-1.5 flex items-center gap-2">
                  <span className={`flex-1 truncate ${showSecret ? "text-[var(--text)]/70" : "text-[var(--text)]/20 tracking-widest"}`}>{showSecret ? me.secret : "••••••••••••••••••••••••••••••••"}</span>
                </div>
                <p className="text-[11px] text-[var(--text)]/30 mt-1.5">Hidden by default. Reveal only when needed.</p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <span className={`px-2.5 py-1 rounded-full text-[11px] border ${me.discord_linked ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/20":"bg-[var(--glass)] text-[var(--text)]/40 border-[var(--border)]"}`}>
                  {me.discord_linked ? "● Discord linked" : "○ Discord not linked"}
                </span>
                {me.discord_linked ? (
                  <button onClick={()=>setConfirmOpen(true)} disabled={disconnecting} className="text-[11px] px-2.5 py-1 rounded-full bg-red-500/10 hover:bg-red-500/15 text-red-600 dark:text-red-300 border border-red-500/20 flex items-center gap-1">
                    {disconnecting ? <Loader2 size={10} className="animate-spin"/> : <Unlink size={10}/>} Disconnect
                  </button>
                ) : (
                  <span className="text-[11px] text-[var(--text)]/30">Link via <code className="px-1 py-0.5 rounded bg-[var(--glass)] border border-[var(--border)]">/connect</code></span>
                )}
              </div>
              <Link href="/dashboard/settings" className="block text-center py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs">Manage account →</Link>
            </div>
          ) : (
            <div className="py-8 text-center space-y-3">
              <AlertCircle size={20} className="mx-auto text-[var(--text)]/20"/>
              <p className="text-sm text-[var(--text)]/60">Not signed in</p>
              <Link href="/signin" className="inline-flex px-4 py-2 rounded-xl bg-brand text-white text-sm font-semibold">Sign in</Link>
            </div>
          )}
        </div>

        {/* Quick start + What's next */}
        <div className="lg:col-span-2 space-y-4">
          <div className="glass rounded-xl p-5">
            <div className="font-semibold flex items-center gap-2"><Zap size={14} className="text-amber-500"/> Get started</div>
            <div className="mt-4 grid sm:grid-cols-3 gap-3">
              {[
                {n:"1", t:"Create app", d:"One per product", href:"/dashboard/apps"},
                {n:"2", t:"Add plan", d:"Free / Pro • levels", href:"/dashboard/subs"},
                {n:"3", t:"Issue license", d:"In one click", href:"/dashboard/keys"},
              ].map(s=>(
                <Link key={s.n} href={s.href} className="p-4 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] hover:border-[var(--border)] transition group">
                  <div className="w-6 h-6 rounded-full bg-brand text-white text-xs flex items-center justify-center font-bold">{s.n}</div>
                  <div className="font-medium text-sm mt-2 group-hover:text-[var(--text)] transition">{s.t}</div>
                  <div className="text-xs text-[var(--text)]/40 mt-1">{s.d}</div>
                </Link>
              ))}
            </div>
            <div className="mt-4 p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] flex items-start gap-2.5 text-xs leading-relaxed">
              <BookOpen size={14} className="text-[var(--text)]/40 mt-0.5"/>
              <span className="text-[var(--text)]/60">
                Tip: All Discord commands are also here. Try <b className="text-[var(--text)]">Keys → Ban / Reset HWID</b> or <b className="text-[var(--text)]">Settings → Update secret</b> without touching Discord.
              </span>
            </div>
          </div>

          <div className="glass rounded-xl p-5">
            <div className="font-semibold text-sm">What you can do here</div>
            <div className="mt-3 grid sm:grid-cols-2 gap-3 text-xs">
              {[
                {icon: Shield, title:"Licenses & HWID", desc:"Per-key lock, reset, ban, extend"},
                {icon: Layers, title:"Plans", desc:"Shared levels, default auto"},
                {icon: Key, title:"Variables", desc:"Remote config, no redeploy"},
                {icon: Users, title:"Users", desc:"Username logins, same flow"},
              ].map(f=>(
                <div key={f.title} className="flex gap-2.5 p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                  <f.icon size={14} className="text-brand mt-0.5"/>
                  <div>
                    <div className="font-medium">{f.title}</div>
                    <div className="text-[var(--text)]/40">{f.desc}</div>
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              <a href="https://discord.gg/raff" target="_blank" className="px-3 py-1.5 rounded-full bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1.5 transition"><ExternalLink size={12}/> Support</a>
              <Link href="/dashboard/apps" className="px-3 py-1.5 rounded-full bg-brand/15 hover:bg-brand/25 border border-brand/20 text-brand text-xs flex items-center gap-1.5 transition">Explore →</Link>
            </div>
          </div>
        </div>
      </div>

      <div className="text-xs text-[var(--text)]/30 text-center">
        Updates sync instantly between Discord and web. Prefer Discord? All features work there too: <code className="px-1 py-0.5 rounded bg-[var(--glass)] border border-[var(--border)]">/help</code>
      </div>
    </div>
  );
}
