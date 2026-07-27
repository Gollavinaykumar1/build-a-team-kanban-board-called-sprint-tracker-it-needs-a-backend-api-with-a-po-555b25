import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  base: "/build-a-team-kanban-board-called-sprint-tracker-it-needs-a-backend-api-with-a-po-555b25/",
  build: { outDir: "dist", assetsDir: "assets" },
  server: { port: 3000 },
});
