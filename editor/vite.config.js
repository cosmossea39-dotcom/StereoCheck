
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  base: "./",

  resolve: {
    alias: [
      {
        find: /^events$/,
        replacement: "events/"
      }
    ]
  },

  optimizeDeps: {
    include: ["events", "raphael"]
  },

  build: {
    commonjsOptions: {
      transformMixedEsModules: true,
      include: [/node_modules/]
    }
  },

  server: {
    host: "0.0.0.0",
    port: 5173
  }
});
