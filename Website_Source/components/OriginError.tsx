"use client";
import { useEffect, useState } from "react";

// Stunning Origin/CDN Error — ELLEN AUTH
// Matches KeyAuth screenshot: black bg, centered logo, red "A CDN error has occurred.",
// grey box with Ray ID / IP / Error ref / Cloudflare location, Discord button.
// Shown when API is down / not returning connection.
export function OriginError({
  rayId,
  ip,
  errorCode = "521",
  location = "Marseille",
  onRetry,
}: {
  rayId?: string;
  ip?: string;
  errorCode?: string;
  location?: string;
  onRetry?: () => void;
}) {
  const [rid, setRid] = useState(rayId || "");
  const [clientIp, setClientIp] = useState(ip || "");
  const [loc, setLoc] = useState(location);

  useEffect(() => {
    if (!rid) {
      // Generate Ray ID similar to Cloudflare: 16 hex chars
      const gen = () =>
        Array.from({ length: 16 }, () =>
          Math.floor(Math.random() * 16).toString(16)
        ).join("");
      setRid(gen());
    }
    if (!clientIp) {
      fetch("https://api.ipify.org?format=json")
        .then((r) => r.json())
        .then((d) => setClientIp(d.ip))
        .catch(() => setClientIp("—"));
    }
    // Try to guess location from timezone
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      if (tz && !location) setLoc(tz.split("/").pop() || "Marseille");
    } catch {}
  }, [rid, clientIp, location]);

  return (
    <div className="min-h-[100vh] bg-black flex flex-col items-center justify-center px-6 py-16 text-center selection:bg-brand/30">
      {/* Logo */}
      <div className="mb-10">
        <h1 className="text-4xl md:text-5xl font-black tracking-tight text-white" style={{ fontFamily: "var(--font-space), var(--font-outfit), sans-serif", letterSpacing: "-0.03em" }}>
          <span className="inline-flex items-center gap-2">
            <span className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center text-lg shadow-lg shadow-brand/20">◈</span>
            ELLEN AUTH
          </span>
        </h1>
        {/* subtle crimson glow under logo */}
        <div className="mx-auto mt-3 h-px w-32 bg-gradient-to-r from-transparent via-brand/30 to-transparent" />
      </div>

      {/* Red heading */}
      <p className="text-[#e11d48] font-semibold text-sm md:text-[15px] tracking-wide">
        A CDN error has occurred.
      </p>

      {/* Grey box */}
      <div className="mt-4 w-full max-w-[560px] rounded-lg bg-[#0e0e0e] border border-white/[0.06] px-6 py-5 shadow-[0_16px_48px_rgba(0,0,0,0.6)]">
        <p className="text-[13px] font-semibold text-white/90">
          Web server is down
        </p>
        <p className="text-[11px] leading-relaxed text-white/60 mt-1">
          The web server is not returning a connection. As a result, the web page is not displaying.
        </p>

        <div className="mt-4 space-y-1 text-[11px] leading-relaxed">
          <p className="text-white/80">
            Ray ID: <span className="font-mono text-white/60">{rid || "—"}</span>
          </p>
          <p className="text-white/80">
            Your IP address: <span className="font-mono text-white/60">{clientIp || "—"}</span>
          </p>
          <p className="text-white/80">
            Error reference number: <span className="font-mono text-white/60">{errorCode}</span>
          </p>
          <p className="text-white/80">
            Cloudflare Location: <span className="text-white/60">{loc}</span>
          </p>
        </div>

        <div className="mt-3 text-[11px] text-white/30">
          API: <span className="font-mono">{typeof window !== "undefined" ? window.location.host : "api.ellen-auth.local"}</span> • ELLEN AUTH • Project Raff
        </div>
      </div>

      {/* Discord button + Retry */}
      <div className="mt-6 flex flex-col sm:flex-row items-center gap-3">
        <a
          href="https://discord.gg/raff"
          target="_blank"
          rel="noopener noreferrer"
          className="px-7 py-2.5 rounded-md bg-[#1a1a1a] hover:bg-[#232323] border border-white/10 text-white text-sm font-medium transition shadow-md min-w-[120px] text-center"
        >
          Discord
        </a>
        {onRetry && (
          <button
            onClick={onRetry}
            className="px-7 py-2.5 rounded-md bg-brand hover:bg-brand-dark text-white text-sm font-medium transition shadow-lg shadow-brand/20 min-w-[120px]"
          >
            Retry
          </button>
        )}
      </div>

      <p className="mt-8 text-[11px] text-white/20">
        If this persists, check <span className="text-white/40">Pterodactyl → API logs</span> or contact support on Discord.
      </p>
    </div>
  );
}

// Full-page variant for standalone route
export default function OriginErrorPage() {
  return (
    <div className="bg-black min-h-screen">
      <OriginError />
      <div className="fixed bottom-4 left-1/2 -translate-x-1/2 text-[11px] text-white/20">
        ELLEN AUTH • Origin Error • 521
      </div>
    </div>
  );
}
