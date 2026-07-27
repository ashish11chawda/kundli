"use client";

import Link from "next/link";
import { useState } from "react";

import { EmptyState, ErrorPanel, Loading } from "@/components/EmptyState";
import { BigThree, Highlights, NakshatraCard, PlanetReadings } from "@/components/Insight";
import { KundliChart } from "@/components/KundliChart";
import { Term } from "@/components/Term";
import { PlanetDot, Pill, Reference, SectionHeading } from "@/components/ui";
import { GRAHA_ORDER } from "@/lib/types";
import { useChart } from "@/lib/useChart";
import { useGlossary } from "@/lib/useGlossary";

export default function ChartPage() {
  const { profile, chart, loading, error } = useChart();
  const glossary = useGlossary();
  const [varga, setVarga] = useState("D9");

  if (loading) return <Loading />;
  if (!profile) return <EmptyState message="No birth details yet." />;
  if (error) return <ErrorPanel message={error} />;
  if (!chart) return <ErrorPanel message="No chart returned." />;

  const insight = chart.insight;
  const name = profile.birth.name?.trim();

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="eyebrow">{name ? `${name}'s chart` : "Your chart"}</p>
          <h1 className="text-2xl font-semibold sm:text-3xl">
            {insight?.nakshatra
              ? `${insight.nakshatra.vibe}.`
              : "Your birth chart"}
          </h1>
          <p className="mt-1 max-w-xl text-sm" style={{ color: "var(--muted)" }}>
            A <Term k="kundli">kundli</Term> is a snapshot of the sky from your
            birthplace at the moment you were born. Hover any dotted word for a
            plain explanation.
          </p>
        </div>

        <Link href="/report?print=1" className="btn btn-ghost shrink-0 no-underline">
          ⤓ Download PDF
        </Link>
      </div>

      {chart.house_basis === "chandra_lagna" && (
        <div
          className="panel p-4 text-sm"
          style={{ borderLeft: "3px solid var(--accent)" }}
        >
          No birth time given, so your <Term k="lagna">rising sign</Term> is left
          out and houses are counted from the Moon instead. Everything about your
          planets and life chapters still holds.
        </div>
      )}

      {chart.time.advisories.map((advisory) => (
        <div
          key={advisory}
          className="panel p-4 text-sm"
          style={{ borderLeft: "3px solid var(--accent)" }}
        >
          {advisory}
        </div>
      ))}

      {insight && <BigThree insight={insight} />}
      {insight && <NakshatraCard insight={insight} />}
      {insight && <Highlights insight={insight} />}

      <section className="panel p-5 sm:p-6">
        <div className="grid gap-8 lg:grid-cols-2">
          <KundliChart
            houses={chart.houses}
            title="Your birth chart"
            subtitle="The main chart — the Rasi, or D1."
          />

          <div>
            <SectionHeading title="Where everything sits" />
            <div className="scroll-x">
              <table className="w-full text-sm">
                <thead>
                  <tr style={{ color: "var(--muted)" }}>
                    <th className="pb-2 text-left text-xs font-semibold uppercase">Planet</th>
                    <th className="pb-2 text-left text-xs font-semibold uppercase">Sign</th>
                    <th className="pb-2 text-left text-xs font-semibold uppercase">
                      <Term k="nakshatra">Star</Term>
                    </th>
                    <th className="pb-2 text-left text-xs font-semibold uppercase">State</th>
                  </tr>
                </thead>
                <tbody>
                  {GRAHA_ORDER.map((planet) => {
                    const p = chart.planets[planet];
                    const reading = insight?.planet_readings.find(
                      (r) => r.planet === planet,
                    );
                    return (
                      <tr key={planet} style={{ borderTop: "1px solid var(--line)" }}>
                        <td className="py-2">
                          <span className="inline-flex items-center gap-1.5 font-medium">
                            <PlanetDot planet={planet} />
                            {planet}
                          </span>
                        </td>
                        <td className="py-2">
                          {p.sign}{" "}
                          <span className="tabular-nums" style={{ color: "var(--muted)" }}>
                            {p.sign_degrees.toFixed(1)}°
                          </span>
                        </td>
                        <td className="py-2">
                          {p.nakshatra}
                          <span
                            className="block text-xs"
                            style={{ color: "var(--muted)" }}
                          >
                            pada {p.pada}
                          </span>
                        </td>
                        <td className="py-2">
                          <span className="flex flex-wrap gap-1">
                            {reading?.dignity.tone === "strong" && (
                              <Pill tone="good">{reading.dignity.label}</Pill>
                            )}
                            {reading?.dignity.tone === "hard" && (
                              <Pill tone="hard">{reading.dignity.label}</Pill>
                            )}
                            {p.retrograde && planet !== "Rahu" && planet !== "Ketu" && (
                              <Pill>↺</Pill>
                            )}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {insight && <PlanetReadings readings={insight.planet_readings} />}

      {chart.houses_explained && (
        <section className="panel p-5 sm:p-6">
          <SectionHeading
            eyebrow="Areas of life"
            title="Your 12 houses"
            lede="Each house is one part of life. Planets sitting in a house colour that part."
          />
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {chart.houses_explained.map((house) => (
              <div key={house.number} className="tile p-4">
                <div className="flex items-baseline justify-between gap-2">
                  <p className="font-semibold">
                    <span style={{ color: "var(--accent)" }}>{house.number}</span>{" "}
                    {house.area}
                  </p>
                  <span className="text-xs" style={{ color: "var(--muted)" }}>
                    {house.sign}
                  </span>
                </div>
                <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>
                  {house.plain}
                </p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {house.occupants.length ? (
                    house.occupants.map((planet) => (
                      <span
                        key={planet}
                        className="inline-flex items-center gap-1 text-sm font-medium"
                      >
                        <PlanetDot planet={planet} />
                        {planet}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs italic" style={{ color: "var(--muted)" }}>
                      empty — normal, there are more houses than planets
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="panel p-5 sm:p-6">
        <SectionHeading
          eyebrow="Zoom in"
          title="Divisional charts"
          lede="The same birth data re-cut to focus on one area of life. Read these alongside the main chart, never instead of it."
        />
        <select
          className="field mb-4 max-w-md"
          value={varga}
          onChange={(e) => setVarga(e.target.value)}
        >
          {Object.keys(chart.vargas).map((key) => {
            const meta = glossary?.vargas[key];
            return (
              <option key={key} value={key}>
                {key} {meta ? `${meta.name} — ${meta.plain.split(".")[0]}` : ""}
              </option>
            );
          })}
        </select>
        {chart.vargas[varga] && (
          <KundliChart
            houses={chart.vargas[varga]}
            title={`${varga} · ${glossary?.vargas[varga]?.name ?? ""}`}
            subtitle={glossary?.vargas[varga]?.plain}
          />
        )}
      </section>

      <section className="panel p-5 sm:p-6">
        <SectionHeading
          eyebrow="Under the hood"
          title="How this was calculated"
          lede="Shown because accuracy you can check is the point — most apps hide this."
        />
        <Reference label="Calculation details">
          <dl className="grid gap-x-6 gap-y-1.5 sm:grid-cols-[auto_1fr]">
            <dt style={{ color: "var(--muted)" }}>
              <Term k="ayanamsa">Ayanamsa</Term>
            </dt>
            <dd className="tabular-nums">
              {chart.ayanamsa.degrees.toFixed(4)}° ({chart.ayanamsa.system})
            </dd>
            <dt style={{ color: "var(--muted)" }}>Timezone applied</dt>
            <dd>
              {chart.time.tz_name}, UTC
              {chart.time.utc_offset_hours >= 0 ? "+" : ""}
              {chart.time.utc_offset_hours} ({chart.time.source})
            </dd>
            <dt style={{ color: "var(--muted)" }}>Moment in UTC</dt>
            <dd className="tabular-nums">{chart.time.utc_datetime}</dd>
            <dt style={{ color: "var(--muted)" }}>Ephemeris</dt>
            <dd>NASA JPL DE421 via Skyfield</dd>
          </dl>
        </Reference>
      </section>
    </div>
  );
}
