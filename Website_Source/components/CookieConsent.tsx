"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Cookie, Shield, X, Check, ExternalLink } from "lucide-react";
import Link from "next/link";

export default function CookieConsent() {
  const [visible, setVisible] = useState(false);
  const [prefs, setPrefs] = useState(false);

  useEffect(() => {
    try {
      const v = localStorage.getItem("ellen_cookie_consent");
      if (!v) {
        const t = setTimeout(() => setVisible(true), 900);
        return () => clearTimeout(t);
      }
    } catch {}
  }, []);

  const accept = (type: "all" | "necessary") => {
    try {
      localStorage.setItem("ellen_cookie_consent", type);
      localStorage.setItem("ellen_cookie_consent_at", new Date().toISOString());
    } catch {}
    setVisible(false);
  };

  return (
    <AnimatePresence>
      {visible && (
        <>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[90] bg-black/20 backdrop-blur-[1px] md:hidden" onClick={() => setVisible(false)} />
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 12, scale: 0.98 }}
            transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
            className="fixed bottom-4 left-4 right-4 md:left-auto md:right-6 md:bottom-6 md:max-w-[420px] z-[100]"
          >
            <div className="relative overflow-hidden rounded-[16px] border border-white/[0.08] bg-[rgba(17,17,19,0.92)] backdrop-blur-[20px] shadow-[0_16px_50px_rgba(0,0,0,0.55),0_0_0_1px_rgba(255,255,255,0.06)_inset] p-4">
              <div className="pointer-events-none absolute inset-0 bg-gradient-to-br from-white/[0.04] to-transparent" />
              <div className="pointer-events-none absolute -top-10 left-1/2 h-20 w-48 -translate-x-1/2 rounded-full bg-[#BE123C]/10 blur-[24px]" />
              <button onClick={() => setVisible(false)} className="absolute right-2.5 top-2.5 p-1 rounded-lg hover:bg-white/5 text-white/30 hover:text-white transition">
                <X size={14} />
              </button>
              <div className="relative flex gap-3">
                <div className="w-9 h-9 rounded-[10px] bg-amber-500/15 border border-amber-500/20 flex items-center justify-center shrink-0">
                  <Cookie size={16} className="text-amber-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-[13px] font-semibold text-white tracking-tight">We use cookies</div>
                  <p className="text-[12px] leading-[1.5] text-zinc-400 mt-1">
                    We use essential cookies for auth & security, and optional analytics to improve ELLEN AUTH. See our <Link href="/privacy" className="underline decoration-white/20 hover:text-white">Privacy</Link> & <Link href="/gdpr" className="underline decoration-white/20 hover:text-white">GDPR</Link> pages.
                  </p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    <button onClick={() => accept("all")} className="flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-white text-zinc-900 text-xs font-semibold hover:bg-zinc-100 transition">
                      <Check size={12} /> Accept all
                    </button>
                    <button onClick={() => accept("necessary")} className="px-3.5 py-2 rounded-full bg-white/[0.06] hover:bg-white/[0.08] border border-white/[0.08] text-xs font-medium text-white transition">
                      Necessary only
                    </button>
                    <button onClick={() => setPrefs(!prefs)} className="px-3 py-2 rounded-full bg-transparent hover:bg-white/[0.04] border border-transparent text-xs text-zinc-400 hover:text-white transition flex items-center gap-1">
                      <Shield size={12} /> Preferences
                    </button>
                  </div>
                  {prefs && (
                    <div className="mt-3 p-2.5 rounded-xl bg-white/[0.04] border border-white/[0.06] text-[11px] leading-relaxed text-zinc-400">
                      <div className="font-medium text-white">Cookie preferences</div>
                      <div className="mt-1 space-y-1">
                        <div className="flex justify-between"><span>Necessary (auth, CSRF, session)</span><span className="text-emerald-400">Always on</span></div>
                        <div className="flex justify-between"><span>Analytics (usage, performance)</span><span className="text-zinc-500">Opt-in via Accept all</span></div>
                        <div className="flex justify-between"><span>Marketing</span><span className="text-zinc-500">Disabled</span></div>
                      </div>
                      <div className="mt-2 text-[11px] text-zinc-500">Stored in localStorage as <code className="px-1 py-0.5 rounded bg-white/10">ellen_cookie_consent</code>. No tracking without consent.</div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
