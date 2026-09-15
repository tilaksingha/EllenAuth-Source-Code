"use client";
import { createContext, useContext, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Check, AlertCircle, Info, X } from "lucide-react";

type ToastType = "success" | "error" | "info";
type Toast = { id: string; type: ToastType; message: string };

const ToastCtx = createContext<{ showToast: (type: ToastType, message: string) => void } | null>(null);

export function useToast() {
  const c = useContext(ToastCtx);
  if (!c) throw new Error("useToast outside provider");
  return c;
}

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const showToast = useCallback((type: ToastType, message: string) => {
    const id = Math.random().toString(36).slice(2, 9);
    setToasts((prev) => [...prev, { id, type, message }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 3800);
  }, []);
  return (
    <ToastCtx.Provider value={{ showToast }}>
      {children}
      <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 pointer-events-none max-w-[360px] w-[calc(100vw-32px)]">
        <AnimatePresence>
          {toasts.map((t) => (
            <motion.div
              key={t.id}
              initial={{ opacity: 0, y: 8, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 4, scale: 0.98 }}
              transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
              className={`pointer-events-auto flex items-start gap-2.5 px-3.5 py-3 rounded-[12px] text-[13px] leading-5 shadow-[0_8px_24px_rgba(0,0,0,0.5),0_1px_2px_rgba(0,0,0,0.3)] border backdrop-blur-xl ${
                t.type === "success"
                  ? "bg-zinc-900 border-zinc-800 text-zinc-100"
                  : t.type === "error"
                  ? "bg-zinc-900 border-red-900/30 text-zinc-100"
                  : "bg-zinc-900 border-zinc-800 text-zinc-100"
              }`}
            >
              <span className={`w-6 h-6 rounded-[7px] flex items-center justify-center shrink-0 mt-0.5 border ${
                t.type === "success" ? "bg-emerald-500/10 border-emerald-500/15 text-emerald-400" : t.type === "error" ? "bg-red-500/10 border-red-500/15 text-red-400" : "bg-zinc-800 border-zinc-700 text-zinc-400"
              }`}>
                {t.type === "success" ? <Check size={12} strokeWidth={2.25} /> : t.type === "error" ? <AlertCircle size={12} /> : <Info size={12} />}
              </span>
              <span className="flex-1 tracking-[-0.01em] font-[450]">{t.message}</span>
              <button onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))} className="w-6 h-6 rounded-[7px] bg-zinc-800 hover:bg-zinc-700 border border-zinc-700 flex items-center justify-center shrink-0 transition">
                <X size={11} className="text-zinc-400" />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastCtx.Provider>
  );
}
