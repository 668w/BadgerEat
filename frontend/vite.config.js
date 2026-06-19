import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      // "/api": "http://192.168.1.69:8000", // use this if running data on tyler's computer, connecting to jolin's computer
      "/api": "http://localhost:8000", // use this if running data on own computer
    },
  },
});
