"use client";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { AlertTriangle, X } from "lucide-react";

export function ConfirmModal({
  open,
  title,
  message,
  confirmText = "Confirm",
  cancelText = "Cancel",
  variant = "danger",
  onConfirm,
  onCancel,
}: {
  open: boolean;
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  variant?: "danger" | "primary";
  onConfirm: () => void;
  onCancel: () => void;
}) {
  if (!open) return null;
  return (
    <AnimatePresence>
      {open && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[90] flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={onCancel} />
          <motion.div initial={{ scale: 0.97, y: 8 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.97, y: 8 }} className="relative w-full max-w-md glass-strong rounded-2xl p-6 shadow-2xl border border-white/10">
            <button onClick={onCancel} className="absolute top-3 right-3 p-1.5 rounded-lg hover:bg-white/10">
              <X size={14} />
            </button>
            <div className="flex items-start gap-3">
              <div className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${variant === "danger" ? "bg-red-500/15 border border-red-500/20 text-red-400" : "bg-brand/15 border border-brand/20 text-brand"}`}>
                <AlertTriangle size={16} />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-base">{title}</h3>
                <p className="text-sm text-white/60 mt-1 leading-relaxed">{message}</p>
              </div>
            </div>
            <div className="flex gap-2 mt-6 justify-end">
              <button onClick={onCancel} className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-sm">
                {cancelText}
              </button>
              <button
                onClick={onConfirm}
                className={`px-5 py-2 rounded-xl text-sm font-semibold ${variant === "danger" ? "bg-red-500 hover:bg-red-600 text-white" : "bg-brand hover:bg-brand-dark text-white"}`}
              >
                {confirmText}
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

export function PromptModal({
  open,
  title,
  message,
  placeholder,
  onConfirm,
  onCancel,
}: {
  open: boolean;
  title: string;
  message: string;
  placeholder?: string;
  onConfirm: (value: string) => void;
  onCancel: () => void;
}) {
  const [val, setVal] = useState("");
  if (!open) return null;
  return (
    <AnimatePresence>
      {open && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[90] flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={onCancel} />
          <motion.div initial={{ scale: 0.97, y: 8 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.97, y: 8 }} className="relative w-full max-w-md glass-strong rounded-2xl p-6 shadow-2xl border border-white/10">
            <h3 className="font-semibold">{title}</h3>
            <p className="text-sm text-white/60 mt-1">{message}</p>
            <input value={val} onChange={(e) => setVal(e.target.value)} placeholder={placeholder} className="w-full mt-4 px-3 py-2.5 rounded-xl bg-black/40 border border-white/10 text-sm input-focus" autoFocus />
            <div className="flex gap-2 mt-4 justify-end">
              <button onClick={onCancel} className="px-4 py-2 rounded-xl bg-white/5 border border-white/10 text-sm">
                Cancel
              </button>
              <button onClick={() => onConfirm(val)} className="px-4 py-2 rounded-xl bg-brand text-white text-sm font-semibold">
                Confirm
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
