/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: "#BE123C",
          dark: "#881337",
          light: "#FB7185",
          neon: "#FDA4AF",
          subtle: "#4C0519",
          muted: "rgba(190,18,60,0.12)",
        },
        surface: {
          DEFAULT: "#09090B",
          card: "#111113",
          raised: "#18181B",
          hover: "#1C1C1F",
          border: "#1E1E21",
          "border-subtle": "#242428",
        },
        zinc: {
          950: "#09090B",
          900: "#18181B",
          800: "#27272A",
          700: "#3F3F46",
        },
      },
      fontFamily: {
        sans: ["var(--font-sans)", "Inter", "system-ui", "-apple-system", "sans-serif"],
        display: ["var(--font-display)", "Space Grotesk", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "JetBrains Mono", "ui-monospace", "monospace"],
        // back-compat
        inter: ["var(--font-sans)", "system-ui", "sans-serif"],
        outfit: ["var(--font-sans)", "system-ui", "sans-serif"],
        space: ["var(--font-display)", "system-ui", "sans-serif"],
      },
      fontSize: {
        "2xs": ["0.6875rem", { lineHeight: "1rem", letterSpacing: "0.02em" }],
      },
      borderRadius: {
        "4xl": "2rem",
      },
      boxShadow: {
        "premium": "0 1px 2px rgba(0,0,0,0.4), 0 4px 12px rgba(0,0,0,0.3)",
        "premium-lg": "0 4px 24px rgba(0,0,0,0.4), 0 1px 3px rgba(0,0,0,0.3)",
        "crimson": "0 4px 16px rgba(190,18,60,0.18)",
        "crimson-lg": "0 8px 24px rgba(190,18,60,0.22)",
      },
      animation: {
        "fade-in": "fadeIn 0.4s ease-out",
        "slide-up": "slideUp 0.35s cubic-bezier(0.16,1,0.3,1)",
        "shimmer": "shimmer 2s infinite",
      },
      keyframes: {
        fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        slideUp: { "0%": { opacity: "0", transform: "translateY(6px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
        shimmer: { "0%": { backgroundPosition: "-200% 0" }, "100%": { backgroundPosition: "200% 0" } },
      },
    },
  },
  plugins: [],
};
