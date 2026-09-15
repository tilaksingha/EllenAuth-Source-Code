import type { Metadata } from "next";
import "./globals.css";
import { Inter, JetBrains_Mono, Space_Grotesk } from "next/font/google";
import { ThemeProvider } from "../components/ThemeProvider";
import { ToastProvider } from "../components/Toast";
import CookieConsent from "../components/CookieConsent";

// Display heading font — geometric-modern with character for "Welcome back" etc.
const display = Space_Grotesk({ subsets: ["latin"], variable: "--font-display", display: "swap", weight: ["400","500","600","700"] });
// Body/UI font — clean, highly legible for dashboard
const sans = Inter({ subsets: ["latin"], variable: "--font-sans", display: "swap", weight: ["400","500","600","700"] });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap", weight: ["400","500","700"] });
// Back-compat aliases — keep old variable names wired to new fonts to not break existing className usage
const geistSans = sans;
const geistMono = mono;
const inter = sans;
const jetbrains = mono;

export const metadata: Metadata = {
  title: "ELLEN AUTH — Authentication Infrastructure",
  description: "Premium authentication & licensing infrastructure for modern applications. HWID lock, subscriptions, variables, blacklist — one SDK, one dashboard.",
  icons: { icon: "/favicon.ico" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${sans.variable} ${mono.variable}`} suppressHydrationWarning>
      <body className="font-sans antialiased min-h-screen bg-[var(--bg)] text-[var(--text)] selection:bg-brand/30 selection:text-white" style={{ fontFamily: "var(--font-sans), system-ui, -apple-system, sans-serif", fontFeatureSettings: '"rlig" 1, "calt" 1, "ss01" 1, "kern" 1', textRendering: "optimizeLegibility" }}>
        <ThemeProvider>
          <ToastProvider>{children}<CookieConsent /></ToastProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
