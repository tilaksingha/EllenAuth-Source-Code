"use client";

// Minimal premium indicator — no theme switching (Crimson/AMOLED locked)
export function ThemeSwitcher({ compact }: { compact?: boolean }) {
  return (
    <div className={`inline-flex items-center gap-2 rounded-full bg-[#131316] border border-zinc-800 ${compact ? "h-7 px-2.5" : "h-7 px-3"}`}>
      <span className="w-2 h-2 rounded-full bg-[#BE123C] shadow-[0_0_8px_rgba(190,18,60,0.5)]" />
      <span className={`text-[11px] font-medium tracking-wide ${compact ? "text-zinc-400" : "text-zinc-400"}`}>
        {compact ? "Crimson" : "Crimson • AMOLED"}
      </span>
    </div>
  );
}
