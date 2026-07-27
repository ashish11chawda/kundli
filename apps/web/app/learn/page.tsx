"use client";

import { useState } from "react";

import { Loading } from "@/components/EmptyState";
import { useGlossary } from "@/lib/useGlossary";

export default function LearnPage() {
  const glossary = useGlossary();
  const [query, setQuery] = useState("");

  if (!glossary) return <Loading what="the glossary" />;

  const q = query.trim().toLowerCase();
  const match = (text: string) => !q || text.toLowerCase().includes(q);

  const terms = Object.entries(glossary.terms).filter(
    ([term, meaning]) => match(term) || match(meaning),
  );
  const grahas = Object.entries(glossary.grahas).filter(
    ([name, g]) => match(name) || match(g.governs) || match(g.plain),
  );
  const houses = Object.entries(glossary.houses).filter(
    ([, h]) => match(h.name) || match(h.plain),
  );
  const signs = Object.entries(glossary.signs).filter(
    ([name, s]) => match(name) || match(s.traits) || match(s.sanskrit),
  );

  return (
    <div className="space-y-6">
      <section className="panel p-5">
        <h1 className="text-lg font-semibold">Learn the vocabulary</h1>
        <p className="mb-4 mt-1 text-sm" style={{ color: "var(--muted)" }}>
          Every term this app uses, in plain English. You don&apos;t need to read
          this to use the app — it&apos;s here for when a word on your chart makes
          you curious.
        </p>
        <input
          className="field max-w-sm"
          placeholder="Search — try 'moon', 'marriage', 'dasha'"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </section>

      {grahas.length > 0 && (
        <section className="panel p-5">
          <h2 className="mb-3 text-base font-semibold">The nine planets</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {grahas.map(([name, g]) => (
              <div key={name} className="rounded-lg p-4" style={{ background: "var(--soft)" }}>
                <h3 className="text-sm font-semibold">
                  {name} <span style={{ color: "var(--muted)" }}>· {g.sanskrit}</span>
                </h3>
                <p className="mt-1 text-xs uppercase tracking-wide"
                   style={{ color: "var(--muted)" }}>
                  {g.governs}
                </p>
                <p className="mt-2 text-sm">{g.plain}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {houses.length > 0 && (
        <section className="panel p-5">
          <h2 className="mb-3 text-base font-semibold">The twelve houses</h2>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {houses.map(([number, h]) => (
              <div key={number} className="text-sm">
                <strong>
                  {number}. {h.name}
                </strong>
                <p style={{ color: "var(--muted)" }}>{h.plain}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {signs.length > 0 && (
        <section className="panel p-5">
          <h2 className="mb-3 text-base font-semibold">The twelve signs</h2>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {signs.map(([name, s]) => (
              <div key={name} className="text-sm">
                <strong>
                  {name} <span style={{ color: "var(--muted)" }}>· {s.sanskrit}</span>
                </strong>
                <p style={{ color: "var(--muted)" }}>
                  {s.traits} · ruled by {s.lord}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {terms.length > 0 && (
        <section className="panel p-5">
          <h2 className="mb-3 text-base font-semibold">Terms</h2>
          <dl className="space-y-3">
            {terms.map(([term, meaning]) => (
              <div key={term}>
                <dt className="text-sm font-semibold capitalize">{term}</dt>
                <dd className="text-sm" style={{ color: "var(--muted)" }}>
                  {meaning}
                </dd>
              </div>
            ))}
          </dl>
        </section>
      )}

      {terms.length === 0 && grahas.length === 0 && houses.length === 0 &&
        signs.length === 0 && (
          <div className="panel p-8 text-center text-sm" style={{ color: "var(--muted)" }}>
            Nothing matches “{query}”.
          </div>
        )}
    </div>
  );
}
