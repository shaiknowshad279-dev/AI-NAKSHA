export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: { extend: {
    colors: { navy: { 950: "#050a1c", 900: "#0a1230", 800: "#101a40" }, electric: "#3b82f6", violet2: "#8b5cf6", cyan2: "#22d3ee" },
    fontFamily: { display: ["Sora", "system-ui", "sans-serif"], sans: ["DM Sans", "system-ui", "sans-serif"] }
  } },
  plugins: []
};
