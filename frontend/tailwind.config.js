/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Poppins", "system-ui", "sans-serif"],
      },
      colors: {
        ink: {
          50: "#f7f8f9",
          100: "#eef0f3",
          200: "#d9dee5",
          300: "#b8c1cd",
          500: "#6b7788",
          700: "#3a4553",
          900: "#1a222c",
        },
        accent: {
          DEFAULT: "#1f6f5b",
          soft: "#e7f3ef",
          dark: "#155445",
        },
      },
      maxWidth: {
        content: "800px",
      },
      boxShadow: {
        card: "0 1px 2px rgba(26, 34, 44, 0.04), 0 8px 24px rgba(26, 34, 44, 0.06)",
      },
    },
  },
  plugins: [],
};
