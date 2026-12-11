module.exports = () => {
  const hosted = process.env.VERCEL === "1";
  const configured = process.env.SIGNAL_BACKEND_URL?.trim();
  if (hosted && !configured) {
    throw new Error("Set SIGNAL_BACKEND_URL to the independent SIGNAL 2.0 API origin.");
  }

  const backend = new URL(configured || "http://127.0.0.1:18000");
  if (
    !["https:", "http:"].includes(backend.protocol) ||
    (hosted && backend.protocol !== "https:") ||
    backend.hostname === "signal-intelligence-engine.onrender.com" ||
    backend.hostname === "signal-intelligence-engine.vercel.app" ||
    backend.username || backend.password ||
    backend.pathname !== "/" || backend.search || backend.hash
  ) {
    throw new Error("SIGNAL_BACKEND_URL must be an independent API origin.");
  }

  return {
    reactStrictMode: true,
    skipTrailingSlashRedirect: true,
    async rewrites() {
      return [
        { source: "/backend-health", destination: `${backend.origin}/` },
        {
          source: "/api/:resource(intelligence|signals|risks|organisations|chat)/",
          destination: `${backend.origin}/api/:resource/`,
        },
        { source: "/api/:path*", destination: `${backend.origin}/api/:path*` },
      ];
    },
  };
};
