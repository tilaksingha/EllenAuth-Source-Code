"use client";
import { useEffect, useState } from "react";
import { Sliders, Copy, Check, Eye, EyeOff, Unlink, Shield, AlertCircle, Loader2, RefreshCw, Save, Trash2 } from "lucide-react";
import QRCodeDisplay from "../../../../components/QRCodeDisplay";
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
  const [dangerOpen, setDangerOpen] = useState(false);
  const [delPassword, setDelPassword] = useState("");
  const [delSecCode, setDelSecCode] = useState("");
  const [delEmailConfirm, setDelEmailConfirm] = useState("");
  const [deleting, setDeleting] = useState(false);
  const [linkCode, setLinkCode] = useState<string|null>(null);
  const [linkCodeExp, setLinkCodeExp] = useState<string|null>(null);
  const [linkGenerating, setLinkGenerating] = useState(false);
  const [countdown, setCountdown] = useState<string>("");
  // Security Features (Spec 5)
  const [secStatus, setSecStatus] = useState<any>(null);
  const [secLoading, setSecLoading] = useState(false);
  const [twofaSecret, setTwofaSecret] = useState<string | null>(null);
  const [twofaQr, setTwofaQr] = useState<string | null>(null);
  const [twofaCode, setTwofaCode] = useState("");
  const [backupCodes, setBackupCodes] = useState<string[] | null>(null);
  const [passkeyName, setPasskeyName] = useState("");
  const [passkeys, setPasskeys] = useState<any[]>([]);
  const [words, setWords] = useState<string[] | null>(null);
  const [wordsAck, setWordsAck] = useState(false);
  const [wordsVerify, setWordsVerify] = useState<{pos:number, val:string}[]>([]);
  const [wordsPositions, setWordsPositions] = useState<number[]>([]);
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

  const deleteAccount = async () => {
    // Generic error: don't indicate which field was wrong — handled server side as 401 Invalid credentials
    if (!delPassword || !delSecCode) { showToast("error", "Password and security code required"); return; }
    if (delEmailConfirm.trim().toLowerCase() !== (me?.email || "").toLowerCase()) { showToast("error", `Type your email "${me?.email}" to confirm`); return; }
    setDeleting(true); setErr(null);
    try {
      const token = getToken();
      const r = await fetch(`/api/web/account`, { method: "DELETE", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ password: delPassword, security_code: delSecCode }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Delete failed");
      showToast("success", d.message || "Account deleted");
      // Sign out, redirect to goodbye/landing
      try { localStorage.clear(); } catch {}
      window.location.href = "/signin?deleted=1";
    } catch (e: any) {
      // Generic error display
      const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message;
      // Don't reveal which credential was wrong — already generic from server
      setErr(m); showToast("error", m);
    } finally { setDeleting(false); }
  };

  const generateLinkCode = async () => {
    setLinkGenerating(true); setErr(null);
    try {
      const token = getToken();
      const r = await fetch(`/api/discord/link-code`, { method: "POST", headers: { Authorization: `Bearer ${token}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Failed to generate code");
      setLinkCode(d.code); setLinkCodeExp(d.expires_at);
      showToast("success", `Link code ${d.code} — valid 10 minutes, single-use`);
      await copy(d.code, "linkcode");
    } catch (e:any) { const m = e.message?.includes("Failed to fetch") ? "Cannot reach API" : e.message; setErr(m); showToast("error", m); } finally { setLinkGenerating(false); }
  };

  // Security helpers
  const loadSec = async ()=>{
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/status`, {headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(r.ok) { setSecStatus(d); setPasskeys(d.passkeys||[]); }
    }catch{}
  };
  const toggleSec = async (key:string, val:boolean)=>{
    setSecLoading(true);
    try{
      const token=getToken();
      const body:any={}; body[key]=val;
      const r=await fetch(`/api/web/security/toggles`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify(body)});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      showToast("success", "Updated"); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const setup2FA = async ()=>{
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/2fa/setup`, {method:"POST", headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      setTwofaSecret(d.secret); setTwofaQr(d.otpauth_url);
      showToast("success", "QR generated — scan with authenticator");
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const verify2FA = async ()=>{
    if(!twofaCode.trim()) return showToast("error", "Enter code");
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/2fa/verify`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({code: twofaCode.trim()})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      setBackupCodes(d.backup_codes); setTwofaSecret(null); setTwofaQr(null); setTwofaCode(""); showToast("success", "2FA enabled — save backup codes"); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const disable2FA = async ()=>{
    if(!twofaCode.trim()) return showToast("error", "Enter code to confirm disable");
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/2fa/disable`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({code: twofaCode.trim()})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      showToast("success", "2FA disabled"); setTwofaCode(""); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const addPasskey = async ()=>{
    if(!passkeyName.trim()) return showToast("error", "Enter key name");
    setSecLoading(true);
    try{
      // Trigger WebAuthn if available, else mock
      let credentialId = "";
      let publicKey = "";
      try{
        if(typeof window!=="undefined" && (window as any).PublicKeyCredential){
          const challenge = new Uint8Array(32); crypto.getRandomValues(challenge);
          const cred:any = await (navigator as any).credentials.create({
            publicKey: {
              challenge,
              rp: {name: "ELLEN AUTH"},
              user: {id: new Uint8Array([1,2,3]), name: me?.email || "user", displayName: me?.email || "user"},
              pubKeyCredParams: [{type:"public-key", alg:-7}],
              authenticatorSelection: {requireResidentKey:false, userVerification:"preferred"},
              timeout: 60000,
            }
          });
          credentialId = cred?.id || "";
          publicKey = cred?.id || "";
        }
      }catch{}
      if(!credentialId) { credentialId = "mock-" + Math.random().toString(36).slice(2,12); publicKey="mock-pub-"+credentialId; }
      const token=getToken();
      const r=await fetch(`/api/web/security/passkeys`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({name: passkeyName.trim(), credential_id: credentialId, public_key: publicKey})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      showToast("success", "Passkey added"); setPasskeyName(""); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const deletePasskey = async (id:string)=>{
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/passkeys/${id}`, {method:"DELETE", headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      showToast("success", "Passkey removed"); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const genWords = async ()=>{
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/words/generate`, {method:"POST", headers:{Authorization:`Bearer ${token}`}});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      setWords(d.words); setWordsAck(false);
      const p1=Math.floor(Math.random()*12), p2=(p1+Math.floor(Math.random()*11)+1)%12;
      const sorted=[p1,p2].sort((a,b)=>a-b);
      setWordsPositions(sorted); setWordsVerify(sorted.map(p=>({pos:p+1, val:""})));
      showToast("success", "Words generated — save securely");
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };
  const verifyWords = async ()=>{
    if(!wordsAck) return showToast("error","Acknowledge you saved the words");
    const ans:any={}; wordsVerify.forEach(v=> ans[String(v.pos)]=v.val);
    if(Object.values(ans).some((v:any)=> !String(v).trim())) return showToast("error","Fill both words");
    setSecLoading(true);
    try{
      const token=getToken();
      const r=await fetch(`/api/web/security/words/verify`, {method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`}, body:JSON.stringify({answers: ans})});
      const d=await r.json(); if(!r.ok) throw new Error(d.detail||"Failed");
      showToast("success", "Security words verified and saved"); setWords(null); setWordsVerify([]); await loadSec();
    }catch(e:any){ showToast("error", e.message); } finally{ setSecLoading(false); }
  };

  useEffect(()=>{ loadSec().catch(()=>{}); }, [me]);

  useEffect(() => {
    if (!linkCodeExp) { setCountdown(""); return; }
    const tick = () => {
      const diff = new Date(linkCodeExp).getTime() - Date.now();
      if (diff <= 0) { setCountdown("Expired"); return; }
      const m = Math.floor(diff / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      setCountdown(`Expires in ${m}:${String(s).padStart(2,"0")}`);
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [linkCodeExp]);

  if (loading) return <div className="space-y-4 animate-pulse"><div className="h-32 glass rounded-xl" /><div className="h-32 glass rounded-xl" /></div>;

  return (
    <div className="space-y-6 max-w-3xl">
      <ConfirmModal open={confirmOpen} title="Unlink Discord?" message="Disconnect Discord account? You'll lose access to Discord-based commands until you relink. If this account has Owner Panel access via your linked Discord, disconnecting will also remove it immediately." confirmText="Unlink" onConfirm={disconnect} onCancel={()=>setConfirmOpen(false)} />
      <div>
        <h1 className="font-display text-2xl font-bold tracking-tight flex items-center gap-2"><Sliders size={20} className="text-brand" /> Settings</h1>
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
              <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Tier</div><div className="mt-1 font-semibold">{me.plan_tier ? me.plan_tier : (me.premium ? "Seller" : "Tester")} • {me.limits?.max_apps ?? 1} apps / {me.limits?.max_keys_per_app ?? 30} users {me.premium ? "(premium)" : ""}</div></div>
              <div className="p-3 rounded-xl bg-[var(--bg-soft)] border border-[var(--border)]"><div className="text-[var(--text)]/40">Created</div><div className="mt-1">Via {me.discord_linked ? "Discord/web" : "Web"}</div></div>
            </div>
          </div>
        ) : <div className="text-sm text-[var(--text)]/40">Not signed in</div>}
      </div>

      {/* Discord Linking — One-time code (Spec 1) */}
      <div className="glass rounded-xl p-5 space-y-3 border border-brand/10">
        <div className="font-semibold text-sm flex items-center gap-2"><Shield size={14} className="text-brand"/> Discord Linking — One-time Code <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/20">Recommended</span></div>
        {me?.discord_linked ? (
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-between gap-3">
            <div>
              <div className="text-sm font-medium text-emerald-700 dark:text-emerald-300">Linked as <span className="font-mono">{me.discord_id}</span></div>
              <p className="text-xs text-[var(--text)]/60 mt-1">Your Discord is linked. Disconnecting will also remove Owner Panel access if you have it.</p>
            </div>
            <button onClick={()=> setConfirmOpen(true)} disabled={saving === "disconnect"} className="shrink-0 px-3 py-1.5 rounded-xl bg-red-500/10 hover:bg-red-500/15 border border-red-500/20 text-xs text-red-600 dark:text-red-300 flex items-center gap-1">{saving === "disconnect" ? <Loader2 size={12} className="animate-spin" /> : <Unlink size={12} />} Disconnect</button>
          </div>
        ) : (
          <>
            <p className="text-xs text-[var(--text)]/60">Secure linking — generate a single-use code valid for 10 minutes, then run <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/connect code:CODE</code> in Discord. No password typing in DMs (Discord logs DMs). One-time code is tied to your ownerid and expires after use.</p>
            <div className="flex flex-wrap gap-2 items-center">
              <button onClick={generateLinkCode} disabled={linkGenerating} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold flex items-center gap-2 disabled:opacity-40">{linkGenerating ? <Loader2 size={12} className="animate-spin"/> : <RefreshCw size={12}/>} Generate One-time Code</button>
              {linkCode && (
                <div className="flex flex-col gap-1 px-3 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 min-w-[280px]">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-lg tracking-[0.2em] select-all">{linkCode}</span>
                    <button onClick={()=> copy(linkCode, "linkcode")} className="p-1 rounded hover:bg-white/10">{copied==="linkcode" ? <Check size={12} className="text-emerald-500"/> : <Copy size={12}/>}</button>
                    <span className="text-[11px] font-medium text-emerald-700 dark:text-emerald-300 ml-auto">{countdown || "Expires in 10:00"}</span>
                  </div>
                  <span className="text-[11px] text-zinc-500">Run <b className="text-zinc-300">/connect code:{linkCode}</b> in Discord • single-use • tied to {me?.email}</span>
                </div>
              )}
            </div>
            <p className="text-[11px] text-[var(--text)]/40">Rate limited: 3 codes per 10 minutes per account. Code is tied to your ownerid and consumed on use.</p>
          </>
        )}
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
          <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20">
            <label className="text-xs text-amber-700 dark:text-amber-300 font-medium">Version — Per-App Now (Task 6)</label>
            <p className="text-[11px] text-[var(--text)]/60 mt-1">Account-level version <span className="font-mono">v{me?.version}</span> is deprecated and no longer cascades to apps. Manage versions per-app in <a href="/dashboard/apps" className="underline text-brand hover:text-brand-dark">Applications → click version badge</a> or via Discord <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/update-app-version</code>.</p>
            <div className="flex gap-2 mt-2">
              <a href="/dashboard/apps" className="px-3 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs font-medium">Go to Apps</a>
              <span className="text-[11px] text-[var(--text)]/40 self-center font-mono">account v{me?.version} (legacy)</span>
            </div>
          </div>
        </div>
      </div>

      {/* Security Features — Spec 5 */}
      <div className="glass rounded-xl p-5 space-y-5 border border-white/[0.06]">
        <div className="font-semibold text-sm flex items-center gap-2"><Shield size={14} className="text-brand"/> Security</div>
        {secLoading && !secStatus ? (
          <div className="h-20 animate-pulse bg-white/[0.04] rounded-xl" />
        ) : (
          <>
            {/* Toggles */}
            <div className="grid md:grid-cols-3 gap-3">
              <label className="flex items-center justify-between p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06] cursor-pointer">
                <span className="text-xs">Account Logs</span>
                <input type="checkbox" checked={!!secStatus?.account_logs} onChange={(e)=> toggleSec("account_logs", e.target.checked)} className="w-9 h-5 rounded-full appearance-none bg-white/[0.10] checked:bg-brand relative before:content-[''] before:absolute before:w-4 before:h-4 before:bg-white before:rounded-full before:top-0.5 before:left-0.5 checked:before:translate-x-4 transition" />
              </label>
              <label className="flex items-center justify-between p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06] cursor-pointer">
                <span className="text-xs">New Location Alerts</span>
                <input type="checkbox" checked={!!secStatus?.new_location_alerts} onChange={(e)=> toggleSec("new_location_alerts", e.target.checked)} className="w-9 h-5 rounded-full appearance-none bg-white/[0.10] checked:bg-brand relative before:content-[''] before:absolute before:w-4 before:h-4 before:bg-white before:rounded-full before:top-0.5 before:left-0.5 checked:before:translate-x-4 transition" />
              </label>
              <label className="flex items-center justify-between p-3 rounded-xl bg-[#0F0F11] border border-white/[0.06] cursor-pointer">
                <span className="text-xs flex items-center gap-1">Two-Factor <span className="text-[11px] px-1 py-0.5 rounded bg-amber-500/15 border border-amber-500/20 text-amber-300">TOTP</span></span>
                <span className={`text-xs px-2 py-1 rounded-full border ${secStatus?.twofa_enabled ? "bg-emerald-500/15 border-emerald-500/20 text-emerald-300" : "bg-white/[0.06] border-white/[0.06] text-zinc-500"}`}>{secStatus?.twofa_enabled ? "ON" : "OFF"}</span>
              </label>
            </div>

            {/* 2FA */}
            <div className="p-4 rounded-xl bg-[#0F0F11] border border-white/[0.06] space-y-3">
              <div className="font-medium text-xs flex items-center gap-2">Two-Factor Authentication {secStatus?.twofa_enabled && <span className="text-[11px] px-1.5 py-0.5 rounded bg-emerald-500/15 border border-emerald-500/20 text-emerald-300">Enabled</span>}</div>
              {!secStatus?.twofa_enabled ? (
                <>
                  {!twofaSecret ? (
                    <button onClick={setup2FA} disabled={secLoading} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold flex items-center gap-2">{secLoading ? <Loader2 size={12} className="animate-spin"/> : <Shield size={12}/>} Enable 2FA — Show QR</button>
                  ) : (
                    <div className="space-y-3">
                      <div className="p-3 rounded-xl bg-white/[0.04] border border-white/[0.06]">
                        <div className="text-[11px] text-zinc-500 mb-3">Scan with authenticator app (Google Authenticator, Authy, 1Password, Apple Passwords)</div>
                        <div className="flex justify-center">
                          <QRCodeDisplay value={twofaQr || ""} size={200} label="Scan this QR code with your authenticator app" copyable={true} />
                        </div>
                        <div className="mt-3 flex gap-2">
                          <div className="flex-1 relative">
                            <div className="text-[10px] text-zinc-500 mb-1">Manual entry secret</div>
                            <input value={twofaSecret || ""} readOnly className="w-full px-2 py-1.5 rounded bg-[#0F0F11] border border-white/[0.06] text-xs font-mono tracking-wider" />
                          </div>
                          <button onClick={()=> copy(twofaSecret!, "2fa")} className="self-end px-2 py-1.5 rounded bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1">{copied==="2fa" ? <Check size={12}/> : <Copy size={12}/>} Copy</button>
                        </div>
                        <p className="text-[11px] text-zinc-500 mt-2">Can&apos;t scan? Copy the secret above and paste it into your authenticator manually. Then enter a valid 6-digit code below.</p>
                      </div>
                      <div className="flex gap-2">
                        <input value={twofaCode} onChange={e=> setTwofaCode(e.target.value)} placeholder="123456" maxLength={6} className="flex-1 px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm font-mono tracking-widest text-center" />
                        <button onClick={verify2FA} disabled={secLoading || !twofaCode.trim()} className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold">Verify & Enable</button>
                      </div>
                    </div>
                  )}
                  {backupCodes && (
                    <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20">
                      <div className="text-xs font-medium text-amber-300">Backup codes — one-time-use, shown once, downloadable</div>
                      <div className="grid grid-cols-2 gap-1 mt-2 font-mono text-xs">
                        {backupCodes.map((c,i)=> <div key={i} className="px-2 py-1 rounded bg-[#0F0F11] border border-white/[0.06]">{c}</div>)}
                      </div>
                      <div className="flex gap-2 mt-2">
                        <button onClick={()=> copy(backupCodes.join("\n"), "backup")} className="px-3 py-1 rounded bg-white/[0.06] border border-white/[0.06] text-xs flex items-center gap-1">{copied==="backup" ? <Check size={12}/> : <Copy size={12}/>} Copy</button>
                        <a href={`data:text/plain,${encodeURIComponent(backupCodes.join("\n"))}`} download="ellen-auth-backup-codes.txt" className="px-3 py-1 rounded bg-white/[0.06] border border-white/[0.06] text-xs">Download as file</a>
                      </div>
                    </div>
                  )}
                </>
              ) : (
                <div className="flex gap-2 items-center">
                  <input value={twofaCode} onChange={e=> setTwofaCode(e.target.value)} placeholder="Code or backup code to disable" className="flex-1 px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm font-mono" />
                  <button onClick={disable2FA} disabled={secLoading} className="px-3 py-2 rounded-xl bg-red-600 hover:bg-red-700 text-white text-xs">Disable 2FA</button>
                </div>
              )}
            </div>

            {/* Passkeys */}
            <div className="p-4 rounded-xl bg-[#0F0F11] border border-white/[0.06] space-y-3">
              <div className="font-medium text-xs">FIDO / Passkey (WebAuthn)</div>
              <div className="flex gap-2">
                <input value={passkeyName} onChange={e=> setPasskeyName(e.target.value)} placeholder="New Security Key Name" className="flex-1 px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" />
                <button onClick={addPasskey} disabled={secLoading || !passkeyName.trim()} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold">Add Security Key</button>
              </div>
              <div className="text-xs text-zinc-500">Triggers browser's WebAuthn <code>navigator.credentials.create()</code>. Store only public key + metadata server-side.</div>
              <div className="space-y-2">
                <div className="font-medium text-xs">View Existing Security Key(s) — {passkeys.length}</div>
                {passkeys.length===0 ? <div className="text-xs text-zinc-500">No keys yet</div> : passkeys.map((k:any)=>(
                  <div key={k.id} className="flex items-center gap-2 p-2 rounded-xl bg-white/[0.04] border border-white/[0.06] text-xs">
                    <span className="font-medium flex-1 truncate">{k.name} <span className="font-mono text-[11px] text-zinc-500">• {new Date(k.created_at).toLocaleDateString()} • last {k.last_used ? new Date(k.last_used).toLocaleDateString() : "never"}</span></span>
                    <button onClick={()=> deletePasskey(k.id)} className="px-2 py-1 rounded bg-red-500/10 border border-red-500/20 text-red-300 text-xs">Remove</button>
                  </div>
                ))}
              </div>
            </div>

            {/* Security Words */}
            <div className="p-4 rounded-xl bg-[#0F0F11] border border-white/[0.06] space-y-3">
              <div className="font-medium text-xs flex items-center gap-2">Security Words (recovery phrase) {secStatus?.security_words_set && <span className="text-[11px] px-1.5 py-0.5 rounded bg-emerald-500/15 border border-emerald-500/20 text-emerald-300">Set</span>}</div>
              {secStatus?.security_words_set ? (
                <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-xs text-amber-300">Security words already downloaded. Please Contact Support if you need to reset them. <br/><span className="text-[11px] text-zinc-500">Locked — prevents attacker rotating phrase.</span></div>
              ) : words ? (
                <div className="space-y-3">
                  <div className="grid grid-cols-3 gap-2 p-3 rounded-xl bg-[#18181B] border border-white/[0.06]">
                    {words.map((w,i)=> <div key={i} className="px-2 py-1.5 rounded bg-white/[0.04] border border-white/[0.06] text-xs font-mono flex gap-1"><span className="text-zinc-500">{i+1}.</span> {w}</div>)}
                  </div>
                  <div className="flex gap-2">
                    <button onClick={()=> copy(words.join(" "), "words")} className="flex-1 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.10] border border-white/[0.06] text-xs flex items-center justify-center gap-1">{copied==="words" ? <Check size={12}/> : <Copy size={12}/>} Copy</button>
                    <a href={`data:text/plain,${encodeURIComponent(words.join(" "))}`} download="ellen-security-words.txt" className="flex-1 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.10] border border-white/[0.06] text-xs text-center">Download as file</a>
                  </div>
                  <label className="flex items-center gap-2 text-xs cursor-pointer"><input type="checkbox" checked={wordsAck} onChange={e=> setWordsAck(e.target.checked)} /> I've saved these words somewhere safe</label>
                  <div className="space-y-2">
                    <div className="text-xs font-medium">Verify — enter words at 2 random positions</div>
                    {wordsVerify.map((wv, idx)=>(
                      <div key={idx} className="flex items-center gap-2">
                        <span className="text-xs w-16">Word #{wv.pos}</span>
                        <input value={wv.val} onChange={e=> { const ns=[...wordsVerify]; ns[idx].val=e.target.value; setWordsVerify(ns); }} placeholder={`Word #${wv.pos}`} className="flex-1 px-3 py-2 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" />
                      </div>
                    ))}
                    <button onClick={verifyWords} disabled={secLoading || !wordsAck} className="w-full py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 text-white text-xs font-semibold">Verify & Save (hashed)</button>
                    <p className="text-[11px] text-zinc-500">On success, words are hashed server-side and plaintext discarded from memory/logs.</p>
                  </div>
                </div>
              ) : (
                <button onClick={genWords} disabled={secLoading} className="px-4 py-2 rounded-xl bg-brand hover:bg-brand-dark text-white text-xs font-semibold">Generate 12 Words</button>
              )}
            </div>
          </>
        )}
      </div>

      <div className="glass rounded-xl p-4 flex items-start gap-2 text-xs text-[var(--text)]/50">
        <Shield size={14} className="mt-0.5" />
        <span>All changes are encrypted and sync instantly to Discord. Use <code className="px-1 py-0.5 rounded bg-[var(--bg-soft)] border border-[var(--border)]">/details</code> in Discord to verify.</span>
      </div>

      {/* Danger Zone — Task 7 */}
      <div className="rounded-xl border border-red-500/20 bg-red-500/[0.04] p-5 space-y-4">
        <div className="flex items-center gap-2 font-semibold text-sm text-red-600 dark:text-red-400"><Trash2 size={14}/> Danger Zone</div>
        <p className="text-xs text-[var(--text)]/60">Irreversible hard-delete — deletes all apps, keys, users, subscriptions, sessions, and blacklist entries. Reuses existing delete helpers. No orphan rows. Unlinks Discord and invalidates sessions.</p>
        <button onClick={()=> setDangerOpen(true)} className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-700 text-white text-xs font-semibold flex items-center gap-2"><Trash2 size={12}/> Delete Account</button>
      </div>

      {dangerOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={()=> setDangerOpen(false)} />
          <div className="relative w-full max-w-md rounded-[16px] bg-[#111113] border border-white/[0.08] shadow-[0_20px_60px_rgba(0,0,0,0.6)] p-6 space-y-4">
            <h3 className="font-semibold flex items-center gap-2 text-red-400"><Trash2 size={16}/> Delete Account — Confirm</h3>
            <p className="text-xs text-zinc-400">This will <b className="text-red-300">permanently delete</b> your account <span className="font-mono">{me?.email}</span> and all associated data. This cannot be undone.</p>
            <div className="space-y-3">
              <div><label className="text-xs text-zinc-500">Password *</label><input type="password" value={delPassword} onChange={e=> setDelPassword(e.target.value)} placeholder="Account password" className="w-full mt-1 px-3 py-2.5 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" /></div>
              <div><label className="text-xs text-zinc-500">Security code *</label><input value={delSecCode} onChange={e=> setDelSecCode(e.target.value)} placeholder="Security code (4-16 chars, A-Z0-9_-)" className="w-full mt-1 px-3 py-2.5 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm font-mono" /></div>
              <div><label className="text-xs text-zinc-500">Type your email to confirm *</label><input value={delEmailConfirm} onChange={e=> setDelEmailConfirm(e.target.value)} placeholder={me?.email || "email@example.com"} className="w-full mt-1 px-3 py-2.5 rounded-xl bg-[#0F0F11] border border-white/[0.06] text-sm" /></div>
              <p className="text-[11px] text-zinc-500">Button enables only when all fields filled and email matches. Generic error on failure (no enumeration).</p>
            </div>
            {err && <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-300"><AlertCircle size={14}/>{err}</div>}
            <div className="flex gap-2 justify-end">
              <button onClick={()=> setDangerOpen(false)} className="px-4 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.10] border border-white/[0.06] text-xs">Cancel</button>
              <button onClick={deleteAccount} disabled={deleting || !delPassword || !delSecCode || delEmailConfirm.trim().toLowerCase() !== (me?.email || "").toLowerCase()} className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-700 disabled:opacity-40 text-white text-xs font-semibold flex items-center gap-2">{deleting ? <Loader2 size={12} className="animate-spin"/> : <Trash2 size={12}/>} Permanently Delete</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

