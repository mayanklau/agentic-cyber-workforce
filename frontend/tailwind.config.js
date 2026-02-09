/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cyber: {
          50: "#eef9ff",
          100: "#d8f1ff",
          200: "#bae7ff",
          300: "#8bdbff",
          400: "#54c4ff",
          500: "#2ba3ff",
          600: "#1484f5",
          700: "#0d6ce1",
          800: "#1157b6",
          900: "#144a8f",
          950: "#0f2d57",
        },
      },
      animation: {
        "pulse-slow": "pulse 3s ease-in-out infinite",
        "glow": "glow 2s ease-in-out infinite alternate",
      },
      keyframes: {
        glow: {
          "0%": { boxShadow: "0 0 5px rgba(43,163,255,0.2)" },
          "100%": { boxShadow: "0 0 20px rgba(43,163,255,0.6)" },
        },
      },
    },
  },
  plugins: [],
};
