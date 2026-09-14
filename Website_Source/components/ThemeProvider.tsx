"use client";
import { createContext, useContext, useEffect, useState } from "react";

// Crimson + AMOLED only — per requirements no other themes
export type ThemeName = "crimson";
export type ModeName = "amoled";

export const themes: Record<ThemeName, { label: string; brand: string; dark: string; light: string; neon: string; bg: string }> = {
  crimson: { label: "Crimson", brand: "#BE123C", dark: "#881337", light: "#FB7185", neon: "#FDA4AF", bg: "radial-gradient(ellipse 800px 600px at 20% -10%, rgba(190,18,60,0.12), transparent 60%)" },
};

export const modes: Record<ModeName, { label: string; icon: string }> = {
  amoled: { label: "AMOLED", icon: "🖤" },
};

const ThemeCtx = createContext<{ theme: ThemeName; mode: ModeName; setTheme: (t: ThemeName) => void; setMode: (m: ModeName) => void } | null>(null);

export function useTheme() {
  const c = useContext(ThemeCtx);
  if (!c) throw new Error("useTheme outside provider");
  return c;
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme] = useState<ThemeName>("crimson");
  const [mode] = useState<ModeName>("amoled");

  useEffect(() => {
    const r = document.documentElement;
    const t = themes["crimson"];
    r.style.setProperty("--brand", t.brand);
    r.style.setProperty("--brand-dark", t.dark);
    r.style.setProperty("--brand-light", t.light);
    r.style.setProperty("--brand-neon", t.neon);
    r.dataset.theme = "crimson";
    r.dataset.mode = "amoled";
    r.style.colorScheme = "dark";
    localStorage.setItem("raff_theme", "crimson");
    localStorage.setItem("raff_mode", "amoled");
    // enforce body background
    document.body.style.background = "var(--bg)";
  }, []);

  const setTheme = (_: ThemeName) => {};
  const setMode = (_: ModeName) => {};

  return <ThemeCtx.Provider value={{ theme, mode, setTheme, setMode }}>{children}</ThemeCtx.Provider>;
}
