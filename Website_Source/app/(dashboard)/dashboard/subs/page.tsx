"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Layers, Plus, Trash2, Search, AlertCircle, Loader2, Crown, Sparkles } from "lucide-react";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";
import { BulkActionBar } from "../../../../components/BulkActionBar";

const PAGE_SIZE = 15;

export default function SubsPage() {
  const [subs,setSubs]=useState<any[]>([]); const [name,setName]=useState(""); const [level,setLevel]=useState(0);
  const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(true);
  const [err,setErr]=useState<string|null>(null); const [search,setSearch]=useState("");
  const [confirm,setConfirm]=useState<{open:boolean, name:string} | null>(null);
  const [bulkConfirm, setBulkConfirm] = useState<{open:boolean, names:string[]} | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const [selected, setSelected]=useState<Set<string>>(new Set());
  const [bulkLoading, setBulkLoading]=useState(false);
  const { showToast } = useToast();
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
  const load=async(p=page)=>{
    setFetching(true); setErr(null);
    try{
      const token=getToken(); if(!token) throw new Error("Not signed in");
      const r=await fetch(`/api/web/subs?page=${p}&pageSize=${PAGE_SIZE}`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      if(d.success){ setSubs(d.subs||[]); setTotal(d.total ?? d.subs?.length ?? 0); setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.subs?.length ?? 0)/PAGE_SIZE))); setPage(d.page ?? p); } else throw new Error(d.message||"Failed");
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{load(1).catch(()=>{});},[]);
  useEffect(()=>{ setPage(1); },[search]);
  const create=async()=>{
    if(!name.trim()) { setErr("Name required (1-64 chars)"); showToast("error","Name required"); return; }
    if(!/^[A-Za-z0-9_-]+$/.test(name)) { setErr("Name: letters, numbers, _ - only"); showToast("error","Invalid name"); return; }
    if(level<0||level>9999) { setErr("Level 0-9999"); showToast("error","Level 0-9999"); return; }
    setLoading(true); setErr(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/subs/create`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({name: name.trim(), level})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Create failed");
      setName(""); setLevel(0); showToast("success", `Subscription ${name} lvl ${level} created`); await load(1);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally{ setLoading(false); }
  };
  const remove=async()=>{
    if(!confirm) return;
    const n = confirm.name;
    setConfirm(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/subs/delete`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({name:n})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Delete failed");
      showToast("success", `Deleted ${n}`); await load(page);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
  };
  const toggleSelect=(name:string)=>{ const ns=new Set(selected); if(ns.has(name)) ns.delete(name); else ns.add(name); setSelected(ns); };
  const toggleSelectAll=()=>{ if(selected.size===paginated.length) setSelected(new Set()); else setSelected(new Set(paginated.filter(s=> s.name!=="default").map(s=> s.name))); };
  const bulkDelete=async()=>{
    if(selected.size===0 || !bulkConfirm) return;
    const names = bulkConfirm.names;
    setBulkConfirm(null); setBulkLoading(true);
    try{
      const token=getToken();
      for(const n of names){
        const r=await fetch(`/api/web/subs/delete`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({name:n})});
        const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Delete failed");
      }
      showToast("success", `Deleted ${names.length} subscriptions`); setSelected(new Set()); await load(page);
    }catch(e:any){ setErr(e.message); showToast("error", e.message); } finally{ setBulkLoading(false); }
  };
  const filtered = subs.filter(s=> !search || s.name.toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length>0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;
  const handlePageChange=(newPage:number)=>{
    if(isSearching) setPage(newPage);
    else load(newPage);
  };
  return (
    <div className="space-y-6 max-w-6xl">
      {confirm && <ConfirmModal open={confirm.open} title={`Delete "${confirm.name}"?`} message={`Delete subscription "${confirm.name}"? Keys using it will keep their level but sub will be gone. This cannot be undone.`} onConfirm={remove} onCancel={()=>setConfirm(null)} />}
      {bulkConfirm && <ConfirmModal open={bulkConfirm.open} title={`Bulk delete ${bulkConfirm.names.length} subscriptions?`} message={`Delete ${bulkConfirm.names.length} subscriptions: ${bulkConfirm.names.join(", ")}? Keys/users using these plans will keep their current level but the plan will be gone. Affected keys/users count unknown — check each plan's usage before confirming. This cannot be undone.`} onConfirm={bulkDelete} onCancel={()=>setBulkConfirm(null)} />}
      <div>
        <h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2 tracking-tight"><Layers size={20} className="text-brand"/> Subscriptions</h1>
        <p className="text-sm text-[var(--text)]/60 mt-1">Shared across all your apps — same hierarchy as applications. Default <code className="px-1.5 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">default lvl1</code> auto. Use in keys/users via <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">subscription</code> param.</p>
      </div>

      <div className="glass rounded-xl p-5 space-y-4">
        <div className="flex items-center gap-2 font-semibold text-sm"><Plus size={14} className="text-emerald-400"/> Create subscription</div>
        <div className="grid md:grid-cols-[1fr_120px_auto] gap-3 items-end">
          <div>
            <label className="text-xs text-[var(--text)]/60 font-medium">Name <span className="text-red-500">*</span></label>
            <input value={name} onChange={e=>setName(e.target.value)} placeholder="vip, premium, trial…" className="w-full mt-1.5 px-3.5 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus" />
            <p className="text-[11px] text-[var(--text)]/30 mt-1">Unique per ownerid</p>
          </div>
          <div>
            <label className="text-xs text-[var(--text)]/60 font-medium">Level 0-9999</label>
            <input type="number" min={0} max={9999} value={level} onChange={e=>setLevel(Math.max(0, Math.min(9999, parseInt(e.target.value)||0)))} className="w-full mt-1.5 px-3.5 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus" />
            <p className="text-[11px] text-[var(--text)]/30 mt-1">Higher = more access (0 = default)</p>
          </div>
          <button onClick={create} disabled={loading || !name.trim()} className="px-6 py-3 rounded-xl bg-[#DC2626] hover:bg-[#B91C1C] shadow-[0_0_20px_rgba\(220,38,38,0\.15\)] hover:shadow-[0_0_20px_rgba\(220,38,38,0\.22\)] disabled:opacity-40 text-white text-sm font-semibold flex items-center justify-center gap-2 h-[46px] transition">
            {loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Create
          </button>
        </div>
        {err && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-600 dark:text-red-200"><AlertCircle size={14}/>{err}</div>}
        <div className="text-[11px] text-[var(--text)]/30 flex items-center gap-1.5"><Crown size={12}/> Tip: Create <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">vip lvl 5</code> then use it when creating keys: subscription="vip"</div>
      </div>

      <div className="flex items-center gap-3">
        <div className="flex-1 relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/>
          <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search subscriptions…" className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus"/>
        </div>
        <span className="text-xs px-2.5 py-1.5 rounded-full bg-[var(--glass)] border border-[var(--border)] font-medium">{total} total • Page {page} of {totalPages}</span>
      </div>

      {!fetching && paginated.length>0 && (
        <div className="flex items-center gap-2 px-1">
          <label className="flex items-center gap-2 text-xs text-zinc-500 cursor-pointer select-none">
            <input type="checkbox" checked={selected.size===paginated.filter(s=> s.name!=="default").length && paginated.filter(s=> s.name!=="default").length>0} onChange={toggleSelectAll} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626]" />
            Select all (excludes default) {selected.size>0 && `(${selected.size}/${paginated.filter(s=> s.name!=="default").length})`}
          </label>
        </div>
      )}
      <BulkActionBar selectedCount={selected.size} onClear={()=> setSelected(new Set())} actions={[
        {label: `Delete (${selected.size})`, variant:"danger" as const, icon:<Trash2 size={12}/>, onClick:()=> setBulkConfirm({open:true, names: Array.from(selected)}), loading: bulkLoading},
      ]} />

      {fetching ? (
        <div className="grid md:grid-cols-3 gap-4">{[1,2,3].map(i=> <div key={i} className="h-28 glass rounded-xl animate-pulse" />)}</div>
      ) : filtered.length===0 ? (
        <div className="glass rounded-xl p-10 text-center space-y-3">
          <div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><Layers size={18} className="text-[var(--text)]/40"/></div>
          <div className="font-medium">{subs.length===0?"No subscriptions yet":"No matches"}</div>
          <p className="text-sm text-[var(--text)]/40">{subs.length===0?"Default lvl 0 exists automatically. Create vip / premium above.":"No subscription matches search"}</p>
        </div>
      ) : (
        <>
          <div className="grid md:grid-cols-3 gap-4">
            {paginated.map((s,i)=>(
              <motion.div key={s.id} initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} transition={{delay:i*0.03}} className={`glass rounded-xl p-5 hover:bg-[var(--bg-soft)]/50 transition group ${selected.has(s.name) ? "border-brand/20 bg-brand/5" : ""}`}>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2"><input type="checkbox" disabled={s.name==="default"} checked={selected.has(s.name)} onChange={()=> toggleSelect(s.name)} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626] disabled:opacity-30" /><div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand/20 to-brand-neon/20 border border-brand/20 flex items-center justify-center"><Layers size={14} className="text-brand"/></div></div>
                  <span className="text-xs px-2 py-1 rounded-full bg-brand/10 border border-brand/20 text-brand font-mono min-w-[4ch] text-center tabular-nums">lvl {String(s.level).padStart(1,'0')}</span>
                </div>
                <div className="font-semibold mt-3 flex items-center gap-2">{s.name} {s.name==="default" && <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/20">AUTO</span>}</div>
                <div className="text-xs font-mono text-[var(--text)]/40 mt-1 break-all">id {s.id.slice(0,12)}…</div>
                <div className="text-[11px] text-[var(--text)]/30 mt-1">owner {s.ownerid} • <span className="font-mono">{new Date(s.created_at).toLocaleDateString()}</span></div>
                <div className="flex gap-2 mt-3">
                  <span className="flex-1 py-1.5 rounded-lg bg-[var(--glass)] border border-[var(--border)] text-xs text-center text-[var(--text)]/60">Use: subscription="{s.name}"</span>
                  {s.name!=="default" && <button onClick={()=>setConfirm({open:true, name:s.name})} className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-300 border border-red-500/20"><Trash2 size={12}/></button>}
                </div>
              </motion.div>
            ))}
          </div>
          <Pagination page={displayPage} totalPages={displayTotalPages} total={displayTotal} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
        </>
      )}

      <div className="glass rounded-xl p-4 text-xs leading-relaxed flex gap-2.5">
        <Sparkles size={14} className="text-amber-500 mt-0.5"/>
        <span className="text-[var(--text)]/50">Keys and users inherit the subscription’s <b>level</b> automatically. Change level by deleting & recreating the sub. Shared = same name works in any app for this ownerid.</span>
      </div>
    </div>
  );
}

