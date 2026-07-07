import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export", // static site → Cloudflare Pages; all data via NEXT_PUBLIC_API_URL
};

export default nextConfig;
