/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        sentinel: {
          bg: "#0A0F1A",
          panel: "#111827",
          elevated: "#16202F",
          border: "#1F2937",
          accent: "#22D3EE",
          danger: "#EF4444",
          warning: "#F59E0B",
          safe: "#22C55E",
          text: "#E5E9F0",
          muted: "#6B7A90",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["\"JetBrains Mono\"", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      animation: {
        "pulse-glow": "pulseGlow 2.2s ease-in-out infinite",
      },
      keyframes: {
        pulseGlow: {
          "0%, 100%": { boxShadow: "0 0 0 0 rgba(239, 68, 68, 0.35)" },
          "50%": { boxShadow: "0 0 0 6px rgba(239, 68, 68, 0)" },
        },
      },
    },
  },
  plugins: [],
};
