import Link from "next/link";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col bg-[#09090B] relative overflow-hidden selection:bg-brand/30" style={{ fontFamily: "var(--font-geist-sans), system-ui, sans-serif" }}>
      {/* Premium dark workspace — subtle, no blue, no neon */}
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute inset-0 bg-[#09090B]" />
        {/* very subtle crimson wash — strategic accent only */}
        <div className="absolute -top-24 left-1/2 -translate-x-1/2 w-[720px] h-[420px] rounded-full bg-[#BE123C]/[0.04] blur-[80px]" />
        <div className="absolute top-[40%] right-[-8%] w-[480px] h-[480px] rounded-full bg-[#BE123C]/[0.03] blur-[90px]" />
        {/* barely-there grid */}
        <div className="absolute inset-0 opacity-[0.015]" style={{ backgroundImage: `linear-gradient(rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.06) 1px, transparent 1px)`, backgroundSize: "28px 28px" }} />
      </div>

      {/* Header — minimal, tight */}
      <header className="relative z-10 w-full max-w-[1120px] mx-auto px-6 h-[56px] flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5">
          <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
          <span className="text-[13.5px] font-[650] tracking-[-0.02em] text-zinc-100">ELLEN AUTH</span>
          <span className="hidden sm:inline text-[10.5px] font-medium tracking-[0.08em] uppercase text-zinc-500 ml-1">Project Raff</span>
        </Link>
        <Link href="/" className="text-[12.5px] font-[450] text-zinc-500 hover:text-zinc-200 transition flex items-center gap-1.5">
          <span className="group-hover:-translate-x-0.5 transition-transform">←</span> Back to home
        </Link>
      </header>

      {/* Centered card area */}
      <div className="relative z-10 flex-1 flex flex-col items-center justify-center p-6 pt-2 pb-10">
        <Link href="/" className="flex flex-col items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-[12px] bg-[#BE123C] flex items-center justify-center shadow-sm">
            <span className="text-white font-bold text-[16px] tracking-tighter">◈</span>
          </div>
          <div className="text-center">
            <div className="text-[14px] font-[650] tracking-[-0.02em] text-zinc-100 leading-none">ELLEN AUTH</div>
            <div className="text-[10.5px] tracking-[0.12em] uppercase font-medium text-zinc-500 mt-1">Project Raff • Secure</div>
          </div>
        </Link>

        <div className="w-full max-w-[440px]">{children}</div>

        <p className="text-center text-[11px] tracking-wide text-zinc-600 mt-6">
          Protected by RAFF AUTH • <a href="https://dsc.gg/rafff" className="hover:text-zinc-400 transition">Support</a> • <span className="font-mono">Crimson #BE123C</span>
        </p>
        <p className="text-center text-[10px] tracking-wide text-zinc-700 mt-2">© 2026 - EllenAuth LLC. All Rights Reserved.</p>
      </div>
    </div>
  );
}
