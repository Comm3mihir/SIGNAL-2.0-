"use client";
import { useState } from "react";
import { signalApi } from "@/lib/signal-api";
export default function PrivateSearch() {
  const [q, set] = useState(""),
    [rows, show] = useState<any[]>(),
    [error, fail] = useState("");
  return (
    <section className="py-6 space-y-4">
      <h2>Search archive and session documents</h2>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          fail("");
          show(undefined);
          signalApi<any[]>("/api/research/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ q }),
          })
            .then(show)
            .catch((e) => fail(e.message));
        }}
      >
        <input
          className="bg-panel p-2"
          aria-label="Evidence search"
          minLength={3}
          required
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        <button className="ml-4 text-signal">Search</button>
      </form>
      {error && <p>{error}</p>}
      {rows?.length === 0 && <p>Insufficient evidence.</p>}
      {rows?.map((r) => (
        <article key={r.id}>
          <b>{r.title}</b>
          <p className="whitespace-pre-wrap break-words text-paper-dim">
            {r.excerpt}
          </p>
        </article>
      ))}
    </section>
  );
}
