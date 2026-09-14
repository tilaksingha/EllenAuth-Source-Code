"use client";
import { useEffect, useState } from "react";
import { Sliders, Copy, Check, Eye, EyeOff, Unlink, Shield, AlertCircle, Loader2, RefreshCw, Save } from "lucide-react";
import { useToast } from "../../../../components/Toast";
import { ConfirmModal } from "../../../../components/ConfirmModal";

export default function SettingsPage() {
  const [me, setMe] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [showSecret, setShowSecret] = useState(false);
  const [copied, setCopied] = useState<string | null>(null);
  const [editId, setEditId] = useState(""); const [editSecret, setEditSecret] = useState(""); const [editVersion, setEditVersion] = useState("");
  const [saving, setSaving] = useState<string | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const { showToast } = useToast();
  const getToken = () => typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;

  const load = async () => {
    setLoading(true);
    try {
      const token = getToken();
      const r = await fetch(`/api/web/me`, { headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Failed to load profile");
      setMe(d);
      setEditId(d.ownerid); setEditVersion(d.version);
    } catch (e: any) { const m = e.message?.includes("Failed to fetch") ? "Cannot reach API. Is backend running?" : e.message; setErr(m); showToast("error", m); } finally { setLoading(false); }
  };
  useEffect(() => { load().catch(() => {}); }, []);

  const copy = async (t: string, k: string) => { try { await navigator.clipboard.writeText(t); setCopied(k); setTimeout(() => setCopied(null), 1200); showToast("success","Copied") } catch { showToast("error","Copy failed"); } };

  const update = async (what: "id" | "secret" | "version", value?: string) => {
    if (what === "id" && (!value || value.length !== 10)) { showToast("error","OwnerID must be 10 chars A-Z0-9"); return; }
    if (what === "version" && (!value || value.length>32)) { showToast("error","Version 1-32 chars"); return; }
    setSaving(what); setErr(null); setMsg(null);
    try {
      const token = getToken();
      const r = await fetch(`/api/web/client/update`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ what, value }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Update failed");
      const m = d.message || "Updated";
      setMsg(m); showToast("success", m);
      // Update localStorage if ownerid changed
      if (what === "id" && d.ownerid) localStorage.setItem("raff_ownerid", d.ownerid);
      await load();
      if (what === "secret") setEditSecret("");
    } catch (e: any) { const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally { setSaving(null); }
  };

  const disconnect = async () => {
    setSaving("disconnect");
    try {
      const token = getToken();
      const r = await fetch(`/api/web/disconnect`, { method: "POST", headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Disconnect failed");
      showToast("success", d.message || "Disconnected");
      setMsg(d.message);
      await load();
    } catch (e: any) { const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally { setSaving(null); setConfirmOpen(false); }
  };

  if (loading) return <div className="space-y-4 animate-pulse"><div className="h-32 glass rounded-xl" /><div className="h-32 glass rounded-xl" /></div>;

  return (
    <div className="space-y-6 max-w-3xl">
      <ConfirmModal open={confirmOpen} title="Unlink Discord?" message="Unlink your Discord from this account? You can relink anytime with /connect in Discord. Your apps and keys will remain." confirmText="Unlink" onConfirm={disconnect} onCancel={()=>setConfirmOpen(false)} />
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2"><Sliders size={20} className="text-brand" /> Settings</h1>
        <p className="text-sm text-[var(--text)]/60 mt-1">Manage your workspace. Changes sync to Discord and vice versa.</p>
      </div>

      {err && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-600 dark:text-red-200"><AlertCircle size={14} />{err}</div>}
      {msg && <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-200"><Check size={14} />{msg}</div>}

      <div className="glass rounded-xl p-5 space-y-4">
        <div className="font-semibold text-sm flex items-center gap-2"><Shield size={14} className="text-brand" /> Account</div>
        {me ? (
          <div className="space-y-3">
            <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
              <div className="text-[11px] text-[var(--text)]/40">Email</div>
              <div className="text-sm font-medium mt-1">{me.email}</div>
            </div>
            <div className="flex items-center justify-between p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]">
              <div>
                <div className="text-[11px] text-[var(--text)]/40">Discord</div>
                <div className="text-sm mt-1">{me.discord_linked ? <span className="text-emerald-600 dark:text-emerald-300">● Linked <span className="font-mono text-xs">({me.discord_id})</span></span> : <span className="text-[var(--text)]/40">○ Not linked — use /connect in Discord</span>}</div>
              </div>
              {me.discord_linked && <button onClick={()=>setConfirmOpen(true)} disabled={saving === "disconnect"} className="px-3 py-1.5 rounded-xl bg-red-500/10 hover:bg-red-500/15 border border-red-500/20 text-xs text-red-600 dark:text-red-300 flex items-center gap-1">{saving === "disconnect" ? <Loader2 size={12} className="animate-spin" /> : <Unlink size={12} />} Disconnect</button>}
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Premium</div><div className="mt-1 font-semibold">{me.premium ? "Yes" : "No"} • 1 app / 50 keys {me.premium ? "(unlimited)" : ""}</div></div>
              <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Created</div><div className="mt-1">Via {me.discord_linked ? "Discord/web" : "Web"}</div></div>
            </div>
          </div>
        ) : <div className="text-sm text-[var(--text)]/40">Not signed in</div>}
      </div>

      <div className="glass rounded-xl p-5 space-y-4">
        <div className="font-semibold text-sm">Credentials</div>
        <p className="text-xs text-[var(--text)]/50">These are used in your SDK: <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">new EllenAuth(name, ownerid, secret, version)</code>. Keep secret private.</p>

        <div className="space-y-3">
          <div>
            <label className="text-xs text-[var(--text)]/60">OwnerID (10 chars, A-Z0-9)</label>
            <div className="flex gap-2 mt-1.5">
              <input value={editId} onChange={e => setEditId(e.target.value.toUpperCase())} maxLength={10} placeholder="10 chars" className="flex-1 px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm font-mono input-focus" />
              <button onClick={() => copy(me?.ownerid || editId, "oid")} className="px-3 py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs flex items-center gap-1">{copied === "oid" ? <Check size={12} /> : <Copy size={12} />} Copy</button>
              <button onClick={() => update("id", editId)} disabled={saving === "id" || editId === me?.ownerid} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold flex items-center gap-1 disabled:opacity-40">{saving === "id" ? <Loader2 size={12} className="animate-spin" /> : <Save size={12} />} Save</button>
            </div>
            <p className="text-[11px] text-[var(--text)]/30 mt-1">Changing moves all apps/keys to new ownerid.</p>
          </div>
          <div>
            <label className="text-xs text-[var(--text)]/60">Secret (64 hex)</label>
            <div className="flex gap-2 mt-1.5">
              <div className="flex-1 relative">
                <input value={editSecret} onChange={e => setEditSecret(e.target.value)} placeholder={showSecret ? me?.secret : "•••••••••••••••• (leave empty to auto-generate)"} className="w-full px-3 py-2.5 pr-9 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm font-mono input-focus" />
                <button onClick={() => setShowSecret(!showSecret)} className="absolute right-2 top-1/2 -translate-y-1/2 p-1 rounded hover:bg-[var(--glass)] text-[var(--text)]/40">{showSecret ? <EyeOff size={14} /> : <Eye size={14} />}</button>
              </div>
              <button onClick={() => update("secret", editSecret || undefined)} disabled={saving === "secret"} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold flex items-center gap-1">{saving === "secret" ? <Loader2 size={12} className="animate-spin" /> : <RefreshCw size={12} />} Regenerate</button>
            </div>
            <div className="flex items-center gap-2 mt-1.5">
              <div className="text-[11px] font-mono text-[var(--text)]/30 truncate flex-1">{showSecret ? me?.secret : "••••••••••••••••••••••••••••••••••••••••••••••••••••••••••••••••"}</div>
              <button onClick={() => setShowSecret(!showSecret)} className="text-[11px] text-[var(--text)]/40 hover:text-[var(--text)]">{showSecret ? "Hide" : "Reveal"}</button>
            </div>
          </div>
          <div>
            <label className="text-xs text-[var(--text)]/60">Version</label>
            <div className="flex gap-2 mt-1.5">
              <input value={editVersion} onChange={e => setEditVersion(e.target.value)} placeholder="1.0" className="flex-1 px-3 py-2.5 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)] text-sm input-focus" />
              <button onClick={() => update("version", editVersion)} disabled={saving === "version" || editVersion === me?.version} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold flex items-center gap-1 disabled:opacity-40">{saving === "version" ? <Loader2 size={12} className="animate-spin" /> : <Save size={12} />} Save</button>
            </div>
            <p className="text-[11px] text-[var(--text)]/30 mt-1">Updates all your apps’ version.</p>
          </div>
        </div>
      </div>

      <div className="glass rounded-xl p-4 flex items-start gap-2 text-xs text-[var(--text)]/50">
        <Shield size={14} className="mt-0.5" />
        <span>All changes are encrypted and sync instantly to Discord. Use <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/details</code> in Discord to verify.</span>
      </div>
    </div>
  );
}
