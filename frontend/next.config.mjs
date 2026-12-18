import { mkdirSync } from "node:fs";
import { join } from "node:path";

export default {
  output: "export",
  devIndicators: false,
  experimental: { cpus: 2 },
  webpack(config, { dir, dev }) {
    // Prepare nested destinations after Next cleans .next. On some Windows
    // volumes parallel creation by the compiler and static exporter fails.
    if (!dev && process.platform === "win32") {
      for (const folder of [
        "static/chunks/next/dist/client",
        "server/app/_global-error.segments/_global-error",
        "server/app/_not-found.segments/_not-found",
      ]) {
        mkdirSync(join(dir, ".next", folder), { recursive: true });
      }
    }
    return config;
  },
};
