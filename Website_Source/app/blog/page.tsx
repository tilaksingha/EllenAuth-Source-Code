import Link from "next/link";

export const metadata = { title: "Engineering Blog — ELLEN AUTH", description: "Deep dives on securing binaries, high-throughput licensing on MongoDB & FastAPI, and zero-trust auth." };

const posts = [
  {
    slug: "securing-csharp-cpp-binaries-2026",
    title: "Securing C# & C++ Binaries in 2026: Beyond Basic HWID Locking",
    excerpt: "Why HWID alone fails, how SID binding + server-side authority + obfuscation + integrity hashes stops DLL injection and memory dumping — with real SDK snippets.",
    date: "2026-09-10",
    read: "9 min",
    tags: ["Security", "C#", "C++", "HWID"],
    cover: "from-red-500/20 to-orange-500/20",
  },
  {
    slug: "high-throughput-licensing-mongodb-fastapi",
    title: "Architecting High-Throughput Licensing Infrastructure on MongoDB 7 & FastAPI",
    excerpt: "How we sharded MongoDB 7, indexed ownerid/app/key, used Motor async, and hit 23ms p95 at 10k validations/day — plus pagination & rate limits.",
    date: "2026-08-28",
    read: "11 min",
    tags: ["MongoDB", "FastAPI", "Architecture"],
    cover: "from-violet-500/20 to-indigo-500/20",
  },
  {
    slug: "zero-trust-passkeys-totp-hwid",
    title: "Zero-Trust Client Authentication: Passkeys, TOTP, and Hardware Identity in Modern App Distribution",
    excerpt: "Combining WebAuthn, RFC 6238 TOTP (with backup codes), security words, and SID-bound sessions for phishing-resistant licensing.",
    date: "2026-08-15",
    read: "10 min",
    tags: ["Zero-Trust", "Passkeys", "TOTP"],
    cover: "from-emerald-500/20 to-teal-500/20",
  },
];

export default function BlogIndex() {
  return (
    <main className="min-h-screen bg-[#09090B] text-zinc-100">
      <nav className="sticky top-0 z-50 bg-[#09090B]/80 backdrop-blur-xl border-b border-zinc-800/80">
        <div className="max-w-[1120px] mx-auto px-6 h-[56px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white">◈</span>
            <span className="text-[13.5px] font-[650] tracking-[-0.02em]">ELLEN AUTH</span>
            <span className="hidden sm:inline text-[10.5px] font-medium tracking-[0.06em] uppercase px-2 py-1 rounded-full bg-zinc-900 border border-zinc-800 text-zinc-500">by Project Raff</span>
          </Link>
          <Link href="/" className="text-[13px] text-zinc-500 hover:text-zinc-200">← Back to home</Link>
        </div>
      </nav>

      <div className="max-w-[1120px] mx-auto px-6 py-10">
        <div className="inline-flex items-center gap-2 h-7 px-3 rounded-full bg-white/[0.06] border border-white/[0.08] text-xs">📝 Engineering Blog • 3 posts • 2026</div>
        <h1 className="text-[32px] font-bold tracking-tight mt-4">Engineering Blog</h1>
        <p className="text-sm text-zinc-500 mt-2 max-w-[640px] leading-relaxed">No marketing fluff — just real architecture, security, and scale lessons from building ELLEN AUTH on MongoDB 7, FastAPI, and Discord-native infra.</p>

        <div className="grid md:grid-cols-3 gap-4 mt-8">
          {posts.map((p) => (
            <Link key={p.slug} href={`/blog/${p.slug}`} className="group rounded-[16px] bg-[#111113] border border-white/[0.06] overflow-hidden hover:border-white/[0.10] transition">
              <div className={`h-28 bg-gradient-to-br ${p.cover} relative overflow-hidden`}>
                <div className="absolute inset-0 bg-gradient-to-t from-[#111113] to-transparent" />
                <div className="absolute bottom-3 left-4 flex gap-1.5 flex-wrap">
                  {p.tags.map((t) => (
                    <span key={t} className="text-[11px] px-2 py-0.5 rounded-full bg-white/10 backdrop-blur border border-white/10">{t}</span>
                  ))}
                </div>
              </div>
              <div className="p-4">
                <div className="text-[11px] text-zinc-500">{p.date} • {p.read} • by Project Raff</div>
                <div className="text-[15px] font-semibold leading-tight mt-1 group-hover:text-white transition">{p.title}</div>
                <div className="text-[13px] leading-5 text-zinc-500 mt-2 line-clamp-3">{p.excerpt}</div>
                <div className="text-xs text-[#BE123C] mt-3 font-medium group-hover:gap-1.5 flex items-center gap-1">Read post <span>→</span></div>
              </div>
            </Link>
          ))}
        </div>

        <div className="mt-8 rounded-[14px] bg-[#111113] border border-zinc-800 p-6 text-sm text-zinc-500">
          <div className="font-semibold text-zinc-200">Why we blog</div>
          <p className="mt-1 leading-relaxed">We ship in public. Each post includes SDK snippets, threat analysis, and benchmarks you can reproduce. No gated content — everything is open, so you can judge the infra before you commit.</p>
          <div className="mt-3 flex gap-2">
            <a href="https://github.com/tilaksingha/RAFF_AUTH" className="px-3 py-1.5 rounded-lg bg-white text-zinc-900 text-xs font-semibold">GitHub →</a>
            <Link href="/docs" className="px-3 py-1.5 rounded-lg bg-white/[0.06] border border-white/[0.06] text-xs">Docs</Link>
            <Link href="/threats" className="px-3 py-1.5 rounded-lg bg-white/[0.06] border border-white/[0.06] text-xs">Threat Model</Link>
          </div>
        </div>
      </div>

      <footer className="border-t border-zinc-800 mt-8">
        <div className="max-w-[1120px] mx-auto px-6 py-6 text-xs text-zinc-600">© 2026 - EllenAuth LLC. All Rights Reserved.</div>
        <div className="max-w-[1120px] mx-auto px-6 pb-6 text-xs text-zinc-700">Engineering Blog • 3 deep dives • ELLEN AUTH</div>
      </footer>
    </main>
  );
}
