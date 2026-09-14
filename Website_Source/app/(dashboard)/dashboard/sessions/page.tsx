"use client";
import { useEffect, useState } from "react";
import { Activity, Search, RefreshCw, BarChart3, Key, Users, Layers, Ban, Settings } from "lucide-react";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

export default function SessionsPage() {
  const [apps, setApps] = useState<any[]>([]); const [appName, setApp] = useState("");
  const [stats, setStats] = useState<any>(null); const [sessions, setSessions] = useState<any[]>([]);
  const [fetching, setFetching] = useState(false); const [err, setErr] = useState<string | null>(null);
  const [page,setPage]=useState(1); const [total,setTotal]=useState(0); const [totalPages,setTotalPages]=useState(1);
  const getToken = () => typeof window !== "undefined" ? localStorage.getItem("raff_token") : null;

  const loadApps = async () => {
    const token = getToken();
    const r = await fetch(`/api/web/apps?page=1&pageSize=100`, { headers: { Authorization: `Bearer ${token}` } });
    const d = await r.json(); if (d.success) { setApps(d.apps || []); if (d.apps[0] && !appName) setApp(d.apps[0].name); }
  };
  const load = async (p=page) => {
    if (!appName) return;
    setFetching(true);
    try {
      const token = getToken();
      const [sRes, sessRes] = await Promise.all([
        fetch(`/api/web/app-stats?app_name=${encodeURIComponent(appName)}`, { headers: { Authorization: `Bearer ${token}` } }),
        fetch(`/api/web/sessions?app_name=${encodeURIComponent(appName)}&page=${p}&pageSize=${PAGE_SIZE}`, { headers: { Authorization: `Bearer ${token}` } })
      ]);
      const s = await sRes.json(); const sess = await sessRes.json();
      if (!sRes.ok) throw new Error(s.detail || "Stats failed"); if (!sessRes.ok) throw new Error(sess.detail || "Sessions failed");
      setStats(s.stats); setSessions(sess.sessions || []);
      setTotal(sess.total ?? sess.sessions?.length ?? 0);
      setTotalPages(sess.totalPages ?? Math.max(1, Math.ceil((sess.total ?? sess.sessions?.length ?? 0)/PAGE_SIZE)));
      setPage(sess.page ?? p);
    } catch (e: any) { const msg = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running? Check RAFF_API and run: python main.py on port 8000" : e.message; setErr(msg); } finally { setFetching(false); }
  };
  useEffect(() => { loadApps().catch(() => {}); }, []);
  useEffect(() => { if (appName){ setPage(1); load(1).catch(() => {}); } }, [appName]);
  const handlePageChange=(newPage:number)=> load(newPage);

  return (
    <div className="space-y-6 max-w-6xl font-outfit">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2 font-outfit tracking-tight"><Activity size={20} className="text-brand" /> Sessions & Stats</h1>
          <p className="text-sm text-[var(--text)]/60 mt-1 font-outfit">Per-app insights. Same as Discord <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/app-stats</code> and <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/sessions</code>.</p>
        </div>
        <select value={appName} onChange={e => setApp(e.target.value)} className="px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit">
          <option value="">Select app</option>
          {apps.map(a => <option key={a.id} value={a.name}>{a.name}</option>)}
        </select>
      </div>

      {err && <div className="px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-200 font-outfit">{err}</div>}

      {stats && (
        <div className="grid md:grid-cols-4 gap-4">
          {[
            { k: "Total keys", v: stats.total, icon: Key, desc: `${stats.active} active` },
            { k: "Users", v: stats.users, icon: Users, desc: "Logins" },
            { k: "Sessions", v: stats.sessions, icon: Activity, desc: "Recent" },
            { k: "Vars / Blacklists", v: `${stats.vars} / ${stats.blacklists}`, icon: Settings, desc: `${stats.banned} banned • ${stats.paused} paused` },
          ].map(c => (
            <div key={c.k} className="glass rounded-xl p-4">
              <div className="w-8 h-8 rounded-lg bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center"><c.icon size={14} /></div>
              <div className="text-xs text-[var(--text)]/40 mt-3 font-outfit">{c.k}</div>
              <div className="text-xl font-bold font-outfit">{c.v}</div>
              <div className="text-[11px] text-[var(--text)]/30 font-outfit">{c.desc}</div>
            </div>
          ))}
        </div>
      )}

      <div className="glass rounded-xl p-5">
        <div className="flex items-center justify-between">
          <div className="font-semibold text-sm flex items-center gap-2 font-outfit"><BarChart3 size={14} /> Recent sessions{appName ? ` • ${appName}` : ""} <span className="text-xs font-normal text-[var(--text)]/40">• Page {page} of {totalPages} • {total} total</span></div>
          <button onClick={()=>load(page)} className="p-2 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><RefreshCw size={14} /></button>
        </div>
        {fetching ? <div className="mt-4 h-24 animate-pulse bg-[var(--glass)] rounded-xl" /> : sessions.length === 0 ? (
          <div className="mt-4 p-8 text-center text-sm text-[var(--text)]/40 font-outfit">No sessions yet. Valid licenses will create sessions on login.</div>
        ) : (
          <>
            <div className="mt-4 space-y-2">
              {sessions.map((s, i) => (
                <div key={i} className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] flex flex-wrap items-center gap-3 text-xs font-outfit">
                  <span className="font-mono truncate">token {s.token}</span>
                  <span className="text-[var(--text)]/30">•</span>
                  <span className="font-mono truncate">hwid {s.hwid || "—"}</span>
                  <span className="text-[var(--text)]/30">•</span>
                  <span>IP {s.ip || "—"}</span>
                  <span className="ml-auto text-[11px] px-1.5 py-0.5 rounded bg-[var(--glass)] border border-[var(--border)]">{s.validated ? "validated" : "pending"}</span>
                  <span className="text-[var(--text)]/30">{s.created_at ? new Date(s.created_at).toLocaleString() : ""}</span>
                </div>
              ))}
            </div>
            <div className="mt-4">
              <Pagination page={page} totalPages={totalPages} total={total} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
            </div>
          </>
        )}
      </div>
    </div>
  );
}
