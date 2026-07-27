"use client";

import { PLANET_COLOR } from "@/lib/planetColors";

/** A collapsible "traditional reference" block.
 *
 * The engagement problem this solves: a beginner needs the plain reading first,
 * but the classical detail has to stay available or the app is just vibes.
 * Progressive disclosure lets both live on the page without the technical layer
 * being the first thing anyone hits.
 */
export function Reference({
  label = "Traditional reference",
  children,
}: {
  label?: string;
  children: React.ReactNode;
}) {
  return (
    <details className="mt-3">
      <summary
        className="inline-flex items-center gap-1.5 text-xs font-semibold"
        style={{ color: "var(--muted)" }}
      >
        <span aria-hidden>▸</span>
        {label}
      </summary>
      <div
        className="mt-2 rounded-lg border p-3 text-sm"
        style={{ borderColor: "var(--line)", color: "var(--ink-soft)" }}
      >
        {children}
      </div>
    </details>
  );
}

export function PlanetDot({ planet, size = 9 }: { planet: string; size?: number }) {
  return (
    <span
      aria-hidden
      className="inline-block shrink-0 rounded-full"
      style={{
        width: size,
        height: size,
        background: PLANET_COLOR[planet] ?? "var(--muted)",
      }}
    />
  );
}

export function PlanetName({ planet }: { planet: string }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <PlanetDot planet={planet} />
      {planet}
    </span>
  );
}

export function Pill({
  children,
  tone = "neutral",
}: {
  children: React.ReactNode;
  tone?: "neutral" | "good" | "hard" | "strong";
}) {
  const cls =
    tone === "good" || tone === "strong"
      ? "pill pill-good"
      : tone === "hard"
        ? "pill pill-hard"
        : "pill";
  return <span className={cls}>{children}</span>;
}

export function SectionHeading({
  eyebrow,
  title,
  lede,
}: {
  eyebrow?: string;
  title: string;
  lede?: React.ReactNode;
}) {
  return (
    <div className="mb-4">
      {eyebrow && <p className="eyebrow mb-1">{eyebrow}</p>}
      <h2 className="text-lg font-semibold">{title}</h2>
      {lede && (
        <p className="mt-1 text-sm" style={{ color: "var(--muted)" }}>
          {lede}
        </p>
      )}
    </div>
  );
}
