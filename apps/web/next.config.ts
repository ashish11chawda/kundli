import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // The engine URL is read server-side only, inside route handlers. It is
  // deliberately not exposed to the browser: the plan keeps the engine private
  // so responses can be cached and rate-limited at the Next.js edge.
  env: {},
};

export default nextConfig;
