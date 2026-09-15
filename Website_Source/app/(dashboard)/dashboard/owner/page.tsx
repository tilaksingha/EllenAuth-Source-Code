"use client";
import { useEffect, useState } from "react";
import { Crown, Search, Shield, Users, Key, AppWindow, Layers, Loader2, AlertCircle, Eye, Copy, Check } from "lucide-react";
import { motion } from "framer-motion";
import { useToast } from "../../../../components/Toast";

export default function OwnerPanelPage() {
  const [clients, setClients] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<any | null>(null);
  const [apps, setApps] = useState<any[]>([]);
  const [licenses, setLicenses] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [audit, setAudit] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const { showToast } = useToast();
  const getToken = () => typeof window !== "undefined" ? localStorage.getItem("raff_token") : null;

  const loadClients = async () => {
    setLoading(true); setErr(null);
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/clients?search=${encodeURIComponent(search)}&page=1&pageSize=20`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Owner check failed — is your Discord in OWNER_IDS?");
      setClients(d.clients || []);
    } catch (e: any) {
      setErr(e.message); showToast("error", e.message);
    } finally { setLoading(false); }
  };
  useEffect(() => { loadClients().catch(() => {}); }, []);
  const loadAudit = async () => {
    try {
      const token = getToken();
      const r = await fetch(`/api/owner/audit?page=1&pageSize=10`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (r.ok) setAudit(d.logs || []);
    } catch {}
  };
  useEffect(() => { loadAudit().catch(()=>{}); }, []);

  const selectClient = async (c: any) => {
    setSelected(c);
    try {
      const token = getToken();
      const [aR, lR, uR] = await Promise.all([
        fetch(`/api/owner/apps?ownerid=${encodeURIComponent(c.ownerid)}&page=1&pageSize=10`, { headers: { Authorization: `Bearer ${token}` } }),
        fetch(`/api/owner/licenses?ownerid=${encodeURIComponent(c.ownerid)}&page=1&pageSize=10`, { headers: { Authorization: `Bearer ${token}` } }),
        fetch(`/api/owner/users?ownerid=${encodeURIComponent(c.ownerid)}&page=1&pageSize=10`, { headers: { Authorization: `Bearer ${token}` } }),
      ]);
      const aD = await aR.json(); if (aR.ok) setApps(aD.apps || []);
      const lD = await lR.json(); if (lR.ok) setLicenses(lD.licenses || []);
      const uD = await uR.json(); if (uR.ok) setUsers(uD.users || []);
    } catch (e: any) { showToast("error", e.message); }
  };

  const copy = async (txt: string, k: string) => {
    try { await navigator.clipboard.writeText(txt); setCopied(k); setTimeout(() => setCopied(null), 1200); showToast("success", "Copied"); } catch { showToast("error", "Copy failed"); }
  };

  if (loading && clients.length === 0) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-20 glass rounded-xl" />
        <div className="h-40 glass rounded-xl" />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl">
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-[12px] bg-amber-500/15 border border-amber-500/20 flex items-center justify-center"><Crown size={16} className="text-amber-400" /></div>
        <div>
          <h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2">Owner Panel <span className="text-[11px] px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/20 text-amber-300 font-mono">PLATFORM-WIDE</span></h1>
          <p className="text-sm text-zinc-500 mt-1">Operational oversight — view/manage every client's apps, licenses, keys, users. <span className="text-amber-400">Cannot edit client ID/secret/app version.</span> All actions are audit-logged.</p>
        </div>
      </div>

      {err && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14} />{err}</div>}

      <div className="glass rounded-xl p-4 flex items-center gap-3">
        <Search size={14} className="text-zinc-500" />
        <input value={search} onChange={(e) => setSearch(e.target.value)} onKeyDown={(e) => e.key === "Enter" && loadClients()} placeholder="Search clients by email / ownerid / discord_id..." className="flex-1 bg-transparent text-sm focus:outline-none" />
        <button onClick={loadClients} className="px-3 py-1.5 rounded-lg bg-amber-500/10 hover:bg-amber-500/15 border border-amber-500/20 text-xs text-amber-300">Search</button>
        <span className="text-xs text-zinc-500">{clients.length} clients</span>
      </div>

      <div className="grid md:grid-cols-[360px_1fr] gap-4">
        <div className="space-y-2 max-h-[70vh] overflow-y-auto scroll-thin pr-1">
          {clients.map((c) => (
            <motion.button
              key={c.ownerid}
              onClick={() => selectClient(c)}
              whileHover={{ scale: 1.01 }}
              whileTap={{ scale: 0.99 }}
              className={`w-full text-left p-3 rounded-xl border flex items-center gap-3 ${selected?.ownerid === c.ownerid ? "bg-amber-500/10 border-amber-500/20" : "bg-[#111113] border-white/[0.06] hover:border-white/[0.10]"}`}
            >
              <div className="w-8 h-8 rounded-full bg-white/[0.06] border border-white/[0.06] flex items-center justify-center text-xs font-bold shrink-0">{(c.email?.[0] || "C").toUpperCase()}</div>
              <div className="min-w-0 flex-1">
                <div className="text-xs font-medium truncate">{c.email}</div>
                <div className="text-[11px] font-mono text-zinc-500 truncate">{c.ownerid} {c.discord_id ? `• ${c.discord_id}` : "• not linked"}</div>
                <div className="text-[11px] text-zinc-500">{c.premium ? "premium" : "free"} • {c.limits?.max_apps} apps</div>
              </div>
              <Eye size={12} className="text-zinc-500" />
            </motion.button>
          ))}
          {clients.length === 0 && !loading && <div className="text-xs text-zinc-500 p-4 text-center">No clients match search</div>}
        </div>

        <div className="space-y-4">
          {!selected ? (
            <div className="glass rounded-xl p-8 text-center">
              <Shield size={20} className="mx-auto text-zinc-500" />
              <div className="font-medium mt-2">Select a client</div>
              <p className="text-sm text-zinc-500 mt-1">Pick a client on the left to drill into their Apps / Licenses / Users. Owner Panel is read-only for client credentials.</p>
              <div className="mt-4 p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-left text-xs">
                <div className="font-medium text-amber-300">Audit Log (recent)</div>
                {audit.length === 0 ? <div className="text-zinc-500 mt-1">No actions yet</div> : audit.slice(0, 5).map((l, i) => (
                  <div key={i} className="flex gap-2 mt-1 text-[11px] font-mono text-zinc-400"><span>{new Date(l.created_at).toLocaleTimeString()}</span><span className="text-amber-300">{l.owner_email}</span><span>{l.action}</span><span className="truncate">{l.target}</span></div>
                ))}
              </div>
            </div>
          ) : (
            <>
              <div className="glass rounded-xl p-4">
                <div className="font-semibold text-sm flex items-center gap-2"><Crown size={14} className="text-amber-400" />{selected.email} <span className="font-mono text-xs text-zinc-500">{selected.ownerid}</span></div>
                <div className="mt-2 grid grid-cols-3 gap-2 text-xs">
                  <div className="p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06]"><div className="text-zinc-500">Discord</div><div className="font-mono truncate">{selected.discord_id || "not linked"}</div></div>
                  <div className="p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06]"><div className="text-zinc-500">Secret</div><div className="font-mono truncate blur-sm hover:blur-none transition">••••••••</div><div className="text-[11px] text-amber-400 mt-1">Hidden — owner cannot view/edit</div></div>
                  <div className="p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06]"><div className="text-zinc-500">Client ID</div><div className="font-mono truncate">{selected.ownerid}</div><div className="text-[11px] text-amber-400 mt-1">Read-only</div></div>
                </div>
                <p className="text-[11px] text-amber-500/70 mt-2">Owner Panel explicitly cannot edit client ID, secret, or app version numbers — operational oversight only.</p>
              </div>

              <div className="grid md:grid-cols-3 gap-3">
                <div className="glass rounded-xl p-3">
                  <div className="font-medium text-xs flex items-center gap-1"><AppWindow size={12} /> Apps ({apps.length})</div>
                  {apps.map((a) => (
                    <div key={a._id || a.id} className="mt-2 p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06] text-xs">
                      <div className="font-medium flex items-center gap-1">{a.name} <span className="font-mono text-[11px] px-1 py-0.5 rounded bg-white/[0.06] border border-white/[0.06]">v{a.version}</span> <span className="ml-auto text-[11px] text-amber-400">version locked</span></div>
                      <div className="font-mono text-[11px] text-zinc-500">id {a._id || a.id} • owner {a.ownerid}</div>
                    </div>
                  ))}
                  {apps.length === 0 && <div className="text-xs text-zinc-500 mt-2">No apps</div>}
                </div>
                <div className="glass rounded-xl p-3">
                  <div className="font-medium text-xs flex items-center gap-1"><Key size={12} /> Licenses ({licenses.length})</div>
                  {licenses.map((l) => (
                    <div key={l._id || l.key} className="mt-2 p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06] text-xs font-mono truncate">{l.key} <span className="text-zinc-500">• {l.status} • {l.app_name}</span></div>
                  ))}
                  {licenses.length === 0 && <div className="text-xs text-zinc-500 mt-2">No licenses</div>}
                </div>
                <div className="glass rounded-xl p-3">
                  <div className="font-medium text-xs flex items-center gap-1"><Users size={12} /> Users ({users.length})</div>
                  {users.map((u) => (
                    <div key={u._id || u.username} className="mt-2 p-2 rounded-lg bg-[#0F0F11] border border-white/[0.06] text-xs">
                      <div className="font-medium">{u.username} <span className="text-zinc-500">• {u.subscription}</span></div>
                      <div className="font-mono text-[11px] text-zinc-500">hwid {u.hwid ? u.hwid.slice(0, 12) + "…" : "—"} • {u.banned ? "banned" : "active"}</div>
                    </div>
                  ))}
                  {users.length === 0 && <div className="text-xs text-zinc-500 mt-2">No users</div>}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
