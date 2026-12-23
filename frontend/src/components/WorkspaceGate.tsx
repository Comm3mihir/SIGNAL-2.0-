"use client";
import { useState, useEffect } from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
const routes = [
  ["/", "Overview", "overview"],
  ["/signals", "OSINT Ingestion", "research"],
  ["/intelmap", "IntelMap", "intelmap"],
  ["/forecasting", "Forecasting", "forecasting"],
  ["/markets", "Markets", "markets"],
  ["/chat", "Assistant", "assistant"],
];
export default function WorkspaceGate({
  children,
}: {
  children: React.ReactNode;
}) {
  const path = usePathname();
  const [features, set] = useState<string[]>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    fetch("/api/workspace/capabilities", {
      cache: "no-store",
      signal: AbortSignal.timeout(9000),
    })
      .then(async (r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((r) => {
        if (r.version !== 1 || !Array.isArray(r.features)) throw Error();
        set(r.features);
      })
      .catch(() => fail(true));
  }, []);
  if (process.env.NEXT_PUBLIC_PILOT === "1")
    return path === "/" ? (
      children
    ) : (
      <Link href="/">Return to pilot overview</Link>
    );
  const key = path.startsWith("/intelligence/country/")
    ? "countries"
    : routes.find((r) => r[0] === path)?.[2];
  return (
    <>
      <nav className="flex gap-5 items-center border-b border-line py-4 overflow-auto whitespace-nowrap text-sm">
        <b className="text-signal mr-auto tracking-widest">◢ SIGNAL 2</b>
        {routes.map(([url, title, id]) =>
          features?.includes(id) ? (
            <Link
              key={id}
              className={path === url ? "text-signal" : ""}
              href={url}
            >
              {title}
            </Link>
          ) : (
            <span
              key={id}
              aria-disabled
              className="text-paper-dim"
              title="Waiting for backend configuration"
            >
              {title}
            </span>
          ),
        )}
      </nav>
      {failed ? (
        <p role="alert">
          Intelligence backend unavailable.{" "}
          <button onClick={() => location.reload()}>Retry</button>
        </p>
      ) : !features ? (
        <p>Checking services…</p>
      ) : !key || !features.includes(key) ? (
        <p className="py-10">
          This workspace is unavailable until its service is configured and
          validated. <Link href="/">Overview</Link>
        </p>
      ) : (
        children
      )}
    </>
  );
}
