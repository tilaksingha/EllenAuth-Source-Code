/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    const raffApi = process.env.RAFF_API || process.env.NEXT_PUBLIC_RAFF_API || "http://localhost:8000";
    return [
      {
        source: "/api/raff/:path*",
        destination: `${raffApi}/api/:path*`,
      },
      {
        source: "/api/web/:path*",
        destination: `${raffApi}/api/web/:path*`,
      },
      {
        source: "/api/discord/:path*",
        destination: `${raffApi}/api/discord/:path*`,
      },
      {
        source: "/api/owner/:path*",
        destination: `${raffApi}/api/owner/:path*`,
      },
      {
        source: "/api/demo/:path*",
        destination: `${raffApi}/api/demo/:path*`,
      },
      {
        source: "/api/health",
        destination: `${raffApi}/health`,
      },
      {
        source: "/api/ping",
        destination: `${raffApi}/health`,
      },
    ];
  },
};

module.exports = nextConfig;
