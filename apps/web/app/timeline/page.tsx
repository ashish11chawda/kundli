"use client";

import { useMemo, useState } from "react";

import { EmptyState, ErrorPanel, Loading } from "@/components/EmptyState";
import { Term } from "@/components/Term";
import { PlanetDot, SectionHeading } from "@/components/ui";
import { PLANET_COLOR } from "@/lib/planetColors";
import { useChart } from "@/lib/useChart";
import { useGlossary } from "@/lib/useGlossary";
import { GRAHA_ABBR, type DashaPeriod } from "@/lib/types";

const fmtDate = (iso: string) =>
  new Date(iso).toLocaleDateString(undefined, {
    year: "numeric", month: "short", day: "numeric",
  });

function findActive(periods: DashaPeriod[], at: number): DashaPeriod | undefined {
  return periods.find(
    (p) => at >= new Date(p.start).getTime() && at < new Date(p.end).getTime(),
  );
}

export default function TimelinePage() {
  const { profile, dasha, loading, error } = useChart();
  const glossary = useGlossary();
  const [scrub, setScrub] = useState(() => new Date().toISOString().slice(0, 10));
  const [selected, setSelected] = useState<number | null>(null);

  const scrubTime = useMemo(() => new Date(scrub).getTime(), [scrub]);

  if (loading) return <Loading what="your life chapters" />;
  if (!profile) return <EmptyState message="No birth details yet." />;
  if (error) return <ErrorPanel message={error} />;
  if (!dasha) return <ErrorPanel message="No dasha data returned." />;

  const activeAtScrub = findActive(dasha.periods, scrubTime);
  const activeNow = findActive(dasha.periods, Date.now());
  const totalSpan =
    new Date(dasha.periods[dasha.periods.length - 1].end).getTime() -
    new Date(dasha.periods[0].start).getTime();
  const openIndex =
    selected ??
    (activeAtScrub ? dasha.periods.indexOf(activeAtScrub) : 0);
  const open = dasha.periods[openIndex];

  return (
    <div className="space-y-6">
      <section className="panel p-5">
        <h1 className="text-lg font-semibold">
          Your life chapters — past, present and future
        </h1>
        <p className="mt-1 text-sm" style={{ color: "var(--muted)" }}>
          Indian astrology divides life into chapters called{" "}
          <Term k="dasha">dashas</Term>, each ruled by one planet, running in a
          fixed <Term k="vimshottari">120-year cycle</Term>. Which chapter you
          were born into depends on exactly where your Moon was — which is why
          your birth date and time matter here.
        </p>

        {activeNow && (
          <div className="mt-4 rounded-lg p-4" style={{ background: "var(--soft)" }}>
            <h2 className="text-sm font-semibold">
              Right now: your {activeNow.lord} chapter
            </h2>
            <p className="mt-1 text-sm" style={{ color: "var(--muted)" }}>
              {glossary?.dasha_themes[activeNow.lord]}
            </p>
            <p className="mt-2 text-xs" style={{ color: "var(--muted)" }}>
              Running {fmtDate(activeNow.start)} to {fmtDate(activeNow.end)}.
            </p>
          </div>
        )}

        <p className="mt-4 text-sm" style={{ color: "var(--muted)" }}>
          You were born partway through a <strong>{dasha.birth_lord}</strong>{" "}
          chapter, with {dasha.balance_years.toFixed(1)} years of it still to run.
        </p>
      </section>

      <section className="panel p-5">
        <label className="mb-1 block text-xs" style={{ color: "var(--muted)" }}>
          Drag to any date — past or future — to see what was or will be running
        </label>
        <input
          className="field max-w-xs"
          type="date"
          value={scrub}
          onChange={(e) => {
            setScrub(e.target.value);
            setSelected(null);
          }}
        />

        {/* A proportional band: each chapter's width is its real length, so a
            19-year Saturn period visibly dwarfs a 6-year Sun one. Equal-height
            rows hid the single most striking thing about the cycle. */}
        <div className="mt-5">
          <div
            className="flex h-14 w-full overflow-hidden rounded-xl"
            style={{ border: "1px solid var(--line)" }}
          >
            {dasha.periods.map((period, i) => {
              const start = new Date(period.start).getTime();
              const end = new Date(period.end).getTime();
              const isAtScrub = scrubTime >= start && scrubTime < end;
              const isPast = end < Date.now();
              const share = (end - start) / totalSpan;

              return (
                <button
                  key={`${period.lord}-${period.start}`}
                  type="button"
                  onClick={() => {
                    setSelected(i);
                    setScrub(new Date(start + (end - start) / 2).toISOString().slice(0, 10));
                  }}
                  title={`${period.lord}: ${fmtDate(period.start)} – ${fmtDate(period.end)}`}
                  className="relative flex items-center justify-center overflow-hidden text-[10px] font-bold text-white transition-opacity"
                  style={{
                    flex: `${share} 1 0`,
                    background: PLANET_COLOR[period.lord] ?? "var(--muted)",
                    opacity: isPast && !isAtScrub ? 0.45 : 1,
                    boxShadow: isAtScrub ? "inset 0 0 0 3px var(--ink)" : undefined,
                  }}
                >
                  {share > 0.055 && GRAHA_ABBR[period.lord]}
                </button>
              );
            })}
          </div>
          <div className="mt-1 flex justify-between text-xs" style={{ color: "var(--muted)" }}>
            <span>{new Date(dasha.periods[0].start).getFullYear()}</span>
            <span>born</span>
            <span>
              {new Date(dasha.periods[dasha.periods.length - 1].end).getFullYear()}
            </span>
          </div>
        </div>

        <div className="mt-5 space-y-1.5">
          {dasha.periods.map((period, i) => {
            const start = new Date(period.start).getTime();
            const end = new Date(period.end).getTime();
            const isAtScrub = scrubTime >= start && scrubTime < end;
            const isPast = end < Date.now();
            const years = (end - start) / (1000 * 60 * 60 * 24 * 365.25);

            return (
              <button
                key={`${period.lord}-${period.start}`}
                type="button"
                onClick={() => setSelected(i)}
                className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm"
                style={{
                  background: isAtScrub ? "var(--soft)" : "transparent",
                  border: `1px solid ${isAtScrub ? "var(--accent)" : "transparent"}`,
                  opacity: isPast && !isAtScrub ? 0.62 : 1,
                }}
              >
                <PlanetDot planet={period.lord} size={11} />
                <strong className="w-20 shrink-0">{period.lord}</strong>
                <span className="tabular-nums" style={{ color: "var(--muted)" }}>
                  {fmtDate(period.start)} – {fmtDate(period.end)}
                </span>
                <span
                  className="ml-auto shrink-0 tabular-nums text-xs"
                  style={{ color: "var(--muted)" }}
                >
                  {years.toFixed(0)}y
                </span>
                {isAtScrub && (
                  <span className="shrink-0 text-xs font-bold" style={{ color: "var(--accent)" }}>
                    ←
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </section>

      {open && (
        <section className="panel p-5">
          <h2 className="text-base font-semibold">
            Inside the {open.lord} chapter
          </h2>
          <p className="mt-1 text-sm" style={{ color: "var(--muted)" }}>
            {glossary?.dasha_themes[open.lord]}
          </p>
          <p className="mt-2 text-xs" style={{ color: "var(--muted)" }}>
            These smaller <Term k="antardasha">antardasha</Term> periods are the
            finer texture within the big chapter — each blends its own planet
            with the chapter&apos;s ruler.
          </p>

          <div className="scroll-x mt-3">
            <table className="w-full text-sm">
              <thead>
                <tr style={{ color: "var(--muted)" }}>
                  <th className="pb-2 text-left text-xs font-semibold uppercase">Period</th>
                  <th className="pb-2 text-left text-xs font-semibold uppercase">From</th>
                  <th className="pb-2 text-left text-xs font-semibold uppercase">To</th>
                  <th className="pb-2 text-left text-xs font-semibold uppercase">Flavour</th>
                </tr>
              </thead>
              <tbody>
                {open.children.map((child) => {
                  const isActive =
                    scrubTime >= new Date(child.start).getTime() &&
                    scrubTime < new Date(child.end).getTime();
                  return (
                    <tr
                      key={`${child.lord}-${child.start}`}
                      style={{
                        borderTop: "1px solid var(--line)",
                        color: isActive ? "var(--accent)" : undefined,
                        fontWeight: isActive ? 600 : undefined,
                      }}
                    >
                      <td className="py-2">
                        {open.lord} / {child.lord}
                      </td>
                      <td className="py-2 tabular-nums">{fmtDate(child.start)}</td>
                      <td className="py-2 tabular-nums">{fmtDate(child.end)}</td>
                      <td className="py-2 text-xs" style={{ color: "var(--muted)" }}>
                        {glossary?.dasha_themes[child.lord]?.split(".")[0]}.
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
