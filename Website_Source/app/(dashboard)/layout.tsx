"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, AppWindow, Key, Users, Layers, Settings, LogOut, Menu, X, Shield, ExternalLink, Sliders, Ban, Activity, Crown, BookOpen, Loader2 } from "lucide-react";
import { useState, useEffect } from "react";
import { ThemeSwitcher } from "../../components/ThemeSwitcher";
import { OriginError } from "../../components/OriginError";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [user, setUser] = useState<{email:string, ownerid:string}|null>(null);
  const [isAdmin, setIsAdmin] = useState(false);
  const [apiLive, setApiLive] = useState<boolean | null>(null as boolean | null);

  useEffect(()=>{
    try{
      const email = localStorage.getItem("raff_email") || "";
      const ownerid = localStorage.getItem("raff_ownerid") || "";
      if(email||ownerid) setUser({email, ownerid});
    }catch{}
    // check admin visible
    try{
      const token = typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
      if(token){
        fetch(`/api/web/admin/check`, {headers:{Authorization:`Bearer ${token}`}}).then(r=>r.json()).then(d=>{
          if(d.is_admin) setIsAdmin(true);
        }).catch(()=>{});
      }
    }catch{}
    // API health — gate: check FIRST before showing dashboard; if live → dashboard, else → full error page
    // Only network failure (null) or 521/522/523/502/503/504 means down; 401/404/500 do NOT mean down
    let cancelled = false;
    async function checkHealth(){
      try{
        const ctrl = new AbortController();
        const t = setTimeout(()=> ctrl.abort(), 6000);
        const res = await fetch(`/api/health`, {method:"GET", signal: ctrl.signal as any, cache: "no-store"} as any).catch(()=> null);
        clearTimeout(t);
        if(cancelled) return;
        if(!res) {
          setApiLive(false);
          return;
        }
        if([521,522,523,502,503,504].includes(res.status)) {
          setApiLive(false);
          return;
        }
        // Any other status (200, 401, 404, even 500) means API process is up — not origin error
        setApiLive(true);
      }catch{
        if(!cancelled) setApiLive(false);
      }
    }
    checkHealth();
    const id = setInterval(checkHealth, 30000);
    return ()=>{ cancelled=true; clearInterval(id); };
  },[]);

  const navBase = [
    { href: "/dashboard", label: "Overview", icon: LayoutDashboard, desc:"Stats & quick start" },
    { href: "/dashboard/apps", label: "Apps", icon: AppWindow, desc:"Your applications" },
    { href: "/dashboard/subs", label: "Subscriptions", icon: Layers, desc:"Shared across apps" },
    { href: "/dashboard/keys", label: "Keys", icon: Key, desc:"RAFF-XXXX licenses" },
    { href: "/dashboard/users", label: "Users", icon: Users, desc:"Username logins" },
    { href: "/dashboard/vars", label: "Vars", icon: Settings, desc:"Global & per-user" },
    { href: "/dashboard/blacklist", label: "Blacklist", icon: Ban, desc:"HWID & IP blocks" },
    { href: "/dashboard/sessions", label: "Sessions", icon: Activity, desc:"Active & stats" },
    { href: "/docs", label: "Documentation", icon: BookOpen, desc:"EllenAuth guides & API" },
    { href: "/dashboard/settings", label: "Settings", icon: Sliders, desc:"Account & Discord" },
  ];
  const nav = isAdmin ? [...navBase, { href: "/dashboard/admin", label: "Admin Panel", icon: Crown, desc:"Owner / Admin only" }] : navBase;

  const isActive = (href:string) => pathname===href || (href!=="/dashboard" && pathname?.startsWith(href));

  // Gate: while checking health (null), show stunning loader — not dashboard yet.
  // If live → dashboard opens; if down → full error page only (no chrome) — matches KeyAuth screenshot.
  if (apiLive === null) {
    return (
      <div className="min-h-screen bg-black flex flex-col items-center justify-center px-6 text-center">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center shadow-lg shadow-brand/20 animate-pulse">◈</div>
        <p className="mt-4 text-sm font-semibold text-white/80 flex items-center gap-2">
          <Loader2 size={14} className="animate-spin text-brand" /> Checking API health…
        </p>
        <p className="mt-1 text-[11px] text-white/30">ELLEN AUTH • Project Raff • Verifying origin</p>
      </div>
    );
  }
  // When API is down / origin error (521), show ONLY the full-page error — no sidebar, top bar, or dashboard chrome.
  // Matches KeyAuth screenshot: full black page with centered logo + red "A CDN error has occurred." + grey box.
  // @ts-ignore — apiLive is boolean|null, check for false (down)
  if ((apiLive as any) === false) {
    return (
      <div className="min-h-screen bg-black">
        <OriginError onRetry={() => window.location.reload()} />
      </div>
    );
  }

  const SidebarContent = () => (
    <>
      <div className="p-6">
        <Link href="/" className="flex items-center gap-2.5 font-bold text-[15px]">
          <span className="w-8 h-8 rounded-xl bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center text-sm shadow-md shadow-brand/20">◈</span>
          ELLEN AUTH
        </Link>
        <p className="text-[11px] text-[var(--text)]/50 mt-1">Project Raff • Dashboard</p>
      </div>

      <nav className="flex-1 px-3 space-y-1 overflow-y-auto">
        {nav.map(n=> (
          <Link key={n.href} href={n.href} onClick={()=>setMobileOpen(false)} className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition group ${isActive(n.href) ? "bg-[var(--glass)] text-[var(--text)] border border-[var(--border)] shadow-sm" : "text-[var(--text)]/60 hover:bg-[var(--glass)] hover:text-[var(--text)] border border-transparent"}`}>
            <span className={`w-8 h-8 rounded-lg flex items-center justify-center transition ${isActive(n.href) ? "bg-brand text-white" : "bg-[var(--glass)] group-hover:bg-[var(--bg-soft)]"}`}>
              <n.icon size={16}/>
            </span>
            <span className="flex-1">
              <span className="block font-medium leading-none">{n.label}</span>
              <span className="block text-[11px] opacity-60 leading-none mt-1">{n.desc}</span>
            </span>
          </Link>
        ))}
      </nav>

      <div className="p-3 space-y-3">
        {user && (
          <div className="p-3 rounded-xl bg-[var(--glass)] border border-[var(--border)]">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand to-brand-neon flex items-center justify-center text-xs font-bold text-white">{(user.email[0]||"U").toUpperCase()}</div>
              <div className="min-w-0 flex-1">
                <div className="text-xs font-medium truncate">{user.email || "User"}</div>
                <div className="text-[11px] font-mono text-[var(--text)]/40 truncate">{user.ownerid || "—"}</div>
              </div>
            </div>
            <div className="mt-2 flex gap-1.5">
              <a href="https://discord.gg/raff" target="_blank" className="flex-1 py-1.5 rounded-lg bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-[11px] text-center transition flex items-center justify-center gap-1"><ExternalLink size={10}/> Support</a>
              <button onClick={()=>{ localStorage.clear(); window.location.href="/signin"; }} className="flex-1 py-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-300 text-[11px] flex items-center justify-center gap-1"><LogOut size={10}/> Sign out</button>
            </div>
          </div>
        )}
        <div className="px-2 text-[11px] text-[var(--text)]/30 text-center">
          © 2026 Project Raff<br/>MongoDB 7 • Sharded
        </div>
      </div>
    </>
  );

  return (
    <div className="min-h-screen flex bg-[var(--bg)] text-[var(--text)]">
      {/* Desktop sidebar */}
      <aside className="w-[280px] glass border-r border-[var(--border)] hidden md:flex flex-col sticky top-0 h-screen">
        <SidebarContent />
      </aside>

      {/* Mobile overlay */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 md:hidden">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={()=>setMobileOpen(false)} />
          <aside className="absolute left-0 top-0 bottom-0 w-[300px] glass-strong border-r border-white/10 flex flex-col">
            <div className="p-4 flex items-center justify-between border-b border-white/5">
              <span className="font-bold flex items-center gap-2"><span className="w-7 h-7 rounded bg-brand flex items-center justify-center">◈</span> ELLEN AUTH</span>
              <button onClick={()=>setMobileOpen(false)} className="p-2 rounded-xl hover:bg-white/5"><X size={16}/></button>
            </div>
            <div className="flex-1 overflow-auto">
              <SidebarContent />
            </div>
          </aside>
        </div>
      )}

      <div className="flex-1 min-w-0 flex flex-col">
        {/* Top bar */}
        <header className="sticky top-0 z-30 glass border-b border-[var(--border)] px-4 md:px-8 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button onClick={()=>setMobileOpen(true)} className="md:hidden p-2 rounded-xl bg-white/5 hover:bg-white/10"><Menu size={16}/></button>
            <div className="hidden md:flex items-center gap-2 text-xs text-white/40">
              <Shield size={12} className="text-brand" />
              <span>Dashboard</span>
              <span className="text-white/20">/</span>
              <span className="text-white/80 capitalize">{pathname?.split("/").pop() || "overview"}</span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <ThemeSwitcher />
            <a href="https://github.com/tilaksingha/RAFF_AUTH" target="_blank" className="hidden lg:flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 text-xs transition">GitHub</a>
            <div className="w-px h-6 bg-white/10 hidden sm:block" />
            {apiLive === false ? (
              <span className="text-[11px] px-2.5 py-1 rounded-full bg-red-500/10 border border-red-500/20 text-red-300 hidden sm:inline-flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse" /> API down • 521</span>
            ) : apiLive === true ? (
              <span className="text-[11px] px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 hidden sm:inline-flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" /> API live</span>
            ) : (
              <span className="text-[11px] px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-white/40 hidden sm:inline-flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-white/20 animate-pulse" /> Checking…</span>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 md:p-8 overflow-auto bg-gradient-to-b from-transparent to-black/20">
          {children}
        </main>
      </div>
    </div>
  );
}
