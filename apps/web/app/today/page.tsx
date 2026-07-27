"use client";

import { useEffect, useState } from "react";

import { ErrorPanel, Loading } from "@/components/EmptyState";
import { Term } from "@/components/Term";
import { getActiveProfile } from "@/lib/profiles";
import type { PanchangResponse } from "@/lib/types";

const fmtTime = (iso: string | null) =>
  iso
    ? new Date(iso).toLocaleTimeString(undefined, {
        hour: "2-digit", minute: "2-digit",
      })
    : "—";

export default function TodayPage() {
  const [date, setDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [panchang, setPanchang] = useState<PanchangResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [place, setPlace] = useState<{ lat: number; lon: number; label: string }>({
    lat: 26.9124, lon: 75.7873, label: "Jaipur",
  });

  // Default to the saved birth place; the panchang is location-dependent
  // because sunrise drives most of it.
  useEffect(() => {
    const profile = getActiveProfile();
    if (profile) {
      setPlace({
        lat: profile.birth.latitude,
        lon: profile.birth.longitude,
        label: profile.birth.place_label ?? "your birth place",
      });
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    (async () => {
      try {
        const res = await fetch(
          `/api/panchang?on=${date}&latitude=${place.lat}&longitude=${place.lon}`,
        );
        if (!res.ok) throw new Error((await res.json()).error ?? "Request failed");
        const data = (await res.json()) as PanchangResponse;
        if (!cancelled) {
          setPanchang(data);
          setError(null);
        }
      } catch (e) {
        if (!cancelled) {
          setError(e instanceof Error ? e.message : "Something went wrong");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [date, place.lat, place.lon]);

  return (
    <div className="space-y-6">
      <section className="panel p-5">
        <h1 className="text-lg font-semibold">
          <Term k="panchanga">Panchanga</Term> — the qualities of a day
        </h1>
        <p className="mb-4 mt-1 text-sm" style={{ color: "var(--muted)" }}>
          Five traditional measures that describe any day in the Indian calendar.
          Because they depend on sunrise, they are specific to a place — showing{" "}
          {place.label}.
        </p>
        <label className="mb-1 block text-xs" style={{ color: "var(--muted)" }}>
          Date
        </label>
        <input
          className="field max-w-xs"
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
      </section>

      {loading && <Loading what="the panchang" />}
      {error && <ErrorPanel message={error} />}

      {panchang && !loading && (
        <>
          <section className="panel p-5">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <Card
                term="tithi"
                label="Tithi"
                sub="lunar day"
                value={panchang.tithi.name}
                note={
                  panchang.tithi.paksha === "Shukla"
                    ? "waxing — the Moon is growing"
                    : "waning — the Moon is shrinking"
                }
              />
              <Card
                term="nakshatra"
                label="Nakshatra"
                sub="Moon's star group"
                value={panchang.nakshatra.name}
                note={`quarter ${panchang.nakshatra.pada} of 4`}
              />
              <Card
                term="yoga"
                label="Yoga"
                sub="Sun + Moon quality"
                value={panchang.yoga.name}
              />
              <Card
                term="karana"
                label="Karana"
                sub="half a lunar day"
                value={panchang.karana.name}
              />
              <Card
                term="vaara"
                label="Vaara"
                sub="weekday, sunrise to sunrise"
                value={panchang.vaara}
              />
              <Card
                label="Sun"
                sub="rise and set"
                value={`${fmtTime(panchang.sunrise)} – ${fmtTime(panchang.sunset)}`}
              />
            </div>
          </section>

          <section className="panel p-5">
            <h2 className="text-base font-semibold">Windows in the day</h2>
            <div className="mt-3 grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg p-4" style={{ background: "var(--soft)" }}>
                <h3 className="text-sm font-semibold">
                  <Term k="rahu kalam">Rahu Kalam</Term>
                </h3>
                <p className="mt-1 text-lg tabular-nums">
                  {panchang.rahu_kalam
                    ? `${fmtTime(panchang.rahu_kalam.start)} – ${fmtTime(panchang.rahu_kalam.end)}`
                    : "—"}
                </p>
                <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>
                  Traditionally avoided for starting anything important. Its
                  timing shifts daily with sunrise.
                </p>
              </div>
              <div className="rounded-lg p-4" style={{ background: "var(--soft)" }}>
                <h3 className="text-sm font-semibold">
                  <Term k="abhijit muhurat">Abhijit Muhurat</Term>
                </h3>
                <p className="mt-1 text-lg tabular-nums">
                  {panchang.abhijit_muhurat
                    ? `${fmtTime(panchang.abhijit_muhurat.start)} – ${fmtTime(panchang.abhijit_muhurat.end)}`
                    : "—"}
                </p>
                <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>
                  A short, traditionally auspicious window around midday —
                  considered a good time to begin things.
                </p>
              </div>
            </div>
            <p className="mt-4 text-xs" style={{ color: "var(--muted)" }}>
              Times are shown in your browser&apos;s timezone. The place used is{" "}
              {panchang.tz_name} (UTC
              {panchang.utc_offset_hours >= 0 ? "+" : ""}
              {panchang.utc_offset_hours}).
            </p>
          </section>
        </>
      )}
    </div>
  );
}

function Card({
  term, label, sub, value, note,
}: {
  term?: string;
  label: string;
  sub: string;
  value: string;
  note?: string;
}) {
  return (
    <div className="rounded-lg p-4" style={{ background: "var(--soft)" }}>
      <h3 className="text-sm font-semibold">
        {term ? <Term k={term}>{label}</Term> : label}
      </h3>
      <p className="text-xs" style={{ color: "var(--muted)" }}>{sub}</p>
      <p className="mt-2 text-lg">{value}</p>
      {note && (
        <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>{note}</p>
      )}
    </div>
  );
}
