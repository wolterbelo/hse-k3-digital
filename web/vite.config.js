import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Saat development, semua request /api dan /media diteruskan ke backend Django (port 8000)
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // izinkan diakses lewat alamat tunnel (Cloudflare / Tailscale) saat uji coba
    allowedHosts: true,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/media": "http://127.0.0.1:8000",
    },
  },
});
