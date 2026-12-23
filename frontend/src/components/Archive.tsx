"use client";
import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { signalApi } from "@/lib/signal-api";
const MapView = dynamic(() => import("./SampleMap"), { ssr: false });
type RecordItem = {
  id: string;
  title: string;
  flags: string[];
  category: string;
  countries: string[];
  status: string;
  publisher: string;
  documents: number;
  url: string;
  published_at: string;
  coded_date: string;
  collected_at: string;
  mentions: string[];
};
type ArchiveData = {
  items: RecordItem[];
  countries: Record<string, { name: string; location: number[] }>;
  sources: {
    id: string;
    last_success: string;
    error: string;
    status: string;
  }[];
};
const field = "max-w-full text-sm px-3 py-2 bg-panel border border-line";
const label = "font-mono uppercase text-xs tracking-widest text-paper-dim";
export default function Archive() {
  const [data, set] = useState<ArchiveData>(),
    [error, fail] = useState(""),
    [country, choose] = useState(""),
    [start, from] = useState(""),
    [end, to] = useState(""),
    [query, search] = useState(""),
    [review, audit] = useState(false),
    [limit, more] = useState(12);
  const [terms, edit] = useState(""),
    [alerts, show] = useState([]),
    [note, msg] = useState("");
  const watch = (r) => {
    edit(r.terms.join(", "));
    show(r.alerts);
  };
  function refresh() {
    fail("");
    signalApi<ArchiveData>("/api/workspace/archive?review=" + review)
      .then(set)
      .catch((e) => fail(e.message));
  }
  useEffect(() => {
    set(undefined);
    refresh();
  }, [review]);
  useEffect(() => {
    signalApi("/api/research/watch")
      .then(watch)
      .catch((e) => msg(e.message));
  }, []);
  const rows = (data?.items ?? []).filter((i) => {
    const day = (i.published_at || i.coded_date || "").slice(0, 10);
    return (
      (!country || i.countries.includes(country)) &&
      (!start || day >= start) &&
      (!end || (day && day <= end)) &&
      [i.title, i.publisher, i.category, ...i.mentions]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase())
    );
  });
  const pins = Array.from(new Set(rows.flatMap((r) => r.countries))).map(
    (id) => {
      const c = data.countries[id];
      return {
        id,
        headline: c.name,
        latitude: c.location[0],
        longitude: c.location[1],
      };
    },
  );
  return (
    <section className="space-y-6 py-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-display">Intelligence overview</h1>
        <button className="text-signal" onClick={refresh}>
          Refresh archive ↻
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
      {!data && !error && <p>Reading the archive…</p>}
      {data && (
        <>
          <div className="flex flex-wrap gap-2">
            <select
              aria-label="Country"
              className={field}
              value={country}
              onChange={(e) => choose(e.target.value)}
            >
              <option value="">All countries</option>
              {Object.entries(data.countries).map(([id, c]) => (
                <option key={id} value={id}>
                  {c.name}
                </option>
              ))}
            </select>
            <input
              aria-label="From"
              className={field}
              type="date"
              value={start}
              onChange={(e) => from(e.target.value)}
            />
            <input
              aria-label="Until"
              className={field}
              type="date"
              value={end}
              onChange={(e) => to(e.target.value)}
            />
            <input
              aria-label="Filter"
              placeholder="Topic or publisher"
              className={field}
              value={query}
              onChange={(e) => search(e.target.value)}
            />
            <button className={field} onClick={() => audit(!review)}>
              {review ? "Back to archive" : "Review excluded"}
            </button>
          </div>
          <div className="grid lg:grid-cols-[2fr_1fr] gap-6">
            <div className="bg-gradient-to-br from-[#101923] to-black p-4">
              <p className={label}>
                {rows.length} candidate clusters · {pins.length} country
                associations
              </p>
              <MapView items={pins} pick={(p) => choose(p.id)} />
              <p className="text-sm text-paper-dim">
                <span className="text-signal">●</span> Country references at
                national centres. Incident locations unverified. Six-hour
                samples from{" "}
                <a href="https://www.gdeltproject.org/" className="underline">
                  GDELT Project
                </a>{" "}
                and Federal Reserve releases.
              </p>
            </div>
            <aside className="space-y-5">
              {country && (
                <Link
                  className="text-signal block"
                  href={"/intelligence/country/" + country}
                >
                  Open {data.countries[country].name} dossier ↗
                </Link>
              )}
              <h2 className={label}>Source activity</h2>
              {data.sources
                .filter((s) => s.status === "scheduled")
                .map((s) => (
                  <div className="border-b border-line pb-3" key={s.id}>
                    {s.id === "fed" ? "Federal Reserve" : "GDELT Project"}
                    <div className="text-paper-dim text-sm">
                      {s.error || "Last success"}{" "}
                      {s.last_success?.slice(0, 16).replace("T", " ") ||
                        "Unavailable"}{" "}
                      UTC
                    </div>
                  </div>
                ))}
              <h2 className={label}>Watch new reports</h2>
              <input
                aria-label="Watch terms"
                className={field + " w-full"}
                placeholder="Comma-separated terms"
                value={terms}
                onChange={(e) => edit(e.target.value)}
              />
              <button
                className="text-signal"
                onClick={() =>
                  signalApi("/api/research/watch", {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(
                      terms
                        .split(",")
                        .map((t) => t.trim())
                        .filter(Boolean),
                    ),
                  })
                    .then((r) => {
                      watch(r);
                      msg("Saved for this session");
                    })
                    .catch((e) => msg(e.message))
                }
              >
                Save watchlist
              </button>
              <p className="text-sm">{note}</p>
              {alerts.map((a, i) => (
                <a className="block" key={i} href={a.url}>
                  {a.term} · {a.title}
                </a>
              ))}
            </aside>
          </div>
          <h2 className="text-xl">Evidence timeline</h2>
          <p className="text-sm text-paper-dim">
            Ordered by publication or coded date. Document counts include
            possible syndication. Independence and contradictions have not been
            assessed.
          </p>
          {!rows.length && <p>No records match these filters.</p>}
          {rows.slice(0, limit).map((r) => (
            <article
              key={r.id}
              className="border-t border-line pt-4 grid gap-2 sm:grid-cols-[155px_1fr]"
            >
              <span className={label}>
                {(r.published_at || r.coded_date || "Unknown").slice(0, 10)}
                <br />
                {r.published_at ? "Published" : "Coded"}
              </span>
              <div>
                <a
                  className="text-lg hover:text-signal break-words"
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                >
                  {r.title} ↗
                </a>
                <p className="text-sm text-paper-dim">
                  {r.status} · {r.publisher} · {r.documents} document(s) ·
                  Collected {r.collected_at.slice(0, 10)}
                </p>
                {r.flags.map((f) => (
                  <span key={f} className="text-caution text-sm">
                    Review · {f}
                  </span>
                ))}
              </div>
            </article>
          ))}
          {limit < rows.length && (
            <button className="text-signal" onClick={() => more(limit + 12)}>
              More records ↓
            </button>
          )}
        </>
      )}
    </section>
  );
}
