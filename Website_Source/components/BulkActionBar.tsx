"use client";
import { motion, AnimatePresence } from "framer-motion";
import { Loader2 } from "lucide-react";

export type BulkAction = {
  label: string;
  icon?: React.ReactNode;
  variant?: "danger" | "default" | "warning";
  onClick: () => void;
  loading?: boolean;
  disabled?: boolean;
};

export function BulkActionBar({
  selectedCount,
  onClear,
  actions,
}: {
  selectedCount: number;
  onClear: () => void;
  actions: BulkAction[];
}) {
  if (selectedCount === 0) return null;
  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: -6 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -6 }}
        className="flex flex-wrap items-center gap-2 p-3 rounded-[12px] bg-[#18181B] border border-white/[0.06] shadow-[0_4px_16px_rgba(0,0,0,0.4)]"
      >
        <span className="text-xs font-medium text-zinc-300 px-2">{selectedCount} selected</span>
        <div className="w-px h-4 bg-white/[0.06]" />
        {actions.map((a, i) => (
          <button
            key={i}
            onClick={a.onClick}
            disabled={a.disabled || a.loading}
            className={`h-7 px-3 rounded-full border text-xs font-medium flex items-center gap-1.5 disabled:opacity-50 ${
              a.variant === "danger"
                ? "bg-red-500/10 hover:bg-red-500/15 border-red-500/15 text-red-300"
                : a.variant === "warning"
                ? "bg-amber-500/10 hover:bg-amber-500/15 border-amber-500/15 text-amber-300"
                : "bg-white/[0.04] hover:bg-white/[0.06] border-white/[0.06] text-zinc-300"
            }`}
          >
            {a.loading ? <Loader2 size={12} className="animate-spin" /> : a.icon}
            {a.label}
          </button>
        ))}
        <button onClick={onClear} className="ml-auto text-xs text-zinc-500 hover:text-zinc-300 px-2">
          Clear
        </button>
      </motion.div>
    </AnimatePresence>
  );
}
