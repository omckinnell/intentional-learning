import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  // Development only: let a phone on the same Wi-Fi open the dev server, by the Mac's local
  // name (e.g. MacBook-Air-243.local) or its home-network address. Ignored in production.
  allowedDevOrigins: ["*.local", "192.168.*.*", "10.*.*.*"],
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
