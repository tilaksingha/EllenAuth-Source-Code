"use client";
import { useEffect, useState } from "react";
import { Users, Plus, Search, AlertCircle, Loader2, Shield, Trash2, Ban, RotateCcw, Edit3, RefreshCw, Check, MoreHorizontal, Info, Clock3 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal, PromptModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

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
        className="w-3.5 h-3.5 rounded-full bg-white/[0.06] border border-white/[0.06] flex items-center justify-center hover:bg-white/[0.10] transition"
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

export default function UsersPage() {
  const [apps,setApps]=useState<any[]>([]); const [appName,setApp]=useState("");
  const [username,setUsername]=useState(""); const [password,setPassword]=useState(""); const [sub,setSub]=useState("default");
  const [subsList,setSubsList]=useState<any[]>([]); const [subsLoading,setSubsLoading]=useState(false);
  const [users,setUsers]=useState<any[]>([]); const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(true);
  const [err,setErr]=useState<string|null>(null); const [msg,setMsg]=useState<string|null>(null); const [search,setSearch]=useState(""); const [expanded,setExpanded]=useState<string|null>(null);
  const [confirm,setConfirm]=useState<{open:boolean, title:string, message:string, onConfirm:()=>void} | null>(null);
  const [promptOpen,setPromptOpen]=useState<{open:boolean, title:string, message:string, placeholder?:string, onConfirm:(v:string)=>void} | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const [selected,setSelected]=useState<Set<string>>(new Set());
  const [bulkLoading,setBulkLoading]=useState<string|null>(null);
  const [expiryMode,setExpiryMode]=useState<"lifetime"|"custom">("lifetime");
  const [expiryDate,setExpiryDate]=useState("");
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
  const loadUsers=async(p=page)=>{
    if(!appName) return; setFetching(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/users?app_name=${encodeURIComponent(appName)}&page=${p}&pageSize=${PAGE_SIZE}`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      setUsers(d.users||[]);
      setTotal(d.total ?? d.users?.length ?? 0);
      setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.users?.length ?? 0)/PAGE_SIZE)));
      setPage(d.page ?? p);
      setSelected(new Set());
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{ loadApps().catch(()=>{}); loadSubs().catch(()=>{}); },[]);
  useEffect(()=>{ if(appName){ setPage(1); loadUsers(1).catch(()=>{}); loadSubs().catch(()=>{}); } },[appName]);
  useEffect(()=>{ setPage(1); },[search]);
  const create=async()=>{
    if(!username || !/^[A-Za-z0-9_-]{3,32}$/.test(username)) { setErr("Username 3-32 alnum _ -"); showToast("error","Invalid username"); return; }
    if(password.length<1) { setErr("Password 1+ chars"); showToast("error","Password too short"); return; } if(!appName) { setErr("Select app"); showToast("error","Select app"); return; }
    let expires_at: string|null = null;
    if(expiryMode==="custom"){
      if(!expiryDate){ setErr("Pick expiry date/time"); showToast("error","Pick expiry date/time"); return; }
      try{ expires_at = new Date(expiryDate).toISOString(); }catch{ setErr("Invalid expiry date"); showToast("error","Invalid expiry date"); return; }
    } else {
      expires_at = null;
    }
    setLoading(true); setErr(null); setMsg(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/users/create`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({app_name: appName, username, password, subscription: sub || "default", expires_at})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Create failed");
      setUsername(""); setPassword(""); setExpiryMode("lifetime"); setExpiryDate(""); setMsg(`User ${username} created`); showToast("success", `User ${username} created`); await loadUsers(1);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally{ setLoading(false); }
  };
  const doAct = async (uname:string, action:string, extra?:any)=>{
    try{
      const token=getToken();
      const map:any={
        ban:"/api/web/users/ban",
        unban:"/api/web/users/unban",
        delete:"/api/web/users/delete",
        reset:"/api/web/users/reset-hwid",
        edit:"/api/web/users/edit"
      };
      const ep=map[action];
      if(!ep) throw new Error("Unknown action");
      const r=await fetch(ep, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({app_name:appName, username: uname, ...extra})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Failed"); setMsg(d.message); showToast("success", d.message); await loadUsers(page);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); }
  };
  const ask = (title:string, message:string, onConfirm:()=>void)=>{
    setConfirm({open:true, title, message, onConfirm: ()=>{ setConfirm(null); onConfirm(); }});
  };
  const filtered = users.filter(u=> !search || u.username.toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length>0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;
  const handlePageChange=(newPage:number)=>{
    if(isSearching) setPage(newPage);
    else loadUsers(newPage);
  };
  const toggleSelect=(u:string)=>{ const ns=new Set(selected); if(ns.has(u)) ns.delete(u); else ns.add(u); setSelected(ns); };
  const toggleSelectAll=()=>{ if(selected.size===paginated.length) setSelected(new Set()); else setSelected(new Set(paginated.map(p=>p.username))); };
  const bulkAction=async(act:string)=>{
    if(selected.size===0) return;
    ask(`Bulk ${act} ${selected.size} users?`, `This will ${act} ${selected.size} selected users. ${act==="delete"?"This cannot be undone.":""}`, async()=>{
      setBulkLoading(act);
      try{ for(const u of Array.from(selected)){ await doAct(u, act); } showToast("success", `Bulk ${act} done`); setSelected(new Set()); await loadUsers(page);} finally{ setBulkLoading(null); }
    });
  };
  return (
    <div className="space-y-6 max-w-6xl">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}
      {promptOpen && <PromptModal open={promptOpen.open} title={promptOpen.title} message={promptOpen.message} placeholder={promptOpen.placeholder || "New password"} onConfirm={(v)=>{ const cb=promptOpen.onConfirm; setPromptOpen(null); cb(v); }} onCancel={()=>setPromptOpen(null)} />}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div><h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2 tracking-tight"><Users size={20} className="text-brand"/> Users</h1><p className="text-sm text-zinc-500 mt-1">Full parity: create, list, ban, delete, reset HWID, edit. Quick actions and bulk selection available.</p></div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/[0.06] font-medium text-zinc-400">{total} users • Page {page} of {totalPages}</span>
      </div>
      <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-5 space-y-4 shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
        <div className="relative grid md:grid-cols-[140px_1fr_1fr_170px_auto] gap-3 items-end">
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500">App *</label><select value={appName} onChange={e=>setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)]"><option value="">Select app</option>{apps.map(a=> <option key={a.id} value={a.name}>{a.name}</option>)}</select></div>
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Username * <FieldTip text="3–32 characters, letters, numbers, underscore or hyphen. Must be unique per app." /></label><input value={username} onChange={e=>setUsername(e.target.value)} placeholder="alice" className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)]" /></div>
          <div><label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Password * <FieldTip text="1–64 characters. Hashed securely, never stored in plain text. Use a strong password or generate one." /></label><input value={password} onChange={e=>setPassword(e.target.value)} type="password" placeholder="1+ chars" className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)]" /></div>
          <div>
            <label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Sub <FieldTip text="Subscription plan / level for new user. Same levels as keys — controls access. Shared across apps. Fetched from your plans." /></label>
            {subsList.length===0 && !subsLoading ? (
              <select disabled className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm text-zinc-500"><option>No plans yet — add one first</option></select>
            ) : (
              <select value={sub} onChange={e=>setSub(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.45)]">
                {subsList.map((s:any)=> <option key={s.id} value={s.name}>{s.name} — lvl {s.level}</option>)}
              </select>
            )}
          </div>
          <motion.button whileHover={{scale:1.02}} whileTap={{scale:0.97}} onClick={create} disabled={loading || !appName} className="px-5 py-3 rounded-[10px] bg-[#DC2626] hover:bg-[#B91C1C] shadow-[0_0_20px_rgba(220,38,38,0.15)] disabled:opacity-40 text-white text-sm font-semibold flex items-center justify-center gap-2 h-[46px]">{loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Create</motion.button>
        </div>
        <div className="relative flex flex-wrap items-center gap-3">
          <label className="text-[11px] font-medium tracking-wide uppercase text-zinc-500 flex items-center">Expiry <FieldTip text="Lifetime = never expires. Set date = ISO-8601 expiry, checked on login (403 if expired). Stored as UTC datetime. Frontend sends null for lifetime, ISO string for date." /></label>
          <div className="flex items-center gap-2 ml-2">
            <label className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-medium cursor-pointer ${expiryMode==="lifetime"?"bg-white/[0.06] border-white/[0.10] text-zinc-100":"bg-transparent border-white/[0.06] text-zinc-500 hover:text-zinc-300"}`}><input type="radio" name="expiry" checked={expiryMode==="lifetime"} onChange={()=>setExpiryMode("lifetime")} className="accent-[#DC2626] w-3 h-3" /> Lifetime</label>
            <label className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-medium cursor-pointer ${expiryMode==="custom"?"bg-white/[0.06] border-white/[0.10] text-zinc-100":"bg-transparent border-white/[0.06] text-zinc-500 hover:text-zinc-300"}`}><input type="radio" name="expiry" checked={expiryMode==="custom"} onChange={()=>setExpiryMode("custom")} className="accent-[#DC2626] w-3 h-3" /> Set date</label>
          </div>
          {expiryMode==="custom" && <input type="datetime-local" value={expiryDate} onChange={e=>setExpiryDate(e.target.value)} className="px-3 py-2 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm text-zinc-200 focus:outline-none focus:border-[rgba(220,38,38,0.45)]" />}
          <span className="text-[11px] text-zinc-500 ml-auto hidden sm:inline flex items-center gap-1"><Clock3 size={12}/> {expiryMode==="lifetime"?"User never expires":"Pick UTC datetime"}</span>
        </div>
        {err && <div className="flex items-center gap-2 px-3 py-2 rounded-[10px] bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14}/>{err}</div>}
        {msg && <div className="flex items-center gap-2 px-3 py-2 rounded-[10px] bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-300"><Check size={14}/>{msg}</div>}
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search username..." className="w-full pl-9 pr-3 py-2.5 rounded-[10px] bg-[#0F0F11] border border-white/[0.06] text-sm focus:outline-none focus:border-[rgba(220,38,38,0.35)]"/></div>
        <button onClick={()=>loadUsers(page)} className="p-2.5 rounded-[10px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06]"><RefreshCw size={14}/></button>
      </div>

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

      {!fetching && paginated.length>0 && (
        <div className="flex items-center gap-2 px-1">
          <label className="flex items-center gap-2 text-xs text-zinc-500 cursor-pointer select-none">
            <input type="checkbox" checked={selected.size===paginated.length && paginated.length>0} onChange={toggleSelectAll} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626]" />
            Select all {selected.size>0 && `(${selected.size}/${paginated.length})`}
          </label>
          <span className="text-[11px] text-zinc-600 ml-auto">Quick actions: Reset / Ban / Delete per row</span>
        </div>
      )}

      {fetching ? <div className="space-y-2">{[1,2,3].map(i=> <div key={i} className="h-14 rounded-[14px] bg-[#111113] border border-white/[0.06] animate-pulse"/> )}</div> : filtered.length===0 ? (
        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-10 text-center shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)]"><div className="w-12 h-12 rounded-full bg-white/[0.04] border border-white/[0.06] flex items-center justify-center mx-auto"><Users size={18} className="text-zinc-500"/></div><div className="font-medium mt-3 text-zinc-100">No users</div><p className="text-sm text-zinc-500">{search?`No users match "${search}"`:`Create users for ${appName||"your app"}.`}</p></div>
      ) : (
        <>
          <div className="space-y-2">
            {paginated.map((u,i)=>(
              <motion.div key={u.username||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.015}} className={`group relative overflow-hidden rounded-[14px] bg-[#111113] border p-4 hover:shadow-[0_8px_24px_rgba(0,0,0,0.35)] transition ${selected.has(u.username)?"border-[#DC2626]/20 bg-[#18181B]":"border-white/[0.06] hover:border-white/[0.09]"}`}>
                <div className="absolute inset-0 bg-gradient-to-b from-white/[0.02] to-transparent pointer-events-none" />
                <div className="relative flex items-center gap-3">
                  <input type="checkbox" checked={selected.has(u.username)} onChange={()=>toggleSelect(u.username)} className="w-3.5 h-3.5 rounded-[4px] bg-[#0F0F11] border-white/[0.10] accent-[#DC2626]" />
                  <span className="w-7 h-7 rounded-full bg-white/[0.04] border border-white/[0.06] flex items-center justify-center text-xs font-bold text-zinc-300 shrink-0">{u.username[0].toUpperCase()}</span>
                  <span className="font-mono text-sm font-medium flex-1 truncate text-zinc-100">{u.username}</span>
                  <span className="text-xs px-2 py-1 rounded-full bg-[#BE123C]/10 border border-[#BE123C]/15 text-[#FDA4AF] hidden sm:inline">{u.subscription||"default"}</span>
                  {u.banned && <span className="text-xs px-2 py-1 rounded-full bg-red-500/10 border border-red-500/20 text-red-300">banned</span>}
                  {u.status==="expired" && <span className="text-xs px-2 py-1 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-300">expired</span>}
                  <span className="text-[11px] font-mono text-zinc-500 hidden md:inline">{u.expires_at ? new Date(u.expires_at).toLocaleDateString() : "Lifetime"}</span>
                  <span className="text-[11px] font-mono text-zinc-500 hidden lg:inline">{u.hwid ? u.hwid.slice(0,12)+"…":"—"}</span>
                  <div className="flex items-center gap-1 ml-1">
                    <motion.button whileTap={{scale:0.93}} title="Reset HWID" onClick={()=>ask(`Reset HWID for ${u.username}?`, `Reset HWID for "${u.username}"? They can login from new PC.`, ()=>doAct(u.username,"reset"))} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.08] border border-white/[0.06] flex items-center justify-center text-zinc-500 hover:text-zinc-200"><RotateCcw size={12}/></motion.button>
                    <motion.button whileTap={{scale:0.93}} title={u.banned?"Unban":"Ban"} onClick={()=> u.banned ? doAct(u.username,"unban") : ask(`Ban ${u.username}?`, `Ban user "${u.username}"? They will not be able to login.`, ()=>doAct(u.username,"ban"))} className={`w-7 h-7 rounded-[8px] border flex items-center justify-center ${u.banned?"bg-emerald-500/10 border-emerald-500/15 text-emerald-300 hover:bg-emerald-500/15":"bg-red-500/10 border-red-500/15 text-red-300 hover:bg-red-500/15"}`}>{u.banned?<Check size={12}/>:<Ban size={12}/>}</motion.button>
                    <motion.button whileTap={{scale:0.93}} title="Change password" onClick={()=>setPromptOpen({open:true, title:`New password for ${u.username}`, message:"Enter new password (1-64 chars)", placeholder:"new password", onConfirm:(v)=>{ if(!v || v.length<1) { showToast("error","Password 1+ chars"); return; } if(v.length>64){ showToast("error","Password max 64"); return; } doAct(u.username,"edit",{new_password:v}); }})} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-zinc-400 hover:text-zinc-200 flex items-center justify-center"><Edit3 size={12}/></motion.button>
                    <motion.button whileTap={{scale:0.93}} title="Delete" onClick={()=>ask(`Delete ${u.username}?`, `Delete user "${u.username}"? This cannot be undone.`, ()=>doAct(u.username,"delete"))} className="w-7 h-7 rounded-[8px] bg-red-500/10 hover:bg-red-500/15 border border-red-500/20 text-red-400 flex items-center justify-center"><Trash2 size={12}/></motion.button>
                    <button onClick={()=> setExpanded(expanded===u.username?null:u.username)} className="w-7 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] flex items-center justify-center ml-1"><MoreHorizontal size={12} className="text-zinc-500"/></button>
                  </div>
                </div>
                {expanded===u.username && (
                  <div className="relative mt-3 pt-3 border-t border-white/[0.06] flex flex-wrap gap-1.5">
                    <button onClick={()=>ask(`Ban ${u.username}?`, `Ban user "${u.username}"? They will not be able to login.`, ()=>doAct(u.username,"ban"))} className="px-2.5 py-1.5 rounded-[8px] bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-300 text-xs flex items-center gap-1"><Ban size={12}/> Ban</button>
                    <button onClick={()=>doAct(u.username,"unban")} className="px-2.5 py-1.5 rounded-[8px] bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/20 text-emerald-300 text-xs flex items-center gap-1"><Check size={12}/> Unban</button>
                    <button onClick={()=>ask(`Reset HWID for ${u.username}?`, `Reset HWID for "${u.username}"? They can login from new PC.`, ()=>doAct(u.username,"reset"))} className="px-2.5 py-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1 text-zinc-300"><RotateCcw size={12}/> Reset HWID</button>
                    <button onClick={()=>ask(`Delete ${u.username}?`, `Delete user "${u.username}"? This cannot be undone.`, ()=>doAct(u.username,"delete"))} className="px-2.5 py-1.5 rounded-[8px] bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-300 text-xs flex items-center gap-1"><Trash2 size={12}/> Delete</button>
                    <button onClick={()=>setPromptOpen({open:true, title:`New password for ${u.username}`, message:"Enter new password (1-64 chars)", placeholder:"new password", onConfirm:(v)=>{ if(!v || v.length<1) { showToast("error","Password 1+ chars"); return; } if(v.length>64){ showToast("error","Password max 64"); return; } doAct(u.username,"edit",{new_password:v}); }})} className="px-2.5 py-1.5 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1 text-zinc-300"><Edit3 size={12}/> Password</button>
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
