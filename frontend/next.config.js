module.exports = () => {
  const hosted = process.env.VERCEL === "1";
  function service(name, port) {
    const value = process.env[name]?.trim();
    if (hosted && !value) throw Error("Missing " + name);
    const url = new URL(value || "http://127.0.0.1:" + port);
    if (!["http:", "https:"].includes(url.protocol) || (hosted && url.protocol !== "https:") ||
        url.username || url.password || url.pathname !== "/" || url.search || url.hash ||
        /^signal-intelligence-engine\./.test(url.hostname)) throw Error("Invalid SIGNAL 2 origin");
    return url.origin;
  }
  const backend = service("SIGNAL_BACKEND_URL", 18000);
  const collector = service("SIGNAL_COLLECTOR_URL", 18001);
  if (backend === collector) throw Error("Separate collector and backend required");
  return {
    reactStrictMode: true,
    env: {NEXT_PUBLIC_PILOT: process.env.SIGNAL_WORKSPACE === "1" ? "0" : "1"},
    skipTrailingSlashRedirect: true,
    async rewrites() {
      return [
        {source: "/backend-health", destination: backend + "/"},
        {source: "/api/overview", destination: collector + "/api/overview"},
        {source: "/api/:resource(intelligence|signals|risks|organisations|chat)/", destination: backend + "/api/:resource/"},
        {source: "/api/:path*", destination: backend + "/api/:path*"},
      ];
    },
  };
};
