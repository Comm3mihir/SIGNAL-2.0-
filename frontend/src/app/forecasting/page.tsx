"use client";
import { useState, useEffect } from "react";
import { signalApi } from "@/lib/signal-api";
export default function Forecasts() {
  const [data, set] = useState<any>(),
    [error, fail] = useState("");
  useEffect(() => {
    Promise.all(
      ["evaluate", "track"].map((x) => signalApi("/api/intelmap/" + x)),
    )
      .then(set)
      .catch((e) => fail(e.message));
  }, []);
  if (!data) return <p>{error || "Loading outcomes…"}</p>;
  const [metrics, rows] = data;
  return (
    <section className="py-6 space-y-5">
      <h1 className="text-3xl">Forecast verification</h1>
      <p>
        Public outcomes · {metrics.resolved} resolved of {metrics.total}
      </p>
      {["original", "revised_24h"].map((k) => (
        <p key={k}>
          {k === "original" ? "Original" : "Revised before cutoff"} · n ={" "}
          {metrics[k].count} · Brier{" "}
          {metrics[k].brier?.toFixed(3) ??
            "unavailable below 10 eligible outcomes"}
        </p>
      ))}
      {!rows.length && <p>No forecasts available for this session.</p>}
      {rows.map((r) => (
        <article className="border-t border-line pt-4" key={r.id}>
          <h2>{r.original.title}</h2>
          <p>
            {r.resolution?.status || "Pending"} · {r.deadline?.slice(0, 10)} ·
            Uncalibrated
          </p>
          <p>{r.original.confirm_if}</p>
          <p>{r.original.refute_if}</p>
        </article>
      ))}
    </section>
  );
}
