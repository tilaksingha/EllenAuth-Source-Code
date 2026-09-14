"use client";
import { useEffect, useState } from "react";
import { Ban, Plus, Search, Trash2, AlertCircle, Loader2, Shield, RefreshCw } from "lucide-react";
import { Pagination } from "../../../../components/Pagination";

const PAGE_SIZE = 15;

export default function BlacklistPage() {
  const [apps, setApps] = useState<any[]>([]); const [appName, setApp] = useState("");
  const [entries, setEntries] = useState<any[]>([]); const [hwid, setHwid] = useState(""); const [ip, setIp] = useState(""); const [reason, setReason] = useState("");
  const [loading, setLoading] = useState(false); const [fetching, setFetching] = useState(false); const [err, setErr] = useState<string | null>(null); const [search, setSearch] = useState("");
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
      const r = await fetch(`/api/web/blacklists?app_name=${encodeURIComponent(appName)}&page=${p}&pageSize=${PAGE_SIZE}`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json(); if (!r.ok) throw new Error(d.detail || "Failed");
      setEntries(d.blacklists || []);
      setTotal(d.total ?? d.blacklists?.length ?? 0);
      setTotalPages(d.totalPages ?? Math.max(1, Math.ceil((d.total ?? d.blacklists?.length ?? 0)/PAGE_SIZE)));
      setPage(d.page ?? p);
    } catch (e: any) { const msg = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running? Check RAFF_API and run: python main.py on port 8000" : e.message; setErr(msg); } finally { setFetching(false); }
  };
  useEffect(() => { loadApps().catch(() => {}); }, []);
  useEffect(() => { if (appName){ setPage(1); load(1).catch(() => {}); } }, [appName]);
  useEffect(()=>{ setPage(1); },[search]);

  const add = async () => {
    if (!appName || (!hwid.trim() && !ip.trim())) return setErr("Select app and provide HWID or IP");
    setLoading(true); setErr(null);
    try {
      const token = getToken();
      const r = await fetch(`/api/web/blacklist/add`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ app_name: appName, hwid: hwid.trim() || undefined, ip: ip.trim() || undefined, reason }) });
      const d = await r.json(); if (!r.ok) throw new Error(d.detail || "Failed");
      setHwid(""); setIp(""); setReason(""); await load(1);
    } catch (e: any) { const msg = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running? Check RAFF_API and run: python main.py on port 8000" : e.message; setErr(msg); } finally { setLoading(false); }
  };
  const remove = async (e: any) => {
    if (!confirm(`Remove block for ${e.hwid || e.ip}?`)) return;
    try {
      const token = getToken();
      const r = await fetch(`/api/web/blacklist/remove`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ app_name: appName, hwid: e.hwid, ip: e.ip }) });
      const d = await r.json(); if (!r.ok) throw new Error(d.detail || "Failed"); await load(page);
    } catch (e: any) { setErr(e.message); }
  };
  const filtered = entries.filter(x => !search || (x.hwid || "").toLowerCase().includes(search.toLowerCase()) || (x.ip || "").toLowerCase().includes(search.toLowerCase()));
  const isSearching = search.trim().length>0;
  const displayTotal = isSearching ? filtered.length : total;
  const displayTotalPages = isSearching ? Math.max(1, Math.ceil(filtered.length / PAGE_SIZE)) : totalPages;
  const displayPage = isSearching ? Math.min(page, displayTotalPages) : page;
  const paginated = isSearching ? filtered.slice((displayPage-1)*PAGE_SIZE, displayPage*PAGE_SIZE) : filtered;
  const handlePageChange=(newPage:number)=>{ if(isSearching) setPage(newPage); else load(newPage); };

  return (
    <div className="space-y-6 max-w-6xl font-outfit">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2 font-outfit tracking-tight"><Ban size={20} className="text-red-500" /> Blacklist</h1>
        <p className="text-sm text-[var(--text)]/60 mt-1 font-outfit">Block HWID or IP per app. Checked on <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/init</code> and <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/license</code>.</p>
      </div>
      <div className="glass rounded-xl p-5 space-y-4">
        <div className="grid md:grid-cols-[160px_1fr_1fr_auto] gap-3 items-end">
          <div>
            <label className="text-xs text-[var(--text)]/60 font-outfit font-medium">App</label>
            <select value={appName} onChange={e => setApp(e.target.value)} className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit">
              <option value="">Select app</option>
              {apps.map(a => <option key={a.id} value={a.name}>{a.name}</option>)}
            </select>
          </div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">HWID (SID)</label><input value={hwid} onChange={e => setHwid(e.target.value)} placeholder="S-1-5-21-..." className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <div><label className="text-xs text-[var(--text)]/60 font-outfit font-medium">IP</label><input value={ip} onChange={e => setIp(e.target.value)} placeholder="1.2.3.4" className="w-full mt-1.5 px-3 py-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
          <button onClick={add} disabled={loading || !appName} className="px-5 py-3 rounded-xl bg-red-500 hover:bg-red-600 text-white text-sm font-semibold flex items-center gap-2 h-[46px] disabled:opacity-40 font-outfit">{loading ? <Loader2 size={14} className="animate-spin" /> : <Plus size={14} />} Block</button>
        </div>
        <input value={reason} onChange={e => setReason(e.target.value)} placeholder="Reason (optional)" className="w-full px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" />
        {err && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-200 font-outfit"><AlertCircle size={14} />{err}</div>}
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 relative"><Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text)]/30" /><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search HWID/IP..." className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus font-outfit" /></div>
        <button onClick={()=>load(page)} className="p-2.5 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)]"><RefreshCw size={14} /></button>
        <span className="text-xs px-2.5 py-1 rounded-full bg-[var(--glass)] border border-[var(--border)] font-outfit font-medium">{total} blocks • Page {page} of {totalPages}</span>
      </div>
      {fetching ? <div className="h-20 glass rounded-xl animate-pulse" /> : filtered.length === 0 ? (
        <div className="glass rounded-xl p-10 text-center"><div className="w-12 h-12 rounded-full bg-[var(--glass)] border border-[var(--border)] flex items-center justify-center mx-auto"><Shield size={18} className="text-[var(--text)]/40" /></div><div className="font-medium mt-3 font-outfit">No blocks</div><p className="text-sm text-[var(--text)]/40 font-outfit">{search?`No blocks match "${search}"`:"Add HWID or IP above. Empty state is good — no one blocked."}</p></div>
      ) : (
        <>
          <div className="space-y-2">
            {paginated.map((e, i) => (
              <div key={i} className="glass rounded-xl px-4 py-3 flex items-center gap-3">
                <div className="flex-1 min-w-0">
                  <div className="text-xs font-mono truncate">{e.hwid ? `HWID ${e.hwid}` : `IP ${e.ip}`}</div>
                  <div className="text-[11px] text-[var(--text)]/30 truncate font-outfit">{e.reason || "no reason"} • {e.created_at ? new Date(e.created_at).toLocaleString() : ""}</div>
                </div>
                <button onClick={() => remove(e)} className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-300 border border-red-500/20"><Trash2 size={14} /></button>
              </div>
            ))}
          </div>
          <Pagination page={displayPage} totalPages={displayTotalPages} total={displayTotal} pageSize={PAGE_SIZE} onPageChange={handlePageChange} />
        </>
      )}
    </div>
  );
}
