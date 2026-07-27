"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorPanel, Loading } from "@/components/EmptyState";
import { KundliChart } from "@/components/KundliChart";
import { DashaBand, DignityScale, Temperament } from "@/components/ReportCharts";
import { PlanetDot } from "@/components/ui";
import { GRAHA_ORDER } from "@/lib/types";
import { useChart } from "@/lib/useChart";
import { useGlossary } from "@/lib/useGlossary";

import "./report.css";

const fmtDate = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", {
    year: "numeric", month: "short", day: "numeric",
  });

const fmtTime = (iso: string | null) =>
  iso
    ? new Date(iso).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })
    : "—";

export default function ReportPage() {
  const { profile, chart, dasha, loading, error } = useChart();
  const glossary = useGlossary();
  const [printed, setPrinted] = useState(false);

  // ?print=1 opens the print dialog once everything has rendered. Waiting for
  // the glossary too, otherwise the terms appendix prints empty.
  useEffect(() => {
    if (printed || loading || !chart || !glossary) return;
    if (new URLSearchParams(window.location.search).get("print") !== "1") return;

    setPrinted(true);
    // A frame plus a tick, so fonts and SVG are laid out before the snapshot.
    const timer = setTimeout(() => window.print(), 400);
    return () => clearTimeout(timer);
  }, [printed, loading, chart, glossary]);

  if (loading) return <Loading what="your report" />;
  if (!profile) return <EmptyState message="No birth details yet." />;
  if (error) return <ErrorPanel message={error} />;
  if (!chart) return <ErrorPanel message="No chart returned." />;

  const insight = chart.insight;
  const birth = profile.birth;
  const name = birth.name?.trim() || "Unnamed";
  const generated = new Date().toLocaleDateString("en-GB", {
    year: "numeric", month: "long", day: "numeric",
  });

  // Terms actually used in this document, so the appendix teaches rather than dumps.
  const termKeys = [
    "kundli", "lagna", "rashi", "bhava", "graha", "nakshatra", "pada",
    "dasha", "mahadasha", "antardasha", "vimshottari", "panchanga",
    "tithi", "paksha", "yoga", "karana", "vaara", "rahu kalam",
    "abhijit muhurat", "varga", "navamsa", "ayanamsa", "sidereal",
  ];

  return (
    <div className="report">
      <div className="no-print mb-5 flex flex-wrap items-center gap-3">
        <button type="button" className="btn" onClick={() => window.print()}>
          Download PDF
        </button>
        <p className="text-sm" style={{ color: "var(--muted)" }}>
          Opens your browser&apos;s print dialog — choose{" "}
          <strong>Save as PDF</strong> as the destination.
        </p>
      </div>

      {/* Repeats on every printed page (Chrome repeats fixed elements). */}
      <div className="running-footer">
        <div className="flex justify-between">
          <span>{name} · Vedic birth chart</span>
          <span>Computed from NASA JPL ephemerides · {generated}</span>
        </div>
      </div>

      {/* ---------- cover ---------- */}
      <div className="cover">
        <p className="eyebrow">Insights report</p>
        <h1 className="mt-2 font-semibold">{name}</h1>
        <p className="mt-3 max-w-md text-base" style={{ color: "var(--ink-soft)" }}>
          A reading of your Vedic birth chart — what the sky looked like from{" "}
          {birth.place_label ?? "your birthplace"} at the moment you were born,
          and what the tradition makes of it.
        </p>

        {insight && (
          <div className="mt-8">
            <p className="pull">
              <strong>{insight.nakshatra?.vibe ?? "Your chart"}.</strong>{" "}
              {insight.big_three[0].value !== "Unknown — no birth time"
                ? `${insight.big_three[0].value} rising, ${insight.big_three[1].value} moon, born under ${insight.nakshatra?.name}.`
                : `${insight.big_three[1].value} moon, born under ${insight.nakshatra?.name}.`}
            </p>
          </div>
        )}

        <dl className="stat-grid mt-8">
          <div className="stat">
            <dt>Born</dt>
            <dd>{fmtDate(birth.birth_date)}</dd>
          </div>
          <div className="stat">
            <dt>Time</dt>
            <dd>
              {birth.time_known ? birth.birth_time?.slice(0, 5) : "Not known"}
            </dd>
          </div>
          <div className="stat">
            <dt>Place</dt>
            <dd style={{ fontSize: "0.85rem" }}>{birth.place_label ?? "—"}</dd>
          </div>
          <div className="stat">
            <dt>Ayanamsa</dt>
            <dd style={{ fontSize: "0.85rem" }}>
              {chart.ayanamsa.system} {chart.ayanamsa.degrees.toFixed(2)}°
            </dd>
          </div>
        </dl>

        <p className="mt-6 text-xs" style={{ color: "var(--muted)" }}>
          Generated {generated}. For reflection and self-understanding — not
          medical, legal or financial advice, and nothing here is fixed or fated.
        </p>
      </div>

      {/* ---------- 01 birth data ---------- */}
      <section className="report-section">
        <div className="section-head">
          <h2 className="font-semibold">The data this is built on</h2>
        </div>

        <div className="panel p-4 avoid-break">
          <dl className="grid gap-x-8 gap-y-1 text-sm sm:grid-cols-[auto_1fr]">
            <dt style={{ color: "var(--muted)" }}>Date</dt>
            <dd>{fmtDate(birth.birth_date)}</dd>
            <dt style={{ color: "var(--muted)" }}>Time</dt>
            <dd>
              {birth.time_known
                ? `${birth.birth_time?.slice(0, 5)} local clock time`
                : "Not known — see note below"}
            </dd>
            <dt style={{ color: "var(--muted)" }}>Place</dt>
            <dd>
              {birth.place_label ?? "—"} ({birth.latitude.toFixed(4)}°,{" "}
              {birth.longitude.toFixed(4)}°)
            </dd>
            <dt style={{ color: "var(--muted)" }}>Timezone applied</dt>
            <dd>
              {chart.time.tz_name}, UTC
              {chart.time.utc_offset_hours >= 0 ? "+" : ""}
              {chart.time.utc_offset_hours}{" "}
              <span style={{ color: "var(--muted)" }}>({chart.time.source})</span>
            </dd>
            <dt style={{ color: "var(--muted)" }}>Ayanamsa</dt>
            <dd>
              {chart.ayanamsa.system}, {chart.ayanamsa.degrees.toFixed(4)}°
            </dd>
          </dl>

          {chart.house_basis === "chandra_lagna" && (
            <p
              className="mt-3 border-l-2 pl-3 text-sm"
              style={{ borderColor: "var(--accent)" }}
            >
              No birth time was given, so the rising sign is omitted and houses
              are counted from the Moon. Planet positions and the dasha timeline
              are unaffected.
            </p>
          )}

          {chart.time.advisories.map((a) => (
            <p
              key={a}
              className="mt-3 border-l-2 pl-3 text-sm"
              style={{ borderColor: "var(--accent)" }}
            >
              {a}
            </p>
          ))}
        </div>
      </section>

      {/* ---------- 02 big three ---------- */}
      {insight && (
        <section className="report-section avoid-break">
          <div className="section-head">
            <h2 className="font-semibold">Your big three</h2>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {insight.big_three.map((item) => (
              <div key={item.label} className="panel report-card p-3">
                <p className="eyebrow">{item.label}</p>
                <p className="text-lg font-semibold">{item.value}</p>
                <p className="text-xs" style={{ color: "var(--muted)" }}>
                  {item.sanskrit}
                </p>
                <p className="mt-1.5 text-xs" style={{ color: "var(--ink-soft)" }}>
                  {item.why}
                </p>
              </div>
            ))}
          </div>
          <p className="mt-3 text-sm" style={{ color: "var(--ink-soft)" }}>
            {insight.western_bridge.note}
          </p>
        </section>
      )}

      {/* ---------- 03 birth star ---------- */}
      {insight?.nakshatra && (
        <section className="report-section avoid-break">
          <div className="section-head">
            <h2 className="font-semibold">
              Birth star — {insight.nakshatra.name}
            </h2>
          </div>
          <div className="panel p-4">
            <p className="font-semibold" style={{ color: "var(--accent)" }}>
              {insight.nakshatra.vibe}
            </p>
            <p className="mt-1.5 text-sm">{insight.nakshatra.plain}</p>
            <dl className="mt-3 grid gap-x-8 gap-y-1 text-xs sm:grid-cols-[auto_1fr]"
                style={{ color: "var(--muted)" }}>
              <dt>Symbol</dt><dd>{insight.nakshatra.symbol}</dd>
              <dt>Deity</dt><dd>{insight.nakshatra.deity}</dd>
              <dt>Ruling planet</dt><dd>{insight.nakshatra.lord}</dd>
            </dl>
          </div>
        </section>
      )}

      {/* ---------- 04 temperament ---------- */}
      <section className="report-section page-break">
        <div className="section-head">
          <h2 className="font-semibold">The shape of your chart</h2>
        </div>
        <Temperament chart={chart} />
      </section>

      {/* ---------- 05 findings ---------- */}
      {insight && insight.highlights.length > 0 && (
        <section className="report-section avoid-break">
          <div className="section-head">
            <h2 className="font-semibold">Key findings</h2>
          </div>
          <p className="mb-1 text-sm" style={{ color: "var(--muted)" }}>
            Patterns that are genuinely present in this chart. A plain chart
            honestly produces a short list — nothing is padded.
          </p>
          {insight.highlights.map((h, i) => (
            <div key={h.title} className="finding report-card">
              <span className="finding-index">
                {String(i + 1).padStart(2, "0")}
              </span>
              <div>
                <h3 className="font-semibold">{h.title}</h3>
                <p className="text-sm" style={{ color: "var(--ink-soft)" }}>
                  {h.body}
                </p>
              </div>
            </div>
          ))}
        </section>
      )}

      {/* ---------- 06 chart ---------- */}
      <section className="report-section page-break">
        <div className="section-head">
          <h2 className="font-semibold">Rasi chart (D1)</h2>
        </div>
        <div className="avoid-break">
          <KundliChart houses={chart.houses} title="" />
        </div>
      </section>

      {/* ---------- 07 planets ---------- */}
      <section className="report-section avoid-break">
        <div className="section-head">
          <h2 className="font-semibold">Planetary positions</h2>
        </div>
        <table className="w-full text-sm">
          <thead>
            <tr style={{ color: "var(--muted)", borderBottom: "1px solid var(--line)" }}>
              <th className="pb-1 text-left text-xs uppercase">Planet</th>
              <th className="pb-1 text-left text-xs uppercase">Sign</th>
              <th className="pb-1 text-right text-xs uppercase">Degree</th>
              <th className="pb-1 text-left text-xs uppercase">Nakshatra</th>
              <th className="pb-1 text-center text-xs uppercase">Pada</th>
              <th className="pb-1 text-center text-xs uppercase">House</th>
              <th className="pb-1 text-left text-xs uppercase">Dignity</th>
            </tr>
          </thead>
          <tbody>
            {GRAHA_ORDER.map((planet) => {
              const p = chart.planets[planet];
              const r = insight?.planet_readings.find((x) => x.planet === planet);
              return (
                <tr key={planet} style={{ borderBottom: "1px solid var(--line)" }}>
                  <td className="py-1">
                    <span className="inline-flex items-center gap-1.5">
                      <PlanetDot planet={planet} size={7} />
                      {planet}
                      {p.retrograde && planet !== "Rahu" && planet !== "Ketu" && (
                        <span style={{ color: "var(--muted)" }}>℞</span>
                      )}
                    </span>
                  </td>
                  <td className="py-1">{p.sign}</td>
                  <td className="py-1 text-right tabular-nums">
                    {p.sign_degrees.toFixed(2)}°
                  </td>
                  <td className="py-1">{p.nakshatra}</td>
                  <td className="py-1 text-center tabular-nums">{p.pada}</td>
                  <td className="py-1 text-center tabular-nums">{r?.house ?? "—"}</td>
                  <td className="py-1">{r?.dignity.label ?? "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="mt-2 text-xs" style={{ color: "var(--muted)" }}>
          ℞ marks a planet retrograde at birth. Rahu and Ketu are always
          retrograde and are not marked.
        </p>
      </section>

      {/* ---------- 08 readings ---------- */}
      {insight && (
        <section className="report-section page-break">
          <div className="section-head">
            <h2 className="font-semibold">Placement by placement</h2>
          </div>
          <p className="mb-3 text-sm" style={{ color: "var(--muted)" }}>
            A planet is a function, the sign is the style it runs in, and the
            house is where it shows up. The scale on each shows how comfortably
            that planet sits in its sign — weakest to strongest.
          </p>
          {insight.planet_readings.map((r) => (
            <div
              key={r.planet}
              className="report-card mb-3 pb-3"
              style={{ borderBottom: "1px solid var(--line)" }}
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="flex items-center gap-1.5 font-semibold">
                  <PlanetDot planet={r.planet} size={8} />
                  {r.headline}
                  {r.retrograde && r.planet !== "Rahu" && r.planet !== "Ketu" && (
                    <span className="text-xs font-normal"
                          style={{ color: "var(--muted)" }}>
                      ℞ retrograde
                    </span>
                  )}
                </h3>
                <DignityScale reading={r} />
              </div>
              <p className="mt-1 text-sm" style={{ color: "var(--ink-soft)" }}>
                {r.body}
              </p>
              {r.notes.map((note) => (
                <p key={note} className="mt-1.5 border-l-2 pl-2 text-sm"
                   style={{ borderColor: "var(--accent)", color: "var(--ink-soft)" }}>
                  {note}
                </p>
              ))}
            </div>
          ))}
        </section>
      )}

      {/* ---------- houses ---------- */}
      {chart.houses_explained && (
        <section className="report-section page-break">
          <div className="section-head">
            <h2 className="font-semibold">The twelve houses</h2>
          </div>
          <table className="w-full text-sm">
            <thead>
              <tr style={{ color: "var(--muted)", borderBottom: "1px solid var(--line)" }}>
                <th className="pb-1 text-left text-xs uppercase">#</th>
                <th className="pb-1 text-left text-xs uppercase">Sign</th>
                <th className="pb-1 text-left text-xs uppercase">Area of life</th>
                <th className="pb-1 text-left text-xs uppercase">Planets</th>
              </tr>
            </thead>
            <tbody>
              {chart.houses_explained.map((h) => (
                <tr key={h.number} style={{ borderBottom: "1px solid var(--line)" }}>
                  <td className="py-1 tabular-nums">{h.number}</td>
                  <td className="py-1">{h.sign}</td>
                  <td className="py-1">
                    {h.area}
                    <span className="block text-xs" style={{ color: "var(--muted)" }}>
                      {h.plain}
                    </span>
                  </td>
                  <td className="py-1">
                    {h.occupants.length ? h.occupants.join(", ") : (
                      <span style={{ color: "var(--muted)" }}>—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {/* ---------- dasha ---------- */}
      {dasha && (
        <section className="report-section page-break">
          <div className="section-head">
            <h2 className="font-semibold">Vimshottari dasha — life chapters</h2>
          </div>
          <p className="mb-3 text-sm" style={{ color: "var(--muted)" }}>
            Born partway through a {dasha.birth_lord} period, with{" "}
            {dasha.balance_years.toFixed(2)} years of it remaining at birth.
          </p>
          <div className="mb-4">
            <DashaBand periods={dasha.periods} />
          </div>
          <table className="w-full text-sm">
            <thead>
              <tr style={{ color: "var(--muted)", borderBottom: "1px solid var(--line)" }}>
                <th className="pb-1 text-left text-xs uppercase">Mahadasha</th>
                <th className="pb-1 text-left text-xs uppercase">From</th>
                <th className="pb-1 text-left text-xs uppercase">To</th>
                <th className="pb-1 text-left text-xs uppercase">Theme</th>
              </tr>
            </thead>
            <tbody>
              {dasha.periods.map((p) => (
                <tr key={`${p.lord}-${p.start}`}
                    style={{ borderBottom: "1px solid var(--line)" }}>
                  <td className="py-1">
                    <span className="inline-flex items-center gap-1.5">
                      <PlanetDot planet={p.lord} size={7} />
                      {p.lord}
                    </span>
                  </td>
                  <td className="py-1 tabular-nums">{fmtDate(p.start)}</td>
                  <td className="py-1 tabular-nums">{fmtDate(p.end)}</td>
                  <td className="py-1 text-xs" style={{ color: "var(--muted)" }}>
                    {glossary?.dasha_themes[p.lord]?.split(".")[0]}.
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Antardashas for the period running now -- the detail people
              actually want, without printing all 81 sub-periods. */}
          {(() => {
            const now = Date.now();
            const active = dasha.periods.find(
              (p) => now >= new Date(p.start).getTime() && now < new Date(p.end).getTime(),
            );
            if (!active?.children.length) return null;
            return (
              <div className="mt-5 avoid-break">
                <h3 className="mb-2 font-semibold">
                  Sub-periods within the current {active.lord} chapter
                </h3>
                <table className="w-full text-sm">
                  <thead>
                    <tr style={{ color: "var(--muted)", borderBottom: "1px solid var(--line)" }}>
                      <th className="pb-1 text-left text-xs uppercase">Antardasha</th>
                      <th className="pb-1 text-left text-xs uppercase">From</th>
                      <th className="pb-1 text-left text-xs uppercase">To</th>
                    </tr>
                  </thead>
                  <tbody>
                    {active.children.map((c) => (
                      <tr key={`${c.lord}-${c.start}`}
                          style={{ borderBottom: "1px solid var(--line)" }}>
                        <td className="py-1">{active.lord} / {c.lord}</td>
                        <td className="py-1 tabular-nums">{fmtDate(c.start)}</td>
                        <td className="py-1 tabular-nums">{fmtDate(c.end)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            );
          })()}
        </section>
      )}

      {/* ---------- divisional charts ---------- */}
      <section className="report-section page-break">
        <div className="section-head">
          <h2 className="font-semibold">Divisional charts</h2>
        </div>
        <div className="grid gap-6 sm:grid-cols-2">
          {["D9", "D10"].map((key) =>
            chart.vargas[key] ? (
              <div key={key} className="avoid-break">
                <KundliChart
                  houses={chart.vargas[key]}
                  title={`${key} · ${glossary?.vargas[key]?.name ?? ""}`}
                  subtitle={glossary?.vargas[key]?.plain}
                />
              </div>
            ) : null,
          )}
        </div>
      </section>

      {/* ---------- panchanga ---------- */}
      <section className="report-section avoid-break">
        <div className="section-head">
          <h2 className="font-semibold">Panchanga at birth</h2>
        </div>
        <dl className="grid gap-x-8 gap-y-1 text-sm sm:grid-cols-[auto_1fr]">
          <dt style={{ color: "var(--muted)" }}>Tithi</dt>
          <dd>{chart.panchanga.tithi.name}</dd>
          <dt style={{ color: "var(--muted)" }}>Nakshatra</dt>
          <dd>
            {chart.panchanga.nakshatra.name}, pada {chart.panchanga.nakshatra.pada}
          </dd>
          <dt style={{ color: "var(--muted)" }}>Yoga</dt>
          <dd>{chart.panchanga.yoga.name}</dd>
          <dt style={{ color: "var(--muted)" }}>Karana</dt>
          <dd>{chart.panchanga.karana.name}</dd>
          <dt style={{ color: "var(--muted)" }}>Vaara</dt>
          <dd>{chart.panchanga.vaara}</dd>
          <dt style={{ color: "var(--muted)" }}>Sunrise / sunset</dt>
          <dd>
            {fmtTime(chart.panchanga.sunrise)} / {fmtTime(chart.panchanga.sunset)}
          </dd>
          <dt style={{ color: "var(--muted)" }}>Rahu Kalam</dt>
          <dd>
            {chart.panchanga.rahu_kalam
              ? `${fmtTime(chart.panchanga.rahu_kalam.start)} – ${fmtTime(chart.panchanga.rahu_kalam.end)}`
              : "—"}
          </dd>
          <dt style={{ color: "var(--muted)" }}>Abhijit Muhurat</dt>
          <dd>
            {chart.panchanga.abhijit_muhurat
              ? `${fmtTime(chart.panchanga.abhijit_muhurat.start)} – ${fmtTime(chart.panchanga.abhijit_muhurat.end)}`
              : "—"}
          </dd>
        </dl>
        <p className="mt-2 text-xs" style={{ color: "var(--muted)" }}>
          Times shown in the reader&apos;s local timezone.
        </p>
      </section>

      {/* ---------- glossary ---------- */}
      {glossary && (
        <section className="report-section page-break">
          <div className="section-head">
            <h2 className="font-semibold">Glossary</h2>
          </div>
          <p className="mb-3 text-sm" style={{ color: "var(--muted)" }}>
            Every term used in this report.
          </p>
          <dl className="text-sm">
            {termKeys
              .filter((k) => glossary.terms[k])
              .map((k) => (
                <div key={k} className="mb-2 avoid-break">
                  <dt className="font-semibold capitalize">{k}</dt>
                  <dd style={{ color: "var(--ink-soft)" }}>{glossary.terms[k]}</dd>
                </div>
              ))}
          </dl>
        </section>
      )}

      {/* ---------- provenance ---------- */}
      <section className="report-section avoid-break">
        <div className="section-head">
          <h2 className="font-semibold">How this was calculated</h2>
        </div>
        <p className="text-sm" style={{ color: "var(--ink-soft)" }}>
          Planetary positions are computed from NASA JPL DE421 ephemerides via
          Skyfield, accurate to well under an arcsecond. Sidereal longitudes use
          the <strong>{chart.ayanamsa.system}</strong> ayanamsa
          ({chart.ayanamsa.degrees.toFixed(4)}° at the moment of birth) — Lahiri
          is the Government of India standard. Houses are whole-sign. The
          Vimshottari dasha is derived from the Moon&apos;s exact position within
          its nakshatra, using a 365.25-day year.
        </p>
        <p className="mt-2 text-sm" style={{ color: "var(--ink-soft)" }}>
          The birth moment resolved to{" "}
          <span className="tabular-nums">{chart.time.utc_datetime}</span> UTC using{" "}
          {chart.time.tz_name}
          {chart.time.source === "override"
            ? " with a manual offset override."
            : ", with the historical offset in force on that date."}
        </p>
        <p className="mt-3 text-xs" style={{ color: "var(--muted)" }}>
          This report is for reflection and self-understanding. It is not medical,
          legal or financial advice, and nothing in it is fixed or fated.
          Interpretations are composed from classical rules applied to the
          computed positions above.
        </p>
      </section>
    </div>
  );
}
