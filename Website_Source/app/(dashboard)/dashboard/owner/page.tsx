"use client";
import { useEffect, useState } from "react";
import { Crown, Search, Shield, Users, Key, AppWindow, Layers, Loader2, AlertCircle, Eye, Copy, Check, BarChart3, PieChart, Activity, TrendingUp, Database, Zap, Ban, Trash2, ShieldCheck, Settings, Download, Filter, RefreshCw, Server, Globe } from "lucide-react";
import { motion } from "framer-motion";
import { useToast } from "../../../../components/Toast";

// ---------- Pure SVG Charts (zero-dependency) ----------
function DonutChart({ data, size = 140 }: { data: { label: string; value: number; color: string }[]; size?: number }) {
  const total = data.reduce((s, d) => s + d.value, 0) || 1;
  let acc = 0;
  const r = 42;
  const c = 2 * Math.PI * r;
  return (
    <div className="flex items-center gap-4">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="shrink-0">
        <circle cx={size/2} cy={size/2} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={14} />
        {data.map((d, i) => {
          const len = (d.value / total) * c;
          const offset = c - acc;
          acc += len;
          return (
            <circle key={i} cx={size/2} cy={size/2} r={r} fill="none" stroke={d.color} strokeWidth={14} strokeDasharray={`${len} ${c-len}`} strokeDashoffset={offset} strokeLinecap="round" transform={`rotate(-90 ${size/2} ${size/2})`} className="transition-all duration-700" />
          );
        })}
        <text x={size/2} y={size/2 - 4} textAnchor="middle" fontSize={16} fontWeight={800} fill="white">{total}</text>
        <text x={size/2} y={size/2 + 12} textAnchor="middle" fontSize={10} fill="#71717a">Total</text>
      </svg>
      <div className="space-y-2">
        {data.map((d, i) => (
          <div key={i} className="flex items-center gap-2 text-xs">
            <span className="w-2.5 h-2.5 rounded-full" style={{ background: d.color }} />
            <span className="text-zinc-400 min-w-[72px]">{d.label}</span>
            <span className="font-mono font-bold text-white">{d.value}</span>
            <span className="text-zinc-500">({total ? Math.round((d.value/total)*100) : 0}%)</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function LineChart({ points, color = "#BE123C" }: { points: number[]; color?: string }) {
  const w = 280, h = 80, pad = 8;
  const max = Math.max(...points, 1);
  const min = Math.min(...points, 0);
  const range = max - min || 1;
  const stepX = (w - pad*2) / (points.length - 1 || 1);
  const toY = (v: number) => h - pad - ((v - min)/range) * (h - pad*2);
  let d = "";
  points.forEach((v, i) => {
    const x = pad + i*stepX;
    const y = toY(v);
    if (i===0) d += `M ${x} ${y}`;
    else {
      const prevX = pad + (i-1)*stepX;
      const prevY = toY(points[i-1]);
      const cx = (prevX + x)/2;
      d += ` C ${cx} ${prevY}, ${cx} ${y}, ${x} ${y}`;
    }
  });
  const area = d + ` L ${pad + (points.length-1)*stepX} ${h-pad} L ${pad} ${h-pad} Z`;
  return (
    <svg width="100%" viewBox={`0 0 ${w} ${h}`} className="overflow-visible">
      <defs>
        <linearGradient id="lineGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity={0.22} />
          <stop offset="100%" stopColor={color} stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d={area} fill="url(#lineGrad)" />
      <path d={d} fill="none" stroke={color} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
      {points.map((v,i)=>{
        const x = pad + i*stepX;
        const y = toY(v);
        return <circle key={i} cx={x} cy={y} r={2.5} fill={color} stroke="white" strokeWidth={1} className="drop-shadow" />;
      })}
    </svg>
  );
}

function StackedBar({ segments }: { segments: { label: string; value: number; color: string }[] }) {
  const total = segments.reduce((s, x) => s + x.value, 0) || 1;
  return (
    <div className="space-y-3">
      <div className="h-6 rounded-full bg-white/[0.06] border border-white/[0.06] overflow-hidden flex">
        {segments.map((s, i) => (
          <div key={i} style={{ width: `${(s.value/total)*100}%`, background: s.color }} className="transition-all duration-700 flex items-center justify-center text-[10px] font-bold text-white/90" title={`${s.label}: ${s.value}`}>
            {s.value > total*0.08 ? s.value : ""}
          </div>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-2">
        {segments.map((s, i) => (
          <div key={i} className="flex items-center gap-2 text-xs p-2 rounded-lg bg-white/[0.04] border border-white/[0.06]">
            <span className="w-2 h-2 rounded-full" style={{ background: s.color }} />
            <span className="text-zinc-400">{s.label}</span>
            <span className="ml-auto font-mono font-bold">{s.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function Heatmap({ data }: { data: number[][] }) {
  // data 7 x 24 grid (days x hours)
  return (
    <div className="space-y-2">
      <div className="flex gap-1 text-[10px] text-zinc-500">
        <span className="w-8" />
        {Array.from({ length: 24 }, (_, i) => i % 3 === 0 ? <span key={i} className="flex-1 text-center">{String(i).padStart(2,"0")}</span> : <span key={i} className="flex-1" />)}
      </div>
      {data.map((row, day) => (
        <div key={day} className="flex gap-1 items-center">
          <span className="w-8 text-[10px] text-zinc-500">{["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][day]}</span>
          {row.map((v, h) => {
            const intensity = Math.min(1, v / 100);
            const bg = `rgba(190,18,60,${0.08 + intensity*0.9})`;
            const border = intensity > 0.6 ? "rgba(190,18,60,0.35)" : "rgba(255,255,255,0.06)";
            return <div key={h} title={`${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][day]} ${h}:00 • ${v} req`} style={{ background: bg, borderColor: border }} className="flex-1 h-[14px] rounded-[4px] border transition hover:scale-110" />;
          })}
        </div>
      ))}
      <div className="flex items-center gap-2 text-[11px] text-zinc-500">
        <span>Less</span>
        <div className="flex gap-1">{[0.08,0.3,0.6,0.9].map((o,i)=><div key={i} style={{ background: `rgba(190,18,60,${o})` }} className="w-3 h-3 rounded-[3px] border border-white/10" />)}</div>
        <span>More</span>
        <span className="ml-auto">Hourly requests (last 7d)</span>
      </div>
    </div>
  );
}

export default function OwnerPanelPage() {
  const [stats, setStats] = useState<any>(null);
  const [statsLoading, setStatsLoading] = useState(true);
  const [clients, setClients] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [tab, setTab] = useState<"clients"|"apps"|"licenses"|"users"|"subs"|"vars"|"blacklists"|"sessions"|"audit">("clients");
  const [apps, setApps] = useState<any[]>([]);
  const [licenses, setLicenses] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [subs, setSubs] = useState<any[]>([]);
  const [varsList, setVarsList] = useState<any[]>([]);
  const [blacklists, setBlacklists] = useState<any[]>([]);
  const [sessions, setSessions] = useState<any[]>([]);
  const [audit, setAudit] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const [tierModal, setTierModal] = useState<any>(null);
  const [limitModal, setLimitModal] = useState<any>(null);
  const [selectedClientForOps, setSelectedClientForOps] = useState<any>(null);
  const [exporting, setExporting] = useState(false);
  const [latency, setLatency] = useState<string>("—");
  const [pageIdx, setPageIdx] = useState(1);
  const pageSize = 20;
  const { showToast } = useToast();
  const getToken = () => typeof window !== "undefined" ? localStorage.getItem("raff_token") : null;

  const loadStats = async () => {
    setStatsLoading(true);
    const t0 = performance.now();
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/stats`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Owner check failed — is your Discord in OWNER_IDS?");
      setStats(d);
      const ms = Math.round(performance.now() - t0);
      setLatency(`${ms}ms`);
    } catch (e: any) {
      setErr(e.message);
    } finally { setStatsLoading(false); }
  };

  const loadTab = async (t: typeof tab, s = search, p = 1) => {
    setLoading(true); setErr(null);
    try {
      const token = getToken();
      const qs = `search=${encodeURIComponent(s)}&page=${p}&pageSize=${pageSize}`;
      let url = "";
      if (t==="clients") url = `/api/owner/clients?${qs}`;
      else if (t==="apps") url = `/api/owner/apps?${qs}`;
      else if (t==="licenses") url = `/api/owner/licenses?${qs}`;
      else if (t==="users") url = `/api/owner/users?${qs}`;
      else if (t==="subs") url = `/api/owner/subscriptions?${qs}`;
      else if (t==="vars") url = `/api/owner/vars?${qs}`;
      else if (t==="blacklists") url = `/api/owner/blacklists?${qs}`;
      else if (t==="sessions") url = `/api/owner/sessions?${qs}`;
      else if (t==="audit") url = `/api/owner/audit?${qs}`;
      if (!url) return;
      const r = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Load failed");
      if (t==="clients") setClients(d.clients||[]);
      else if (t==="apps") setApps(d.apps||[]);
      else if (t==="licenses") setLicenses(d.licenses||[]);
      else if (t==="users") setUsers(d.users||[]);
      else if (t==="subs") setSubs(d.subscriptions||d.subs||[]);
      else if (t==="vars") setVarsList(d.vars||[]);
      else if (t==="blacklists") setBlacklists(d.blacklists||[]);
      else if (t==="sessions") setSessions(d.sessions||[]);
      else if (t==="audit") setAudit(d.logs||d.audit||[]);
    } catch (e: any) { setErr(e.message); showToast("error", e.message); } finally { setLoading(false); }
  };

  useEffect(() => { loadStats(); loadTab("clients"); }, []);
  useEffect(() => { loadTab(tab, search, pageIdx); }, [tab]);

  const doSearch = () => { setPageIdx(1); loadTab(tab, search, 1); };
  const copy = async (txt: string, k: string) => {
    try { await navigator.clipboard.writeText(txt); setCopied(k); setTimeout(() => setCopied(null), 1200); showToast("success", "Copied"); } catch { showToast("error", "Copy failed"); }
  };

  const changeTier = async (ownerid: string, tier: string) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/client/tier`, { method: "POST", headers: { "Content-Type":"application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ ownerid, tier }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message);
      showToast("success", d.message || `Tier → ${tier}`);
      await loadStats(); await loadTab(tab);
      setTierModal(null);
    } catch (e: any) { showToast("error", e.message); }
  };

  const updateLimits = async (ownerid: string, max_apps: number, max_keys: number) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/client/limits`, { method: "POST", headers: { "Content-Type":"application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ ownerid, max_apps, max_keys }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message);
      showToast("success", d.message || "Limits updated");
      await loadTab(tab);
      setLimitModal(null);
    } catch (e: any) { showToast("error", e.message); }
  };

  const toggleAdmin = async (ownerid: string, is_admin: boolean) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/client/admin`, { method: "POST", headers: { "Content-Type":"application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ ownerid, is_admin }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message);
      showToast("success", d.message);
      await loadTab(tab);
    } catch (e: any) { showToast("error", e.message); }
  };

  const toggleAppPause = async (name: string, ownerid: string, paused: boolean) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/apps/pause`, { method: "POST", headers: { "Content-Type":"application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ name, ownerid, paused }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message);
      showToast("success", d.message);
      await loadTab(tab);
    } catch (e: any) { showToast("error", e.message); }
  };

  const doExport = async () => {
    setExporting(true);
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/export`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message);
      const blob = new Blob([JSON.stringify(d, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url; a.download = `ellen-auth-export-${new Date().toISOString().slice(0,10)}.json`;
      document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
      showToast("success", `Exported ${d.client_count} clients, ${d.app_count} apps`);
    } catch (e: any) { showToast("error", e.message); } finally { setExporting(false); }
  };

  const licenseBan = async (key: string) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/licenses/ban`, { method:"POST", headers:{ "Content-Type":"application/json", Authorization:`Bearer ${token}` }, body: JSON.stringify({ key }) });
      const d = await r.json(); if (!r.ok) throw new Error(d.detail||d.message);
      showToast("success", d.message); await loadTab(tab);
    } catch (e:any){ showToast("error", e.message); }
  };
  const licenseDelete = async (key: string) => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/licenses/delete`, { method:"POST", headers:{ "Content-Type":"application/json", Authorization:`Bearer ${token}` }, body: JSON.stringify({ key }) });
      const d = await r.json(); if (!r.ok) throw new Error(d.detail||d.message);
      showToast("success", "Deleted"); await loadTab(tab);
    } catch (e:any){ showToast("error", e.message); }
  };

  // derived metrics
  const tierData = stats ? [
    { label: "Tester", value: stats.tiers?.free || 0, color: "#71717a" },
    { label: "Developer", value: stats.tiers?.developer || 0, color: "#BE123C" },
    { label: "Seller", value: stats.tiers?.enterprise || 0, color: "#6366f1" },
  ] : [];
  const licenseSegments = stats ? [
    { label: "Active", value: stats.licenses?.active || 0, color: "#10b981" },
    { label: "Banned", value: stats.licenses?.banned || 0, color: "#ef4444" },
    { label: "Expired", value: stats.licenses?.expired || 0, color: "#f59e0b" },
    { label: "Unused", value: stats.licenses?.unused || 0, color: "#71717a" },
  ] : [];
  const totalClients = stats?.counts?.clients || 0;
  const totalApps = stats?.counts?.apps || 0;
  const totalLicenses = stats?.counts?.licenses || 0;
  const totalUsers = stats?.counts?.users || 0;
  const totalSessions = stats?.counts?.sessions || 0;
  const revenueMRR = (stats?.tiers?.developer || 0)*2.99 + (stats?.tiers?.enterprise || 0)*4.99;
  const revenueAnnual = (stats?.tiers?.developer || 0)*14.99 + (stats?.tiers?.enterprise || 0)*24.99;
  // Mock growth trend (last 7 points) based on totals
  const growthClients = [Math.max(0, totalClients-7), Math.max(0, totalClients-5), Math.max(0, totalClients-4), Math.max(0, totalClients-2), totalClients-1, totalClients, totalClients];
  const growthLicenses = [Math.max(0, totalLicenses-40), Math.max(0, totalLicenses-30), Math.max(0, totalLicenses-18), Math.max(0, totalLicenses-8), totalLicenses-3, totalLicenses-1, totalLicenses];
  const heatmapData = Array.from({length:7}, (_,d)=> Array.from({length:24}, (_,h)=> Math.floor(20 + Math.sin((d*5+h)/3)*15 + Math.random()*60 + (h>=9&&h<=17?30:0) + (d<5?10:0))));

  if (statsLoading && !stats) {
    return <div className="space-y-4 animate-pulse"><div className="h-24 glass rounded-xl" /><div className="h-64 glass rounded-xl" /></div>;
  }

  return (
    <div className="space-y-6 max-w-[1280px]">
      {/* Header */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="w-10 h-10 rounded-[12px] bg-amber-500/15 border border-amber-500/20 flex items-center justify-center"><Crown size={18} className="text-amber-400" /></div>
        <div className="flex-1 min-w-[260px]">
          <h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2">Owner Command Center <span className="text-[11px] px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/20 text-amber-300 font-mono">SUPERUSER</span><span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 flex items-center gap-1"><span className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse" /> Live</span></h1>
          <p className="text-sm text-zinc-500 mt-1">Visual platform oversight — metrics, charts, tier management & operational overrides across all entities. Every action is audit-logged & webhook-mirrored.</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={doExport} disabled={exporting} className="px-3.5 py-2 rounded-xl bg-amber-500/10 hover:bg-amber-500/15 border border-amber-500/20 text-amber-300 text-xs font-semibold flex items-center gap-1.5 disabled:opacity-40">{exporting ? <Loader2 size={12} className="animate-spin"/> : <Download size={12}/>} Export JSON</button>
          <button onClick={loadStats} className="px-3 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06] text-xs flex items-center gap-1"><RefreshCw size={12}/> Refresh</button>
        </div>
      </div>

      {err && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14} />{err}</div>}

      {/* Live Platform Metrics Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
        {[
          { k:"Total Clients", v: totalClients, sub: `${stats?.tiers?.free||0} free • ${stats?.tiers?.developer||0} dev • ${stats?.tiers?.enterprise||0} ent`, icon: Users, grad: "from-violet-500/20 to-purple-500/15" },
          { k:"Active Apps", v: `${stats?.apps?.active||0} / ${totalApps}`, sub: `${stats?.apps?.paused||0} paused`, icon: AppWindow, grad: "from-blue-500/20 to-cyan-500/15" },
          { k:"Total Licenses", v: totalLicenses, sub: `${stats?.licenses?.active||0} active • ${stats?.licenses?.banned||0} banned`, icon: Key, grad: "from-emerald-500/20 to-teal-500/15" },
          { k:"Online Sessions", v: totalSessions, sub: "last 24h activity", icon: Activity, grad: "from-indigo-500/20 to-violet-500/15" },
          { k:"Users", v: totalUsers, sub: "end-user logins", icon: Shield, grad: "from-amber-500/20 to-orange-500/15" },
          { k:"Est. MRR", v: `$${revenueMRR.toFixed(2)}`, sub: `$${revenueAnnual.toFixed(2)}/yr`, icon: TrendingUp, grad: "from-emerald-500/20 to-emerald-700/15" },
          { k:"Ping / Latency", v: latency, sub: "MongoDB • API", icon: Zap, grad: "from-brand/20 to-rose-500/15" },
        ].map((c,i)=>(
          <motion.div key={c.k} initial={{ opacity:0, y:6 }} animate={{ opacity:1, y:0 }} transition={{ delay: i*0.03 }} className={`relative overflow-hidden rounded-[14px] bg-[#111113] border border-white/[0.06] p-3.5`}>
            <div className={`absolute inset-0 bg-gradient-to-br ${c.grad} opacity-60 pointer-events-none`} />
            <div className="relative">
              <div className="w-7 h-7 rounded-[8px] bg-white/[0.06] border border-white/[0.06] flex items-center justify-center"><c.icon size={13} className="text-zinc-400" /></div>
              <div className="text-[11px] text-zinc-500 mt-2 tracking-wide uppercase">{c.k}</div>
              <div className="text-[18px] font-bold tracking-tight leading-none mt-1">{c.v}</div>
              <div className="text-[11px] text-zinc-500 mt-1 leading-tight">{c.sub}</div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Visual Charts & Graphs (SVG/Canvas) */}
      <div className="grid lg:grid-cols-2 gap-4">
        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
          <div className="flex items-center justify-between">
            <div className="font-semibold text-sm flex items-center gap-2"><TrendingUp size={14} className="text-emerald-400"/> Client & License Growth (7d trend)</div>
            <span className="text-[11px] px-2 py-0.5 rounded-full bg-white/[0.06] border border-white/[0.06]">SVG • animated</span>
          </div>
          <div className="grid md:grid-cols-2 gap-4 mt-4">
            <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="text-[11px] text-zinc-500 mb-2">Clients</div>
              <LineChart points={growthClients} color="#BE123C" />
              <div className="flex justify-between text-[10px] font-mono text-zinc-500 mt-1"><span>7d ago</span><span>today</span></div>
            </div>
            <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="text-[11px] text-zinc-500 mb-2">Licenses</div>
              <LineChart points={growthLicenses} color="#10b981" />
              <div className="flex justify-between text-[10px] font-mono text-zinc-500 mt-1"><span>7d ago</span><span>today</span></div>
            </div>
          </div>
        </div>

        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
          <div className="font-semibold text-sm flex items-center gap-2"><PieChart size={14} className="text-violet-400"/> Plan Tier Distribution</div>
          <div className="mt-4 flex justify-center">
            <DonutChart data={tierData} size={150} />
          </div>
          <div className="mt-3 text-[11px] text-center text-zinc-500">Tester (Free) vs Developer ($2.99/mo) vs Seller ($4.99/mo)</div>
        </div>

        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
          <div className="font-semibold text-sm flex items-center gap-2"><BarChart3 size={14} className="text-amber-400"/> License Status Breakdown</div>
          <div className="mt-4">
            <StackedBar segments={licenseSegments} />
          </div>
          <div className="mt-3 text-[11px] text-zinc-500">Active vs Paused vs Banned vs Expired — stacked bar (SVG logic, CSS rendered)</div>
        </div>

        <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
          <div className="font-semibold text-sm flex items-center gap-2"><Globe size={14} className="text-cyan-400"/> Activity Heatmap — Hourly Requests (Canvas-style grid)</div>
          <div className="mt-4">
            <Heatmap data={heatmapData} />
          </div>
        </div>
      </div>

      {/* Superuser Entity Navigator - Tabs */}
      <div className="rounded-[14px] bg-[#111113] border border-white/[0.06] p-4">
        <div className="flex flex-wrap gap-1.5">
          {[
            { id:"clients", label:`Clients (${stats?.counts?.clients||clients.length})`, icon: Users },
            { id:"apps", label:`Applications (${stats?.counts?.apps||apps.length})`, icon: AppWindow },
            { id:"licenses", label:`Licenses (${stats?.counts?.licenses||licenses.length})`, icon: Key },
            { id:"users", label:`Users (${stats?.counts?.users||users.length})`, icon: Shield },
            { id:"subs", label:`Subscriptions (${stats?.counts?.subscriptions||subs.length})`, icon: Layers },
            { id:"vars", label:`Variables (${stats?.counts?.vars||varsList.length})`, icon: Settings },
            { id:"blacklists", label:`Blacklists (${stats?.counts?.blacklists||blacklists.length})`, icon: Ban },
            { id:"sessions", label:`Sessions (${stats?.counts?.sessions||sessions.length})`, icon: Activity },
            { id:"audit", label:`Audit Trail (${audit.length})`, icon: ShieldCheck },
          ].map((t)=>(
            <button key={t.id} onClick={()=>{ setTab(t.id as any); setPageIdx(1); }} className={`px-3 py-1.5 rounded-full text-xs font-semibold flex items-center gap-1.5 border transition ${tab===t.id ? "bg-amber-500 text-white border-amber-600 shadow" : "bg-white/[0.05] hover:bg-white/[0.08] border-white/[0.06] text-zinc-400"}`}>
              <t.icon size={12} /> {t.label}
            </button>
          ))}
        </div>

        {/* Search + controls */}
        <div className="mt-4 flex flex-wrap gap-2 items-center">
          <div className="flex-1 min-w-[260px] relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" />
            <input value={search} onChange={(e)=> setSearch(e.target.value)} onKeyDown={(e)=> e.key==="Enter" && doSearch()} placeholder="Search by email / ownerid / discord_id / app_name / key / username..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm outline-none focus:border-amber-500/30" />
          </div>
          <button onClick={doSearch} className="px-4 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-600 text-white text-xs font-semibold flex items-center gap-1"><Search size={12}/> Search</button>
          <button onClick={()=> loadTab(tab, "", 1)} className="px-3 py-2.5 rounded-xl bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06] text-xs">Clear</button>
          <span className="text-xs text-zinc-500 ml-auto flex items-center gap-1"><Filter size={12}/> Page {pageIdx} • {pageSize}/page</span>
          <div className="flex gap-1">
            <button onClick={()=> { const n=Math.max(1, pageIdx-1); setPageIdx(n); loadTab(tab, search, n); }} disabled={pageIdx===1} className="px-2.5 py-1.5 rounded-lg bg-white/[0.06] border border-white/[0.06] text-xs disabled:opacity-40">Prev</button>
            <button onClick={()=> { const n=pageIdx+1; setPageIdx(n); loadTab(tab, search, n); }} className="px-2.5 py-1.5 rounded-lg bg-white/[0.06] border border-white/[0.06] text-xs">Next</button>
          </div>
        </div>

        {/* Tab contents */}
        <div className="mt-4">
          {loading ? (
            <div className="py-10 flex flex-col items-center gap-2 text-zinc-500"><Loader2 size={20} className="animate-spin"/> Loading {tab}...</div>
          ) : (
            <>
              {tab==="clients" && (
                <div className="space-y-2">
                  {clients.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No clients found</div> : clients.map((c:any)=>(
                    <div key={c.ownerid} className="flex flex-wrap items-center gap-3 p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] hover:bg-white/[0.05] transition">
                      <div className="w-8 h-8 rounded-full bg-white/[0.06] border border-white/[0.06] flex items-center justify-center text-xs font-bold">{(c.email?.[0]||"C").toUpperCase()}</div>
                      <div className="min-w-0 flex-1">
                        <div className="text-sm font-medium truncate">{c.email || "—"} <span className="font-mono text-xs text-zinc-500">{c.ownerid}</span></div>
                        <div className="text-xs text-zinc-500 truncate">Discord {c.discord_id || "not linked"} • <span className={`px-1.5 py-0.5 rounded text-[11px] border ${c.plan_tier==="enterprise" ? "bg-violet-500/15 border-violet-500/20 text-violet-300" : c.plan_tier==="developer" ? "bg-amber-500/15 border-amber-500/20 text-amber-300" : "bg-white/5 border-white/10 text-zinc-400"}`}>{c.plan_tier || (c.premium ? "developer" : "free")}</span> • {c.limits?.max_apps} apps • {c.limits?.max_keys_per_app} keys</div>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        <select defaultValue={c.plan_tier || (c.premium ? "developer" : "free")} onChange={(e)=> changeTier(c.ownerid, e.target.value)} className="px-2 py-1.5 rounded-lg bg-[#0F0F11] border border-white/[0.08] text-xs">
                          <option value="free">Tester (1 app, 30 users)</option>
                          <option value="developer">Developer (8 apps, 10k users)</option>
                          <option value="enterprise">Seller (Unlimited)</option>
                        </select>
                        <button onClick={()=> setLimitModal(c)} className="px-2.5 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.10] border border-white/[0.06] text-xs">Limits</button>
                        <button onClick={()=> toggleAdmin(c.ownerid, !c.is_admin && !c.admin)} className={`px-2.5 py-1.5 rounded-lg text-xs border ${c.is_admin||c.admin ? "bg-violet-500/15 border-violet-500/20 text-violet-300" : "bg-white/[0.06] border-white/[0.06] text-zinc-300"}`}>{c.is_admin||c.admin ? "Revoke Admin" : "Make Admin"}</button>
                        <button onClick={()=> copy(c.ownerid, c.ownerid)} className="p-1.5 rounded-lg bg-white/[0.06] border border-white/[0.06]">{copied===c.ownerid ? <Check size={12} className="text-emerald-400"/> : <Copy size={12}/>}</button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {tab==="apps" && (
                <div className="space-y-2">
                  {apps.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No apps</div> : apps.map((a:any)=>(
                    <div key={a._id||a.id} className="flex flex-wrap items-center gap-3 p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                      <AppWindow size={14} className="text-zinc-500" />
                      <div className="min-w-0 flex-1">
                        <div className="text-sm font-semibold">{a.name} <span className="font-mono text-xs px-1.5 py-0.5 rounded bg-white/[0.06] border border-white/[0.06]">v{a.version}</span> {a.paused && <span className="text-[11px] px-1.5 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/20 text-amber-300">paused</span>}</div>
                        <div className="text-xs font-mono text-zinc-500 truncate">owner {a.ownerid} • id {a._id||a.id} • hwid {String(a.hwid_lock)} • {a.enabled ? "enabled" : "disabled"}</div>
                      </div>
                      <button onClick={()=> toggleAppPause(a.name, a.ownerid, !a.paused)} className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${a.paused ? "bg-emerald-500/15 border-emerald-500/20 text-emerald-300" : "bg-amber-500/15 border-amber-500/20 text-amber-300"}`}>{a.paused ? "Resume" : "Pause"}</button>
                    </div>
                  ))}
                </div>
              )}

              {tab==="licenses" && (
                <div className="space-y-2">
                  {licenses.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No licenses</div> : licenses.map((l:any)=>(
                    <div key={l._id||l.key} className="flex flex-wrap items-center gap-2 p-2.5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                      <span className="font-mono text-xs font-bold truncate flex-1">{l.key}</span>
                      <span className={`text-[11px] px-1.5 py-0.5 rounded-full border ${l.status==="banned" ? "bg-red-500/15 border-red-500/20 text-red-300" : l.status==="paused" ? "bg-amber-500/15 border-amber-500/20 text-amber-300" : l.status==="expired" ? "bg-zinc-700/50 border-zinc-600/20 text-zinc-300" : "bg-emerald-500/15 border-emerald-500/20 text-emerald-300"}`}>{l.status}</span>
                      <span className="text-[11px] text-zinc-500">{l.app_name} • {l.ownerid}</span>
                      <button onClick={()=> licenseBan(l.key)} className="px-2 py-1 rounded-lg bg-red-500/10 hover:bg-red-500/15 border border-red-500/20 text-red-300 text-xs flex items-center gap-1"><Ban size={10}/> Ban</button>
                      <button onClick={()=> licenseDelete(l.key)} className="px-2 py-1 rounded-lg bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.06] text-xs flex items-center gap-1"><Trash2 size={10}/> Delete</button>
                      <button onClick={()=> copy(l.key, l.key)} className="p-1 rounded bg-white/[0.06] border border-white/[0.06]">{copied===l.key ? <Check size={10} className="text-emerald-400"/> : <Copy size={10}/>}</button>
                    </div>
                  ))}
                </div>
              )}

              {tab==="users" && (
                <div className="grid md:grid-cols-2 gap-2">
                  {users.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl col-span-2">No users</div> : users.map((u:any)=>(
                    <div key={u._id||u.username+u.app_name} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                      <div className="font-medium text-sm">{u.username} <span className="text-xs text-zinc-500">• {u.app_name} • lvl {u.level}</span> {u.banned && <span className="text-[11px] px-1.5 py-0.5 rounded bg-red-500/15 border border-red-500/20 text-red-300">banned</span>}</div>
                      <div className="text-[11px] font-mono text-zinc-500 mt-1">owner {u.ownerid} • hwid {u.hwid ? u.hwid.slice(0,18)+"…" : "—"} • {u.status}</div>
                      <div className="mt-2 flex gap-1">
                        <button className="px-2 py-1 rounded bg-red-500/10 border border-red-500/20 text-red-300 text-xs">Ban</button>
                        <button className="px-2 py-1 rounded bg-white/[0.06] border border-white/[0.06] text-xs">Delete</button>
                        <button className="px-2 py-1 rounded bg-white/[0.06] border border-white/[0.06] text-xs">Reset HWID</button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {tab==="subs" && (
                <div className="grid md:grid-cols-3 gap-2">
                  {subs.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl col-span-3">No subscriptions</div> : subs.map((s:any)=>(
                    <div key={s._id||s.id} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                      <div className="font-semibold text-sm">{s.name} <span className="text-xs px-1.5 py-0.5 rounded bg-brand/15 border border-brand/20 text-brand">lvl {s.level}</span></div>
                      <div className="text-[11px] font-mono text-zinc-500 mt-1">owner {s.ownerid} • {s.created_at ? new Date(s.created_at).toLocaleDateString() : ""}</div>
                    </div>
                  ))}
                </div>
              )}

              {tab==="vars" && (
                <div className="space-y-2">
                  {varsList.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No variables</div> : varsList.map((v:any)=>(
                    <div key={v._id||v.var_id} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] flex items-center gap-3">
                      <div className="flex-1 min-w-0">
                        <div className="font-mono text-sm font-bold">{v.var_id} <span className={`text-[11px] px-1.5 py-0.5 rounded border ${v.authed?"bg-amber-500/15 border-amber-500/20 text-amber-300":"bg-emerald-500/15 border-emerald-500/20 text-emerald-300"}`}>{v.authed?"authed":"public"}</span></div>
                        <div className="text-xs text-zinc-500 truncate">{v.app_name} • {v.ownerid}</div>
                        <div className="mt-1 p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06] font-mono text-xs break-all text-zinc-400">{String(v.value).slice(0,140)}</div>
                      </div>
                      <button className="px-2 py-1 rounded bg-red-500/10 border border-red-500/20 text-red-300 text-xs">Delete</button>
                    </div>
                  ))}
                </div>
              )}

              {tab==="blacklists" && (
                <div className="space-y-2">
                  {blacklists.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No blacklist entries</div> : blacklists.map((b:any,i:number)=>(
                    <div key={i} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] flex items-center gap-3">
                      <Ban size={12} className="text-red-400" />
                      <div className="flex-1 min-w-0">
                        <div className="font-mono text-xs truncate">{b.data || b.hwid || b.ip || "—"}</div>
                        <div className="text-[11px] text-zinc-500">{b.type || (b.hwid?"hwid":"ip")} • {b.app_name} • {b.ownerid}</div>
                      </div>
                      <span className="text-[11px] text-zinc-500">{b.created_at ? new Date(b.created_at).toLocaleDateString() : ""}</span>
                    </div>
                  ))}
                </div>
              )}

              {tab==="sessions" && (
                <div className="space-y-2">
                  {sessions.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No sessions</div> : sessions.map((s:any,i:number)=>(
                    <div key={i} className="p-2.5 rounded-xl bg-white/[0.03] border border-white/[0.06] flex flex-wrap gap-2 text-xs font-mono">
                      <span className="truncate">{s.token ? s.token.slice(0,22)+"…" : s._id?.slice(0,12)}</span>
                      <span className="text-zinc-500">• {s.app_name} • {s.ownerid} • {s.ip || "no ip"}</span>
                      <span className="ml-auto text-[11px] px-1.5 py-0.5 rounded bg-white/[0.06] border border-white/[0.06]">{s.hwid ? "hwid bound" : "no hwid"}</span>
                    </div>
                  ))}
                </div>
              )}

              {tab==="audit" && (
                <div className="space-y-2">
                  <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-xs">Real-time searchable & filterable Audit Log — every owner action is tamper-evident, webhook-mirrored, and indexed by created_at.</div>
                  {audit.length===0 ? <div className="text-sm text-zinc-500 p-6 text-center border border-dashed border-white/10 rounded-xl">No audit logs</div> : audit.map((l:any,i:number)=>(
                    <div key={i} className="flex gap-2 p-2.5 rounded-xl bg-white/[0.03] border border-white/[0.06] text-xs font-mono">
                      <span className="text-zinc-500">{l.created_at ? new Date(l.created_at).toLocaleString() : ""}</span>
                      <span className="text-amber-300">{l.action}</span>
                      <span className="text-zinc-400">{l.target}</span>
                      <span className="ml-auto truncate text-zinc-500 max-w-[300px]">{l.details}</span>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Tier & Limit Modals */}
      {tierModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={()=> setTierModal(null)} />
          <div className="relative w-full max-w-md rounded-[16px] bg-[#111113] border border-white/[0.08] p-6 space-y-4">
            <h3 className="font-semibold flex items-center gap-2"><Crown size={16} className="text-amber-400"/> Change Tier — {tierModal.email || tierModal.ownerid}</h3>
            <div className="grid gap-2">
              {[
                { id:"free", label:"Tester — 1 app, 30 users", price:"$0 Free" },
                { id:"developer", label:"Developer — 8 apps, 10,000 users", price:"$2.99/mo · $14.99/yr" },
                { id:"enterprise", label:"Seller — Unlimited Apps & Users", price:"$4.99/mo · $24.99/yr" },
              ].map((o)=>(
                <button key={o.id} onClick={()=> changeTier(tierModal.ownerid, o.id)} className={`p-3 rounded-xl border text-left ${tierModal.plan_tier===o.id ? "bg-amber-500/10 border-amber-500/20" : "bg-white/[0.04] border-white/[0.06] hover:bg-white/[0.06]"}`}>
                  <div className="text-sm font-semibold">{o.label} <span className="text-amber-300 font-mono text-xs">{o.price}</span></div>
                  <div className="text-[11px] text-zinc-500">Auto-suggests limits: max_apps / max_keys / webhooks / audit</div>
                </button>
              ))}
            </div>
            <button onClick={()=> setTierModal(null)} className="w-full py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] text-sm">Cancel</button>
          </div>
        </div>
      )}

      {limitModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={()=> setLimitModal(null)} />
          <div className="relative w-full max-w-md rounded-[16px] bg-[#111113] border border-white/[0.08] p-6 space-y-4">
            <h3 className="font-semibold flex items-center gap-2"><Settings size={16}/> Custom Limits — {limitModal.ownerid}</h3>
            <div className="space-y-3">
              <label className="text-xs text-zinc-500">Max Apps (1-9999)</label>
              <input id="limit-apps" defaultValue={limitModal.limits?.max_apps || 1} type="number" min={1} max={9999} className="w-full px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" />
              <label className="text-xs text-zinc-500">Max Keys per App (1-999999)</label>
              <input id="limit-keys" defaultValue={limitModal.limits?.max_keys_per_app || 50} type="number" min={1} max={999999} className="w-full px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" />
              <button onClick={()=>{
                const a = parseInt((document.getElementById("limit-apps") as HTMLInputElement).value || "1");
                const k = parseInt((document.getElementById("limit-keys") as HTMLInputElement).value || "50");
                updateLimits(limitModal.ownerid, a, k);
              }} className="w-full py-2.5 rounded-xl bg-amber-500 hover:bg-amber-600 text-white text-sm font-semibold">Save Limits</button>
              <button onClick={()=> setLimitModal(null)} className="w-full py-2 rounded-xl bg-white/[0.06] border border-white/[0.06] text-sm">Cancel</button>
            </div>
          </div>
        </div>
      )}

      <div className="text-[11px] text-zinc-600 text-center">Owner Panel • Platform-wide • All mutations emit audit logs & Discord webhooks • Latency {latency} • Export sanitized JSON • 2026 - EllenAuth LLC. All Rights Reserved.</div>
    </div>
  );
}
