import type { Config } from "tailwindcss";

// Token warna merujuk ke CSS variables di app/globals.css (:root / .dark) — design.md §8.
const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: "var(--bg-base)",
        surface: "var(--bg-surface)",
        muted: "var(--bg-muted)",
        primary: {
          DEFAULT: "var(--green-primary)",
          hover: "var(--green-primary-hover)",
          soft: "var(--green-soft)",
        },
        text: {
          primary: "var(--text-primary)",
          secondary: "var(--text-secondary)",
        },
        border: "var(--border)",
        // Level confidence (design.md §2) — dipakai ConfidenceBadge.
        conf: {
          high: "var(--conf-high)",
          "high-soft": "var(--conf-high-soft)",
          mid: "var(--conf-mid)",
          "mid-soft": "var(--conf-mid-soft)",
          low: "var(--conf-low)",
          "low-soft": "var(--conf-low-soft)",
        },
        // Error teknis (design.md §2) — merah tanah, terbatas.
        danger: {
          DEFAULT: "var(--danger)",
          soft: "var(--danger-soft)",
        },
      },
      fontFamily: {
        sans: ["Plus Jakarta Sans", "Inter", "sans-serif"],
        arabic: ["Noto Naskh Arabic", "Amiri", "serif"],
      },
      maxWidth: {
        content: "1200px",
      },
      boxShadow: {
        card: "0 1px 3px rgba(0, 0, 0, 0.06)",
      },
      keyframes: {
        "progress-slide": {
          "0%": { left: "-40%" },
          "100%": { left: "105%" },
        },
      },
      animation: {
        "progress-slide": "progress-slide 1.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
