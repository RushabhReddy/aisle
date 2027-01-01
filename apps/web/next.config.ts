import type { NextConfig } from "next";

const config: NextConfig = {
  // This app lives inside a Python monorepo; pin the root so Next doesn't guess.
  output: "standalone",
  outputFileTracingRoot: __dirname,
  devIndicators: false,
  poweredByHeader: false,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          // Product photos come from Amazon; nothing else should load from outside.
          {
            key: "Content-Security-Policy",
            value: "img-src 'self' data: https://m.media-amazon.com; object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
          },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "no-referrer" },
        ],
      },
    ];
  },
  turbopack: { root: __dirname },
};

export default config;
