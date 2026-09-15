"use client";
import { useState, useMemo, useEffect } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { Mail, Shield, KeyRound, AlertCircle, Loader2, ArrowRight, Check, Eye, EyeOff, RefreshCw } from "lucide-react";
import { useToast } from "../../../components/Toast";

export default function ForgotPage() {
  const { showToast } = useToast();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [email, setEmail] = useState("");
  const [lookupLoading, setLookupLoading] = useState(false);
  const [challengeId, setChallengeId] = useState<string | null>(null);
  const [factors, setFactors] = useState<any>(null);
  const [wordPositions, setWordPositions] = useState<number[] | null>(null);
  const [questions, setQuestions] = useState<string[]>([]);
  const [method, setMethod] = useState<"words"|"2fa"|"questions"|"security_code"|"">("");
  const [answersWords, setAnswersWords] = useState<Record<string, string>>({});
  const [code2fa, setCode2fa] = useState("");
  const [secCode, setSecCode] = useState("");
  const [qAnswers, setQAnswers] = useState<string[]>([]);
  const [verifying, setVerifying] = useState(false);
  const [resetTicket, setResetTicket] = useState<string | null>(null);
  const [newPass, setNewPass] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [toast, setToast] = useState<{ type: "error" | "success"; msg: string } | null>(null);

  const showLocalToast = (type: "error" | "success", msg: string) => {
    setToast({ type, msg });
    setTimeout(() => setToast(null), 4000);
  };

  useEffect(() => {
    try { if (localStorage.getItem("raff_token")) window.location.href = "/dashboard"; } catch {}
  }, []);

  const passStrength = useMemo(() => {
    if (!newPass) return 0;
    let s = 0;
    if (newPass.length >= 6) s++;
    if (newPass.length >= 8) s++;
    if (/[A-Z]/.test(newPass) && /[0-9]/.test(newPass)) s++;
    if (/[^A-Za-z0-9]/.test(newPass)) s++;
    return s;
  }, [newPass]);

  const doLookup = async () => {
    if (!email || !/^[^@]+@[^@]+\.[^@]+$/.test(email)) return showLocalToast("error", "Enter a valid email");
    setLookupLoading(true);
    try {
      const r = await fetch(`/api/web/security/recovery/lookup`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ identifier: email.trim().toLowerCase() }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Lookup failed");
      setChallengeId(d.challenge_id);
      setFactors(d.factors);
      setWordPositions(d.word_positions || null);
      setQuestions(d.security_questions || []);
      // auto-pick first available method
      if (d.factors?.has_words) setMethod("words");
      else if (d.factors?.has_2fa) setMethod("2fa");
      else if (d.factors?.has_security_code) setMethod("security_code");
      else if (d.factors?.has_questions) setMethod("questions");
      else setMethod("");
      if (d.word_positions) {
        const init: Record<string, string> = {};
        d.word_positions.forEach((p: number) => (init[String(p)] = ""));
        setAnswersWords(init);
      }
      if (d.security_questions?.length) setQAnswers(Array(d.security_questions.length).fill(""));
      setStep(2);
      showLocalToast("success", "Recovery factors detected");
    } catch (e: any) {
      showLocalToast("error", e.message);
      showToast("error", e.message);
    } finally { setLookupLoading(false); }
  };

  const doVerify = async () => {
    if (!challengeId || !method) return showLocalToast("error", "Select a recovery method");
    setVerifying(true);
    try {
      const body: any = { challenge_id: challengeId, method };
      if (method === "words") {
        body.answers = answersWords;
        if (wordPositions && wordPositions.some((p) => !String(answersWords[String(p)] || "").trim())) throw new Error("Fill both words");
      } else if (method === "2fa") {
        body.code = code2fa.trim();
        if (!body.code) throw new Error("Enter 6-digit TOTP code");
      } else if (method === "security_code") {
        body.security_code = secCode.trim();
        if (!body.security_code) throw new Error("Enter security code");
      } else if (method === "questions") {
        body.answers = qAnswers;
        if (qAnswers.some((a) => !a.trim())) throw new Error("Answer all questions");
      }
      const r = await fetch(`/api/web/security/recovery/verify`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Verification failed");
      setResetTicket(d.reset_ticket);
      setStep(3);
      showLocalToast("success", "Factor verified — set new password");
    } catch (e: any) {
      showLocalToast("error", e.message);
      showToast("error", e.message);
    } finally { setVerifying(false); }
  };

  const doReset = async () => {
    if (!resetTicket) return;
    if (newPass.length < 6 || newPass.length > 128) return showLocalToast("error", "Password 6–128 chars");
    setResetting(true);
    try {
      const r = await fetch(`/api/web/security/recovery/reset`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ reset_ticket: resetTicket, new_password: newPass }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || d.message || "Reset failed");
      showLocalToast("success", "Password reset — redirecting to sign in…");
      showToast("success", "Password reset successfully");
      setTimeout(() => (window.location.href = "/signin?recovered=1"), 900);
    } catch (e: any) {
      showLocalToast("error", e.message);
      showToast("error", e.message);
    } finally { setResetting(false); }
  };

  return (
    <motion.div initial={{ opacity: 0, y: 14, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }} className="relative overflow-hidden rounded-[22px] border border-white/[0.07] bg-[rgba(14,14,18,0.75)] backdrop-blur-[22px] shadow-[0_16px_50px_rgba(0,0,0,0.55)] p-6 sm:p-[26px]" style={{ fontFamily: "var(--font-outfit), system-ui, sans-serif" }}>
      <div className="pointer-events-none absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent" />
      <div className="pointer-events-none absolute -top-28 left-1/2 h-40 w-64 -translate-x-1/2 rounded-full bg-brand/12 blur-[42px]" />
      <div className="text-center">
        <p className="text-[12.5px] leading-none tracking-[-0.01em]"><span className="text-white/45">Remembered?</span> <Link href="/signin" className="font-semibold text-[#60A5FA] hover:text-[#93C5FD]">Sign in</Link></p>
        <h1 className="mt-4 text-[17px] font-semibold tracking-[-0.02em] text-white flex items-center justify-center gap-2"><KeyRound size={16} className="text-brand-light"/> Account Recovery</h1>
        <p className="mt-1 text-[11.5px] text-white/35">Multi-factor password reset — choose a verified factor</p>
      </div>

      <div className="mt-5 flex items-center justify-center gap-1.5">
        {[1,2,3].map((n)=>(
          <div key={n} className="flex items-center gap-1.5">
            <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold border ${step===n ? "bg-brand border-brand text-white" : step>n ? "bg-emerald-500 border-emerald-500 text-white" : "bg-white/[0.06] border-white/10 text-white/30"}`}>{step>n ? <Check size={12}/> : n}</div>
            {n<3 && <div className={`w-8 h-[2px] rounded ${step>n ? "bg-emerald-500" : "bg-white/10"}`} />}
          </div>
        ))}
      </div>
      <div className="text-center mt-2 text-[10px] tracking-[0.12em] uppercase font-medium text-white/30">Step {step} of 3 — {step===1?"Email":step===2?"Verify factor":"New password"}</div>

      <AnimatePresence>
        {toast && (
          <motion.div initial={{ opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} className={`mt-4 flex items-start gap-2.5 px-3.5 py-3 rounded-xl text-xs leading-relaxed border backdrop-blur ${toast.type==="error"?"bg-red-500/10 border-red-500/20 text-red-200":"bg-emerald-500/10 border-emerald-500/20 text-emerald-200"}`}>
            <AlertCircle size={14} className="mt-0.5 shrink-0 opacity-90" /><span className="flex-1">{toast.msg}</span><button onClick={()=>setToast(null)} className="ml-auto text-white/40 hover:text-white">✕</button>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence mode="wait">
        {step===1 && (
          <motion.div key="s1" initial={{ opacity:0, y:8 }} animate={{ opacity:1, y:0 }} exit={{ opacity:0, y:-6 }} className="mt-5 space-y-4">
            <div>
              <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Email / OwnerID</label>
              <div className="relative mt-1.5">
                <Mail size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                <input value={email} onChange={(e)=> setEmail(e.target.value)} onKeyDown={(e)=> e.key==="Enter" && doLookup()} placeholder="you@example.com" type="email" autoComplete="email" className="w-full pl-9 pr-3 py-[13px] rounded-[12px] bg-[#0e0e12] border border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 text-[13.5px] placeholder:text-white/25 outline-none" />
              </div>
              <p className="text-[11px] text-white/25 mt-1.5">We’ll detect available recovery factors: security words, 2FA, questions, security code</p>
            </div>
            <motion.button whileTap={{scale:0.98}} onClick={doLookup} disabled={lookupLoading} className="w-full flex items-center justify-center gap-2 rounded-[12px] bg-[#0a0a0f] hover:bg-black border border-white/10 hover:border-[#BE123C]/30 text-white font-semibold text-[13.5px] py-[13px] disabled:opacity-40">{lookupLoading ? <><Loader2 size={16} className="animate-spin"/> Checking…</> : <>Continue <ArrowRight size={16}/></>}</motion.button>
            <div className="text-center text-[11px] text-white/25">Protected • hashed verification • 15-min reset window</div>
          </motion.div>
        )}
        {step===2 && (
          <motion.div key="s2" initial={{ opacity:0, y:8 }} animate={{ opacity:1, y:0 }} exit={{ opacity:0, y:-6 }} className="mt-5 space-y-4">
            <div className="p-3 rounded-xl bg-brand/10 border border-brand/20 text-xs text-white/70">Detected for <b className="text-white">{email}</b> — choose one verified factor. Challenge valid 10 min.</div>
            <div className="grid grid-cols-2 gap-2">
              {[
                { id:"words", label:"Security Words", desc: wordPositions ? `#${wordPositions.join(" & #")}` : "12-word phrase", on: !!factors?.has_words, icon: Shield },
                { id:"2fa", label:"Authenticator", desc:"6-digit TOTP", on: !!factors?.has_2fa, icon: KeyRound },
                { id:"security_code", label:"Security Code", desc:"4-16 chars", on: !!factors?.has_security_code, icon: RefreshCw },
                { id:"questions", label:"Security Qs", desc: `${questions.length} questions`, on: !!factors?.has_questions, icon: Mail },
              ].map((f)=>(
                <button key={f.id} disabled={!f.on} onClick={()=> setMethod(f.id as any)} className={`p-3 rounded-xl border text-left flex gap-2 items-center ${!f.on ? "opacity-35 cursor-not-allowed bg-white/[0.03] border-white/[0.06]" : method===f.id ? "bg-brand/15 border-brand/30" : "bg-[#0e0e12] border-white/[0.08] hover:border-white/15"}`}>
                  <f.icon size={14} className={method===f.id?"text-brand-light":"text-white/60"} />
                  <div><div className="text-xs font-semibold">{f.label}</div><div className="text-[11px] text-white/40">{f.desc} {!f.on && "• not set"}</div></div>
                  {method===f.id && <Check size={14} className="ml-auto text-emerald-400"/>}
                </button>
              ))}
            </div>

            {method==="words" && wordPositions && (
              <div className="space-y-2 p-3 rounded-xl bg-white/[0.04] border border-white/[0.06]">
                <div className="text-xs font-medium">Enter words at positions {wordPositions.join(" & ")}</div>
                {wordPositions.map((pos)=>(
                  <div key={pos} className="flex items-center gap-2">
                    <span className="text-xs w-16">Word #{pos}</span>
                    <input value={answersWords[String(pos)]||""} onChange={(e)=> setAnswersWords({...answersWords, [String(pos)]: e.target.value})} placeholder={`Word #${pos}`} className="flex-1 px-3 py-2 rounded-xl bg-[#0e0e12] border border-white/[0.08] text-sm" />
                  </div>
                ))}
              </div>
            )}
            {method==="2fa" && (
              <div className="space-y-2">
                <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">6-digit TOTP code</label>
                <input value={code2fa} onChange={(e)=> setCode2fa(e.target.value)} placeholder="123456" maxLength={6} className="w-full px-3 py-[13px] rounded-[12px] bg-[#0e0e12] border border-white/[0.08] text-center font-mono tracking-[0.2em] text-[16px]" />
                <p className="text-[11px] text-white/25">Open Google Authenticator / Authy / 1Password — backup codes also work</p>
              </div>
            )}
            {method==="security_code" && (
              <div className="space-y-2">
                <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Security Code</label>
                <input value={secCode} onChange={(e)=> setSecCode(e.target.value)} placeholder="Your 6-char security code" className="w-full px-3 py-[13px] rounded-[12px] bg-[#0e0e12] border border-white/[0.08] font-mono tracking-widest text-center" />
              </div>
            )}
            {method==="questions" && (
              <div className="space-y-2">
                {questions.map((q,i)=>(
                  <div key={i}>
                    <div className="text-xs text-white/60 mb-1">Q{i+1}: {q}</div>
                    <input value={qAnswers[i]||""} onChange={(e)=>{ const ns=[...qAnswers]; ns[i]=e.target.value; setQAnswers(ns); }} placeholder={`Answer ${i+1}`} className="w-full px-3 py-2.5 rounded-xl bg-[#0e0e12] border border-white/[0.08] text-sm" />
                  </div>
                ))}
              </div>
            )}

            <div className="flex gap-2">
              <button onClick={()=> setStep(1)} className="px-4 py-[13px] rounded-[12px] bg-white/[0.06] hover:bg-white/10 border border-white/10 text-sm">Back</button>
              <motion.button whileTap={{scale:0.98}} onClick={doVerify} disabled={verifying || !method} className="flex-1 flex items-center justify-center gap-2 rounded-[12px] bg-brand hover:bg-brand-dark text-white font-semibold text-[13.5px] py-[13px] disabled:opacity-40">{verifying ? <><Loader2 size={16} className="animate-spin"/> Verifying…</> : <>Verify & Continue <ArrowRight size={16}/></>}</motion.button>
            </div>
          </motion.div>
        )}
        {step===3 && (
          <motion.div key="s3" initial={{ opacity:0, y:8 }} animate={{ opacity:1, y:0 }} exit={{ opacity:0, y:-6 }} className="mt-5 space-y-4">
            <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-200 flex items-center gap-2"><Check size={14}/> Factor verified — ticket valid 15 minutes (single-use)</div>
            <div>
              <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">New Password</label>
              <div className="relative mt-1.5">
                <input value={newPass} onChange={(e)=> setNewPass(e.target.value)} placeholder="At least 6 characters" type={showPass?"text":"password"} className="w-full px-4 py-[13px] pr-10 rounded-[12px] bg-[#0e0e12] border border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 text-[13.5px] outline-none" />
                <button type="button" onClick={()=> setShowPass(!showPass)} className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg hover:bg-white/5 text-white/35">{showPass ? <EyeOff size={16}/> : <Eye size={16}/>}</button>
              </div>
              {newPass && (
                <div className="mt-2 flex gap-1 items-center">
                  {[1,2,3,4].map((i)=> <div key={i} className={`flex-1 h-1 rounded-full transition ${i<=passStrength ? (passStrength<=2?"bg-amber-400":passStrength===3?"bg-emerald-400":"bg-emerald-500") : "bg-white/10"}`} />)}
                  <span className="text-[11px] ml-2 text-white/40">{passStrength<=1?"Weak":passStrength===2?"Fair":passStrength===3?"Good":"Strong"}</span>
                </div>
              )}
            </div>
            <motion.button whileTap={{scale:0.98}} onClick={doReset} disabled={resetting || newPass.length<6} className="w-full flex items-center justify-center gap-2 rounded-[12px] bg-gradient-to-r from-brand to-[#7f0f28] hover:brightness-[1.08] text-white font-bold text-[13.5px] py-[13px] disabled:opacity-40">{resetting ? <><Loader2 size={16} className="animate-spin"/> Resetting…</> : <>Reset Password <Check size={16}/></>}</motion.button>
            <button onClick={()=> setStep(2)} className="w-full py-2 text-xs text-white/35 hover:text-white">Back to verification</button>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
