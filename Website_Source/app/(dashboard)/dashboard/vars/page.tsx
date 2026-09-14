"use client";
import { useEffect, useState } from "react";
import { Settings, Plus, Search, AlertCircle, Loader2, Shield, Copy, Check, RefreshCw, Lock, Globe } from "lucide-react";
import { motion } from "framer-motion";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

export default function VarsPage() {
  const [apps,setApps]=useState<any[]>([]); const [appName,setApp]=useState("raff2");
  const [varId,setVar]=useState(""); const [value,setValue]=useState(""); const [authed,setAuthed]=useState(false);
  const [vars,setVars]=useState<any[]>([]); const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(false);
  const [err,setErr]=useState<string|null>(null); const [search,setSearch]=useState(""); const [copied,setCopied]=useState<string|null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
  const loadApps=async()=>{
    try{
      const token=getToken(); const r=await fetch(`/api/web/apps?page=1&pageSize=100`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(d.success){ setApps(d.apps||[]); if(d.apps[0]) setApp(d.apps[0].name); }
    }catch{}
  };
  const loadVars=async(p=page)=>{
    if(!appName) return;
    setFetching(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/vars?app_name=${encodeURIComponent(appName)}&page=${p}&pageSize=${PAGE_SIZE}`, {headers:{Authorization:`Bearer ${token}`}}).catch(()=>null);
      if(r && r.ok){
        const d=await r.json(); setVars(d.vars||[]); setTotal(d.total ?? d.vars?.length ?? 0); setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.vars?.length ?? 0)/PAGE_SIZE))); setPage(d.page ?? p);
      } else { setVars([]); setTotal(0); setTotalPages(1); }
    }catch{ setVars([]); } finally{ setFetching(false); }
  };
  useEffect(()=>{ loadApps().catch(()=>{}); },[]);
  useEffect(()=>{ if(appName){ setPage(1); loadVars(1).catch(()=>{}); } },[appName]);
  useEffect(()=>{ setPage(1); },[search]);
  const copy=async(txt:string, id:string)=>{ try{ await navigator.clipboard.writeText(txt); setCopied(id); setTimeout(()=>setCopied(null),1400);}catch{} };
  const save=async()=>{
    if(!appName || !varId.trim() || value==null) return setErr("app_name, var_id, value required");
    setLoading(true); setErr(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/vars/set`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({app_name: appName, var_id: varId.trim(), value, authed})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      setVar(""); setValue(""); await loadVars(1);
    }catch(e:any){ const msg = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running? Check RAFF_API and run: python main.py on port 8000" : e.message; setErr(msg); } finally{ setLoading(false); }
  };
  const filtered = vars.filter(v=> !search || v.var_id?.toLowerCase().includes(search.toLowerCase()) || v.value?.toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length>0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;
  const handlePageChange=(newPage:number)=>{ if(isSearching) setPage(newPage); else loadVars(newPage); };
  return (
    <div className="space-y-6 max-w-6xl font-outfit">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2 font-outfit tracking-tight"><Settings size={20} className="text-brand"/> Vars</h1>
          <p className="text-sm text-[var(--text)]/60 mt-1 font-outfit">Global & per-user vars — parity with EllenAuth <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">var</code>/<code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">setvar</code>/<code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">getvar</code> + <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">fetchStats</code>. Use <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">VarAsync</code> in C#.</p>
        </div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-[var(--glass)] border border-[var(--border)] font-outfit font-medium">{total} vars {appName?`• ${appName}`:""} • Page {page} of {totalPages}</span>
      </div>

      <div className="glass rounded-xl p-5 space-y-4">
        <div className="font-semibold text-sm flex items-center gap-2 font-outfit"><Plus size={14} className="text-emerald-400"/> Set variable</div>
        <div className="grid md:grid-cols-[160px_1fr] gap-3">
          <div>
            <label className="text-xs text-[var(--text)]/60 font-outfit font-medium">App <span className="text-red-400">*</span></label>
            <select value={appName} onChange={e=>setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit">
              {apps.map(a=> <option key={a.id} value={a.name}>{a.name}</option>)}
              {apps.length===0 && <option value="raff2">raff2</option>}
            </select>
          </div>
          <div className="grid grid-cols-[1fr_auto] gap-3 items-end">
            <div>
              <label className="text-xs text-[var(--text)]/60 font-outfit font-medium">var_id <span className="text-red-400">*</span></label>
              <input value={varId} onChange={e=>setVar(e.target.value)} placeholder="e.g. announcement, config_url" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" />
            </div>
            <label className="flex items-center gap-2 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-xs cursor-pointer h-[46px] mt-6 font-outfit">
              <input type="checkbox" checked={authed} onChange={e=>setAuthed(e.target.checked)} className="rounded" />
              <span className="flex items-center gap-1"><Lock size={12}/> authed</span>
            </label>
          </div>
        </div>
        <div>
          <label className="text-xs text-[var(--text)]/60 font-outfit font-medium">value <span className="text-red-400">*</span></label>
          <textarea value={value} onChange={e=>setValue(e.target.value)} placeholder="Value — can be JSON, URL, message…" rows={3} className="w-full mt-1.5 px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus resize-none font-outfit" />
        </div>
        <div className="flex gap-2">
          <button onClick={save} disabled={loading || !varId.trim()} className="px-6 py-3 rounded-xl bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 disabled:opacity-40 text-sm font-semibold flex items-center gap-2 transition font-outfit text-white">
            {loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Set var
          </button>
          <span className="text-[11px] text-[var(--text)]/30 self-center font-outfit">{authed ? "Requires valid session to fetch" : "Public — no auth needed to fetch"}</span>
        </div>
        {err && <div className="flex items-start gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-200 font-outfit"><AlertCircle size={14}/>{err}</div>}
      </div>

      <div className="flex items-center gap-3">
        <div className="flex-1 relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/>
          <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search var_id or value…" className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit"/>
        </div>
        <button onClick={()=>loadVars(page)} className="p-2.5 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><RefreshCw size={14}/></button>
      </div>

      {fetching ? (
        <div className="h-24 glass rounded-xl animate-pulse" />
      ) : filtered.length===0 ? (
        <div className="glass rounded-xl p-10 text-center space-y-3">
          <div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><Settings size={18} className="text-[var(--text)]/40"/></div>
          <div className="font-medium font-outfit">No vars yet</div>
          <p className="text-sm text-[var(--text)]/40 font-outfit">Create one above. Fetch via <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">POST /api/v1/{"{app}"}/var</code> with var_id (and session_token if authed).</p>
          <div className="flex justify-center gap-2 pt-2 text-xs font-outfit">
            <span className="px-2 py-1 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center gap-1"><Globe size={10}/> public if authed=false</span>
            <span className="px-2 py-1 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-300 flex items-center gap-1"><Lock size={10}/> private if authed=true</span>
          </div>
        </div>
      ) : (
        <>
          <div className="grid md:grid-cols-2 gap-3">
            {paginated.map((v,i)=>(
              <motion.div key={v.var_id||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4 space-y-2 hover:bg-[var(--bg-soft)]/50 transition">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm font-bold">{v.var_id}</span>
                  <span className={`text-[11px] px-1.5 py-0.5 rounded border font-outfit ${v.authed?"bg-amber-500/10 border-amber-500/20 text-amber-300":"bg-emerald-500/10 border-emerald-500/20 text-emerald-300"}`}>{v.authed?"authed":"public"}</span>
                </div>
                <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] font-mono text-xs break-all text-[var(--text)]/70">{v.value}</div>
                <div className="flex gap-2">
                  <button onClick={()=>copy(v.value, v.var_id)} className="flex-1 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center justify-center gap-1 font-outfit">{copied===v.var_id?<><Check size={10}/> copied</>:<><Copy size={10}/> copy value</>}</button>
                  <button onClick={()=>{ setVar(v.var_id); setValue(v.value); setAuthed(!!v.authed); window.scrollTo({top:0, behavior:"smooth"}); }} className="px-3 py-1.5 rounded-lg bg-brand/15 hover:bg-brand/25 border border-brand/20 text-xs font-outfit">Edit</button>
                </div>
              </motion.div>
            ))}
          </div>
          <Pagination page={displayPage} totalPages={displayTotalPages} total={displayTotal} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
        </>
      )}

      <div className="glass rounded-xl p-4 flex gap-2.5 text-xs leading-relaxed font-outfit">
        <Shield size={14} className="text-brand mt-0.5"/>
        <span className="text-[var(--text)]/50">C# usage: <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">await auth.VarAsync("your_var_id")</code> (or with session). Per-user vars: <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">SetVarAsync / GetVarAsync</code> with session_token.</span>
      </div>
    </div>
  );
}
