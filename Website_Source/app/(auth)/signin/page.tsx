"use client";
import { useState, useMemo, useEffect } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { Eye, EyeOff, AlertCircle, Loader2, ArrowRight, Chrome, Github, MessageCircle, Apple, Send } from "lucide-react";
import { useToast } from "../../../components/Toast";
import { ConfirmModal } from "../../../components/ConfirmModal";

export default function Signin() {
  const { showToast: globalToast } = useToast();
  useEffect(() => {
    try {
      const tok = localStorage.getItem("raff_token");
      if (tok) window.location.href = "/dashboard";
    } catch {}
  }, []);
  const [email, setEmail] = useState("");
  const [password, setPass] = useState("");
  const [show, setShow] = useState(false);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState<{ type: "error" | "success"; msg: string } | null>(null);
  const [touched, setTouched] = useState({ email: false, pass: false });
  const [confirmOpen, setConfirmOpen] = useState(false);

  const showToast = (type: "error" | "success", msg: string) => {
    setToast({ type, msg });
    setTimeout(() => setToast(null), 4000);
  };

  const emailErr = useMemo(() => (!email ? (touched.email ? "Email required" : "") : !/^[^@]+@[^@]+\.[^@]+$/.test(email) ? "Invalid email" : ""), [email, touched.email]);
  const passErr = useMemo(() => (!password ? (touched.pass ? "Password required" : "") : password.length < 4 ? "Too short" : ""), [password, touched.pass]);
  const canSubmit = !!email && !emailErr && !!password && !passErr;

  const submit = async () => {
    setTouched({ email: true, pass: true });
    if (!canSubmit) return showToast("error", emailErr || passErr || "Please fix highlighted fields");
    setLoading(true);
    try {
      const res = await fetch(`/api/web/signin`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: email.trim().toLowerCase(), password }) });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const msg = data.detail || data.message || `Signin failed (${res.status})`;
        showToast("error", msg);
        setLoading(false);
        return;
      }
      localStorage.setItem("raff_token", data.token);
      localStorage.setItem("raff_ownerid", data.ownerid);
      localStorage.setItem("raff_email", email.trim().toLowerCase());
      showToast("success", "Welcome back! Redirecting…");
      globalToast("success", "Welcome back! Redirecting…");
      setTimeout(() => (window.location.href = "/dashboard"), 700);
    } catch (e: any) {
      showToast("error", e.message?.includes("fetch") ? "Cannot reach API. Is it running on http://localhost:8000? Run: python main.py" : `Network error — ${e.message}`);
      setLoading(false);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && canSubmit && !loading) submit();
  };

  const handleSocial = (provider: string) => {
    globalToast("info", `${provider} sign-in coming soon — use email & password for now`);
    showToast("error", `${provider} OAuth is not enabled yet`);
  };

  return (
    <>
      <motion.div
        initial={{ opacity: 0, y: 14, scale: 0.98 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
        className="relative overflow-hidden rounded-[22px] border border-white/[0.07] bg-[rgba(14,14,18,0.75)] backdrop-blur-[22px] shadow-[0_16px_50px_rgba(0,0,0,0.55),0_0_0_1px_rgba(255,255,255,0.04)_inset] p-6 sm:p-[26px]"
        style={{ fontFamily: "var(--font-outfit), system-ui, sans-serif" }}
      >
        {/* top hairline + subtle crimson glow */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent" />
        <div className="pointer-events-none absolute -top-28 left-1/2 h-40 w-64 -translate-x-1/2 rounded-full bg-brand/12 blur-[42px]" />
        <div className="pointer-events-none absolute inset-0 rounded-[22px] ring-1 ring-white/[0.03]" />

        {/* header: Don't have account? */}
        <div className="relative text-center">
          <p className="text-[12.5px] leading-none tracking-[-0.01em]">
            <span className="text-white/45">Don&apos;t have an account yet?</span>{" "}
            <Link href="/signup" className="font-semibold text-[#60A5FA] hover:text-[#93C5FD] transition">
              Sign up
            </Link>
          </p>
          <h1 className="mt-5 text-[17px] font-semibold tracking-[-0.02em] text-white">Welcome back</h1>
          <p className="mt-1 text-[11.5px] text-white/35 tracking-wide">Sign in to your ELLEN AUTH dashboard</p>
        </div>

        <AnimatePresence>
          {toast && (
            <motion.div
              initial={{ opacity: 0, y: -8, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -6 }}
              className={`mt-4 flex items-start gap-2.5 px-3.5 py-3 rounded-xl text-xs leading-relaxed border backdrop-blur ${toast.type === "error" ? "bg-red-500/10 border-red-500/20 text-red-200" : "bg-emerald-500/10 border-emerald-500/20 text-emerald-200"}`}
            >
              <AlertCircle size={14} className="mt-0.5 shrink-0 opacity-90" />
              <span className="flex-1">{toast.msg}</span>
              <button onClick={() => setToast(null)} className="ml-auto text-white/40 hover:text-white transition">
                ✕
              </button>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="relative mt-5 space-y-3.5">
          {/* Email */}
          <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.08 }}>
            <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Email</label>
            <div className="relative mt-1.5 group">
              <input
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                onBlur={() => setTouched((s) => ({ ...s, email: true }))}
                onKeyDown={onKeyDown}
                placeholder="you@example.com"
                type="email"
                autoComplete="email"
                className={`w-full rounded-[12px] bg-[#0e0e12] border px-4 py-[13px] text-[13.5px] placeholder:text-white/25 outline-none transition-all ${emailErr ? "border-red-500/40 focus:border-red-500/60 focus:ring-2 focus:ring-red-500/15" : "border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 hover:border-white/12"}`}
              />
            </div>
            {emailErr && (
              <p className="text-[11px] text-red-300 mt-1.5 flex items-center gap-1">
                <AlertCircle size={10} />
                {emailErr}
              </p>
            )}
          </motion.div>

          {/* Password */}
          <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.12 }}>
            <div className="flex items-center justify-between">
              <label className="text-[11px] font-medium tracking-wide text-white/55 uppercase">Password</label>
              <Link href="/forgot" className="text-[11.5px] font-medium text-[#60A5FA] hover:text-[#93C5FD] transition">
                Forgot your password?
              </Link>
            </div>
            <div className="relative mt-1.5 group">
              <input
                value={password}
                onChange={(e) => setPass(e.target.value)}
                onBlur={() => setTouched((s) => ({ ...s, pass: true }))}
                onKeyDown={onKeyDown}
                placeholder="••••••••"
                type={show ? "text" : "password"}
                autoComplete="current-password"
                className={`w-full rounded-[12px] bg-[#0e0e12] border px-4 py-[13px] pr-11 text-[13.5px] placeholder:text-white/25 outline-none transition-all ${passErr ? "border-red-500/40 focus:border-red-500/60 focus:ring-2 focus:ring-red-500/15" : "border-white/[0.08] focus:border-[#BE123C]/55 focus:ring-[3px] focus:ring-[#BE123C]/15 hover:border-white/12"}`}
              />
              <button
                type="button"
                onClick={() => setShow(!show)}
                className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg hover:bg-white/5 text-white/35 hover:text-white transition"
                aria-label={show ? "Hide password" : "Show password"}
              >
                {show ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {passErr && (
              <p className="text-[11px] text-red-300 mt-1.5 flex items-center gap-1">
                <AlertCircle size={10} />
                {passErr}
              </p>
            )}
          </motion.div>

          {/* Log In button — black premium like KeyAuth, with crimson hover glow */}
          <motion.button
            whileTap={{ scale: 0.98 }}
            whileHover={{ y: -1 }}
            onClick={submit}
            disabled={loading || !canSubmit}
            className="group relative w-full mt-1 flex items-center justify-center gap-2 rounded-[12px] bg-[#0a0a0f] hover:bg-black border border-white/10 hover:border-[#BE123C]/30 text-white font-semibold text-[13.5px] py-[13px] shadow-[0_8px_24px_rgba(0,0,0,0.45)] disabled:opacity-45 disabled:cursor-not-allowed disabled:hover:border-white/10 disabled:hover:bg-[#0a0a0f] transition-all overflow-hidden"
          >
            <span className="absolute inset-0 opacity-0 group-hover:opacity-100 bg-gradient-to-r from-brand/15 via-transparent to-brand-neon/15 transition" />
            {loading ? (
              <>
                <Loader2 size={16} className="animate-spin" /> Signing in…
              </>
            ) : (
              <>
                Log In <ArrowRight size={16} className="opacity-80 group-hover:translate-x-0.5 transition-transform" />
              </>
            )}
          </motion.button>

          {/* or divider — KeyAuth style with thin lines */}
          <div className="relative flex items-center gap-3 py-1.5">
            <div className="flex-1 h-px bg-white/[0.07]" />
            <span className="text-[11px] tracking-[0.08em] text-white/25 uppercase font-medium">or</span>
            <div className="flex-1 h-px bg-white/[0.07]" />
          </div>

          {/* 4 social icons — Discord, Apple, Google, Telegram in dark cards */}
          <div className="grid grid-cols-4 gap-2.5">
            {[
              { label: "Discord", icon: <MessageCircle size={18} className="text-[#5865F2]" />, action: () => handleSocial("Discord") },
              {
                label: "Apple",
                icon: <Apple size={17} className="text-white" />,
                action: () => handleSocial("Apple"),
                extra: "bg-white text-black",
              },
              {
                label: "Google",
                icon: (
                  <span className="w-[18px] h-[18px] rounded-full bg-white flex items-center justify-center text-[10px] font-black">
                    <span className="bg-gradient-to-tr from-[#4285F4] via-[#EA4335] to-[#FBBC05] bg-clip-text text-transparent">G</span>
                  </span>
                ),
                action: () => handleSocial("Google"),
              },
              { label: "Telegram", icon: <Send size={16} className="text-[#26A5E4]" />, action: () => handleSocial("Telegram") },
            ].map((s) => (
              <motion.button
                key={s.label}
                whileHover={{ y: -1, scale: 1.02 }}
                whileTap={{ scale: 0.97 }}
                onClick={s.action}
                aria-label={s.label}
                className="flex items-center justify-center py-[13px] rounded-[12px] bg-[#121218] hover:bg-[#1a1a22] border border-white/[0.06] hover:border-white/10 shadow-sm transition"
              >
                {s.icon}
              </motion.button>
            ))}
          </div>

          {/* Footer hints */}
          <div className="text-center text-[11px] leading-relaxed pt-0.5">
            <span className="text-white/20">Encrypted • Secured with AES-256</span>
          </div>
        </div>
      </motion.div>

      <ConfirmModal
        open={confirmOpen}
        title="Forgot password?"
        message="Password reset is handled via your security questions. If you remember your security code, you can use it to recover access via the signup recovery flow, or contact support on Discord."
        confirmText="Got it"
        cancelText="Close"
        variant="primary"
        onConfirm={() => setConfirmOpen(false)}
        onCancel={() => setConfirmOpen(false)}
      />
    </>
  );
}
