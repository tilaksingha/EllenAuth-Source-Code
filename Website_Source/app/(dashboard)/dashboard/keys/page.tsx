"use client";
import { useEffect, useState } from "react";
import { Key, Plus, Search, Copy, Check, AlertCircle, Loader2, RefreshCw, Shield, Trash2, Ban, Pause, RotateCcw, Edit3, MoreHorizontal } from "lucide-react";
import { motion } from "framer-motion";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal, PromptModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

export default function KeysPage() {
  const [apps,setApps]=useState<any[]>([]); const [appName,setApp]=useState("");
  const [keys,setKeys]=useState<any[]>([]); const [amount,setAmount]=useState(1); const [sub,setSub]=useState("default");
  const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(true);
  const [err,setErr]=useState<string|null>(null); const [msg, setMsg]=useState<string|null>(null); const [search,setSearch]=useState(""); const [copied,setCopied]=useState<string|null>(null);
  const [expanded, setExpanded]=useState<string|null>(null);
  const [confirm,setConfirm]=useState<{open:boolean, title:string, message:string, onConfirm:()=>void} | null>(null);
  const [prompt,setPrompt]=useState<{open:boolean, title:string, message:string, onConfirm:(v:string)=>void} | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const { showToast } = useToast();
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;

  const loadApps=async()=>{
    const token=getToken(); const r=await fetch(`/api/web/apps?page=1&pageSize=100`, {headers:{Authorization:`Bearer ${token}`}});
    const d=await r.json(); if(d.success){ setApps(d.apps||[]); if(d.apps[0] && !appName) setApp(d.apps[0].name); }
  };
  const loadKeys=async(p=page)=>{
    if(!appName) return; setFetching(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/keys?app_name=${encodeURIComponent(appName)}&page=${p}&pageSize=${PAGE_SIZE}`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      setKeys(d.keys||[]);
      setTotal(d.total ?? d.keys?.length ?? 0);
      setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.keys?.length ?? 0)/PAGE_SIZE)));
      setPage(d.page ?? p);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{ loadApps().catch(()=>{}); },[]);
  useEffect(()=>{ if(appName){ setPage(1); loadKeys(1).catch(()=>{}); } },[appName]);
  useEffect(()=>{ setPage(1); },[search]);
  const copy=async(txt:string, id:string)=>{ try{ await navigator.clipboard.writeText(txt); setCopied(id); setTimeout(()=>setCopied(null),1200); showToast("success","Copied");}catch{ showToast("error","Copy failed");} };
  const create=async()=>{
    if(!appName) { setErr("Select app"); showToast("error","Select app"); return; } setLoading(true); setErr(null); setMsg(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/keys/create`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({app_name: appName, amount, subscription: sub || "default"})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Create failed");
      setMsg(`Created ${d.keys.length} keys`); showToast("success", `Created ${d.keys.length} keys`); await loadKeys(1);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally{ setLoading(false); }
  };
  const doAction = async (key:string, act:string, extra?:any)=>{
    try{
      const token=getToken();
      const map:any={ban:"/api/web/keys/ban", unban:"/api/web/keys/unban", pause:"/api/web/keys/pause", delete:"/api/web/keys/delete", reset:"/api/web/keys/reset-hwid", edit:"/api/web/keys/edit"};
      const ep=map[act] || `/api/web/keys/${act}`;
      const r=await fetch(ep, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({key, app_name:appName, ...extra})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      setMsg(d.message); showToast("success", d.message); await loadKeys(page);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
  };
  const ask = (title:string, message:string, onConfirm:()=>void)=> setConfirm({open:true, title, message, onConfirm: ()=>{ setConfirm(null); onConfirm(); }});
  const filtered = keys.filter(k=> !search || k.key.toLowerCase().includes(search.toLowerCase()) || (k.subscription||"").toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length>0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;
  const handlePageChange = (newPage:number)=>{
    if(isSearching) setPage(newPage);
    else loadKeys(newPage);
  };
  return (
    <div className="space-y-6 max-w-6xl font-outfit">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}
      {prompt && <PromptModal open={prompt.open} title={prompt.title} message={prompt.message} placeholder="Enter value" onConfirm={(v)=>{ const cb=prompt.onConfirm; setPrompt(null); cb(v); }} onCancel={()=>setPrompt(null)} />}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div><h1 className="text-2xl font-bold flex items-center gap-2 font-outfit tracking-tight"><Key size={20} className="text-brand"/> Keys</h1><p className="text-sm text-[var(--text)]/60 mt-1 font-outfit">Full parity: create, list, ban, pause, delete, reset HWID, edit.</p></div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-[var(--glass)] border border-[var(--border)] font-outfit font-medium">{total} keys • Page {page} of {totalPages}</span>
      </div>
      <div className="glass rounded-xl p-5 space-y-3">
        <div className="grid md:grid-cols-[1.2fr_100px_150px_auto] gap-3 items-end">
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">App *</label><select value={appName} onChange={e=>setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit"><option value="">Select app</option>{apps.map(a=> <option key={a.id} value={a.name}>{a.name}</option>)}</select></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">Amount</label><input type="number" min={1} max={100} value={amount} onChange={e=>setAmount(Math.max(1,Math.min(100,parseInt(e.target.value)||1)))} className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">Sub</label><input value={sub} onChange={e=>setSub(e.target.value)} placeholder="default" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <button onClick={create} disabled={loading || !appName} className="px-6 py-3 rounded-xl bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 disabled:opacity-40 text-white text-sm font-semibold flex items-center justify-center gap-2 h-[46px] font-outfit">{loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Create</button>
        </div>
        {err && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-600 dark:text-red-200 font-outfit"><AlertCircle size={14}/>{err}</div>}
        {msg && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-200 font-outfit"><Check size={14}/>{msg}</div>}
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search key/sub/status..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit"/></div>
        <button onClick={()=>loadKeys(page)} className="p-2.5 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><RefreshCw size={14}/></button>
      </div>
      {fetching ? <div className="space-y-2">{[1,2,3].map(i=> <div key={i} className="h-16 glass rounded-xl animate-pulse"/> )}</div> : filtered.length===0 ? (
        <div className="glass rounded-xl p-10 text-center"><div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><Key size={18} className="text-[var(--text)]/40"/></div><div className="font-medium mt-3 font-outfit">No keys</div><p className="text-sm text-[var(--text)]/40 font-outfit">{search?`No keys match "${search}"`:`Create keys for ${appName||"your app"}.`}</p></div>
      ) : (
        <>
          <div className="space-y-2">
            {paginated.map((k,i)=>(
              <motion.div key={k.key||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4 hover:bg-[var(--bg-soft)]/50 transition">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-xs font-bold truncate flex-1">{k.key}</span>
                  <button onClick={()=>copy(k.key, k.key)} className="p-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]">{copied===k.key ? <Check size={12} className="text-emerald-500"/> : <Copy size={12}/>}</button>
                  <span className="text-xs px-2 py-1 rounded-full bg-brand/10 border border-brand/20 text-brand font-outfit">{k.subscription||"default"}</span>
                  <span className={`text-xs px-2 py-1 rounded-full border font-outfit ${k.status==="banned"?"bg-red-500/10 border-red-500/20 text-red-600 dark:text-red-300": k.status==="paused"?"bg-amber-500/10 border-amber-500/20 text-amber-700 dark:text-amber-300":"bg-emerald-500/10 border-emerald-500/20 text-emerald-700 dark:text-emerald-300"}`}>{k.status}</span>
                  <button onClick={()=> setExpanded(expanded===k.key?null:k.key)} className="p-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><MoreHorizontal size={12}/></button>
                </div>
                <div className="flex flex-wrap items-center gap-2 mt-2 text-[11px] text-[var(--text)]/40 font-outfit">
                  <span>lvl {k.level}</span><span>•</span><span>uses {k.uses||0}</span><span>•</span><span>hwid {k.hwid ? k.hwid.slice(0,16)+"…":"—"}</span><span>•</span><span>{k.expires_at? new Date(k.expires_at).toLocaleDateString():"lifetime"}</span>
                </div>
                {expanded===k.key && (
                  <div className="mt-3 pt-3 border-t border-[var(--border)] flex flex-wrap gap-1.5">
                    <button onClick={()=>ask(`Ban ${k.key.slice(0,12)}?`, `Ban key "${k.key}"? It will be blocked.`, ()=>doAction(k.key,"ban"))} className="px-2.5 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-600 dark:text-red-300 text-xs flex items-center gap-1 font-outfit"><Ban size={12}/> Ban</button>
                    <button onClick={()=>doAction(k.key,"unban")} className="px-2.5 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/20 text-emerald-700 dark:text-emerald-300 text-xs flex items-center gap-1 font-outfit"><Check size={12}/> Unban</button>
                    <button onClick={()=>ask(`Pause ${k.key.slice(0,12)}?`, `Pause key "${k.key}"?`, ()=>doAction(k.key,"pause"))} className="px-2.5 py-1.5 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/20 text-amber-700 dark:text-amber-300 text-xs flex items-center gap-1 font-outfit"><Pause size={12}/> Pause</button>
                    <button onClick={()=>ask(`Reset HWID?`, `Reset HWID for "${k.key}"? Next use will bind new PC.`, ()=>doAction(k.key,"reset"))} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><RotateCcw size={12}/> Reset HWID</button>
                    <button onClick={()=>ask(`Delete ${k.key.slice(0,12)}?`, `Delete key "${k.key}"? This cannot be undone.`, ()=>doAction(k.key,"delete"))} className="px-2.5 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-600 dark:text-red-300 text-xs flex items-center gap-1 font-outfit"><Trash2 size={12}/> Delete</button>
                    <button onClick={()=>setPrompt({open:true, title:"Edit note", message:`Note for ${k.key.slice(0,12)}`, onConfirm:(v)=>doAction(k.key,"edit",{note:v})})} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><Edit3 size={12}/> Note</button>
                  </div>
                )}
              </motion.div>
            ))}
          </div>
          <Pagination page={displayPage} totalPages={displayTotalPages} total={displayTotal} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
        </>
      )}
    </div>
  );
}
