"use client";
import { Shield, Sparkles } from "lucide-react";

// Crimson + AMOLED only — aesthetic indicator, no switching
export function ThemeSwitcher({ compact }: { compact?: boolean }) {
  return (
    <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full glass border border-white/10 text-xs font-medium backdrop-blur-xl ${compact ? "px-2.5 py-1" : ""}`}>
      <span className="w-2.5 h-2.5 rounded-full bg-[#BE123C] shadow-[0_0_10px_rgba(190,18,60,0.6)] ring-1 ring-white/10" />
      {!compact && (
        <span className="hidden sm:inline-flex items-center gap-1.5 text-white/80 tracking-wide">
          <Shield size={11} className="text-[#FB7185]" /> Crimson
          <span className="text-white/25">•</span> AMOLED
          <Sparkles size={10} className="text-[#FDA4AF] opacity-60" />
        </span>
      )}
      {compact && <span className="text-[11px] text-white/60">Crimson</span>}
    </div>
  );
}
