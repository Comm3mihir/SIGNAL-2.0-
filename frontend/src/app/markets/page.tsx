"use client";
import { useState, useEffect } from "react";
import MarketTicker, { Ticker } from "@/components/MarketTicker";
import { signalApi } from "@/lib/signal-api";
export default function Markets() {
  const [quotes, set] = useState<Ticker>(),
    [input, change] = useState(""),
    [day, date] = useState(""),
    [error, fail] = useState(""),
    [result, show] = useState<any>();
  useEffect(() => {
    signalApi<Ticker>("/api/workspace/markets")
      .then(set)
      .catch((e) => fail(e.message));
  }, []);
  function calculate() {
    fail("");
    show(null);
    const observations = input
      .trim()
      .split("\n")
      .map((line) => {
        const [day, a, b] = line.split(",");
        return { day, value: Number(a), benchmark: Number(b) };
      });
    signalApi("/api/workspace/study", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ observations, event: day }),
    })
      .then(show)
      .catch((e) => fail(e.message));
  }
  const pct = (v: number) => (v * 100).toFixed(2) + "%";
  return (
    <section className="space-y-6 py-8">
      <MarketTicker ticker={quotes} />
      {!quotes?.last_success_at && (
        <p>Market feed unavailable. No licensed quotes have been collected.</p>
      )}
      <h1 className="text-2xl">Event study</h1>
      <p>
        Paste daily closes in ascending order, one row per session. Use
        YYYY-MM-DD, asset close, benchmark close without headers. Include three
        observations on both sides of the event.
      </p>
      <textarea
        className="bg-panel w-full h-44 p-4 font-mono"
        aria-label="Closing prices"
        value={input}
        onChange={(e) => {
          change(e.target.value);
          show(null);
        }}
      />
      <input
        className="bg-panel p-2"
        type="date"
        aria-label="Event date"
        value={day}
        onChange={(e) => {
          date(e.target.value);
          show(null);
        }}
      />
      <button className="text-signal ml-4" onClick={calculate}>
        Compare windows →
      </button>
      {error && <p role="alert">{error}</p>}
      {result && (
        <>
          <p>{result.label}</p>
          {["pre", "post"].map((k) => (
            <p key={k}>
              {k.toUpperCase()} · Movement {pct(result[k].movement)} · Benchmark{" "}
              {pct(result[k].benchmark)} · Excess {pct(result[k].excess)} ·
              Volatility {pct(result[k].volatility)}
            </p>
          ))}
          <p>Walk-forward absolute error · {result.validation.n} estimates</p>
          {Object.entries(result.validation.mae).map(([k, v]) => (
            <span className="mr-6" key={k}>
              {k} {Number(v).toFixed(3)}
            </span>
          ))}
        </>
      )}
    </section>
  );
}
