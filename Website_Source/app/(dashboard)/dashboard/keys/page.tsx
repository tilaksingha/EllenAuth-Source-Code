"use client";
import { useEffect, useState } from "react";
import { Key, Plus, Search, Copy, Check, AlertCircle, Loader2, RefreshCw, Shield, Trash2, Ban, Pause, RotateCcw, Edit3, MoreHorizontal, Info, Clock3 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal, PromptModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

// Tooltip for fields
function FieldTip({ text }: { text: string }) {
  const [open, setOpen] = useState(false);
  return (
    <span className="relative inline-flex align-middle ml-1.5">
      <button
        type="button"
        onMouseEnter={() => setOpen(true)}
        onMouseLeave={() => setOpen(false)}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        className="w-3.5 h-3.5 rounded-full bg-white/[0.06] border border-white/[0.06] flex items-center justify-center hover:bg-white/[0.10] hover:border-white/[0.08] transition"
        aria-label="Info"
      >
        <Info size={8} className="text-zinc-500" strokeWidth={2.5} />
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 4, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 4, scale: 0.97 }}
            transition={{ duration: 0.14, ease: [0.16, 1, 0.3, 1] }}
            className="absolute left-1/2 -translate-x-1/2 bottom-full mb-2 w-[220px] p-2.5 rounded-[10px] bg-zinc-900 border border-zinc-800 text-[11px] leading-4 text-zinc-300 shadow-[0_8px_24px_rgba(0,0,0,0.5)] z-30 pointer-events-none"
          >
            {text}
            <span className="absolute left-1/2 -translate-x-1/2 -bottom-1 w-2 h-2 bg-zinc-900 border-r border-b border-zinc-800 rotate-45" />
          </motion.div>
        )}
      </AnimatePresence>
    </span>
  );
}

export default function KeysPage() {
  const [apps,setApps]=useState<any[]>([]); const [appName,setApp]=useState("");
  const [keys,setKeys]=useState<any[]>([]); const [amount,setAmount]=useState(1); const [sub,setSub]=useState("default");
  const [subsList,setSubsList]=useState<any[]>([]); const [subsLoading,setSubsLoading]=useState(false);
  const [customKey,setCustomKey]=useState(""); const [customKeyError,setCustomKeyError]=useState<string|null>(null);
  const [expiryMode,setExpiryMode]=useState<"lifetime"|"custom">("lifetime");
  const [expiryDate,setExpiryDate]=useState("");
  const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(true);
  const [err,setErr]=useState<string|null>(null); const [msg, setMsg]=useState<string|null>(null); const [search,setSearch]=useState(""); const [copied,setCopied]=useState<string|null>(null);
  const [expanded, setExpanded]=useState<string|null>(null);
  const [confirm,setConfirm]=useState<{open:boolean, title:string, message:string, onConfirm:()=>void} | null>(null);
  const [prompt,setPrompt]=useState<{open:boolean, title:string, message:string, placeholder?:string, onConfirm:(v:string)=>void} | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const [selected,setSelected]=useState<Set<string>>(new Set());
  const [bulkLoading,setBulkLoading]=useState<string|null>(null);
  const { showToast } = useToast();
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;

  const loadApps=async()=>{
    const token=getToken(); const r=await fetch(`/api/web/apps?page=1&pageSize=100`, {headers:{Authorization:`Bearer ${token}`}});
    const d=await r.json(); if(d.success){ setApps(d.apps||[]); if(d.apps[0] && !appName) setApp(d.apps[0].name); }
  };
  const loadSubs=async()=>{
    setSubsLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/subs?page=1&pageSize=100`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(d.success){ setSubsList(d.subs||[]); if(d.subs?.length && !sub) setSub(d.subs[0].name); if(d.subs?.length && sub && !d.subs.find((s:any)=>s.name===sub)) setSub(d.subs[0].name); }
    }catch{} finally{ setSubsLoading(false); }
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
      setSelected(new Set());
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{ loadApps().catch(()=>{}); loadSubs().catch(()=>{}); },[]);
  useEffect(()=>{ if(appName){ setPage(1); loadKeys(1).catch(()=>{}); loadSubs().catch(()=>{}); } },[appName]);
  useEffect(()=>{ setPage(1); },[search]);
  // Task 2: Custom suffix validation — raw suffix appended to RAFF-
  useEffect(()=>{
    if(!customKey.trim()){ setCustomKeyError(null); return; }
    const v = customKey.trim();
    // Strip RAFF- if user pasted full key (backward compat)
    const suffix = v.toUpperCase().startsWith("RAFF-") ? v.slice(5) : v;
    const re = /^[A-Za-z0-9_-]{1,32}$/;
    if(!re.test(suffix)) setCustomKeyError("Suffix must be 1-32 chars: A-Z, a-z, 0-9, '_' or '-'. Will be stored as RAFF-{suffix}. Example: my-key_123");
    else setCustomKeyError(null);
  },[customKey]);

  const copy=async(txt:string, id:string)=>{ try{ await navigator.clipboard.writeText(txt); setCopied(id); setTimeout(()=>setCopied(null),1200); showToast("success","Copied");}catch{ showToast("error","Copy failed");} };
  const create=async()=>{
    if(!appName) { setErr("Select app"); showToast("error","Select app"); return; }
    if(customKey.trim() && customKeyError) { setErr(customKeyError); showToast("error", customKeyError); return; }
    if(customKey.trim() && amount !== 1) setAmount(1);
    let expires_at: string|null = null;
    if(expiryMode==="custom"){
      if(!expiryDate){ setErr("Pick expiry date/time"); showToast("error","Pick expiry date/time"); return; }
      try{ expires_at = new Date(expiryDate).toISOString(); }catch{ setErr("Invalid expiry date"); showToast("error","Invalid expiry date"); return; }
    }
    setLoading(true); setErr(null); setMsg(null);
    try{
      const token=getToken();
      const suffixRaw = customKey.trim();
      const suffix = suffixRaw.toUpperCase().startsWith("RAFF-") ? suffixRaw.slice(5).trim() : suffixRaw.trim();
      const body:any = {app_name: appName, amount: suffix ? 1 : amount, subscription: sub || "default", expires_at};
      if(suffix) body.custom_suffix = suffix;
      const r=await fetch(`/api/web/keys/create`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify(body)});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Create failed");
      if(suffix && d.keys?.length) setCustomKey("");
      setExpiryMode("lifetime"); setExpiryDate("");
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

  const toggleSelect = (k:string)=>{
    const ns = new Set(selected); if(ns.has(k)) ns.delete(k); else ns.add(k); setSelected(ns);
  };
  const toggleSelectAll = ()=>{
    if(selected.size === paginated.length) setSelected(new Set());
    else setSelected(new Set(paginated.map(p=>p.key)));
  };
  const bulkAction = async (act:string)=>{
    if(selected.size===0) return;
    const actionName = act==="ban"?"ban":act==="delete"?"delete":act==="reset"?"reset HWID":"pause";
    ask(`Bulk ${actionName} ${selected.size} keys?`, `This will ${actionName} ${selected.size} selected keys. This cannot be undone for delete.`, async ()=>{
      setBulkLoading(act);
      try{
        for(const k of Array.from(selected)){
          await doAction(k, act);
        }
        showToast("success", `Bulk ${actionName} done for ${selected.size} keys`);
        setSelected(new Set());
        await loadKeys(page);
      }finally{ setBulkLoading(null); }
    });
  };

  return (
    <div className="space-y-6 max-w-6xl">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}
      {prompt && <PromptModal open={prompt.open} title={prompt.title} message={prompt.message} placeholder={prompt.placeholder || "Enter value"} onConfirm={(v)=>{ const cb=prompt.onConfirm; setPrompt(null); cb(v); }} onCancel={()=>setPrompt(null)} />}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div><h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2 tracking-tight"><Key size={20} className="text-brand"/> Keys</h1><p className="text-sm text-zinc-500 mt-1">Full parity: create, list, ban, pause, delete, reset HWID, edit. Use row actions and bulk selection for speed.</p></div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/[0.06] font-medium text-zinc-400">{total} keys • Page {page} of {totalPages}</span>
      </div>
      <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-5 space-y-4 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
        <div className="relative grid md:grid-cols-[1.15fr_90px_160px_1.45fr_auto] gap-3 items-end">
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500">App *</label><select value={appName} onChange={e=>setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)] focus:shadow-[0_0_0_3px_rgba(220,38,38,0.12)]"><option value="">Select app</option>{apps.map(a=> <option key={a.id} value={a.name}>{a.name}</option>)}</select></div>
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Amount <FieldTip text="Number of keys to generate (1–100). Ignored when Custom Key is set — only one custom key is created at a time." /></label><input type="number" min={1} max={100} value={amount} onChange={e=>setAmount(Math.max(1,Math.min(100,parseInt(e.target.value)||1)))} disabled={!!customKey.trim()} className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)] disabled:opacity-50 disabled:cursor-not-allowed" /></div>
          <div>
            <label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Sub <FieldTip text="Subscription plan / level for new keys. Levels gate features (higher level = more access). Fetched from your configured plans. Changes when you switch apps." /></label>
            {subsList.length===0 && !subsLoading ? (
              <select disabled className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm text-zinc-500 cursor-not-allowed">
                <option>No plans yet — add one first</option>
              </select>
            ): (
              <select value={sub} onChange={e=>setSub(e.target.value)} disabled={subsLoading} className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)]">
                {subsList.map((s:any)=> <option key={s.id} value={s.name}>{s.name} — lvl {s.level}</option>)}
              </select>
            )}
          </div>
          <div>
            <label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Custom suffix <span className="normal-case tracking-normal font-normal text-zinc-600 ml-1">(optional)</span> <FieldTip text="Leave blank to auto-generate RAFF-XXXX-XXXX-XXXX-XXXX. If set, raw suffix (1-32 chars A-Z a-z 0-9 _ -) will be stored as RAFF-{suffix}. Validates inline. Backend is single source of truth for RAFF- prefix." /></label>
            <input value={customKey} onChange={e=>setCustomKey(e.target.value)} placeholder="custom suffix (optional)" className={`w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border text-sm font-mono tracking-[-0.02em] focus:outline-none placeholder:tracking-normal placeholder:text-zinc-600 ${customKeyError?"border-red-500/40 focus:border-red-500/60 focus:shadow-[0_0_0_3px_rgba(239,68,68,0.12)]":"border-white/[0.06] focus:border-[rgba(220,38,38,0.45)] focus:shadow-[0_0_0_3px_rgba(220,38,38,0.12)]"}`} />
          </div>
          <motion.button whileHover={{scale:1.02}} whileTap={{scale:0.97}} onClick={create} disabled={loading || !appName || !!customKeyError} className="px-6 py-3 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] shadow-[0_0_20px_rgba(220,38,38,0.15)] disabled:opacity-40 text-white text-sm font-semibold flex items-center justify-center gap-2 h-[46px]">{loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Create</motion.button>
        </div>
        <div className="relative flex flex-wrap items-center gap-3">
          <label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Expiry <FieldTip text="Lifetime = never expires. Set date = ISO-8601 expiry for license, checked on license auth (403 if expired). Lifetime = expires_at null." /></label>
          <div className="flex items-center gap-2 ml-2">
            <label className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-medium cursor-pointer ${expiryMode==="lifetime"?"bg-white/[0.06] border-white/[0.10] text-zinc-100":"bg-transparent border-white/[0.06] text-zinc-500 hover:text-zinc-300"}`}><input type="radio" name="exp_keys" checked={expiryMode==="lifetime"} onChange={()=>setExpiryMode("lifetime")} className="accent-[#DC2626] w-3 h-3" /> Lifetime</label>
            <label className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-medium cursor-pointer ${expiryMode==="custom"?"bg-white/[0.06] border-white/[0.10] text-zinc-100":"bg-transparent border-white/[0.06] text-zinc-500 hover:text-zinc-300"}`}><input type="radio" name="exp_keys" checked={expiryMode==="custom"} onChange={()=>setExpiryMode("custom")} className="accent-[#DC2626] w-3 h-3" /> Set date</label>
          </div>
          {expiryMode==="custom" && <input type="datetime-local" value={expiryDate} onChange={e=>setExpiryDate(e.target.value)} className="px-3 py-2 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm text-zinc-200 focus:outline-none focus:border-[rgba(220,38,38,0.45)]" />}
        </div>
        {customKeyError && <div className="flex items-center gap-2 px-3 py-2 rounded-[10px] bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14}/>{customKeyError}</div>}
        {err && <div className="flex items-center gap-2 px-3 py-2 rounded-[10px] bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14}/>{err}</div>}
        {msg && <div className="flex items-center gap-2 px-3 py-2 rounded-[10px] bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-300"><Check size={14}/>{msg}</div>}
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search key/sub/status..." className="w-full pl-9 pr-3 py-2.5 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.35)]"/></div>
        <button onClick={()=>loadKeys(page)} className="p-2.5 rounded-[10px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] transition"><RefreshCw size={14}/></button>
      </div>

      {/* Bulk bar */}
      <AnimatePresence>
        {selected.size>0 && (
          <motion.div initial={{opacity:0, y:-6}} animate={{opacity:1, y:0}} exit={{opacity:0, y:-6}} className="flex flex-wrap items-center gap-2 p-3 rounded-[12px] bg-[#18181B] border border-white/[0.06] shadow-[0_4px_16px_rgba(0,0,0,0.4)]">
            <span className="text-xs font-medium text-zinc-300 px-2">{selected.size} selected</span>
            <div className="w-px h-4 bg-white/[0.06]" />
            <button onClick={()=>bulkAction("ban")} disabled={!!bulkLoading} className="h-7 px-3 rounded-full bg-red-500/10 hover:bg-red-500/15 border border-red-500/15 text-red-300 text-xs font-medium flex items-center gap-1.5"><Ban size={12}/> {bulkLoading==="ban"?<Loader2 size={12} className="animate-spin"/>:"Ban"}</button>
            <button onClick={()=>bulkAction("reset")} disabled={!!bulkLoading} className="h-7 px-3 rounded-full bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-zinc-300 text-xs font-medium flex items-center gap-1.5"><RotateCcw size={12}/> {bulkLoading==="reset"?<Loader2 size={12} className="animate-spin"/>:"Reset HWID"}</button>
            <button onClick={()=>bulkAction("delete")} disabled={!!bulkLoading} className="h-7 px-3 rounded-full bg-red-500/15 hover:bg-red-500/20 border border-red-500/20 text-red-300 text-xs font-medium flex items-center gap-1.5"><Trash2 size={12}/> {bulkLoading==="delete"?<Loader2 size={12} className="animate-spin"/>:"Delete"}</button>
            <button onClick={()=>setSelected(new Set())} className="ml-auto text-xs text-zinc-500 hover:text-zinc-300 px-2">Clear</button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Select all */}
      {!fetching && paginated.length>0 && (
        <div className="flex items-center gap-2 px-1">
          <label className="flex items-center gap-2 text-xs text-zinc-500 cursor-pointer select-none">
            <input type="checkbox" checked={selected.size===paginated.length && paginated.length>0} onChange={toggleSelectAll} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] text-[#DC2626] focus:ring-0 focus:ring-offset-0 accent-[#DC2626]" />
            Select all {selected.size>0 && `(${selected.size}/${paginated.length})`}
          </label>
          <span className="text-[11px] text-zinc-600 ml-auto">Quick actions: hover row for Reset / Ban / Pause / Extend / Delete</span>
        </div>
      )}

      {fetching ? <div className="space-y-2">{[1,2,3].map(i=> <div key={i} className="h-16 rounded-[14px] bg-[#111113] border border-white/[0.06] animate-pulse"/> )}</div> : filtered.length===0 ? (
        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-10 text-center shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]"><div className="w-12 h-12 rounded-full bg-white/[0.04] border border-white/[0.06] flex items-center justify-center mx-auto"><Key size={18} className="text-zinc-500"/></div><div className="font-medium mt-3 text-zinc-100">No keys</div><p className="text-sm text-zinc-500">{search?`No keys match "${search}"`:`Create keys for ${appName||"your app"}.`}</p></div>
      ) : (
        <>
          <div className="space-y-2">
            {paginated.map((k,i)=>(
              <motion.div key={k.key||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.015}} className={`group relative overflow-hidden rounded-[14px] bg-[#111113] border p-4 hover:shadow-[0_8px_24px_rgba(0,0,0,0.35)] transition ${selected.has(k.key)?"border-[#DC2626]/20 bg-[#18181B]":"border-white/[0.06] hover:border-white/[0.09]"} `}>
                <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
                <div className="relative flex flex-wrap items-center gap-2">
                  <input type="checkbox" checked={selected.has(k.key)} onChange={()=>toggleSelect(k.key)} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626] shrink-0" />
                  <span className="font-mono text-xs font-bold truncate flex-1 tracking-[-0.02em] text-zinc-100">{k.key}</span>
                  <button onClick={()=>copy(k.key, k.key)} className="p-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] transition">{copied===k.key ? <Check size={12} className="text-emerald-400"/> : <Copy size={12} className="text-zinc-500"/>}</button>
                  <span className="text-xs px-2 py-1 rounded-full bg-[#BE123C]/10 border border-[#BE123C]/15 text-[#FDA4AF]">{k.subscription||"default"}</span>
                  <span className={`text-xs px-2 py-1 rounded-full border ${k.status==="banned"?"bg-red-500/10 border-red-500/20 text-red-300": k.status==="paused"?"bg-amber-500/10 border-amber-500/20 text-amber-300":"bg-emerald-500/10 border-emerald-500/20 text-emerald-300"}`}>{k.status}</span>

                  {/* Row-level quick actions — visible on hover + always on mobile */}
                  <div className="flex items-center gap-1 ml-1">
                    <motion.button whileTap={{scale:0.93}} title="Reset HWID" onClick={()=>ask(`Reset HWID?`, `Reset HWID for "${k.key}"? Next use will bind new PC.`, ()=>doAction(k.key,"reset"))} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.08] border border-white/[0.06] hover:border-white/[0.10] flex items-center justify-center text-zinc-500 hover:text-zinc-200 transition"><RotateCcw size={12}/></motion.button>
                    <motion.button whileTap={{scale:0.93}} title={k.status==="banned"?"Unban":"Ban"} onClick={()=> k.status==="banned" ? doAction(k.key,"unban") : ask(`Ban ${k.key.slice(0,12)}?`, `Ban key "${k.key}"? It will be blocked.`, ()=>doAction(k.key,"ban"))} className={`w-7 h-7 rounded-[8px] border flex items-center justify-center transition ${k.status==="banned"?"bg-emerald-500/10 hover:bg-emerald-500/15 border-emerald-500/15 text-emerald-300":"bg-red-500/10 hover:bg-red-500/15 border-red-500/15 text-red-300"}`}>{k.status==="banned"?<Check size={12}/>:<Ban size={12}/>}</motion.button>
                    <motion.button whileTap={{scale:0.93}} title="Pause" onClick={()=>ask(`Pause ${k.key.slice(0,12)}?`, `Pause key "${k.key}"?`, ()=>doAction(k.key,"pause"))} className="w-7 h-7 rounded-[8px] bg-amber-500/10 hover:bg-amber-500/15 border border-amber-500/15 flex items-center justify-center text-amber-300 transition"><Pause size={12}/></motion.button>
                    <motion.button whileTap={{scale:0.93}} title="Extend" onClick={()=>setPrompt({open:true, title:"Extend license", message:`Extend expiry for ${k.key.slice(0,12)} by how many days? (0 = lifetime, e.g. 30)`, placeholder:"30", onConfirm:(v)=>{ const n=parseInt(v); if(isNaN(n)) return; doAction(k.key,"edit",{extend_days:n}); }})} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] flex items-center justify-center text-zinc-400 hover:text-zinc-200 transition"><Clock3 size={12}/></motion.button>
                    <motion.button whileTap={{scale:0.93}} title="Delete" onClick={()=>ask(`Delete ${k.key.slice(0,12)}?`, `Delete key "${k.key}"? This cannot be undone.`, ()=>doAction(k.key,"delete"))} className="w-7 h-7 rounded-[8px] bg-red-500/10 hover:bg-red-500/15 border border-red-500/20 flex items-center justify-center text-red-400 hover:text-red-300 transition"><Trash2 size={12}/></motion.button>
                    <button onClick={()=> setExpanded(expanded===k.key?null:k.key)} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] flex items-center justify-center ml-1"><MoreHorizontal size={12} className="text-zinc-500"/></button>
                  </div>
                </div>
                <div className="relative flex flex-wrap items-center gap-2 mt-2 text-[11px] text-zinc-500">
                  <span>lvl {k.level}</span><span>•</span><span>uses {k.uses||0}</span><span>•</span><span>hwid {k.hwid ? k.hwid.slice(0,16)+"…":"—"}</span><span>•</span><span>{k.expires_at? new Date(k.expires_at).toLocaleDateString():"lifetime"}</span>
                </div>
                {expanded===k.key && (
                  <div className="relative mt-3 pt-3 border-t border-white/[0.06] flex flex-wrap gap-1.5">
                    <button onClick={()=>ask(`Ban ${k.key.slice(0,12)}?`, `Ban key "${k.key}"? It will be blocked.`, ()=>doAction(k.key,"ban"))} className="px-2.5 py-1.5 rounded-[8px] bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-300 text-xs flex items-center gap-1"><Ban size={12}/> Ban</button>
                    <button onClick={()=>doAction(k.key,"unban")} className="px-2.5 py-1.5 rounded-[8px] bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/20 text-emerald-300 text-xs flex items-center gap-1"><Check size={12}/> Unban</button>
                    <button onClick={()=>ask(`Pause ${k.key.slice(0,12)}?`, `Pause key "${k.key}"?`, ()=>doAction(k.key,"pause"))} className="px-2.5 py-1.5 rounded-[8px] bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/20 text-amber-300 text-xs flex items-center gap-1"><Pause size={12}/> Pause</button>
                    <button onClick={()=>ask(`Reset HWID?`, `Reset HWID for "${k.key}"? Next use will bind new PC.`, ()=>doAction(k.key,"reset"))} className="px-2.5 py-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1 text-zinc-300"><RotateCcw size={12}/> Reset HWID</button>
                    <button onClick={()=>ask(`Delete ${k.key.slice(0,12)}?`, `Delete key "${k.key}"? This cannot be undone.`, ()=>doAction(k.key,"delete"))} className="px-2.5 py-1.5 rounded-[8px] bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-300 text-xs flex items-center gap-1"><Trash2 size={12}/> Delete</button>
                    <button onClick={()=>setPrompt({open:true, title:"Edit note", message:`Note for ${k.key.slice(0,12)}`, placeholder:"Note", onConfirm:(v)=>doAction(k.key,"edit",{note:v})})} className="px-2.5 py-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1 text-zinc-300"><Edit3 size={12}/> Note</button>
                    <button onClick={()=>setPrompt({open:true, title:"Extend", message:"Days to extend (0 = lifetime)", placeholder:"30", onConfirm:(v)=>doAction(k.key,"edit",{extend_days: parseInt(v) || 0})})} className="px-2.5 py-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1 text-zinc-300"><Clock3 size={12}/> Extend</button>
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
