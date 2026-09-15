"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Shield, Crown, Users, AppWindow, Key, Layers, Activity, Settings, AlertTriangle, Loader2, Search, Copy, Check, Ban, Star, Zap, Eye, EyeOff, Filter, RefreshCw, Sparkles, Lock, Unlock, TrendingUp, Database, Server, ShieldCheck, Globe } from "lucide-react";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal } from "../../../../components/ConfirmModal";
import { Pagination } from "../../../../components/Pagination";

export default function AdminPage() {
  const [checking, setChecking] = useState(true);
  const [isAdmin, setIsAdmin] = useState(false);
  const [isOwner, setIsOwner] = useState(false);
  const [me, setMe] = useState<any>(null);
  const [stats, setStats] = useState<any>(null);
  const [clients, setClients] = useState<any[]>([]);
  const [apps, setApps] = useState<any[]>([]);
  const [licenses, setLicenses] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"overview"|"clients"|"apps"|"licenses"|"users"|"subs"|"vars"|"blacklists"|"sessions">("overview");
  const [search, setSearch] = useState("");
  const [copied, setCopied] = useState<string|null>(null);
  const [confirm, setConfirm] = useState<{open:boolean,title:string,message:string,onConfirm:()=>void}|null>(null);
  const [toggling, setToggling] = useState<string|null>(null);
  const [filterPremium, setFilterPremium] = useState<"all"|"premium"|"free">("all");
  const [filterAdmin, setFilterAdmin] = useState<"all"|"admin"|"user">("all");
  const [adminPage, setAdminPage] = useState(1);
  const PAGE_SIZE_ADMIN = 15;
  const [subsList, setSubsList] = useState<any[]>([]);
  const [varsList, setVarsList] = useState<any[]>([]);
  const [blacklists, setBlacklists] = useState<any[]>([]);
  const [sessions, setSessions] = useState<any[]>([]);
  const { showToast } = useToast();
  const getToken = () => typeof window !== "undefined" ? localStorage.getItem("raff_token") : null;

  const copy = async (txt:string, key:string) => {
    try { await navigator.clipboard.writeText(txt); setCopied(key); setTimeout(()=>setCopied(null),1200); showToast("success","Copied"); } catch { showToast("error","Copy failed"); }
  };

  useEffect(()=>{
    async function check(){
      setChecking(true);
      try{
        const token=getToken();
        if(!token){ setChecking(false); setIsAdmin(false); return; }
        const r=await fetch(`/api/web/admin/check`, {headers:{Authorization:`Bearer ${token}`}});
        const d=await r.json();
        setIsAdmin(!!d.is_admin);
        setIsOwner(!!d.is_owner);
        setMe(d);
        if(d.is_admin){
          // preload stats and all data
          await Promise.all([loadStats(), loadClients(), loadApps(), loadLicenses(), loadUsers(), loadSubs(), loadVars(), loadBlacklists(), loadSessions()]);
        }
      }catch(e:any){ setIsAdmin(false); } finally{ setChecking(false); setLoading(false); }
    }
    check();
  },[]);

  useEffect(()=>{ setAdminPage(1); }, [tab, search, filterPremium, filterAdmin]);

  const loadStats = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/stats`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setStats(d.stats);
      else throw new Error(d.detail||"Failed");
    }catch(e:any){ /* ignore */ }
  };
  const loadClients = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/clients`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setClients(d.clients||[]);
    }catch{}
  };
  const loadApps = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/apps`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setApps(d.apps||[]);
    }catch{}
  };
  const loadLicenses = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/licenses`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setLicenses(d.licenses||[]);
    }catch{}
  };
  const loadUsers = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/users`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setUsers(d.users||[]);
    }catch{}
  };
  const loadSubs = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/subs`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setSubsList(d.subs||[]);
    }catch{}
  };
  const loadVars = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/vars`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setVarsList(d.vars||[]);
    }catch{}
  };
  const loadBlacklists = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/blacklists`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setBlacklists(d.blacklists||[]);
    }catch{}
  };
  const loadSessions = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/sessions`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json();
      if(r.ok) setSessions(d.sessions||[]);
    }catch{}
  };

  const reloadAll = async ()=>{
    setLoading(true);
    await Promise.all([loadStats(), loadClients(), loadApps(), loadLicenses(), loadUsers(), loadSubs(), loadVars(), loadBlacklists(), loadSessions()]);
    setLoading(false);
    showToast("success","Refreshed");
  };

  const togglePremium = async (ownerid:string, current:boolean)=>{
    setToggling(ownerid+"-premium");
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin/client/premium`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({ownerid, premium: !current})});
      const d=await r.json();
      if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      showToast("success", d.message||`Premium ${!current ? "enabled":"disabled"}`);
      await loadClients(); await loadStats();
    }catch(e:any){ showToast("error", e.message); } finally{ setToggling(null); if(confirm) setConfirm(null); }
  };

  const setTier = async (ownerid:string, tier:string)=>{
    setToggling(ownerid+"-tier");
    try{
      const token=getToken();
      // Prefer owner tier endpoint, fallback to admin tier if owner endpoint fails then premium fallback
      let r = await fetch(`/api/owner/client/tier`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({ ownerid, tier })});
      let d = await r.json();
      if(!r.ok){
        // fallback to admin premium toggle mapping
        const isPremium = tier !== "free";
        r = await fetch(`/api/web/admin/client/premium`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({ownerid, premium: isPremium})});
        d = await r.json();
        if(!r.ok) throw new Error(d.detail||d.message||"Tier update failed");
      }
      showToast("success", d.message||`Tier → ${tier}`);
      await loadClients(); await loadStats();
    }catch(e:any){ showToast("error", e.message); } finally{ setToggling(null); }
  };

  const toggleAdmin = async (ownerid:string, current:boolean)=>{
    if(!isOwner){ showToast("error","Only owner can toggle admin"); return; }
    setToggling(ownerid+"-admin");
    try{
      const token=getToken();
      const r=await fetch(`/api/web/admin-access`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body: JSON.stringify({ownerid, is_admin: !current})});
      const d=await r.json();
      if(!r.ok) throw new Error(d.detail||d.message||"Failed");
      showToast("success", d.message||`Admin ${!current?"granted":"revoked"}`);
      await loadClients(); await loadStats();
    }catch(e:any){ showToast("error", e.message); } finally{ setToggling(null); if(confirm) setConfirm(null); }
  };

  if(checking){
    return (
      <div className="space-y-4 animate-pulse max-w-6xl">
        <div className="h-8 w-56 bg-white/5 rounded" />
        <div className="grid md:grid-cols-4 gap-4">
          {[1,2,3,4].map(i=> <div key={i} className="h-28 bg-white/5 rounded-xl" />)}
        </div>
        <div className="h-64 bg-white/5 rounded-xl" />
      </div>
    );
  }

  if(!isAdmin){
    return (
      <div className="max-w-2xl mx-auto py-12">
        <motion.div initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} className="glass rounded-2xl p-8 text-center border border-red-500/20">
          <div className="w-16 h-16 rounded-2xl bg-red-500/10 border border-red-500/20 flex items-center justify-center mx-auto">
            <Lock size={28} className="text-red-400"/>
          </div>
          <h1 className="text-xl font-bold mt-4 flex items-center justify-center gap-2"><Shield size={18} className="text-red-400"/> Access Denied - Admin only</h1>
          <p className="text-sm text-[var(--text)]/60 mt-2 leading-relaxed">
            This admin panel is restricted to users with <b className="text-[var(--text)]">admin perk</b>.<br/>
            If you are the project <b>owner</b>, grant access via Discord bot:<br/>
            <code className="px-2 py-1 rounded bg-black/40 border border-white/10 font-mono text-xs">/admin-access ownerid:true/false</code> then relink via <code className="px-1.5 py-0.5 rounded bg-black/30 border border-white/10">/connect</code>.
          </p>
          <div className="mt-4 p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-xs text-amber-700 dark:text-amber-200 text-left">
            <div className="font-semibold flex items-center gap-1"><AlertTriangle size={12}/> How to become admin</div>
            <div className="mt-1 opacity-80">Ask the bot owner (OWNER_IDS in .env) to run <code className="px-1 py-0.5 rounded bg-black/20">/admin-access YOUR_OWNERID true</code> in Discord. You need to be signed up via website and linked via <code>/connect</code>.</div>
          </div>
          <div className="mt-6 flex justify-center gap-2">
            <a href="/dashboard" className="px-4 py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-sm">Back to Dashboard</a>
            <a href="https://yourdomain.com/signup" target="_blank" className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-sm font-semibold">Signup Website</a>
          </div>
          {me && (
            <div className="mt-4 text-xs text-white/30">
              Signed as <span className="font-mono">{me.email || me.ownerid || "unknown"}</span> • Owner: {String(isOwner)} • Admin: {String(isAdmin)}
            </div>
          )}
        </motion.div>
      </div>
    );
  }

  const filteredClients = clients.filter(c=>{
    if(search){
      const s=search.toLowerCase();
      if(!( (c.email||"").toLowerCase().includes(s) || (c.ownerid||"").toLowerCase().includes(s) || (c.discord_id||"").toLowerCase().includes(s) )) return false;
    }
    if(filterPremium==="premium" && !c.premium) return false;
    if(filterPremium==="free" && c.premium) return false;
    if(filterAdmin==="admin" && !c.is_admin) return false;
    if(filterAdmin==="user" && c.is_admin) return false;
    return true;
  });

  const filteredApps = apps.filter(a=>{
    if(!search) return true;
    const s=search.toLowerCase();
    return (a.name||"").toLowerCase().includes(s) || (a.ownerid||"").toLowerCase().includes(s);
  });
  const filteredLicenses = licenses.filter(l=>{
    if(!search) return true;
    const s=search.toLowerCase();
    return (l.key||"").toLowerCase().includes(s) || (l.app_name||"").toLowerCase().includes(s) || (l.ownerid||"").toLowerCase().includes(s);
  });

  const filteredUsersBase = users.filter(u=>{
    if(!search) return true;
    const s=search.toLowerCase();
    return (u.username||"").toLowerCase().includes(s) || (u.app_name||"").toLowerCase().includes(s) || (u.ownerid||"").toLowerCase().includes(s);
  });
  const filteredSubs = subsList.filter(s=>{
    if(!search) return true;
    const ss=search.toLowerCase();
    return (s.name||"").toLowerCase().includes(ss) || (s.ownerid||"").toLowerCase().includes(ss);
  });
  const filteredVars = varsList.filter(v=>{
    if(!search) return true;
    const ss=search.toLowerCase();
    return (v.var_id||"").toLowerCase().includes(ss) || (v.app_name||"").toLowerCase().includes(ss) || (v.ownerid||"").toLowerCase().includes(ss);
  });
  const filteredBlacklists = blacklists.filter(b=>{
    if(!search) return true;
    const ss=search.toLowerCase();
    return (b.hwid||"").toLowerCase().includes(ss) || (b.ip||"").toLowerCase().includes(ss) || (b.app_name||"").toLowerCase().includes(ss);
  });
  const filteredSessions = sessions.filter(ss=>{
    if(!search) return true;
    const s=search.toLowerCase();
    return (ss.app_name||"").toLowerCase().includes(s) || (ss.ownerid||"").toLowerCase().includes(s) || (ss.hwid||"").toLowerCase().includes(s);
  });

  // Pagination helpers (15 per page, client-side)
  const paginate = <T,>(arr: T[]) => {
    const total = arr.length;
    const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE_ADMIN));
    const page = Math.min(adminPage, totalPages);
    const slice = arr.slice((page-1)*PAGE_SIZE_ADMIN, page*PAGE_SIZE_ADMIN);
    return { total, totalPages, page, slice };
  };
  const pc = paginate(filteredClients);
  const pa = paginate(filteredApps);
  const pl = paginate(filteredLicenses);
  const pu = paginate(filteredUsersBase);
  const ps = paginate(filteredSubs);
  const pv = paginate(filteredVars);
  const pb = paginate(filteredBlacklists);
  const pse = paginate(filteredSessions);

  return (
    <div className="space-y-6 max-w-7xl">
      {confirm && <ConfirmModal open={confirm.open} title={confirm.title} message={confirm.message} onConfirm={confirm.onConfirm} onCancel={()=>setConfirm(null)} />}

      {/* Header */}
      <div className="relative overflow-hidden glass rounded-2xl p-6 border border-brand/20">
        <div className="absolute inset-0 bg-gradient-to-br from-brand/10 via-transparent to-brand-neon/10 pointer-events-none" />
        <div className="absolute -top-10 -right-10 w-40 h-40 bg-brand/15 rounded-full blur-3xl pointer-events-none" />
        <div className="relative flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center shadow-lg shadow-brand/20">
              <Crown size={22} className="text-white"/>
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight flex items-center gap-2">Admin Panel <span className="px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/20 text-[11px] font-bold tracking-widest text-amber-700 dark:text-amber-300">ADMIN ONLY</span></h1>
              <p className="text-xs text-[var(--text)]/60 mt-1">Full control • Stats • Clients • Apps • Keys • Users • Managed via <code className="px-1 py-0.5 rounded bg-black/20 border border-white/10">/admin-access</code></p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="hidden md:flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-300"><span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"/> Live</span>
            <button onClick={reloadAll} disabled={loading} className="px-3 py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1.5">{loading ? <Loader2 size={12} className="animate-spin"/> : <RefreshCw size={12}/>} Refresh</button>
            {isOwner && <span className="px-2.5 py-1.5 rounded-full bg-brand/15 border border-brand/20 text-brand text-xs font-semibold flex items-center gap-1"><ShieldCheck size={12}/> Owner</span>}
          </div>
        </div>
        {/* Stats quick in header */}
        {stats && (
          <div className="relative mt-5 grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-3">
            {[
              {k:"Clients", v:stats.clients, icon: Users, col:"from-violet-500/20 to-purple-500/20"},
              {k:"Apps", v:stats.apps, icon: AppWindow, col:"from-blue-500/20 to-cyan-500/20"},
              {k:"Licenses", v:stats.keys, icon: Key, col:"from-emerald-500/20 to-teal-500/20"},
              {k:"Users", v:stats.users, icon: Users, col:"from-amber-500/20 to-orange-500/20"},
              {k:"Premium", v:stats.premium_clients, icon: Star, col:"from-amber-500/20 to-yellow-500/20"},
              {k:"Admins", v:stats.admin_clients, icon: Crown, col:"from-pink-500/20 to-rose-500/20"},
              {k:"Sessions", v:stats.sessions, icon: Activity, col:"from-indigo-500/20 to-violet-500/20"},
              {k:"Vars", v:stats.variables, icon: Settings, col:"from-slate-500/20 to-gray-500/20"},
            ].map(s=>(
              <div key={s.k} className="glass rounded-xl p-3 relative overflow-hidden group hover:bg-[var(--bg-soft)]/50 transition">
                <div className={`absolute inset-0 bg-gradient-to-br ${s.col} opacity-0 group-hover:opacity-100 transition`} />
                <div className="relative">
                  <div className="w-7 h-7 rounded-lg bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center"><s.icon size={12} className="text-[var(--text)]/70"/></div>
                  <div className="text-[11px] text-[var(--text)]/40 mt-2">{s.k}</div>
                  <div className="text-lg font-bold leading-none">{s.v ?? "—"}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Tabs — full advanced */}
      <div className="flex flex-wrap items-center gap-2 p-1.5 glass rounded-xl w-fit max-w-full">
        {[
          {id:"overview", label:"Overview", icon: TrendingUp},
          {id:"clients", label:`Clients (${clients.length})`, icon: Users},
          {id:"apps", label:`Apps (${apps.length})`, icon: AppWindow},
          {id:"licenses", label:`Licenses (${licenses.length})`, icon: Key},
          {id:"users", label:`Users (${users.length})`, icon: Shield},
          {id:"subs", label:`Subs (${subsList.length})`, icon: Layers},
          {id:"vars", label:`Vars (${varsList.length})`, icon: Settings},
          {id:"blacklists", label:`Blocks (${blacklists.length})`, icon: Ban},
          {id:"sessions", label:`Sessions (${sessions.length})`, icon: Activity},
        ].map(t=>(
          <button key={t.id} onClick={()=>setTab(t.id as any)} className={`px-4 py-2 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition ${tab===t.id ? "bg-brand text-white shadow" : "hover:bg-[var(--glass)] text-[var(--text)]/60 hover:text-[var(--text)]"}`}>
            <t.icon size={12}/> {t.label}
          </button>
        ))}
      </div>

      {/* Search + Filters */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex-1 min-w-[220px] relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30"/>
          <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search clients / apps / keys / ownerid / email / discord..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus"/>
        </div>
        {tab==="clients" && (
          <>
            <select value={filterPremium} onChange={e=>setFilterPremium(e.target.value as any)} className="px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-xs">
              <option value="all">All tiers</option>
              <option value="premium">Premium only</option>
              <option value="free">Free only</option>
            </select>
            <select value={filterAdmin} onChange={e=>setFilterAdmin(e.target.value as any)} className="px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-xs">
              <option value="all">All roles</option>
              <option value="admin">Admins</option>
              <option value="user">Users</option>
            </select>
          </>
        )}
        <div className="text-xs text-[var(--text)]/40 px-2">
          {tab==="clients" ? `${pc.total}/${clients.length} clients` : tab==="apps" ? `${pa.total}/${apps.length} apps` : tab==="licenses" ? `${pl.total}/${licenses.length} keys` : tab==="users" ? `${pu.total}/${users.length} users` : tab==="subs" ? `${ps.total}/${subsList.length} subs` : tab==="vars" ? `${pv.total}/${varsList.length} vars` : tab==="blacklists" ? `${pb.total}/${blacklists.length} blocks` : tab==="sessions" ? `${pse.total}/${sessions.length} sessions` : ""}
        </div>
      </div>

      {/* Content */}
      <AnimatePresence mode="wait">
        {tab==="overview" && (
          <motion.div key="overview" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-4">
            <div className="grid lg:grid-cols-3 gap-4">
              <div className="lg:col-span-2 glass rounded-xl p-5">
                <div className="font-semibold flex items-center gap-2 text-sm"><Database size={14} className="text-brand"/> Platform Health</div>
                {stats ? (
                  <div className="mt-4 grid grid-cols-2 gap-3">
                    {[
                      {k:"Total Clients", v:stats.clients, desc:"Registered workspaces", icon: Users},
                      {k:"Applications", v:stats.apps, desc:"Across all owners", icon: AppWindow},
                      {k:"Licenses", v:stats.keys, desc:"RAFF-XXXX keys", icon: Key},
                      {k:"End Users", v:stats.users, desc:"Username logins", icon: Shield},
                      {k:"Subscriptions", v:stats.subs, desc:"Shared plans", icon: Layers},
                      {k:"Sessions", v:stats.sessions, desc:"Active auth flows", icon: Activity},
                      {k:"Variables", v:stats.variables, desc:"Remote config", icon: Settings},
                      {k:"Blacklists", v:stats.blacklists, desc:"HWID/IP blocks", icon: Ban},
                    ].map(s=>(
                      <div key={s.k} className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                        <div className="flex items-center gap-2 text-[11px] text-[var(--text)]/40"><s.icon size={12}/> {s.k}</div>
                        <div className="text-xl font-bold mt-1">{s.v}</div>
                        <div className="text-[11px] text-[var(--text)]/30">{s.desc}</div>
                      </div>
                    ))}
                  </div>
                ) : <div className="mt-4 h-32 bg-white/5 animate-pulse rounded-xl" />}
                <div className="mt-4 p-3 rounded-xl bg-brand/10 border border-brand/20 text-xs flex items-start gap-2">
                  <Sparkles size={14} className="text-brand mt-0.5"/>
                  <span className="text-[var(--text)]/70">Admin can toggle <b>premium</b> for any client (unlimited apps/keys) and toggle <b>admin</b> (owner only). Changes sync to Discord bot via <code className="px-1 py-0.5 rounded bg-black/20 border border-white/10">/admin-access</code> + <code>/api/web/admin-access</code>.</span>
                </div>
              </div>
              <div className="space-y-4">
                <div className="glass rounded-xl p-5">
                  <div className="font-semibold text-sm flex items-center gap-2"><Crown size={14} className="text-amber-500"/> Privileges</div>
                  <div className="mt-3 space-y-2 text-xs">
                    <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] flex items-center justify-between">
                      <span className="flex items-center gap-1.5"><Shield size={12} className="text-brand"/> Signed in</span>
                      <span className="font-mono text-[11px] truncate max-w-[150px]">{me?.email || me?.ownerid || "—"}</span>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <div className={`p-2.5 rounded-xl border text-center ${isAdmin ? "bg-amber-500/10 border-amber-500/20 text-amber-700 dark:text-amber-300" : "bg-white/5 border-white/10 text-white/40"}`}>
                        <div className="text-[11px]">Admin</div>
                        <div className="font-bold">{isAdmin ? "YES" : "NO"}</div>
                      </div>
                      <div className={`p-2.5 rounded-xl border text-center ${isOwner ? "bg-brand/15 border-brand/20 text-brand" : "bg-white/5 border-white/10 text-white/40"}`}>
                        <div className="text-[11px]">Owner</div>
                        <div className="font-bold">{isOwner ? "YES" : "NO"}</div>
                      </div>
                    </div>
                    {isOwner ? (
                      <div className="p-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-700 dark:text-emerald-300">
                        <div className="font-semibold flex items-center gap-1"><ShieldCheck size={12}/> Owner powers enabled</div>
                        <div className="mt-1 opacity-80">You can grant/revoke admin via bot or here. Use <code className="px-1 py-0.5 rounded bg-black/20">/admin-access</code>.</div>
                      </div>
                    ) : (
                      <div className="p-2.5 rounded-xl bg-[var(--glass)] border border-[var(--border)] text-[var(--text)]/60">
                        Owner only actions (admin toggle) are hidden. Contact owner: <code className="font-mono text-[11px]">OWNER_IDS in .env</code>
                      </div>
                    )}
                  </div>
                </div>
                <div className="glass rounded-xl p-5">
                  <div className="font-semibold text-sm flex items-center gap-2"><Server size={14} className="text-violet-500"/> Quick Actions</div>
                  <div className="mt-3 grid grid-cols-2 gap-2">
                    <button onClick={()=>setTab("clients")} className="p-3 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-medium flex flex-col items-center gap-1.5"><Users size={14} className="text-brand"/> Manage Clients</button>
                    <button onClick={()=>setTab("apps")} className="p-3 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-medium flex flex-col items-center gap-1.5"><AppWindow size={14} className="text-blue-500"/> View Apps</button>
                    <button onClick={()=>setTab("licenses")} className="p-3 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-medium flex flex-col items-center gap-1.5"><Key size={14} className="text-emerald-500"/> Licenses</button>
                    <button onClick={()=>setTab("users")} className="p-3 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-medium flex flex-col items-center gap-1.5"><Shield size={14} className="text-amber-500"/> Users</button>
                  </div>
                  <div className="mt-3 text-[11px] text-[var(--text)]/30 text-center">Glassmorphic • Real-time • Owner + Admin gated • Auto sync</div>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {tab==="clients" && (
          <motion.div key="clients" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {loading ? (
              <div className="space-y-2">{[1,2,3].map(i=> <div key={i} className="h-20 glass rounded-xl animate-pulse"/> )}</div>
            ) : pc.total===0 ? (
              <div className="glass rounded-xl p-10 text-center">
                <Users size={20} className="mx-auto text-[var(--text)]/20"/>
                <div className="font-medium mt-2">No clients match filters</div>
                <p className="text-sm text-[var(--text)]/40">Try clearing search or filters.</p>
              </div>
            ) : (
              <>
              <div className="grid md:grid-cols-2 gap-3">
                {pc.slice.map((c,i)=>(
                  <motion.div key={c.ownerid||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4 hover:bg-[var(--bg-soft)]/50 transition border border-[var(--border)]">
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2">
                          <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center text-xs font-bold text-white shrink-0">{(c.email||c.ownerid||"?")[0].toUpperCase()}</span>
                          <div className="min-w-0">
                            <div className="text-sm font-semibold truncate">{c.email || "— email —"}</div>
                            <div className="text-[11px] font-mono text-[var(--text)]/40 truncate">{c.ownerid}</div>
                          </div>
                        </div>
                        <div className="mt-2 flex flex-wrap items-center gap-1.5">
                          <span className={`px-2 py-0.5 rounded-full text-[11px] border font-medium ${c.premium ? "bg-amber-500/15 border-amber-500/20 text-amber-700 dark:text-amber-300" : "bg-white/5 border-white/10 text-white/40"}`}>{c.premium ? "● PREMIUM" : "○ FREE"}</span>
                          <span className={`px-2 py-0.5 rounded-full text-[11px] border font-medium ${c.is_admin ? "bg-violet-500/15 border-violet-500/20 text-violet-700 dark:text-violet-300" : "bg-white/5 border-white/10 text-white/40"}`}>{c.is_admin ? "CROWN ADMIN" : "USER"}</span>
                          {c.discord_id ? <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-700 dark:text-emerald-300 text-[11px]">● Discord linked</span> : <span className="px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-[11px] text-white/40">○ No Discord</span>}
                        </div>
                      </div>
                      <div className="flex flex-col gap-1 shrink-0">
                        <select value={c.plan_tier || (c.premium ? "developer" : "free")} onChange={(e)=> setTier(c.ownerid, e.target.value)} disabled={!!toggling} className="px-2 py-1.5 rounded-lg bg-[#0F0F11] border border-white/[0.08] text-xs font-medium">
                          <option value="free">Tester (1 app, 30 users)</option>
                          <option value="developer">Developer (8 apps, 10k)</option>
                          <option value="enterprise">Seller (Unlimited)</option>
                        </select>
                        <button disabled={toggling===c.ownerid+"-premium"} onClick={()=>{
                          setConfirm({open:true, title: `${!c.premium ? "Grant":"Revoke"} Premium`, message: `${!c.premium ? "Grant":"Revoke"} premium for ${c.email || c.ownerid}? ${!c.premium ? "Unlimited apps/keys.":"Free: 1 app, 30 users."}`, onConfirm: ()=>togglePremium(c.ownerid, !!c.premium)});
                        }} className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1 border ${c.premium ? "bg-amber-500/10 hover:bg-amber-500/15 border-amber-500/20 text-amber-700 dark:text-amber-300" : "bg-[var(--glass)] hover:bg-[var(--bg-soft)] border-[var(--border)] text-[var(--text)]/70"}`}>
                          {toggling===c.ownerid+"-premium" ? <Loader2 size={12} className="animate-spin"/> : <Star size={12}/>} {c.premium ? "Revoke Premium" : "Make Premium"}
                        </button>
                        <button disabled={!isOwner || toggling===c.ownerid+"-admin"} onClick={()=>{
                          if(!isOwner){ showToast("error","Only owner can toggle admin"); return; }
                          setConfirm({open:true, title: `${!c.is_admin ? "Grant":"Revoke"} Admin`, message: `${!c.is_admin ? "Grant":"Revoke"} admin panel access for ${c.email || c.ownerid}? Owner only.`, onConfirm: ()=>toggleAdmin(c.ownerid, !!c.is_admin)});
                        }} className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1 border disabled:opacity-40 ${c.is_admin ? "bg-violet-500/10 hover:bg-violet-500/15 border-violet-500/20 text-violet-700 dark:text-violet-300" : "bg-[var(--glass)] hover:bg-[var(--bg-soft)] border-[var(--border)] text-[var(--text)]/60"}`}>
                          {toggling===c.ownerid+"-admin" ? <Loader2 size={12} className="animate-spin"/> : c.is_admin ? <Unlock size={12}/> : <Lock size={12}/>} {c.is_admin ? "Revoke Admin" : "Make Admin"}
                        </button>
                      </div>
                    </div>
                    <div className="mt-3 grid grid-cols-2 gap-2 text-[11px]">
                      <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                        <div className="text-[var(--text)]/40">Discord ID</div>
                        <div className="font-mono flex items-center gap-1 mt-1">
                          <span className="truncate">{c.discord_id || "—"}</span>
                          {c.discord_id && <button onClick={()=>copy(c.discord_id, c.ownerid+"-did")} className="p-1 rounded hover:bg-[var(--glass)]">{copied===c.ownerid+"-did" ? <Check size={10} className="text-emerald-500"/> : <Copy size={10}/>}</button>}
                        </div>
                      </div>
                      <div className="p-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
                        <div className="text-[var(--text)]/40">Version • Limits</div>
                        <div className="mt-1 font-mono">v{c.version} • {c.limits?.max_apps ?? "1"} apps • {c.limits?.max_keys_per_app ?? "30"} users</div>
                      </div>
                    </div>
                    <div className="mt-2 flex items-center justify-between text-[11px] text-[var(--text)]/30">
                      <span>Created: {c.created_at ? new Date(c.created_at).toLocaleDateString() : "—"}</span>
                      <span className="font-mono">{c.ownerid}</span>
                    </div>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pc.page} totalPages={pc.totalPages} total={pc.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="apps" && (
          <motion.div key="apps" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pa.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><AppWindow size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No apps</div><p className="text-sm text-white/40">Apps will appear here across all clients.</p></div>
            ) : (
              <>
              <div className="grid md:grid-cols-2 gap-3">
                {pa.slice.map((a,i)=>(
                  <motion.div key={a.id||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.015}} className="glass rounded-xl p-4">
                    <div className="flex items-center justify-between">
                      <div className="font-semibold text-sm flex items-center gap-2"><AppWindow size={14} className="text-brand"/> {a.name}</div>
                      <span className="text-[11px] px-2 py-0.5 rounded-full bg-[var(--glass)] border border-[var(--border)]">v{a.version}</span>
                    </div>
                    <div className="mt-2 space-y-1.5 text-xs">
                      <div className="flex items-center justify-between p-2 rounded-lg bg-black/20 border border-white/5">
                        <span className="text-white/40">OwnerID</span>
                        <span className="font-mono font-bold flex items-center gap-1">{a.ownerid} <button onClick={()=>copy(a.ownerid, a.id+"oid")} className="p-1 rounded hover:bg-white/10">{copied===a.id+"oid" ? <Check size={10}/>:<Copy size={10}/>}</button></span>
                      </div>
                      <div className="p-2 rounded-lg bg-black/20 border border-white/5">
                        <div className="text-white/40 text-[11px]">Secret (64)</div>
                        <div className="font-mono text-[11px] break-all mt-1">{a.secret}</div>
                      </div>
                      <div className="flex gap-2">
                        <span className="flex-1 p-1.5 rounded-lg bg-white/5 border border-white/10 text-center text-[11px]">HWID: {String(a.hwid_lock)}</span>
                        <span className="flex-1 p-1.5 rounded-lg bg-white/5 border border-white/10 text-center text-[11px]">{a.enabled ? "Enabled" : "Disabled"}</span>
                      </div>
                    </div>
                    <div className="text-[11px] text-white/30 mt-2">Seller: {a.seller_key?.slice(0,24)}... • ID: {a.id?.slice(0,8)}...</div>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pa.page} totalPages={pa.totalPages} total={pa.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="licenses" && (
          <motion.div key="licenses" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pl.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Key size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No licenses</div></div>
            ) : (
              <>
              <div className="space-y-2">
                {pl.slice.map((l,i)=>(
                  <motion.div key={l.key||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.01}} className="glass rounded-xl p-3 flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold flex-1 truncate">{l.key}</span>
                    <span className="text-xs px-2 py-1 rounded-full bg-brand/10 border border-brand/20 text-brand">{l.subscription||"default"}</span>
                    <span className={`text-xs px-2 py-1 rounded-full border ${l.status==="banned"?"bg-red-500/10 border-red-500/20 text-red-500": l.status==="paused"?"bg-amber-500/10 border-amber-500/20 text-amber-600":"bg-emerald-500/10 border-emerald-500/20 text-emerald-600"}`}>{l.status}</span>
                    <span className="text-[11px] text-white/40">lvl {l.level} • {l.app_name} • {l.ownerid}</span>
                    <button onClick={()=>copy(l.key, l.key)} className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10">{copied===l.key ? <Check size={12}/>:<Copy size={12}/>}</button>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pl.page} totalPages={pl.totalPages} total={pl.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="users" && (
          <motion.div key="users" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pu.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Shield size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No users</div><p className="text-sm text-white/40">End-users created via username/password flow.</p></div>
            ) : (
              <>
              <div className="grid md:grid-cols-2 gap-3">
                {pu.slice.map((u,i)=>(
                  <motion.div key={u.id||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.015}} className="glass rounded-xl p-4">
                    <div className="font-semibold text-sm">{u.username} <span className="text-xs font-normal text-white/40">• {u.app_name}</span></div>
                    <div className="mt-2 text-xs space-y-1">
                      <div className="flex justify-between p-1.5 rounded bg-black/20 border border-white/5"><span className="text-white/40">Owner</span><span className="font-mono">{u.ownerid}</span></div>
                      <div className="flex justify-between p-1.5 rounded bg-black/20 border border-white/5"><span className="text-white/40">Level/Sub</span><span>{u.level} • {u.subscription||"default"}</span></div>
                      <div className="flex justify-between p-1.5 rounded bg-black/20 border border-white/5"><span className="text-white/40">HWID</span><span className="font-mono text-[11px] truncate max-w-[160px]">{u.hwid || "not bound"}</span></div>
                      <div className="flex justify-between text-[11px] text-white/30"><span>{u.banned ? "BANNED":"Active"}</span><span>{u.created_at ? new Date(u.created_at).toLocaleDateString() : ""}</span></div>
                    </div>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pu.page} totalPages={pu.totalPages} total={pu.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="subs" && (
          <motion.div key="subs" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {ps.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Layers size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No subscriptions</div><p className="text-sm text-white/40">Shared plans across all owners.</p></div>
            ) : (
              <>
              <div className="grid md:grid-cols-3 gap-3">
                {ps.slice.map((s,i)=>(
                  <motion.div key={s.id||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4">
                    <div className="flex items-center justify-between"><span className="font-semibold text-sm">{s.name}</span><span className="text-xs px-2 py-0.5 rounded-full bg-brand/10 border border-brand/20 text-brand">lvl {s.level}</span></div>
                    <div className="text-xs text-white/30 mt-1 font-mono">owner {s.ownerid}</div>
                    <div className="text-[11px] text-white/20 mt-1">{s.created_at ? new Date(s.created_at).toLocaleDateString() : ""} • id {s.id?.slice(0,10)}...</div>
                  </motion.div>
                ))}
              </div>
              <Pagination page={ps.page} totalPages={ps.totalPages} total={ps.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="vars" && (
          <motion.div key="vars" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pv.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Settings size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No variables</div></div>
            ) : (
              <>
              <div className="grid md:grid-cols-2 gap-3">
                {pv.slice.map((v,i)=>(
                  <motion.div key={v.var_id||i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.02}} className="glass rounded-xl p-4">
                    <div className="flex items-center justify-between"><span className="font-mono text-sm font-bold">{v.var_id}</span><span className={`text-[11px] px-1.5 py-0.5 rounded border ${v.authed?"bg-amber-500/10 border-amber-500/20 text-amber-300":"bg-emerald-500/10 border-emerald-500/20 text-emerald-300"}`}>{v.authed?"authed":"public"}</span></div>
                    <div className="text-xs text-white/40 mt-1 truncate">{v.app_name} • {v.ownerid}</div>
                    <div className="p-2 mt-2 rounded-lg bg-black/20 border border-white/5 font-mono text-xs break-all text-white/60">{String(v.value).slice(0,120)}</div>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pv.page} totalPages={pv.totalPages} total={pv.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="blacklists" && (
          <motion.div key="blacklists" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pb.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Ban size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No blacklists</div></div>
            ) : (
              <>
              <div className="space-y-2">
                {pb.slice.map((b,i)=>(
                  <motion.div key={i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.01}} className="glass rounded-xl p-3 flex items-center gap-3">
                    <div className="flex-1 min-w-0"><div className="text-xs font-mono truncate">{b.hwid ? `HWID ${b.hwid}` : `IP ${b.ip}`}</div><div className="text-[11px] text-white/30 truncate">{b.app_name} • {b.ownerid} • {b.reason||"no reason"}</div></div>
                    <span className="text-[11px] text-white/20">{b.created_at ? new Date(b.created_at).toLocaleDateString() : ""}</span>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pb.page} totalPages={pb.totalPages} total={pb.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}

        {tab==="sessions" && (
          <motion.div key="sessions" initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} className="space-y-3">
            {pse.total===0 ? (
              <div className="glass rounded-xl p-10 text-center"><Activity size={20} className="mx-auto text-white/20"/><div className="font-medium mt-2">No sessions</div></div>
            ) : (
              <>
              <div className="space-y-2">
                {pse.slice.map((s,i)=>(
                  <motion.div key={i} initial={{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{delay:i*0.01}} className="glass rounded-xl p-3 flex flex-wrap items-center gap-2 text-xs">
                    <span className="font-mono truncate">token {String(s.token).slice(0,16)}...</span><span className="text-white/20">•</span><span>{s.app_name}</span><span className="text-white/20">•</span><span className="font-mono">{s.ownerid}</span><span className="ml-auto text-[11px] px-1.5 py-0.5 rounded bg-white/5 border border-white/10">{s.hwid ? "hwid bound" : "no hwid"}</span>
                  </motion.div>
                ))}
              </div>
              <Pagination page={pse.page} totalPages={pse.totalPages} total={pse.total} pageSize={PAGE_SIZE_ADMIN} onPageChange={(p)=>setAdminPage(p)} />
              </>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="text-[11px] text-[var(--text)]/30 text-center">
        Admin panel • Owner can manage via Discord <code className="px-1 py-0.5 rounded bg-[var(--glass)] border border-[var(--border)]">/admin-access ownerid true</code> or here • Premium toggles immediate • Glassmorphic • 2026 - EllenAuth LLC. All Rights Reserved.
      </div>
    </div>
  );
}

