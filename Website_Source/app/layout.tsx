import type { Metadata } from "next";
import "./globals.css";
import { Outfit, Inter, JetBrains_Mono, Space_Grotesk } from "next/font/google";
import { ThemeProvider } from "../components/ThemeProvider";
import { ToastProvider } from "../components/Toast";

const outfit = Outfit({ subsets: ["latin"], variable: "--font-outfit", display: "swap", weight: ["300","400","500","600","700","800"] });
const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap", weight: ["400","500","600","700"] });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap", weight: ["400","500","700"] });
const space = Space_Grotesk({ subsets: ["latin"], variable: "--font-space", display: "swap", weight: ["400","500","600","700"] });

export const metadata: Metadata = {
  title: "ELLEN AUTH — Project Raff | Crimson AMOLED",
  description: "Secure licensing & auth for modern apps. Discord-native, sharded, glassmorphic. HWID, subscriptions, vars, blacklist.",
  icons: { icon: "/favicon.ico" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${outfit.variable} ${inter.variable} ${mono.variable} ${space.variable}`} suppressHydrationWarning>
      <body className="font-sans antialiased min-h-screen bg-[var(--bg)] text-[var(--text)] selection:bg-brand/30 selection:text-white" style={{ fontFamily: "var(--font-outfit), var(--font-inter), system-ui, -apple-system, sans-serif", fontFeatureSettings: '"rlig" 1, "calt" 1, "ss01" 1', textRendering: "optimizeLegibility" }}>
        <ThemeProvider>
          <ToastProvider>{children}</ToastProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
