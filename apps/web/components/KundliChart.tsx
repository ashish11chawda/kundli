"use client";

import { useState } from "react";

import { PLANET_COLOR } from "@/lib/planetColors";
import { GRAHA_ABBR, SIGNS, type House } from "@/lib/types";

/** North Indian: houses are FIXED in position, signs rotate with the lagna.
 *  House 1 is the top-centre diamond, and numbering runs anticlockwise. */
const NORTH_XY: [number, number][] = [
  [50, 26], [26, 13], [13, 26], [26, 50], [13, 74], [26, 87],
  [50, 74], [74, 87], [87, 74], [74, 50], [87, 26], [74, 13],
];

/** South Indian: SIGNS are fixed in a 4x4 ring, houses move.
 *  Grid position of each sign, Aries top-left-ish, running clockwise. */
const SOUTH_CELL: Record<string, [number, number]> = {
  Pisces: [0, 0], Aries: [1, 0], Taurus: [2, 0], Gemini: [3, 0],
  Aquarius: [0, 1], Cancer: [3, 1],
  Capricorn: [0, 2], Leo: [3, 2],
  Sagittarius: [0, 3], Scorpio: [1, 3], Libra: [2, 3], Virgo: [3, 3],
};

/** Planet abbreviations, each in its own colour so the same planet is
 *  recognisable at a glance across chart, tables and timeline. */
function Glyphs({ occupants, x, y }: { occupants: string[]; x: number; y: number }) {
  // Centre the row manually: SVG has no flexbox, and tspan inherits anchoring
  // from the parent text element.
  const step = 5.4;
  const start = x - ((occupants.length - 1) * step) / 2;

  return (
    <>
      {occupants.map((planet, i) => (
        <text
          key={planet}
          x={start + i * step}
          y={y}
          fontSize="4.6"
          fontWeight="700"
          textAnchor="middle"
          fill={PLANET_COLOR[planet] ?? "var(--ink)"}
        >
          {GRAHA_ABBR[planet] ?? planet}
        </text>
      ))}
    </>
  );
}

function NorthChart({ houses }: { houses: House[] }) {
  return (
    <svg viewBox="0 0 100 100" className="w-full max-w-sm" role="img"
         aria-label="North Indian style birth chart">
      <rect x="1" y="1" width="98" height="98" fill="none" stroke="var(--line)" />
      <line x1="1" y1="1" x2="99" y2="99" stroke="var(--line)" />
      <line x1="99" y1="1" x2="1" y2="99" stroke="var(--line)" />
      <polygon points="50,1 99,50 50,99 1,50" fill="none" stroke="var(--line)" />
      {houses.map((house, i) => {
        const [x, y] = NORTH_XY[i];
        return (
          <g key={house.number}>
            <text x={x} y={y - 4} fontSize="4" fill="var(--muted)" textAnchor="middle">
              {house.number}. {house.sign.slice(0, 3)}
            </text>
            <Glyphs occupants={house.occupants} x={x} y={y + 3.6} />
          </g>
        );
      })}
    </svg>
  );
}

function SouthChart({ houses }: { houses: House[] }) {
  const bySign = new Map(houses.map((h) => [h.sign, h]));

  return (
    <svg viewBox="0 0 100 100" className="w-full max-w-sm" role="img"
         aria-label="South Indian style birth chart">
      {SIGNS.map((sign) => {
        const [col, row] = SOUTH_CELL[sign];
        const x = col * 25;
        const y = row * 25;
        const house = bySign.get(sign);
        const isLagna = house?.number === 1;

        return (
          <g key={sign}>
            <rect x={x} y={y} width="25" height="25" fill="none" stroke="var(--line)" />
            {isLagna && (
              /* The lagna cell is marked with a corner slash, as is conventional. */
              <line x1={x} y1={y} x2={x + 8} y2={y + 8} stroke="var(--accent)"
                    strokeWidth="1.2" />
            )}
            <text x={x + 12.5} y={y + 7} fontSize="3.6" fill="var(--muted)"
                  textAnchor="middle">
              {house ? `${house.number}. ` : ""}{sign.slice(0, 3)}
            </text>
            {house && (
              <Glyphs occupants={house.occupants} x={x + 12.5} y={y + 15} />
            )}
          </g>
        );
      })}
    </svg>
  );
}

export function KundliChart({
  houses,
  title,
  subtitle,
}: {
  houses: House[];
  title: string;
  subtitle?: string;
}) {
  const [style, setStyle] = useState<"north" | "south">("north");

  return (
    <div>
      <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
        {title && <h2 className="text-base font-semibold">{title}</h2>}
        {/* Interactive control -- belongs on screen, not in the printed report. */}
        <div className="no-print flex gap-1 text-xs">
          {(["north", "south"] as const).map((option) => (
            <button
              key={option}
              type="button"
              onClick={() => setStyle(option)}
              className="rounded-md px-2 py-1"
              style={{
                background: style === option ? "var(--soft)" : "transparent",
                color: style === option ? "var(--ink)" : "var(--muted)",
                border: "1px solid var(--line)",
                fontWeight: style === option ? 600 : 400,
              }}
            >
              {option === "north" ? "North Indian" : "South Indian"}
            </button>
          ))}
        </div>
      </div>

      {subtitle && (
        <p className="mb-3 text-sm" style={{ color: "var(--muted)" }}>
          {subtitle}
        </p>
      )}

      {style === "north" ? (
        <NorthChart houses={houses} />
      ) : (
        <SouthChart houses={houses} />
      )}

      <p className="mt-3 text-xs" style={{ color: "var(--muted)" }}>
        {style === "north"
          ? "Houses stay in fixed positions and the signs rotate. House 1 is the top-centre diamond."
          : "Signs stay in fixed positions and the houses rotate. The marked corner is house 1."}
      </p>

      <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-xs">
        {Object.entries(GRAHA_ABBR).map(([planet, abbr]) => (
          <span key={planet} className="inline-flex items-center gap-1"
                style={{ color: "var(--muted)" }}>
            <span className="font-bold" style={{ color: PLANET_COLOR[planet] }}>
              {abbr}
            </span>
            {planet}
          </span>
        ))}
      </div>
    </div>
  );
}
