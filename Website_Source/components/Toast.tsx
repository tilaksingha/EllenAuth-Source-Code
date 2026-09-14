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
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 4000);
  }, []);
  return (
    <ToastCtx.Provider value={{ showToast }}>
      {children}
      <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 pointer-events-none">
        <AnimatePresence>
          {toasts.map((t) => (
            <motion.div
              key={t.id}
              initial={{ opacity: 0, y: 10, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 5 }}
              className={`pointer-events-auto flex items-start gap-2.5 px-4 py-3 rounded-xl text-sm shadow-xl border backdrop-blur max-w-sm ${
                t.type === "success"
                  ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-100"
                  : t.type === "error"
                  ? "bg-red-500/10 border-red-500/20 text-red-100"
                  : "bg-white/10 border-white/10 text-white"
              }`}
            >
              {t.type === "success" ? <Check size={16} className="mt-0.5 text-emerald-400" /> : t.type === "error" ? <AlertCircle size={16} className="mt-0.5 text-red-400" /> : <Info size={16} className="mt-0.5" />}
              <span className="flex-1 leading-relaxed">{t.message}</span>
              <button onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))} className="p-1 rounded hover:bg-white/10">
                <X size={12} />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastCtx.Provider>
  );
}
