import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        charcoal: {
          950: "#0b0d12",
          900: "#11141c",
          800: "#171b26",
          700: "#1f2533",
          600: "#2b3346",
        },
        accent: {
          pink: "#f43f8e",
          yellow: "#facc15",
          cyan: "#22d3ee",
          green: "#34d399",
        },
      },
    },
  },
  plugins: [],
};
export default config;
