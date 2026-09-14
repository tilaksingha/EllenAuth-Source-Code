"use client";
import { useEffect, useState } from "react";
import { Users, Plus, Search, AlertCircle, Loader2, Shield, Trash2, Ban, RotateCcw, Edit3, RefreshCw, Check, MoreHorizontal } from "lucide-react";
import { motion } from "framer-motion";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal, PromptModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

export default function UsersPage() {
  const [apps,setApps]=useState<any[]>([]); const [appName,setApp]=useState("");
  const [username,setUsername]=useState(""); const [password,setPassword]=useState(""); const [sub,setSub]=useState("default");
  const [users,setUsers]=useState<any[]>([]); const [loading,setLoading]=useState(false); const [fetching,setFetching]=useState(true);
  const [err,setErr]=useState<string|null>(null); const [msg,setMsg]=useState<string|null>(null); const [search,setSearch]=useState(""); const [expanded,setExpanded]=useState<string|null>(null);
  const [confirm,setConfirm]=useState<{open:boolean, title:string, message:string, onConfirm:()=>void} | null>(null);
  const [promptOpen,setPromptOpen]=useState<{open:boolean, title:string, message:string, onConfirm:(v:string)=>void} | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const { showToast } = useToast();
  const getToken=()=> typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
  const loadApps=async()=>{
    const token=getToken(); const r=await fetch(`/api/web/apps?page=1&pageSize=100`, {headers:{Authorization:`Bearer ${token}`}});
    const d=await r.json(); if(d.success){ setApps(d.apps||[]); if(d.apps[0] && !appName) setApp(d.apps[0].name); }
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
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally{ setFetching(false); }
  };
  useEffect(()=>{ loadApps().catch(()=>{}); },[]);
  useEffect(()=>{ if(appName){ setPage(1); loadUsers(1).catch(()=>{}); } },[appName]);
  useEffect(()=>{ setPage(1); },[search]);
  const create=async()=>{
    if(!username || !/^[A-Za-z0-9_-]{3,32}$/.test(username)) { setErr("Username 3-32 alnum _ -"); showToast("error","Invalid username"); return; }
    if(password.length<4) { setErr("Password 4+"); showToast("error","Password too short"); return; } if(!appName) { setErr("Select app"); showToast("error","Select app"); return; }
    setLoading(true); setErr(null); setMsg(null);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/users/create`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({app_name: appName, username, password, subscription: sub || "default"})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||d.message||"Create failed");
      setUsername(""); setPassword(""); setMsg(`User ${username} created`); showToast("success", `User ${username} created`); await loadUsers(1);
    }catch(e:any){ const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally{ setLoading(false); }
  };
  const doAct = async (username:string, action:string, extra?:any)=>{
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
      const r=await fetch(ep, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({app_name:appName, username, ...extra})});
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
  return (
    <div className="space-y-6 max-w-6xl font-outfit">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}
      {promptOpen && <PromptModal open={promptOpen.open} title={promptOpen.title} message={promptOpen.message} placeholder="New password" onConfirm={(v)=>{ const cb=promptOpen.onConfirm; setPromptOpen(null); cb(v); }} onCancel={()=>setPromptOpen(null)} />}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div><h1 className="text-2xl font-bold flex items-center gap-2 font-outfit tracking-tight"><Users size={20} className="text-brand"/> Users</h1><p className="text-sm text-[var(--text)]/60 mt-1 font-outfit">Full parity: create, list, ban, delete, reset HWID, edit.</p></div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-[var(--glass)] border border-[var(--border)] font-outfit font-medium">{total} users • Page {page} of {totalPages}</span>
      </div>
      <div className="glass rounded-xl p-5 space-y-3">
        <div className="grid md:grid-cols-[140px_1fr_1fr_120px_auto] gap-3 items-end">
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">App *</label><select value={appName} onChange={e=>setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit"><option value="">Select app</option>{apps.map(a=> <option key={a.id} value={a.name}>{a.name}</option>)}</select></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">Username *</label><input value={username} onChange={e=>setUsername(e.target.value)} placeholder="alice" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">Password *</label><input value={password} onChange={e=>setPassword(e.target.value)} type="password" placeholder="4+ chars" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">Sub</label><input value={sub} onChange={e=>setSub(e.target.value)} placeholder="default" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <button onClick={create} disabled={loading || !appName} className="px-5 py-3 rounded-xl bg-gradient-to-r from-brand to-brand-neon hover:brightness-110 disabled:opacity-40 text-white text-sm font-semibold flex items-center justify-center gap-2 h-[46px] font-outfit">{loading?<Loader2 size={16} className="animate-spin"/>:<Plus size={16}/>} Create</button>
        </div>
        {err && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-600 dark:text-red-200 font-outfit"><AlertCircle size={14}/>{err}</div>}
        {msg && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-200 font-outfit"><Check size={14}/>{msg}</div>}
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search username..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit"/></div>
        <button onClick={()=>loadUsers(page)} className="p-2.5 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><RefreshCw size={14}/></button>
      </div>
      {fetching ? <div className="space-y-2">{[1,2,3].map(i=> <div key={i} className="h-14 glass rounded-xl animate-pulse"/> )}</div> : filtered.length===0 ? (
        <div className="glass rounded-xl p-10 text-center"><div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><Users size={18} className="text-[var(--text)]/40"/></div><div className="font-medium mt-3 font-outfit">No users</div><p className="text-sm text-[var(--text)]/40 font-outfit">{search?`No users match "${search}"`:`Create users for ${appName||"your app"}.`}</p></div>
      ) : (
        <>
          <div className="space-y-2">
            {paginated.map((u,i)=>(
              <motion.div key={u.username||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4">
                <div className="flex items-center gap-3">
                  <span className="w-7 h-7 rounded-full bg-gradient-to-br from-brand/20 to-brand-neon/20 border border-brand/20 flex items-center justify-center text-xs font-bold font-outfit">{u.username[0].toUpperCase()}</span>
                  <span className="font-mono text-sm font-medium flex-1 truncate">{u.username}</span>
                  <span className="text-xs px-2 py-1 rounded-full bg-brand/10 border border-brand/20 text-brand hidden sm:inline font-outfit">{u.subscription||"default"}</span>
                  {u.banned && <span className="text-xs px-2 py-1 rounded-full bg-red-500/10 border border-red-500/20 text-red-600 dark:text-red-300 font-outfit">banned</span>}
                  <span className="text-[11px] font-mono text-[var(--text)]/30 hidden md:inline">{u.hwid ? u.hwid.slice(0,12)+"…":"—"}</span>
                  <button onClick={()=> setExpanded(expanded===u.username?null:u.username)} className="p-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><MoreHorizontal size={12}/></button>
                </div>
                {expanded===u.username && (
                  <div className="mt-3 pt-3 border-t border-[var(--border)] flex flex-wrap gap-1.5">
                    <button onClick={()=>ask(`Ban ${u.username}?`, `Ban user "${u.username}"? They will not be able to login.`, ()=>doAct(u.username,"ban"))} className="px-2.5 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-600 dark:text-red-300 text-xs flex items-center gap-1 font-outfit"><Ban size={12}/> Ban</button>
                    <button onClick={()=>doAct(u.username,"unban")} className="px-2.5 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/20 text-emerald-700 dark:text-emerald-300 text-xs flex items-center gap-1 font-outfit"><Check size={12}/> Unban</button>
                    <button onClick={()=>ask(`Reset HWID for ${u.username}?`, `Reset HWID for "${u.username}"? They can login from new PC.`, ()=>doAct(u.username,"reset"))} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><RotateCcw size={12}/> Reset HWID</button>
                    <button onClick={()=>ask(`Delete ${u.username}?`, `Delete user "${u.username}"? This cannot be undone.`, ()=>doAct(u.username,"delete"))} className="px-2.5 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-600 dark:text-red-300 text-xs flex items-center gap-1 font-outfit"><Trash2 size={12}/> Delete</button>
                    <button onClick={()=>setPromptOpen({open:true, title:`New password for ${u.username}`, message:"Enter new password (4-64 chars)", onConfirm:(v)=>{ if(!v || v.length<4) { showToast("error","Password 4+ chars"); return; } doAct(u.username,"edit",{new_password:v}); }})} className="px-2.5 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1 font-outfit"><Edit3 size={12}/> Password</button>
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
