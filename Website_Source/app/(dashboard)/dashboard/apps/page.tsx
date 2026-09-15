"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { AppWindow, Copy, Check, Plus, Trash2, Search, AlertCircle, Loader2, Shield, Key, Sparkles, RefreshCw, BarChart3, Ban, Activity, Edit3 } from "lucide-react";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal, PromptModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";
import { BulkActionBar } from "../../../../components/BulkActionBar";

const PAGE_SIZE = 15;

export default function AppsPage() {
  const [apps, setApps] = useState<any[]>([]);
  const [name, setName] = useState(""); const [version, setVersion] = useState("1.0");
  const [loading, setLoading] = useState(false); const [fetching, setFetching] = useState(true);
  const [err, setErr]=useState<string|null>(null); const [msg, setMsg]=useState<string|null>(null);
  const [search,setSearch]=useState(""); const [copied,setCopied]=useState<string|null>(null);
  const [stats, setStats]=useState<any>(null); const [statsApp, setStatsApp]=useState<string|null>(null);
  const [confirm, setConfirm]=useState<{open:boolean, title:string, message:string, onConfirm:()=>void} | null>(null);
  const [prompt, setPrompt]=useState<{open:boolean, title:string, message:string, placeholder?:string, onConfirm:(v:string)=>void} | null>(null);
  const [page, setPage]=useState(1); const [total, setTotal]=useState(0); const [totalPages, setTotalPages]=useState(1);
  const [selected, setSelected]=useState<Set<string>>(new Set());
  const [bulkLoading, setBulkLoading]=useState<string|null>(null);
  const { showToast } = useToast();
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;

  const load = async (p = page) => {
    setFetching(true); setErr(null);
    try{
      const token = getToken(); if(!token){ setErr("Not signed in. Please sign in."); setFetching(false); return; }
      const r = await fetch(`/api/web/apps?page=${p}&pageSize=${PAGE_SIZE}`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json(); if(!r.ok) throw new Error(d.detail || d.message || "Failed to load apps");
      setApps(d.apps || []);
      setTotal(d.total ?? d.apps?.length ?? 0);
      setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.apps?.length ?? 0)/PAGE_SIZE)));
      setPage(d.page ?? p);
      setSelected(new Set());
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running? Run: python main.py on port 8000" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{ load(1).catch(()=>{}); },[]);
  // Reset page when search changes for client-side pagination
  useEffect(()=>{ setPage(1); },[search]);
  const copy = async (txt:string, key:string)=>{ try{ await navigator.clipboard.writeText(txt); setCopied(key); setTimeout(()=>setCopied(null),1400); showToast("success", "Copied to clipboard");}catch{ showToast("error","Copy failed");} };
  const create = async () => {
    if(!name.trim() || name.trim().length<2) { setErr("App name must be 2+ characters"); showToast("error","App name must be 2+ characters"); return; }
    if(!/^[A-Za-z0-9 _-]{2,64}$/.test(name)) { setErr("App name: letters, numbers, space, _ - only"); showToast("error","Invalid app name"); return; }
    setLoading(true); setErr(null); setMsg(null);
    try{
      const token=getToken();
      const r = await fetch(`/api/web/apps/create`, { method:"POST", headers: {"Content-Type":"application/json", Authorization: `Bearer ${token}`}, body: JSON.stringify({name: name.trim(), version: version.trim() || "1.0"})});
      const d = await r.json(); if(!r.ok) throw new Error(d.detail || d.message || "Create failed");
      setName(""); setMsg(`Created ${d.app.name}`); showToast("success", `App ${d.app.name} created`); await load(1);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally{ setLoading(false); }
  };
  const del = (appName:string)=>{
    setConfirm({open:true, title:`Delete "${appName}"?`, message:`Delete app "${appName}" and ALL its keys, users, vars, sessions, blacklists? This cannot be undone.`, onConfirm: async ()=>{
      setConfirm(null);
      try{
        const token=getToken();
        const r=await fetch(`/api/web/apps/delete`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({name:appName})});
        const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Delete failed");
        setMsg(d.message); showToast("success", d.message); await load(page);
      }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
    }});
  };
  const regen = (appName:string, what:string)=>{
    setConfirm({open:true, title:`Regenerate ${what}?`, message:`Regenerate ${what} for "${appName}"? Old value will be invalid. Update your SDK immediately!`, onConfirm: async ()=>{
      setConfirm(null);
      try{
        const token=getToken();
        const r=await fetch(`/api/web/apps/regen`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({name:appName, what})});
        const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Regen failed");
        setMsg(`Regenerated ${what} for ${appName}`); showToast("success", `Regenerated ${what}`); await load(page);
      }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
    }});
  };
  const showStats = async (appName:string)=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/app-stats?app_name=${encodeURIComponent(appName)}`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed"); setStats(d.stats); setStatsApp(appName);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
  };
  const updateVersion = async (appName:string, newVersion:string)=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/apps/version`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({app_name: appName, version: newVersion})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      setMsg(d.message); showToast("success", d.message); await load(page);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
  };
  const toggleSelect = (name:string)=>{ const ns=new Set(selected); if(ns.has(name)) ns.delete(name); else ns.add(name); setSelected(ns); };
  const toggleSelectAll = ()=>{ if(selected.size===paginated.length) setSelected(new Set()); else setSelected(new Set(paginated.map(a=>a.name))); };
  const bulkDelete = async ()=>{
    if(selected.size===0) return;
    setConfirm({open:true, title:`Bulk delete ${selected.size} apps?`, message:`Delete ${selected.size} selected apps and ALL their keys, users, vars, sessions, blacklists? This cannot be undone.`, onConfirm: async ()=>{
      setConfirm(null); setBulkLoading("delete");
      try{
        const token=getToken();
        for(const n of Array.from(selected)){
          const r=await fetch(`/api/web/apps/delete`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({name:n})});
          const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Delete failed");
        }
        showToast("success", `Deleted ${selected.size} apps`); setSelected(new Set()); await load(1);
      }catch(e:any){ setErr(e.message); showToast("error", e.message); } finally{ setBulkLoading(null); }
    }});
  };
  const filtered = apps.filter(a=> !search || a.name.toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length > 0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;

  const handlePageChange = (newPage:number)=>{
    if(isSearching){
      setPage(newPage);
    } else {
      load(newPage);
    }
  };

  return (
    <div className="space-y-6 max-w-6xl">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}
      {prompt && <PromptModal open={prompt.open} title={prompt.title} message={prompt.message} placeholder={prompt.placeholder || "Enter value"} onConfirm={(v)=>{ const cb=prompt.onConfirm; setPrompt(null); cb(v); }} onCancel={()=>setPrompt(null)} />}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2"><span className="w-8 h-8 rounded-[9px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center"><AppWindow size={16} className="text-zinc-400"/></span> Applications</h1>
          <p className="text-sm text-zinc-500 mt-1.5 tracking-[-0.01em]">Full parity with Discord: create, list, info, delete, regen, stats, blacklist & sessions.</p>
        </div>
        <span className="text-xs px-3 py-1.5 rounded-full bg-white/[0.04] border border-white/[0.06] font-medium tracking-wide text-zinc-400">{total} apps • Page {page} of {totalPages}</span>
      </div>

      <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-6 space-y-4 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
        <div className="relative grid md:grid-cols-[1fr_140px_auto] gap-4 items-end">
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500">App name *</label><input value={name} onChange={e=>setName(e.target.value)} placeholder="MyAwesomeApp" className="w-full mt-2 px-3.5 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm input-focus" /></div>
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500">Version</label><input value={version} onChange={e=>setVersion(e.target.value)} placeholder="1.0" className="w-full mt-2 px-3.5 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm input-focus" /></div>
          <motion.button whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} transition={{ duration: 0.15 }} onClick={create} disabled={loading || !name.trim()} className="px-6 py-3 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] disabled:opacity-40 text-sm font-semibold flex items-center justify-center gap-2 h-[46px] text-white shadow-[0_0_20px_rgba(220,38,38,0.15)] hover:shadow-[0_0_20px_rgba(220,38,38,0.22)]">{loading ? <Loader2 size={16} className="animate-spin"/> : <Plus size={16}/>} Create</motion.button>
        </div>
        {err && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-600 dark:text-red-200 font-outfit"><AlertCircle size={14}/>{err}</div>}
        {msg && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-200 font-outfit"><Check size={14}/>{msg}</div>}
      </div>

      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search apps..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
        <button onClick={()=>load(page)} className="px-4 py-2.5 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs font-outfit font-medium">Refresh</button>
      </div>

      {!fetching && paginated.length>0 && (
        <div className="flex items-center gap-2 px-1">
          <label className="flex items-center gap-2 text-xs text-zinc-500 cursor-pointer select-none">
            <input type="checkbox" checked={selected.size===paginated.length && paginated.length>0} onChange={toggleSelectAll} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626]" />
            Select all {selected.size>0 && `(${selected.size}/${paginated.length})`}
          </label>
        </div>
      )}
      <BulkActionBar selectedCount={selected.size} onClear={()=> setSelected(new Set())} actions={[
        {label: `Delete (${selected.size})`, variant: "danger" as const, icon: <Trash2 size={12}/>, onClick: bulkDelete, loading: bulkLoading==="delete"},
      ]} />

      {stats && (
        <div className="glass rounded-xl p-4">
          <div className="flex items-center justify-between"><span className="font-semibold text-sm font-outfit">Stats: {statsApp}</span><button onClick={()=>setStats(null)} className="text-xs px-2 py-1 rounded bg-[var(--glass)] border border-[var(--border)] font-outfit">Close</button></div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-3 text-xs font-outfit">
            <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Total keys</div><div className="text-lg font-bold">{stats.total}</div><div className="text-[var(--text)]/30">{stats.active} active • {stats.banned} banned • {stats.paused} paused</div></div>
            <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Users</div><div className="text-lg font-bold">{stats.users}</div></div>
            <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Sessions</div><div className="text-lg font-bold">{stats.sessions}</div></div>
            <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Vars / Blocks</div><div className="text-lg font-bold">{stats.vars} / {stats.blacklists}</div></div>
          </div>
        </div>
      )}

      {fetching ? <div className="grid md:grid-cols-2 gap-4">{[1,2,3].map(i=> <div key={i} className="h-36 glass rounded-xl animate-pulse" />)}</div> : filtered.length===0 ? (
        <div className="glass rounded-xl p-10 text-center"><div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><AppWindow size={18} className="text-[var(--text)]/40"/></div><div className="font-medium mt-3 font-outfit">No apps</div><p className="text-sm text-[var(--text)]/40 font-outfit">{search ? `No apps match "${search}"` : "Create your first app above."}</p></div>
      ) : (
        <>
          <div className="grid md:grid-cols-2 gap-4">
            {paginated.map((a,i)=> (
              <motion.div key={a.id} initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className={`glass rounded-xl p-5 space-y-3 ${selected.has(a.name) ? "border-brand/20 bg-brand/5" : ""}`}>
                <div className="flex items-start justify-between gap-2">
                  <div className="font-semibold flex items-center gap-2 font-outfit"><input type="checkbox" checked={selected.has(a.name)} onChange={()=> toggleSelect(a.name)} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626]" /><span className="w-7 h-7 rounded-lg bg-brand/15 border border-brand/20 flex items-center justify-center"><AppWindow size={12} className="text-brand"/></span>{a.name} <button onClick={()=> setPrompt({open:true, title:`Update version for ${a.name}`, message:`Current v${a.version} — enter new version (1-32 chars)`, placeholder: a.version, onConfirm:(v)=>{ if(!v.trim()){ showToast("error","Version required"); return; } if(v.length>32){ showToast("error","Version 1-32 chars"); return; } updateVersion(a.name, v.trim()); }})} className="text-xs px-1.5 py-0.5 rounded bg-[var(--glass)] border border-[var(--border)] font-mono hover:bg-brand/10 hover:border-brand/20 hover:text-brand flex items-center gap-1 transition">v{a.version} <Edit3 size={10} className="opacity-60"/></button></div>
                  <span className="text-[11px] px-2 py-1 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-300 border border-emerald-500/20 font-outfit font-medium">enabled</span>
                </div>
                <div className="text-xs font-mono text-[var(--text)]/40 flex items-center gap-1">ownerid {a.ownerid} <button onClick={()=>copy(a.ownerid, a.id+"-oid")} className="p-1 rounded hover:bg-[var(--glass)]">{copied===a.id+"-oid"?<Check size={12} className="text-emerald-500"/>:<Copy size={12}/>}</button></div>
                <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="flex justify-between text-[11px] text-[var(--text)]/40 font-outfit">secret <button onClick={()=>copy(a.secret, a.id+"-sec")} className="px-2 py-1 rounded bg-[var(--glass)] text-xs font-outfit">{copied===a.id+"-sec"?<Check size={10}/>:<Copy size={10}/>} copy</button></div><div className="font-mono text-[11px] break-all text-[var(--text)]/60 mt-1">{a.secret.slice(0,32)}…</div></div>
                <div className="text-xs text-[var(--text)]/30 font-outfit">seller_key {a.seller_key?.slice(0,16)}… <button onClick={()=>copy(a.seller_key, a.id+"-sk")} className="ml-1 p-1 rounded hover:bg-[var(--glass)]">{copied===a.id+"-sk"?<Check size={10}/>:<Copy size={10}/>}</button> • id {a.id.slice(0,8)}…</div>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <button onClick={()=>showStats(a.name)} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><BarChart3 size={12}/> Stats</button>
                  <button onClick={()=>regen(a.name, "secret")} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><RefreshCw size={12}/> Secret</button>
                  <button onClick={()=>regen(a.name, "seller_key")} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs font-outfit">Seller</button>
                  <a href={`/dashboard/keys?app=${encodeURIComponent(a.name)}`} className="px-2.5 py-1.5 rounded-lg bg-brand/15 hover:bg-brand/25 border border-brand/20 text-xs flex items-center gap-1 text-brand font-outfit"><Key size={12}/> Keys</a>
                  <a href={`/dashboard/blacklist?app=${encodeURIComponent(a.name)}`} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><Ban size={12}/> Blacklist</a>
                  <a href={`/dashboard/sessions?app=${encodeURIComponent(a.name)}`} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><Activity size={12}/> Sessions</a>
                  <button onClick={()=>del(a.name)} className="ml-auto px-2.5 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-600 dark:text-red-300 text-xs flex items-center gap-1 font-outfit"><Trash2 size={12}/> Delete</button>
                </div>
              </motion.div>
            ))}
          </div>
          <Pagination page={displayPage} totalPages={displayTotalPages} total={displayTotal} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
        </>
      )}
    </div>
  );
}
