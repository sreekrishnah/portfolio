import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // lets a production build run beside `next dev` without sharing its output folder
  distDir: process.env.NEXT_DIST_DIR || ".next",
  async redirects() {
    return [{ source: "/village", destination: "/", permanent: true }];
  },
};

export default nextConfig;
