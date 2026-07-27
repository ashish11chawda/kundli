"use client";

import { PLANET_COLOR } from "@/lib/planetColors";
import type { Chart, PlanetReading } from "@/lib/types";

/** Elements and modalities are how a chart's overall temperament is read.
 *  Both are pure functions of which signs the planets occupy. */
const ELEMENT_OF: Record<string, string> = {
  Aries: "Fire", Leo: "Fire", Sagittarius: "Fire",
  Taurus: "Earth", Virgo: "Earth", Capricorn: "Earth",
  Gemini: "Air", Libra: "Air", Aquarius: "Air",
  Cancer: "Water", Scorpio: "Water", Pisces: "Water",
};

const MODALITY_OF: Record<string, string> = {
  Aries: "Movable", Cancer: "Movable", Libra: "Movable", Capricorn: "Movable",
  Taurus: "Fixed", Leo: "Fixed", Scorpio: "Fixed", Aquarius: "Fixed",
  Gemini: "Dual", Virgo: "Dual", Sagittarius: "Dual", Pisces: "Dual",
};

const ELEMENT_MEANING: Record<string, string> = {
  Fire: "drive, action, impulse",
  Earth: "practicality, patience, results",
  Air: "ideas, communication, distance",
  Water: "feeling, intuition, attachment",
};

const MODALITY_MEANING: Record<string, string> = {
  Movable: "starts things",
  Fixed: "holds and sustains",
  Dual: "adapts and switches",
};

function tally(chart: Chart, mapping: Record<string, string>, keys: string[]) {
  const counts = Object.fromEntries(keys.map((k) => [k, 0])) as Record<string, number>;
  const members = Object.fromEntries(keys.map((k) => [k, [] as string[]]));

  for (const [planet, position] of Object.entries(chart.planets)) {
    const bucket = mapping[position.sign];
    if (bucket) {
      counts[bucket] += 1;
      members[bucket].push(planet);
    }
  }
  return { counts, members };
}

/** Counts across four named buckets is a magnitude comparison, so a single
 *  accent hue is correct here -- the category names carry identity, and a
 *  second categorical palette would compete with the planet colours. Each bar
 *  is also directly labelled with its count and its planets. */
function DistributionBar({
  title,
  lede,
  keys,
  counts,
  members,
  meanings,
  total,
}: {
  title: string;
  lede: string;
  keys: string[];
  counts: Record<string, number>;
  members: Record<string, string[]>;
  meanings: Record<string, string>;
  total: number;
}) {
  const max = Math.max(...keys.map((k) => counts[k]), 1);

  return (
    <div className="avoid-break">
      <h3 className="font-semibold">{title}</h3>
      <p className="mb-3 text-xs" style={{ color: "var(--muted)" }}>
        {lede}
      </p>
      <div className="space-y-2.5">
        {keys.map((key) => {
          const count = counts[key];
          const width = (count / max) * 100;
          return (
            <div key={key}>
              <div className="mb-1 flex items-baseline justify-between gap-3 text-xs">
                <span className="font-semibold">
                  {key}{" "}
                  <span className="font-normal" style={{ color: "var(--muted)" }}>
                    · {meanings[key]}
                  </span>
                </span>
                <span className="tabular-nums" style={{ color: "var(--muted)" }}>
                  {count} of {total}
                </span>
              </div>
              <div
                className="h-2.5 w-full overflow-hidden rounded-full"
                style={{ background: "var(--soft)" }}
              >
                <div
                  className="h-full rounded-full"
                  style={{
                    width: `${width}%`,
                    background: "var(--accent)",
                    minWidth: count > 0 ? "0.5rem" : 0,
                  }}
                />
              </div>
              {members[key].length > 0 && (
                <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>
                  {members[key].join(", ")}
                </p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function Temperament({ chart }: { chart: Chart }) {
  const elements = tally(chart, ELEMENT_OF, ["Fire", "Earth", "Air", "Water"]);
  const modalities = tally(chart, MODALITY_OF, ["Movable", "Fixed", "Dual"]);
  const total = Object.keys(chart.planets).length;

  const dominant = (["Fire", "Earth", "Air", "Water"] as const).reduce((a, b) =>
    elements.counts[a] >= elements.counts[b] ? a : b,
  );

  return (
    <div>
      <p className="mb-4 text-sm" style={{ color: "var(--ink-soft)" }}>
        Spread across the four elements and three modalities, your chart leans{" "}
        <strong>{dominant}</strong> — {ELEMENT_MEANING[dominant]}. A strong lean
        means that quality colours most of what you do; an even spread means no
        single mode dominates.
      </p>
      <div className="grid gap-6 sm:grid-cols-2">
        <DistributionBar
          title="Elements"
          lede="The raw material your chart is made of."
          keys={["Fire", "Earth", "Air", "Water"]}
          counts={elements.counts}
          members={elements.members}
          meanings={ELEMENT_MEANING}
          total={total}
        />
        <DistributionBar
          title="Modalities"
          lede="How that material tends to move."
          keys={["Movable", "Fixed", "Dual"]}
          counts={modalities.counts}
          members={modalities.members}
          meanings={MODALITY_MEANING}
          total={total}
        />
      </div>
    </div>
  );
}

/** Dignity is ordinal, so it gets a position on a track rather than a colour.
 *  Six discrete steps, weakest to strongest, with the planet's step marked. */
const DIGNITY_STEPS = [
  "debilitated", "enemy", "neutral", "friendly", "own sign", "exalted",
];

export function DignityScale({ reading }: { reading: PlanetReading }) {
  const index = DIGNITY_STEPS.indexOf(reading.dignity.status);

  return (
    <div className="flex items-center gap-2">
      <div className="flex gap-0.5" role="img"
           aria-label={`Dignity: ${reading.dignity.label}, step ${index + 1} of 6`}>
        {DIGNITY_STEPS.map((step, i) => (
          <span
            key={step}
            className="block h-1.5 w-3.5 rounded-sm"
            style={{
              background:
                i <= index
                  ? i <= 1
                    ? "var(--hard)"
                    : i >= 4
                      ? "var(--good)"
                      : "var(--muted)"
                  : "var(--soft)",
            }}
          />
        ))}
      </div>
      <span className="text-xs" style={{ color: "var(--muted)" }}>
        {reading.dignity.label}
      </span>
    </div>
  );
}

/** The 120-year cycle as one proportional band -- the single clearest way to
 *  show that chapters differ enormously in length. */
export function DashaBand({
  periods,
}: {
  periods: { lord: string; start: string; end: string }[];
}) {
  const first = new Date(periods[0].start).getTime();
  const last = new Date(periods[periods.length - 1].end).getTime();
  const span = last - first;
  const now = Date.now();

  return (
    <div className="avoid-break">
      <div
        className="flex h-9 w-full overflow-hidden rounded-lg"
        style={{ border: "1px solid var(--line)" }}
      >
        {periods.map((p) => {
          const start = new Date(p.start).getTime();
          const end = new Date(p.end).getTime();
          const share = (end - start) / span;
          const isNow = now >= start && now < end;
          return (
            <div
              key={`${p.lord}-${p.start}`}
              className="relative flex items-center justify-center text-[9px] font-bold text-white"
              style={{
                flex: `${share} 1 0`,
                background: PLANET_COLOR[p.lord] ?? "var(--muted)",
                // 2px surface gap between segments, per the mark spec.
                boxShadow: "inset -2px 0 0 var(--panel)",
                outline: isNow ? "2px solid var(--ink)" : undefined,
                outlineOffset: "-2px",
              }}
            >
              {share > 0.06 && p.lord.slice(0, 2)}
            </div>
          );
        })}
      </div>
      <div
        className="mt-1 flex justify-between text-xs tabular-nums"
        style={{ color: "var(--muted)" }}
      >
        <span>{new Date(first).getFullYear()} · birth</span>
        <span>{new Date(last).getFullYear()}</span>
      </div>
    </div>
  );
}
