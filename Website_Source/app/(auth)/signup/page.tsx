"use client";
import { useState, useMemo, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Eye, EyeOff, Copy, Check, RefreshCw, Shield, AlertCircle, Sparkles, ChevronRight, Loader2, ArrowLeft, Github, Chrome, MessageCircle, Apple, Send } from "lucide-react";
import Link from "next/link";
import { useToast } from "../../../components/Toast";
import { ConfirmModal } from "../../../components/ConfirmModal";

const QUESTIONS = [
  "What was your first pet's name?",
  "What city were you born in?",
  "What is your mother's maiden name?",
  "What was your childhood nickname?",
  "What is your favorite book?",
  "What street did you grow up on?",
  "What is your favorite movie?",
  "What was your first car?",
  "What elementary school did you attend?",
  "What is your favorite food?",
  "Who was your childhood hero?",
  "What is your favorite team?",
];

function genCode() {
  return Math.random().toString(36).slice(2, 8).toUpperCase();
}

export default function Signup() {
  const { showToast: globalToast } = useToast();
  useEffect(() => {
    try {
      const tok = localStorage.getItem("raff_token");
      if (tok) window.location.href = "/dashboard";
    } catch {}
  }, []);
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [email, setEmail] = useState("");
  const [password, setPass] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [qs, setQs] = useState<string[]>(["", "", "", ""]);
  const [as, setAs] = useState<string[]>(["", "", "", ""]);
  const [code, setCode] = useState("");
  const [generated, setGen] = useState("");
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState<{ type: "error" | "success" | "info"; msg: string } | null>(null);
  const [copied, setCopied] = useState(false);
  const [touched, setTouched] = useState({ email: false, pass: false });
  const [regenConfirm, setRegenConfirm] = useState(false);

  const showToast = (type: "error" | "success" | "info", msg: string) => {
    setToast({ type, msg });
    setTimeout(() => setToast(null), 4000);
  };

  const emailErr = useMemo(() => {
    if (!email) return touched.email ? "Email is required" : "";
    if (!/^[^@]+@[^@]+\.[^@]+$/.test(email)) return "Enter a valid email";
    return "";
  }, [email, touched.email]);

  const passErr = useMemo(() => {
    if (!password) return touched.pass ? "Password is required" : "";
    if (password.length < 4) return "At least 4 characters";
    if (password.length > 64) return "At most 64 characters";
    return "";
  }, [password, touched.pass]);

  const passStrength = useMemo(() => {
    if (!password) return 0;
    let s = 0;
    if (password.length >= 6) s++;
    if (password.length >= 8) s++;
    if (/[A-Z]/.test(password) && /[0-9]/.test(password)) s++;
    if (/[^A-Za-z0-9]/.test(password)) s++;
    return s;
  }, [password]);

  const canStep1 = !!email && !emailErr && !!password && !passErr;

  const canStep2 = useMemo(() => {
    if (qs.some((q) => !q) || as.some((a) => !a.trim())) return false;
    if (new Set(qs).size !== 4) return false;
    return qs.every((q) => QUESTIONS.includes(q)) && as.every((a) => a.trim().length >= 1);
  }, [qs, as]);

  const next1 = async () => {
    setTouched({ email: true, pass: true });
    if (!canStep1) {
      if (emailErr) showToast("error", emailErr);
      else if (passErr) showToast("error", passErr);
      else showToast("error", "Please fix the highlighted fields");
      return;
    }
    setStep(2);
  };
  const next2 = async () => {
    if (!canStep2) {
      if (qs.some((q) => !q) || as.some((a) => !a.trim())) return showToast("error", "Fill all 4 questions and answers");
      if (new Set(qs).size !== 4) return showToast("error", "Each question must be unique");
      return showToast("error", "Please complete all fields");
    }
    const c = genCode();
    setGen(c);
    setCode(c);
    setStep(3);
  };

  const copyCode = async () => {
    try {
      await navigator.clipboard.writeText(generated);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
      showToast("success", "Copied to clipboard");
      globalToast("success", "Security code copied");
    } catch {
      showToast("error", "Copy failed, select manually");
    }
  };

  const doRegenerate = () => {
    const c = genCode();
    setGen(c);
    setCode(c);
    showToast("info", "New security code generated");
    setRegenConfirm(false);
  };

  const handleSocial = (provider: string) => {
    globalToast("info", `${provider} sign-up coming soon — use email for now`);
    showToast("info", `${provider} OAuth not enabled yet`);
  };

  const submit = async () => {
    if (!code || code.length < 4) return showToast("error", "Security code must be 4+ characters");
    if (!/^[A-Za-z0-9_-]+$/.test(code)) return showToast("error", "Code may only contain letters, numbers, _ and -");
    setLoading(true);
    try {
      const res = await fetch(`/api/web/signup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email.trim().toLowerCase(), password, questions: qs, answers: as, security_code: code }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const msg = data.detail || data.message || `Signup failed (${res.status})`;
        if (res.status === 409 && msg.toLowerCase().includes("email")) {
          showToast("error", "This email is already registered. Try signing in instead.");
          setStep(1);
        } else if (msg.toLowerCase().includes("discord_id")) {
          showToast("error", "Signup temporarily limited, please try again in a moment.");
        } else {
          showToast("error", msg);
        }
        setLoading(false);
        return;
      }
      if (data.token) {
        localStorage.setItem("raff_token", data.token);
        localStorage.setItem("raff_ownerid", data.ownerid);
        localStorage.setItem("raff_email", email.trim().toLowerCase());
      }
      showToast("success", "Account created! Redirecting…");
      globalToast("success", "Account created! Welcome to ELLEN AUTH");
      setTimeout(() => {
        window.location.href = "/dashboard";
      }, 800);
    } catch (e: any) {
      showToast("error", e.message?.includes("fetch") ? "Cannot reach API. Is it running on http://localhost:8000? Start: python main.py" : `Network error: ${e.message}`);
      console.error(e);
    } finally {
      if (!toast || toast.type !== "success") setLoading(false);
    }
  };

  return (
    <>
      <motion.div
        initial={{ opacity: 0, y: 14, scale: 0.985 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
        className="relative overflow-hidden rounded-[22px] border border-white/[0.07] bg-[rgba(14,14,18,0.75)] backdrop-blur-[22px] shadow-[0_16px_50px_rgba(0,0,0,0.55),0_0_0_1px_rgba(255,255,255,0.04)_inset] p-6 sm:p-[26px]"
        style={{ fontFamily: "var(--font-outfit), system-ui, sans-serif" }}
      >
        {/* hairline + glow */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent" />
        <div className="pointer-events-none absolute -top-24 left-1/2 h-32 w-64 -translate-x-1/2 rounded-full bg-brand/12 blur-[36px]" />

        {/* Header row — Already have account? */}
        <div className="relative text-center">
          <p className="text-[12.5px] leading-none tracking-[-0.01em]">
            <span className="text-white/45">Already have an account?</span>{" "}
            <Link href="/signin" className="font-semibold text-[#60A5FA] hover:text-[#93C5FD] transition">
              Sign in
            </Link>
          </p>
          <h1 className="mt-4 text-[17px] font-semibold tracking-[-0.02em] text-white flex items-center justify-center gap-2">
            Create account
          </h1>
          <p className="mt-1 text-[11.5px] text-white/35">Join ELLEN AUTH • Takes ~30 seconds</p>
        </div>

        {/* Premium Progress — glass pill with 3 steps */}
        <div className="relative mt-5 rounded-[14px] bg-[#0e0e12] border border-white/[0.06] p-3">
          <div className="flex items-center justify-between gap-1">
            {[
              { n: 1, label: "Credentials" },
              { n: 2, label: "Security" },
              { n: 3, label: "Code" },
            ].map((s, idx) => {
              const active = step === s.n;
              const done = step > s.n;
              return (
                <div key={s.n} className="flex flex-1 items-center gap-1.5">
                  <div className="flex flex-col items-center gap-1.5 flex-shrink-0">
                    <motion.div
                      animate={{ scale: active ? 1.06 : 1 }}
                      transition={{ duration: 0.25 }}
                      className={`w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold border transition-all ${
                        done
                          ? "bg-emerald-500 border-emerald-500 text-white shadow-sm"
                          : active
                          ? "bg-brand border-brand text-white shadow-[0_0_14px_rgba(190,18,60,0.45)]"
                          : "bg-white/[0.06] border-white/10 text-white/35"
                      }`}
                    >
                      {done ? <Check size={12} /> : s.n}
                    </motion.div>
                    <span className={`text-[10px] leading-none tracking-wide font-medium ${active ? "text-white" : done ? "text-emerald-300/80" : "text-white/30"}`}>{s.label}</span>
                  </div>
                  {idx < 2 && (
                    <div className="flex-1 h-[2px] rounded-full overflow-hidden bg-white/10 mx-1">
                      <motion.div
                        initial={false}
                        animate={{ width: step > s.n ? "100%" : step === s.n ? "50%" : "0%" }}
                        transition={{ duration: 0.45, ease: "easeInOut" }}
                        className="h-full bg-gradient-to-r from-brand to-brand-neon"
                      />
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          <div className="mt-2 text-center">
            <span className="text-[10px] tracking-[0.12em] uppercase font-medium text-white/30">Step {step} of 3</span>
          </div>
        </div>

        {/* Toast banner */}
        <AnimatePresence>
          {toast && (
            <motion.div
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              className={`mt-4 flex items-start gap-2.5 px-3.5 py-3 rounded-xl text-xs leading-relaxed border backdrop-blur ${
                toast.type === "error" ? "bg-red-500/10 border-red-500/20 text-red-200" : toast.type === "success" ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-200" : "bg-white/[0.06] border-white/10 text-white/70"
              }`}
            >
              <AlertCircle size={14} className="mt-0.5 shrink-0 opacity-80" />
              <span className="flex-1">{toast.msg}</span>
              <button onClick={() => setToast(null)} className="ml-auto text-white/40 hover:text-white">
                ✕
              </button>
            </motion.div>
          )}
        </AnimatePresence>

        <AnimatePresence mode="wait">
          {step === 1 && (
            <motion.div key="1" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.28 }} className="mt-5 space-y-4">
              <div className="space-y-3.5">
                <div>
                  <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Email address</label>
                  <input
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    onBlur={() => setTouched((s) => ({ ...s, email: true }))}
                    placeholder="you@example.com"
                    type="email"
                    autoComplete="email"
                    className={`w-full mt-1.5 px-4 py-[13px] rounded-[12px] bg-[#0e0e12] border text-[13.5px] placeholder:text-white/25 outline-none transition ${emailErr ? "border-red-500/40 focus:border-red-500/60 focus:ring-2 focus:ring-red-500/15" : "border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 hover:border-white/10"}`}
                  />
                  {emailErr ? (
                    <p className="text-[11px] text-red-300 mt-1.5 flex items-center gap-1">
                      <AlertCircle size={10} />
                      {emailErr}
                    </p>
                  ) : (
                    <p className="text-[11px] text-white/25 mt-1.5">We&apos;ll never share your email</p>
                  )}
                </div>
                <div>
                  <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Password</label>
                  <div className="relative mt-1.5">
                    <input
                      value={password}
                      onChange={(e) => setPass(e.target.value)}
                      onBlur={() => setTouched((s) => ({ ...s, pass: true }))}
                      placeholder="At least 4 characters"
                      type={showPass ? "text" : "password"}
                      autoComplete="new-password"
                      className={`w-full px-4 py-[13px] pr-11 rounded-[12px] bg-[#0e0e12] border text-[13.5px] placeholder:text-white/25 outline-none transition ${passErr ? "border-red-500/40 focus:border-red-500/60 focus:ring-2 focus:ring-red-500/15" : "border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 hover:border-white/10"}`}
                    />
                    <button type="button" onClick={() => setShowPass(!showPass)} className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg hover:bg-white/5 text-white/35 hover:text-white transition">
                      {showPass ? <EyeOff size={16} /> : <Eye size={16} />}
                    </button>
                  </div>
                  {passErr ? (
                    <p className="text-[11px] text-red-300 mt-1.5 flex items-center gap-1">
                      <AlertCircle size={10} />
                      {passErr}
                    </p>
                  ) : password ? (
                    <div className="mt-2 flex gap-1 items-center">
                      {[1, 2, 3, 4].map((i) => (
                        <div key={i} className={`flex-1 h-1 rounded-full transition ${i <= passStrength ? (passStrength <= 2 ? "bg-amber-400" : passStrength === 3 ? "bg-emerald-400" : "bg-emerald-500") : "bg-white/10"}`} />
                      ))}
                      <span className="text-[11px] ml-2 text-white/40 font-medium">{passStrength <= 1 ? "Weak" : passStrength === 2 ? "Fair" : passStrength === 3 ? "Good" : "Strong"}</span>
                    </div>
                  ) : (
                    <p className="text-[11px] text-white/25 mt-1.5">4–64 characters</p>
                  )}
                </div>
              </div>

              <motion.button
                whileTap={{ scale: 0.98 }}
                whileHover={{ y: -1 }}
                onClick={next1}
                disabled={!canStep1}
                className="group relative w-full flex items-center justify-center gap-2 rounded-[12px] bg-[#0a0a0f] hover:bg-black border border-white/10 hover:border-[#BE123C]/30 text-white font-semibold text-[13.5px] py-[13px] shadow-[0_8px_24px_rgba(0,0,0,0.45)] disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:border-white/10 disabled:hover:bg-[#0a0a0f] transition overflow-hidden"
              >
                <span className="absolute inset-0 opacity-0 group-hover:opacity-100 bg-gradient-to-r from-brand/15 via-transparent to-brand-neon/15 transition" />
                Continue <ChevronRight size={16} className="opacity-80 group-hover:translate-x-0.5 transition" />
              </motion.button>

              <div className="relative flex items-center gap-3 py-1">
                <div className="flex-1 h-px bg-white/[0.07]" />
                <span className="text-[11px] tracking-[0.07em] text-white/25 uppercase font-medium">or continue with</span>
                <div className="flex-1 h-px bg-white/[0.07]" />
              </div>

              <div className="grid grid-cols-4 gap-2.5">
                {[
                  { label: "Discord", icon: <MessageCircle size={18} className="text-[#5865F2]" /> },
                  { label: "Apple", icon: <Apple size={17} className="text-white" /> },
                  {
                    label: "Google",
                    icon: (
                      <span className="w-[18px] h-[18px] rounded-full bg-white flex items-center justify-center text-[10px] font-black">
                        <span className="bg-gradient-to-tr from-[#4285F4] via-[#EA4335] to-[#FBBC05] bg-clip-text text-transparent">G</span>
                      </span>
                    ),
                  },
                  { label: "Telegram", icon: <Send size={16} className="text-[#26A5E4]" /> },
                ].map((s) => (
                  <motion.button
                    key={s.label}
                    whileHover={{ y: -1, scale: 1.02 }}
                    whileTap={{ scale: 0.97 }}
                    onClick={() => handleSocial(s.label)}
                    aria-label={s.label}
                    className="flex items-center justify-center py-[13px] rounded-[12px] bg-[#121218] hover:bg-[#1a1a22] border border-white/[0.06] hover:border-white/10 shadow-sm transition"
                  >
                    {s.icon}
                  </motion.button>
                ))}
              </div>

              <p className="text-center text-[11px] text-white/25">By signing up you agree to our Terms • Encrypted & secure</p>
            </motion.div>
          )}
          {step === 2 && (
            <motion.div key="2" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.28 }} className="mt-5 space-y-3">
              <div className="flex items-center gap-2 px-3 py-2.5 rounded-[12px] bg-brand/8 border border-brand/15 text-xs text-white/60">
                <Sparkles size={13} className="text-brand-light shrink-0" /> Choose 4 different questions • Answers are case-insensitive
              </div>
              {[0, 1, 2, 3].map((i) => {
                const usedElsewhere = qs.filter((q, idx) => idx !== i && q).includes(qs[i]) && qs[i];
                const isEmpty = !qs[i] || !as[i].trim();
                const done = !!(qs[i] && as[i].trim() && !usedElsewhere);
                return (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.05 }}
                    className={`p-3.5 rounded-[14px] border transition backdrop-blur ${isEmpty ? "bg-[#0e0e12] border-white/[0.07]" : usedElsewhere ? "bg-red-500/[0.06] border-red-500/20" : done ? "bg-white/[0.03] border-emerald-500/20" : "bg-white/[0.03] border-white/10"}`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-[10px] font-semibold tracking-[0.1em] text-white/45 uppercase">Question {i + 1}</span>
                      {done ? (
                        <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 flex items-center gap-1 border border-emerald-500/15">
                          <Check size={10} /> done
                        </span>
                      ) : (
                        <span className="text-[10px] text-white/25">required</span>
                      )}
                    </div>
                    <select
                      value={qs[i]}
                      onChange={(e) => {
                        const c = [...qs];
                        c[i] = e.target.value;
                        setQs(c);
                      }}
                      className="w-full px-3 py-2.5 rounded-[10px] bg-[#0e0e12] border border-white/[0.07] text-[13px] outline-none focus:border-[#BE123C]/45 focus:ring-2 focus:ring-[#BE123C]/15 hover:border-white/10 transition"
                    >
                      <option value="">Select a question</option>
                      {QUESTIONS.map((q) => {
                        const taken = qs.includes(q) && qs[i] !== q;
                        return (
                          <option key={q} value={q} disabled={taken}>
                            {q} {taken ? " • (already used)" : ""}
                          </option>
                        );
                      })}
                    </select>
                    <input
                      value={as[i]}
                      onChange={(e) => {
                        const c = [...as];
                        c[i] = e.target.value;
                        setAs(c);
                      }}
                      placeholder={`Your answer for Q${i + 1}`}
                      className="w-full mt-2 px-3 py-2.5 rounded-[10px] bg-[#0e0e12] border border-white/[0.07] text-[13px] placeholder:text-white/25 outline-none focus:border-[#BE123C]/45 focus:ring-2 focus:ring-[#BE123C]/15 hover:border-white/10 transition"
                    />
                    {usedElsewhere && <p className="text-[11px] text-red-300 mt-1.5">Duplicate question, pick another</p>}
                  </motion.div>
                );
              })}
              <div className="flex gap-2 pt-1">
                <button onClick={() => setStep(1)} className="px-5 py-[13px] rounded-[12px] bg-white/[0.06] hover:bg-white/10 border border-white/10 text-sm font-medium transition flex items-center gap-1.5">
                  <ArrowLeft size={14} /> Back
                </button>
                <motion.button
                  whileTap={{ scale: 0.98 }}
                  whileHover={{ y: -1 }}
                  onClick={next2}
                  disabled={!canStep2}
                  className="flex-1 group relative flex items-center justify-center gap-2 rounded-[12px] bg-[#0a0a0f] hover:bg-black border border-white/10 hover:border-[#BE123C]/30 text-white font-semibold text-[13.5px] py-[13px] shadow-[0_8px_24px_rgba(0,0,0,0.45)] disabled:opacity-40 disabled:cursor-not-allowed transition overflow-hidden"
                >
                  <span className="absolute inset-0 opacity-0 group-hover:opacity-100 bg-gradient-to-r from-brand/15 via-transparent to-brand-neon/15 transition" />
                  Generate security code <Sparkles size={14} className="opacity-80" />
                </motion.button>
              </div>
              <p className="text-[11px] text-white/25 text-center">Answers are hashed & never stored in plain text</p>
            </motion.div>
          )}
          {step === 3 && (
            <motion.div key="3" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.28 }} className="mt-5 space-y-4">
              {/* Prominent security code display — premium glass with crimson gradient */}
              <div className="relative p-5 sm:p-6 rounded-[16px] bg-gradient-to-br from-brand/16 via-[#1a0a12]/60 to-transparent border border-brand/20 text-center overflow-hidden backdrop-blur">
                <div className="pointer-events-none absolute inset-0 rounded-[16px] bg-gradient-to-br from-white/[0.04] to-transparent" />
                <div className="pointer-events-none absolute -top-10 left-1/2 h-24 w-48 -translate-x-1/2 rounded-full bg-brand/18 blur-[28px]" />
                <div className="relative">
                  <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white/[0.06] border border-white/10 text-[10px] tracking-[0.12em] text-white/60 uppercase font-medium">
                    <Shield size={11} className="text-emerald-400" /> Security Code • Keep It Safe
                  </div>
                  <div className="mt-4 flex items-center justify-center gap-2">
                    <div className="px-5 py-3 rounded-[12px] bg-black/45 border border-white/10 backdrop-blur flex items-center justify-center shadow-inner">
                      <span className="text-[26px] sm:text-[28px] font-mono font-black tracking-[0.22em] text-white tabular-nums">{generated}</span>
                    </div>
                    <motion.button
                      whileTap={{ scale: 0.92 }}
                      whileHover={{ scale: 1.04, y: -1 }}
                      onClick={copyCode}
                      className="w-11 h-11 rounded-[12px] bg-white text-black hover:bg-white/90 shadow-md flex items-center justify-center transition"
                      title="Copy"
                    >
                      {copied ? <Check size={15} /> : <Copy size={15} />}
                    </motion.button>
                  </div>
                  <div className="mt-3 flex items-center justify-center gap-2">
                    <button onClick={() => setRegenConfirm(true)} className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-white/[0.06] hover:bg-white/10 border border-white/10 text-xs font-medium transition backdrop-blur">
                      <RefreshCw size={12} /> Regenerate
                    </button>
                  </div>
                  <p className="text-[11px] text-white/45 mt-3 leading-relaxed">
                    You&apos;ll need this code in Discord: <code className="px-1.5 py-0.5 rounded bg-white/10 text-white/80 font-mono text-[11px]">/connect code:CODE</code> (10-min one-time code from Settings → Discord Linking)
                    <br className="hidden sm:block" />
                    Secure linking — password never typed in Discord.
                  </p>
                </div>
              </div>

              <div>
                <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Confirm your security code</label>
                <input
                  value={code}
                  onChange={(e) => setCode(e.target.value.toUpperCase())}
                  placeholder="Type the code above"
                  className={`w-full mt-1.5 px-4 py-[13px] rounded-[12px] bg-[#0e0e12] border text-center font-mono tracking-[0.22em] text-[13.5px] placeholder:tracking-normal placeholder:text-white/25 outline-none transition ${code && code !== generated ? "border-amber-500/30 focus:border-amber-500/50 focus:ring-2 focus:ring-amber-500/15" : code === generated && code ? "border-emerald-500/30 focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/15" : "border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 hover:border-white/10"}`}
                />
                {code && code !== generated && <p className="text-[11px] text-amber-300 mt-1.5 text-center">Codes don&apos;t match — please copy exactly</p>}
                {code === generated && code && (
                  <p className="text-[11px] text-emerald-300 mt-1.5 text-center flex items-center justify-center gap-1">
                    <Check size={10} /> Codes match
                  </p>
                )}
              </div>

              <motion.button
                whileTap={{ scale: 0.98 }}
                whileHover={{ y: code === generated ? -1 : 0 }}
                onClick={submit}
                disabled={loading || code !== generated}
                className="group relative w-full flex items-center justify-center gap-2 rounded-[12px] bg-gradient-to-r from-brand to-[#7f0f28] hover:brightness-[1.08] disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:brightness-100 text-white font-bold text-[13.5px] py-[13px] shadow-[0_10px_28px_rgba(190,18,60,0.35)] transition overflow-hidden"
              >
                {loading ? (
                  <>
                    <Loader2 size={16} className="animate-spin" /> Creating account…
                  </>
                ) : (
                  <>
                    Create account <ChevronRight size={16} className="group-hover:translate-x-0.5 transition" />
                  </>
                )}
              </motion.button>

              <button onClick={() => setStep(2)} disabled={loading} className="w-full py-2 text-xs font-medium text-white/35 hover:text-white transition flex items-center justify-center gap-1.5">
                <ArrowLeft size={12} /> Back to questions
              </button>

              <div className="flex items-start gap-2.5 p-3 rounded-[12px] bg-white/[0.03] border border-white/[0.06] text-[11px] leading-relaxed text-white/40">
                <Shield size={13} className="mt-0.5 text-white/30 shrink-0" />
                <span>Website is frontend only — all logic via RAFF API + bot. No secret is exposed. You can change this code later via dashboard.</span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>

      <ConfirmModal
        open={regenConfirm}
        title="Regenerate security code?"
        message="Your current code will be replaced. Make sure you copy the new one — you'll need it to link Discord via /connect."
        confirmText="Regenerate"
        cancelText="Keep current"
        variant="primary"
        onConfirm={doRegenerate}
        onCancel={() => setRegenConfirm(false)}
      />
    </>
  );
}
