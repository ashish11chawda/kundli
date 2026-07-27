"use client";

import { Term } from "@/components/Term";
import { PlanetDot, Pill, Reference, SectionHeading } from "@/components/ui";
import type { Insight, PlanetReading } from "@/lib/types";

const HIGHLIGHT_ICON: Record<string, string> = {
  stellium: "◈",
  exalted: "▲",
  debilitated: "▼",
  retrograde: "↺",
  kendra: "✦",
  new_moon: "●",
};

export function BigThree({ insight }: { insight: Insight }) {
  return (
    <section className="panel p-5 sm:p-6">
      <SectionHeading
        eyebrow="Start here"
        title="Your big three"
        lede={
          <>
            If you know the &ldquo;big three&rdquo; from Western astrology, this
            is the Indian version — and the two systems don&apos;t pick the same
            three.
          </>
        }
      />
      <div className="grid gap-3 sm:grid-cols-3">
        {insight.big_three.map((item) => (
          <div key={item.label} className="tile p-4">
            <p className="eyebrow">{item.label}</p>
            <p className="mt-1 text-xl font-semibold" style={{ lineHeight: 1.2 }}>
              {item.value}
            </p>
            <p className="mt-0.5 text-xs" style={{ color: "var(--muted)" }}>
              {item.sanskrit}
            </p>
            <p className="mt-2.5 text-sm" style={{ color: "var(--ink-soft)" }}>
              {item.why}
            </p>
          </div>
        ))}
      </div>

      <div
        className="mt-4 rounded-xl p-4 text-sm"
        style={{ background: "var(--bg-tint)", color: "var(--ink-soft)" }}
      >
        <strong className="block pb-1" style={{ color: "var(--ink)" }}>
          Wait, why isn&apos;t my sign what I thought?
        </strong>
        {insight.western_bridge.note}
      </div>
    </section>
  );
}

export function Highlights({ insight }: { insight: Insight }) {
  if (!insight.highlights.length) return null;

  return (
    <section className="panel p-5 sm:p-6">
      <SectionHeading
        eyebrow="What stands out"
        title="The unusual bits of your chart"
        lede="Only patterns that are actually present — a plain chart honestly gets a short list."
      />
      <div className="grid gap-3 sm:grid-cols-2">
        {insight.highlights.map((h) => (
          <div key={h.title} className="tile p-4">
            <p className="flex items-start gap-2 font-semibold">
              <span aria-hidden style={{ color: "var(--accent)" }}>
                {HIGHLIGHT_ICON[h.kind] ?? "◆"}
              </span>
              {h.title}
            </p>
            <p className="mt-1.5 text-sm" style={{ color: "var(--ink-soft)" }}>
              {h.body}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

export function NakshatraCard({ insight }: { insight: Insight }) {
  const n = insight.nakshatra;
  if (!n) return null;

  return (
    <section className="panel overflow-hidden">
      <div
        className="px-5 py-4 sm:px-6"
        style={{ background: "var(--bg-tint)", borderBottom: "1px solid var(--line)" }}
      >
        <p className="eyebrow">Your birth star</p>
        <div className="mt-1 flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 className="text-2xl font-semibold">{n.name}</h2>
          <p className="text-sm" style={{ color: "var(--accent)" }}>
            {n.vibe}
          </p>
        </div>
      </div>

      <div className="p-5 sm:p-6">
        <p className="text-base" style={{ color: "var(--ink-soft)" }}>
          {n.plain}
        </p>
        <p className="mt-4 text-sm" style={{ color: "var(--muted)" }}>
          Your <Term k="nakshatra">nakshatra</Term> is the sky divided 27 ways
          instead of 12, so it says far more about you than a sign does. It also
          decides where your life-chapter timeline begins.
        </p>

        <Reference>
          <dl className="grid gap-x-6 gap-y-1 sm:grid-cols-[auto_1fr]">
            <dt style={{ color: "var(--muted)" }}>Symbol</dt>
            <dd>{n.symbol}</dd>
            <dt style={{ color: "var(--muted)" }}>Deity</dt>
            <dd>{n.deity}</dd>
            <dt style={{ color: "var(--muted)" }}>Ruling planet</dt>
            <dd>{n.lord}</dd>
          </dl>
        </Reference>
      </div>
    </section>
  );
}

export function PlanetReadings({ readings }: { readings: PlanetReading[] }) {
  return (
    <section className="panel p-5 sm:p-6">
      <SectionHeading
        eyebrow="Placement by placement"
        title="What each planet is doing in your chart"
        lede="A planet is a function, the sign is the style it runs in, and the house is where it shows up in your life."
      />
      <div className="grid gap-3 lg:grid-cols-2">
        {readings.map((r) => (
          <article key={r.planet} className="tile p-4">
            <div className="flex flex-wrap items-center gap-2">
              <PlanetDot planet={r.planet} size={10} />
              <h3 className="font-semibold">{r.headline}</h3>
              {r.dignity.tone === "strong" && (
                <Pill tone="good">{r.dignity.label}</Pill>
              )}
              {r.dignity.tone === "hard" && (
                <Pill tone="hard">{r.dignity.label}</Pill>
              )}
              {r.retrograde && r.planet !== "Rahu" && r.planet !== "Ketu" && (
                <Pill>↺ Retrograde</Pill>
              )}
            </div>

            <p className="mt-2 text-sm" style={{ color: "var(--ink-soft)" }}>
              {r.body}
            </p>

            {r.notes.map((note) => (
              <p
                key={note}
                className="mt-2 border-l-2 pl-3 text-sm"
                style={{ borderColor: "var(--accent)", color: "var(--ink-soft)" }}
              >
                {note}
              </p>
            ))}

            <Reference label="Technical detail">
              <dl className="grid gap-x-5 gap-y-1 sm:grid-cols-[auto_1fr]">
                <dt style={{ color: "var(--muted)" }}>Sign</dt>
                <dd>
                  {r.sign} (ruled by {r.dignity.sign_lord})
                </dd>
                <dt style={{ color: "var(--muted)" }}>Nakshatra</dt>
                <dd>{r.nakshatra}</dd>
                <dt style={{ color: "var(--muted)" }}>House</dt>
                <dd>{r.house ?? "—"}</dd>
                <dt style={{ color: "var(--muted)" }}>Dignity</dt>
                <dd>{r.dignity.label}</dd>
              </dl>
            </Reference>
          </article>
        ))}
      </div>
    </section>
  );
}
