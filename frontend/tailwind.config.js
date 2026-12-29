/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      colors: {
        brand: {
          50: "#F2F7FF",
          100: "#E4EEFF",
          200: "#C5DBFF",
          500: "#1D63EE",
          600: "#1455D9",
          700: "#0F43B0",
          900: "#0B1F3A",
          950: "#07111F",
        },
      },
      boxShadow: {
        soft: "0 8px 30px rgba(11, 31, 58, 0.06)",
        float: "0 14px 40px rgba(20, 85, 217, 0.25)",
      },
    },
  },
  plugins: [],
};
