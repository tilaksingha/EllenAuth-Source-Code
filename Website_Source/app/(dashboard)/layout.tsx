"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, AppWindow, Key, Users, Layers, Settings, LogOut, Menu, X, Shield, ExternalLink, Sliders, Ban, Activity, Crown, BookOpen, Loader2, FileText, Lock } from "lucide-react";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ThemeSwitcher } from "../../components/ThemeSwitcher";
import { OriginError } from "../../components/OriginError";

// MotionLink wrapper for sidebar hover animation (required: whileHover not just CSS)
const MotionLink: any = (motion as any)(Link);

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [user, setUser] = useState<{email:string, ownerid:string}|null>(null);
  const [isAdmin, setIsAdmin] = useState(false);
  const [isOwner, setIsOwner] = useState(false);
  const [isPremium, setIsPremium] = useState(false);
  const [apiLive, setApiLive] = useState<boolean | null>(null as boolean | null);

  useEffect(()=>{
    try{
      const email = localStorage.getItem("raff_email") || "";
      const ownerid = localStorage.getItem("raff_ownerid") || "";
      if(email||ownerid) setUser({email, ownerid});
    }catch{}
    try{
      const token = typeof window!=="undefined" ? localStorage.getItem("raff_token") : null;
      if(token){
        fetch(`/api/web/admin/check`, {headers:{Authorization:`Bearer ${token}`}}).then(r=>r.json()).then(d=>{
          if(d.is_admin) setIsAdmin(true);
        }).catch(()=>{});
        fetch(`/api/owner/check`, {headers:{Authorization:`Bearer ${token}`}}).then(r=>r.json()).then(d=>{
          if(d.is_owner) { setIsOwner(true); setIsPremium(true); }
        }).catch(()=>{});
        fetch(`/api/web/me`, {headers:{Authorization:`Bearer ${token}`}}).then(r=>r.json()).then(d=>{
          if(d.premium) setIsPremium(true);
          // owners are implicitly premium for gating purposes
          if(d.premium || isOwner) setIsPremium(true);
        }).catch(()=>{});
      }
    }catch{}
    let cancelled = false;
    async function checkHealth(){
      try{
        const ctrl = new AbortController();
        const t = setTimeout(()=> ctrl.abort(), 6000);
        const res = await fetch(`/api/health`, {method:"GET", signal: ctrl.signal as any, cache: "no-store"} as any).catch(()=> null);
        clearTimeout(t);
        if(cancelled) return;
        if(!res) { setApiLive(false); return; }
        if([521,522,523,502,503,504].includes(res.status)) { setApiLive(false); return; }
        setApiLive(true);
      }catch{
        if(!cancelled) setApiLive(false);
      }
    }
    checkHealth();
    const id = setInterval(checkHealth, 30000);
    return ()=>{ cancelled=true; clearInterval(id); };
  },[]);

  const navMain = [
    { href: "/dashboard", label: "Overview", icon: LayoutDashboard, desc:"Stats & quick start" },
    { href: "/dashboard/apps", label: "Apps", icon: AppWindow, desc:"Your applications" },
    { href: "/dashboard/subs", label: "Subscriptions", icon: Layers, desc:"Shared across apps" },
    { href: "/dashboard/keys", label: "Keys", icon: Key, desc:"RAFF-XXXX licenses" },
    { href: "/dashboard/users", label: "Users", icon: Users, desc:"Username logins" },
    { href: "/dashboard/vars", label: "Variables", icon: Settings, desc:"Global & per-user", premiumOnly: true },
    { href: "/dashboard/blacklist", label: "Blacklist", icon: Ban, desc:"HWID & IP blocks" },
    { href: "/dashboard/sessions", label: "Sessions", icon: Activity, desc:"Active & stats" },
  ];
  const navSecondary = [
    { href: "/docs", label: "Documentation", icon: BookOpen, desc:"Guides & API reference" },
    { href: "/terms", label: "Terms of Service", icon: FileText, desc:"Legal • Updated Sep 2026" },
    { href: "/privacy", label: "Privacy Policy", icon: Lock, desc:"Data & retention" },
    { href: "/dashboard/settings", label: "Settings", icon: Sliders, desc:"Account & Discord" },
  ];
  const navOwner = isOwner ? [{ href: "/dashboard/owner", label: "Owner Panel", icon: Crown, desc:"Platform-wide oversight" }] : [];
  const navAdmin = isAdmin ? [{ href: "/dashboard/admin", label: "Admin Panel", icon: Crown, desc:"Owner / Admin only" }] : [];

  const isActive = (href:string) => pathname===href || (href!=="/dashboard" && pathname?.startsWith(href));

  if (apiLive === null) {
    return (
      <div className="min-h-screen bg-[#09090B] flex flex-col items-center justify-center px-6 text-center">
        <motion.div initial={{scale:0.92, opacity:0}} animate={{scale:1, opacity:1}} transition={{duration:0.35, ease:[0.16,1,0.3,1]}} className="w-9 h-9 rounded-[10px] bg-[#BE123C] flex items-center justify-center shadow-[0_0_20px_rgba(220,38,38,0.2)]">◈</motion.div>
        <p className="mt-4 text-[13px] font-medium text-zinc-300 flex items-center gap-2 tracking-tight">
          <Loader2 size={14} className="animate-spin text-[#BE123C]" /> Checking API health
        </p>
        <p className="mt-1.5 text-[11px] text-zinc-500 font-mono tracking-wide">ELLEN AUTH • verifying origin</p>
      </div>
    );
  }
  if ((apiLive as any) === false) {
    return (
      <div className="min-h-screen bg-[#09090B]">
        <OriginError onRetry={() => window.location.reload()} />
      </div>
    );
  }

  const SidebarContent = () => (
    <>
      {/* Brand */}
      <div className="h-[62px] px-5 flex items-center gap-3 border-b border-white/[0.06] shrink-0">
        <div className="w-8 h-8 rounded-[9px] bg-[#BE123C] flex items-center justify-center text-[13px] font-bold text-white shadow-[0_0_16px_rgba(220,38,38,0.18)] shrink-0">◈</div>
        <div className="min-w-0">
          <div className="text-[13.5px] font-semibold tracking-[-0.02em] leading-none text-zinc-100 font-display">ELLEN AUTH</div>
          <div className="text-[10.5px] tracking-[0.08em] uppercase font-medium text-zinc-500 leading-none mt-1">Project Raff</div>
        </div>
      </div>

      {/* Nav */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden py-4 scroll-thin">
        <nav className="px-3 space-y-6">
          {/* Owner Panel — highest authority (Spec 3) */}
          {navOwner.length > 0 && (
            <div>
              <div className="px-2.5 mb-2 text-[10.5px] font-medium tracking-[0.08em] uppercase text-amber-500 flex items-center gap-1">★ Owner Access</div>
              <div className="space-y-1">
                {navOwner.map(n=>{
                  const active = isActive(n.href);
                  return (
                    <MotionLink key={n.href} href={n.href} onClick={()=>setMobileOpen(false)}
                      whileHover={!active ? { backgroundColor: "rgba(251,191,36,0.06)", borderColor: "rgba(251,191,36,0.15)", x: 1 } : undefined}
                      whileTap={{ scale: 0.98 }}
                      transition={{ duration: 0.15, ease: "easeOut" }}
                      className={`group flex items-center gap-3 px-2.5 py-2.5 rounded-[10px] border text-[13px] tracking-[-0.01em]
                      ${active
                        ? "bg-amber-500/10 text-amber-100 border-amber-500/20 shadow-[0_0_0_1px_rgba(251,191,36,0.1),0_4px_12px_rgba(0,0,0,0.3)]"
                        : "text-amber-300/80 border-amber-500/10 bg-amber-500/[0.04]"}`}>
                      <span className={`w-7 h-7 rounded-[8px] flex items-center justify-center shrink-0 border transition-all
                        ${active
                          ? "bg-amber-500/20 border-amber-500/30 text-amber-300 shadow-[0_0_16px_rgba(251,191,36,0.3)]"
                          : "bg-amber-500/10 border-amber-500/20 text-amber-400 group-hover:bg-amber-500/15"}`}>
                        <n.icon size={14} strokeWidth={active ? 2 : 1.75}/>
                      </span>
                      <span className="flex-1 min-w-0">
                        <span className={`block leading-none ${active ? "font-[600] text-amber-50" : "font-[600] text-amber-200"}`}>{n.label}</span>
                        <span className="block text-[11px] leading-none mt-1 font-normal tracking-wide truncate text-amber-500/70">{n.desc}</span>
                      </span>
                      <span className="text-[11px] px-1.5 py-0.5 rounded bg-amber-500/15 border border-amber-500/20 text-amber-300 font-mono">OWNER</span>
                    </MotionLink>
                  );
                })}
              </div>
              <div className="mx-2 mt-3 h-px bg-amber-500/10" />
            </div>
          )}
          {/* Workspace group */}
          <div>
            <div className="px-2.5 mb-2 text-[10.5px] font-medium tracking-[0.08em] uppercase text-zinc-500">Workspace</div>
            <div className="space-y-1">
              {navMain.map(n=>{
                const active = isActive(n.href);
                const isPremiumLocked = (n as any).premiumOnly && !isPremium;
                return (
                  <MotionLink key={n.href} href={isPremiumLocked ? "/dashboard/settings" : n.href} onClick={()=>setMobileOpen(false)}
                    whileHover={!active ? { backgroundColor: "rgba(255,255,255,0.04)", borderColor: "rgba(255,255,255,0.06)", x: 1 } : undefined}
                    whileTap={{ scale: 0.98 }}
                    transition={{ duration: 0.15, ease: "easeOut" }}
                    className={`group flex items-center gap-3 px-2.5 py-2.5 rounded-[10px] border text-[13px] tracking-[-0.01em]
                    ${active
                      ? "bg-[#18181B] text-zinc-100 border-white/[0.07] shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_4px_12px_rgba(0,0,0,0.3)]"
                      : isPremiumLocked ? "text-zinc-500 border-amber-500/10 bg-amber-500/[0.02]" : "text-zinc-400 border-transparent"}`}>
                    <span className={`w-7 h-7 rounded-[8px] flex items-center justify-center shrink-0 border transition-all
                      ${active
                        ? "bg-red-500/10 border-red-500/15 text-[#FB7185] shadow-[0_0_16px_rgba(220,38,38,0.25)]"
                        : isPremiumLocked ? "bg-amber-500/10 border-amber-500/15 text-amber-400" : "bg-white/[0.04] border-white/[0.06] text-zinc-500 group-hover:text-zinc-200 group-hover:bg-white/[0.06] group-hover:border-white/[0.08] group-hover:shadow-[0_0_12px_rgba(255,255,255,0.04)]"}`}>
                      <n.icon size={14} strokeWidth={active ? 2 : 1.75}/>
                    </span>
                    <span className="flex-1 min-w-0">
                      <span className={`block leading-none flex items-center gap-1.5 ${active ? "font-[600] text-zinc-50" : "font-[450] text-zinc-300 group-hover:text-zinc-100"}`}>{n.label} {isPremiumLocked && <span className="text-[10px] px-1 py-0.5 rounded bg-amber-500/15 border border-amber-500/20 text-amber-300 leading-none">PREMIUM</span>}</span>
                      <span className="block text-[11px] leading-none mt-1 font-normal tracking-wide truncate" style={{color: active ? "#71717A" : "#52525B"}}>{isPremiumLocked ? "Premium only — upgrade to unlock" : n.desc}</span>
                    </span>
                    {active && <motion.span layoutId="active-dot" className="w-1.5 h-1.5 rounded-full bg-[#BE123C] shadow-[0_0_8px_rgba(220,38,38,0.5)] shrink-0" />}
                    {isPremiumLocked && !active && <span className="text-amber-400"><Crown size={12}/></span>}
                  </MotionLink>
                );
              })}
            </div>
          </div>

          <div className="mx-2 h-px bg-white/[0.04]" />

          {/* Resources */}
          <div>
            <div className="px-2.5 mb-3 text-[10.5px] font-medium tracking-[0.08em] uppercase text-zinc-500">Resources</div>
            <div className="space-y-1">
              {navSecondary.map(n=>{
                const active = isActive(n.href);
                return (
                  <MotionLink key={n.href} href={n.href} onClick={()=>setMobileOpen(false)}
                    whileHover={!active ? { backgroundColor: "rgba(255,255,255,0.04)", x: 1 } : undefined}
                    whileTap={{ scale: 0.98 }}
                    transition={{ duration: 0.15 }}
                    className={`group flex items-center gap-3 px-2.5 py-2.5 rounded-[10px] border
                    ${active
                      ? "bg-[#18181B] text-zinc-100 border-white/[0.07] shadow-[0_0_0_1px_rgba(255,255,255,0.03)]"
                      : "text-zinc-400 border-transparent"}`}>
                    <span className={`w-7 h-7 rounded-[8px] flex items-center justify-center shrink-0 border transition
                      ${active ? "bg-red-500/10 border-red-500/15 text-[#FB7185] shadow-[0_0_16px_rgba(220,38,38,0.25)]" : "bg-white/[0.04] border-white/[0.06] text-zinc-500 group-hover:text-zinc-200"}`}>
                      <n.icon size={14} strokeWidth={active ? 2 : 1.75}/>
                    </span>
                    <span className="flex-1 min-w-0">
                      <span className={`block text-[13px] leading-none ${active ? "font-[600] text-zinc-50" : "font-[450] text-zinc-300"}`}>{n.label}</span>
                      <span className="block text-[11px] leading-none mt-1 truncate" style={{color: active ? "#71717A" : "#52525B"}}>{n.desc}</span>
                    </span>
                    {active && <span className="w-1.5 h-1.5 rounded-full bg-[#BE123C] shrink-0" />}
                  </MotionLink>
                );
              })}
              {navAdmin.map(n=>{
                const active = isActive(n.href);
                return (
                  <MotionLink key={n.href} href={n.href} onClick={()=>setMobileOpen(false)}
                    whileHover={!active ? { backgroundColor: "rgba(255,255,255,0.04)", x: 1 } : undefined}
                    whileTap={{ scale: 0.98 }}
                    className={`group flex items-center gap-3 px-2.5 py-2.5 rounded-[10px] border
                    ${active ? "bg-[#18181B] text-zinc-100 border-white/[0.07]" : "text-zinc-400 border-transparent"}`}>
                    <span className={`w-7 h-7 rounded-[8px] flex items-center justify-center shrink-0 border ${active ? "bg-amber-500/15 border-amber-500/20 text-amber-400" : "bg-white/[0.04] border-white/[0.06] text-zinc-500"}`}>
                      <n.icon size={14} />
                    </span>
                    <span className="flex-1 min-w-0">
                      <span className={`block text-[13px] leading-none ${active ? "font-[600]" : "font-[450]"}`}>{n.label}</span>
                      <span className="block text-[11px] leading-none mt-1 truncate" style={{color: active ? "#71717A" : "#52525B"}}>{n.desc}</span>
                    </span>
                  </MotionLink>
                );
              })}
            </div>
          </div>
        </nav>
      </div>

      {/* User — increased separation */}
      <div className="shrink-0 p-4 border-t border-white/[0.06]">
        {user && (
          <motion.div whileHover={{ scale: 1.01 }} transition={{ duration: 0.15 }} className="rounded-[12px] bg-gradient-to-b from-white/[0.03] to-transparent bg-[#131316] border border-white/[0.06] shadow-[0_0_0_1px_rgba(255,255,255,0.03),0_8px_24px_rgba(0,0,0,0.4)] p-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-full bg-[#1E1E21] border border-white/[0.08] flex items-center justify-center text-[11px] font-semibold text-zinc-200 shrink-0">
                {(user.email[0]||"U").toUpperCase()}
              </div>
              <div className="min-w-0 flex-1">
                <div className="text-[12.5px] font-[500] tracking-[-0.01em] text-zinc-100 truncate leading-none">{user.email || "User"}</div>
                <div className="text-[11px] font-mono tracking-[-0.02em] text-zinc-500 truncate leading-none mt-1">{user.ownerid || "—"}</div>
              </div>
            </div>
            <div className="mt-3 flex gap-1.5">
              <motion.a whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} href="https://dsc.gg/rafff" target="_blank" className="flex-1 h-7 rounded-[8px] bg-white/[0.04] hover:bg-white/[0.06] border border-white/[0.06] text-[11px] font-medium text-zinc-400 hover:text-zinc-200 flex items-center justify-center gap-1"><ExternalLink size={11}/> Support</motion.a>
              <motion.button whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }} onClick={()=>{ localStorage.clear(); window.location.href="/signin"; }} className="flex-1 h-7 rounded-[8px] bg-red-500/10 hover:bg-red-500/15 border border-red-500/15 text-[11px] font-medium text-[#FB7185] flex items-center justify-center gap-1"><LogOut size={11}/> Sign out</motion.button>
            </div>
          </motion.div>
        )}
        <div className="mt-3 px-1 text-[10.5px] leading-relaxed text-zinc-600 text-center font-mono tracking-wide">
          © 2026 - EllenAuth LLC. All Rights Reserved.
        </div>
      </div>
    </>
  );

  return (
    <div className="h-screen flex bg-[#09090B] text-zinc-100 relative overflow-hidden">
      {/* Ambient mesh — subtle aurora */}
      <div className="pointer-events-none fixed inset-0 -z-10">
        <motion.div
          animate={{ x: [0, 18, -10, 0], y: [0, -12, 8, 0], opacity: [0.08, 0.11, 0.09, 0.08] }}
          transition={{ duration: 18, repeat: Infinity, ease: "easeInOut" }}
          className="absolute -top-24 -left-24 w-[720px] h-[520px] rounded-full bg-[#DC2626]/10 blur-[90px]"
        />
        <motion.div
          animate={{ x: [0, -14, 10, 0], y: [0, 10, -6, 0], opacity: [0.04, 0.07, 0.05, 0.04] }}
          transition={{ duration: 22, repeat: Infinity, ease: "easeInOut", delay: 2 }}
          className="absolute top-[18%] right-[-8%] w-[560px] h-[560px] rounded-full bg-[#991B1B]/10 blur-[100px]"
        />
        {/* Noise overlay */}
        <div
          className="absolute inset-0 opacity-[0.015]"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.4'/%3E%3C/svg%3E")`,
            mixBlendMode: "overlay" as any,
          }}
        />
        {/* Subtle grid */}
        <div className="absolute inset-0 opacity-[0.02]" style={{ backgroundImage: `radial-gradient(circle, rgba(255,255,255,0.35) 1px, transparent 1px)`, backgroundSize: "24px 24px" }} />
      </div>

      {/* Desktop sidebar — independent scroll container (Task 4) */}
      <aside className="w-[264px] bg-[#0F0F10] border-r border-white/[0.06] hidden md:flex flex-col shrink-0 h-full overflow-hidden shadow-[4px_0_24px_rgba(0,0,0,0.5)]">
        <div className="h-full flex flex-col min-h-0">
          <SidebarContent />
        </div>
      </aside>

      {/* Mobile overlay */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 md:hidden">
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="absolute inset-0 bg-black/60 backdrop-blur-[2px]" onClick={()=>setMobileOpen(false)} />
          <motion.aside initial={{ x: -280 }} animate={{ x: 0 }} exit={{ x: -280 }} transition={{ type: "spring", damping: 26, stiffness: 260 }} className="absolute left-0 top-0 bottom-0 w-[288px] bg-[#0F0F10] border-r border-white/[0.06] flex flex-col shadow-2xl">
            <div className="h-[56px] px-4 flex items-center justify-between border-b border-white/[0.06]">
              <span className="font-semibold text-[13px] tracking-[-0.02em] font-display flex items-center gap-2"><span className="w-7 h-7 rounded-[8px] bg-[#BE123C] flex items-center justify-center text-xs">◈</span> ELLEN AUTH</span>
              <button onClick={()=>setMobileOpen(false)} className="w-8 h-8 rounded-[8px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center hover:bg-white/[0.06]"><X size={14}/></button>
            </div>
            <div className="flex-1 overflow-hidden flex flex-col min-h-0">
              <SidebarContent />
            </div>
          </motion.aside>
        </div>
      )}

      <div className="flex-1 min-w-0 flex flex-col h-full overflow-hidden">
        {/* Top bar — glass */}
        <header className="sticky top-0 z-30 h-[54px] bg-[#09090B]/60 backdrop-blur-xl border-b border-white/[0.06] px-4 md:px-6 flex items-center justify-between shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <button onClick={()=>setMobileOpen(true)} className="md:hidden w-8 h-8 rounded-[8px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center hover:bg-white/[0.06]"><Menu size={14}/></button>
            <div className="hidden md:flex items-center gap-2 text-[12px]">
              <span className="w-6 h-6 rounded-[7px] bg-white/[0.04] border border-white/[0.06] flex items-center justify-center"><Shield size={12} className="text-zinc-500" /></span>
              <span className="text-zinc-500 font-medium tracking-wide">Dashboard</span>
              <span className="text-zinc-700">/</span>
              <span className="text-zinc-100 font-[500] tracking-[-0.01em] capitalize font-display">{pathname?.split("/").pop() || "overview"}</span>
            </div>
            <span className="md:hidden text-[13px] font-medium tracking-[-0.01em] font-display capitalize">{pathname?.split("/").pop() || "overview"}</span>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <div className="hidden lg:flex items-center">
              <ThemeSwitcher />
            </div>
            <div className="hidden sm:flex items-center gap-1.5 pl-2 ml-1 border-l border-white/[0.06]">
              {apiLive === false ? (
                <span className="text-[11px] font-medium px-2.5 py-1 rounded-full bg-red-500/10 border border-red-500/15 text-red-300 inline-flex items-center gap-1.5"><span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse shadow-[0_0_8px_rgba(239,68,68,0.6)]" /> API down</span>
              ) : (
                <span className="text-[11px] font-medium px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/15 text-emerald-300 inline-flex items-center gap-1.5">
                  <motion.span
                    animate={{ boxShadow: ["0 0 0px rgba(16,185,129,0.0)", "0 0 10px rgba(16,185,129,0.45)", "0 0 0px rgba(16,185,129,0.0)"] }}
                    transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                    className="w-1.5 h-1.5 rounded-full bg-emerald-400"
                  />
                  Operational
                </span>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6 lg:p-7 bg-transparent overflow-y-auto overflow-x-hidden">
          <AnimatePresence mode="wait">
            <motion.div
              key={pathname}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -4 }}
              transition={{ duration: 0.2, ease: [0.16,1,0.3,1] }}
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}
