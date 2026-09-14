import Link from "next/link";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col bg-[#050508] relative overflow-hidden selection:bg-brand/30" style={{ fontFamily: "var(--font-outfit), system-ui, sans-serif" }}>
      {/* AMOLED base with KeyAuth-style radial glows — crimson + subtle blue */}
      <div className="pointer-events-none absolute inset-0">
        {/* main amoled */}
        <div className="absolute inset-0 bg-[#050508]" />
        {/* blue glow centered top like KeyAuth sample */}
        <div className="absolute -top-[30%] left-1/2 -translate-x-1/2 w-[900px] h-[600px] rounded-full bg-[#0a1a3a]/40 blur-[120px]" />
        <div className="absolute top-[5%] left-1/2 -translate-x-1/2 w-[700px] h-[400px] rounded-full bg-[#1e3a8a]/12 blur-[100px]" />
        {/* crimson accent glows */}
        <div className="absolute -top-28 -left-28 w-[520px] h-[520px] rounded-full bg-brand/10 blur-[110px]" />
        <div className="absolute -bottom-28 -right-28 w-[500px] h-[500px] rounded-full bg-brand-neon/7 blur-[110px]" />
        {/* subtle grid */}
        <div className="absolute inset-0 opacity-[0.03]" style={{ backgroundImage: `linear-gradient(rgba(255,255,255,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.08) 1px, transparent 1px)`, backgroundSize: "32px 32px" }} />
        {/* vignette */}
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-black/40" />
      </div>

      {/* Header — minimal, back link */}
      <header className="relative z-10 w-full max-w-6xl mx-auto px-6 py-5 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5 font-bold text-[15px] tracking-tight">
          <span className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand to-[#7f0f28] flex items-center justify-center text-sm shadow-lg shadow-brand/25 ring-1 ring-white/10">◈</span>
          <span className="tracking-[-0.02em]">ELLEN AUTH</span>
          <span className="hidden sm:inline text-[10px] font-medium tracking-[0.14em] text-white/30 ml-1 uppercase">Project Raff</span>
        </Link>
        <Link href="/" className="text-xs text-white/45 hover:text-white transition flex items-center gap-1.5 group">
          <span className="group-hover:-translate-x-0.5 transition-transform">←</span> Back to home
        </Link>
      </header>

      {/* Centered card area — KeyAuth style: logo centered above card */}
      <div className="relative z-10 flex-1 flex flex-col items-center justify-center p-6 pt-2 pb-10">
        {/* Logo centered like KeyAuth sample */}
        <Link href="/" className="flex flex-col items-center gap-3 mb-6 group">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-brand via-[#BE123C] to-[#7f0f28] flex items-center justify-center shadow-xl shadow-brand/20 ring-1 ring-white/15 group-hover:shadow-brand/30 transition">
            <span className="text-white font-black text-[18px] tracking-tighter">◈</span>
          </div>
          <div className="text-center">
            <div className="font-black tracking-[-0.04em] text-[17px] leading-none">ELLEN AUTH</div>
            <div className="text-[10px] tracking-[0.18em] text-white/30 uppercase mt-1">Project Raff • Secure</div>
          </div>
        </Link>

        <div className="w-full max-w-[440px]">{children}</div>

        <p className="text-center text-[11px] text-white/20 mt-6 tracking-wide">
          Protected by RAFF AUTH • <a href="https://discord.gg/raff" className="hover:text-white/50 transition">Support</a> • <span className="opacity-60">AMOLED • Crimson #BE123C</span>
        </p>
      </div>
    </div>
  );
}
