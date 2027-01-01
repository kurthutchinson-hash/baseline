import { defineConfig } from "vite";

// Dev-only convenience: serve the built app locally and proxy API calls to the
// live Labs instance so visual checks can run without a local backend.
// This file does not affect the production build output (dist/ is served by
// FastAPI on the server).
const API_TARGET = "http://10.11.12.6:8095";

export default defineConfig({
  server: { proxy: { "/api": API_TARGET } },
  preview: { proxy: { "/api": API_TARGET } },
});
