import type { NextConfig } from "next";

const config: NextConfig = {
  // This app lives inside a Python monorepo; pin the root so Next doesn't guess.
  devIndicators: false,
  turbopack: { root: __dirname },
};

export default config;
