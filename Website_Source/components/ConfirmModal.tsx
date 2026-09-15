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
          <div className="absolute inset-0 bg-[#050508]/80 backdrop-blur-[6px]" onClick={onCancel} />
          <motion.div initial={{ scale: 0.98, y: 6, opacity: 0 }} animate={{ scale: 1, y: 0, opacity: 1 }} exit={{ scale: 0.98, y: 6, opacity: 0 }} transition={{ duration: 0.22, ease: [0.16,1,0.3,1] }}
            className="relative w-full max-w-[420px] bg-[#111113] border border-zinc-800 rounded-[16px] p-5 shadow-[0_16px_40px_rgba(0,0,0,0.6),0_1px_3px_rgba(0,0,0,0.4)]">
            <button onClick={onCancel} className="absolute top-3.5 right-3.5 w-7 h-7 rounded-[8px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 flex items-center justify-center transition">
              <X size={13} className="text-zinc-500" />
            </button>
            <div className="flex items-start gap-3 pr-6">
              <div className={`w-9 h-9 rounded-[10px] flex items-center justify-center shrink-0 border ${variant === "danger" ? "bg-red-500/10 border-red-500/15 text-red-400" : "bg-[rgba(190,18,60,0.10)] border-[rgba(190,18,60,0.15)] text-[#FB7185]"}`}>
                <AlertTriangle size={15} />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="text-[14px] font-[600] tracking-[-0.015em] text-zinc-100 leading-tight">{title}</h3>
                <p className="text-[13px] leading-5 text-zinc-500 mt-1.5 tracking-[-0.01em]">{message}</p>
              </div>
            </div>
            <div className="flex gap-2 mt-5 justify-end">
              <button onClick={onCancel} className="h-8 px-4 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[13px] font-[500] text-zinc-300 transition">
                {cancelText}
              </button>
              <button
                onClick={onConfirm}
                className={`h-8 px-4 rounded-[9px] text-[13px] font-[600] tracking-[-0.01em] transition ${variant === "danger" ? "bg-red-600 hover:bg-red-700 text-white shadow-sm" : "bg-[#BE123C] hover:bg-[#9F1239] text-white shadow-sm"}`}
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
          <div className="absolute inset-0 bg-[#050508]/80 backdrop-blur-[6px]" onClick={onCancel} />
          <motion.div initial={{ scale: 0.98, y: 6 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.98, y: 6 }} className="relative w-full max-w-[420px] bg-[#111113] border border-zinc-800 rounded-[16px] p-5 shadow-2xl">
            <h3 className="text-[14px] font-[600] tracking-[-0.015em] text-zinc-100">{title}</h3>
            <p className="text-[13px] leading-5 text-zinc-500 mt-1">{message}</p>
            <input value={val} onChange={(e) => setVal(e.target.value)} placeholder={placeholder}
              className="w-full mt-4 h-9 px-3 rounded-[10px] bg-[#0F0F11] border border-zinc-800 text-[13px] placeholder:text-zinc-600 focus:outline-none focus:border-[rgba(190,18,60,0.4)] focus:shadow-[0_0_0_3px_rgba(190,18,60,0.10)] transition" autoFocus />
            <div className="flex gap-2 mt-4 justify-end">
              <button onClick={onCancel} className="h-8 px-4 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[13px] font-medium">Cancel</button>
              <button onClick={() => onConfirm(val)} className="h-8 px-4 rounded-[9px] bg-[#BE123C] hover:bg-[#9F1239] text-white text-[13px] font-[600]">Confirm</button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
