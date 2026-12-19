/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: {
    optimizePackageImports: ['lucide-react'],
  },
  images: {
    domains: ['localhost', 'media.licdn.com', 'cdn.jsdelivr.net'],
  },
  // For local development without `vercel dev`, rewrite /api/backend to the backend
  // In Vercel (including `vercel dev`), top-level rewrites in vercel.json handle this
  async rewrites() {
    const backendUrl = process.env.BACKEND_URL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    return [
      {
        source: '/api/backend/:path*',
        destination: `${backendUrl}/:path*`,
      },
      // Local-only convenience: lets http://localhost:3000/api/v1/* reach the backend.
      // On Vercel, vercel.json rewrites handle /api/v1/* before this applies.
      {
        source: '/api/v1/:path*',
        destination: `${backendUrl}/api/v1/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;