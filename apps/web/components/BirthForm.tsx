"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { deleteProfile, loadProfiles, saveProfile, setActiveProfileId } from "@/lib/profiles";
import type { AyanamsaSystem, BirthInput, Place, Profile } from "@/lib/types";

const DEFAULT: BirthInput = {
  name: "",
  birth_date: "1990-03-14",
  birth_time: "04:25",
  time_known: true,
  latitude: 26.9124,
  longitude: 75.7873,
  place_label: "Jaipur, Rajasthan, IN",
  ayanamsa: "lahiri",
};

export function BirthForm() {
  const router = useRouter();
  const [form, setForm] = useState<BirthInput>(DEFAULT);
  const [places, setPlaces] = useState<Place[]>([]);
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [override, setOverride] = useState("");

  useEffect(() => setProfiles(loadProfiles()), []);

  // Place typeahead against the bundled city index.
  useEffect(() => {
    const query = form.place_label ?? "";
    if (query.trim().length < 2) return;

    const timer = setTimeout(async () => {
      try {
        const res = await fetch(`/api/places?q=${encodeURIComponent(query)}`);
        if (res.ok) setPlaces(await res.json());
      } catch {
        /* typeahead is optional; coordinates can be typed directly */
      }
    }, 180);

    return () => clearTimeout(timer);
  }, [form.place_label]);

  function pickPlace(label: string) {
    const hit = places.find((p) => p.label === label);
    setForm((f) => ({
      ...f,
      place_label: label,
      ...(hit ? { latitude: hit.latitude, longitude: hit.longitude } : {}),
    }));
  }

  function submit(event: React.FormEvent) {
    event.preventDefault();
    const birth: BirthInput = {
      ...form,
      birth_time: form.time_known && form.birth_time
        ? `${form.birth_time}:00`.slice(0, 8)
        : null,
      ...(override !== "" ? { tz_offset_override: Number(override) } : {}),
    };
    saveProfile(birth);
    router.push("/chart");
  }

  return (
    <div className="grid gap-6 md:grid-cols-[minmax(0,380px)_1fr]">
      <form onSubmit={submit} className="panel p-5">
        <h1 className="text-lg font-semibold">Your birth details</h1>
        <p className="mb-4 mt-1 text-sm" style={{ color: "var(--muted)" }}>
          All three matter, and time matters most — the sky shifts about one
          degree every four minutes.
        </p>

        <label className="mb-1 mt-3 block text-xs" style={{ color: "var(--muted)" }}>
          Name
        </label>
        <input
          className="field"
          value={form.name ?? ""}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          placeholder="Who is this chart for?"
        />

        <label className="mb-1 mt-3 block text-xs" style={{ color: "var(--muted)" }}>
          Date of birth
        </label>
        <input
          className="field"
          type="date"
          required
          value={form.birth_date}
          onChange={(e) => setForm({ ...form, birth_date: e.target.value })}
        />

        <label className="mb-1 mt-3 block text-xs" style={{ color: "var(--muted)" }}>
          Time of birth <span className="opacity-70">(clock time where you were born)</span>
        </label>
        <input
          className="field"
          type="time"
          disabled={!form.time_known}
          value={form.birth_time ?? ""}
          onChange={(e) => setForm({ ...form, birth_time: e.target.value })}
        />

        <label className="mt-3 flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={!form.time_known}
            onChange={(e) => setForm({ ...form, time_known: !e.target.checked })}
          />
          I don&apos;t know my birth time
        </label>
        {!form.time_known && (
          <p className="mt-2 text-xs" style={{ color: "var(--muted)" }}>
            That&apos;s fine. We&apos;ll leave out your rising sign and anything
            house-based rather than guess it, and show everything that stays
            reliable without a time.
          </p>
        )}

        <label className="mb-1 mt-3 block text-xs" style={{ color: "var(--muted)" }}>
          Birth place
        </label>
        <input
          className="field"
          list="place-options"
          value={form.place_label ?? ""}
          onChange={(e) => pickPlace(e.target.value)}
          placeholder="Start typing a city"
        />
        <datalist id="place-options">
          {places.map((p) => (
            <option key={p.label} value={p.label} />
          ))}
        </datalist>

        <div className="mt-3 grid grid-cols-2 gap-2">
          <div>
            <label className="mb-1 block text-xs" style={{ color: "var(--muted)" }}>
              Latitude
            </label>
            <input
              className="field" type="number" step="any" required
              value={form.latitude}
              onChange={(e) => setForm({ ...form, latitude: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="mb-1 block text-xs" style={{ color: "var(--muted)" }}>
              Longitude
            </label>
            <input
              className="field" type="number" step="any" required
              value={form.longitude}
              onChange={(e) => setForm({ ...form, longitude: Number(e.target.value) })}
            />
          </div>
        </div>

        <button
          type="button"
          onClick={() => setShowAdvanced((v) => !v)}
          className="mt-4 text-xs underline"
          style={{ color: "var(--muted)" }}
        >
          {showAdvanced ? "Hide" : "Show"} advanced settings
        </button>

        {showAdvanced && (
          <div className="mt-2">
            <label className="mb-1 block text-xs" style={{ color: "var(--muted)" }}>
              Ayanamsa — leave as Lahiri unless you know you want otherwise
            </label>
            <select
              className="field"
              value={form.ayanamsa}
              onChange={(e) =>
                setForm({ ...form, ayanamsa: e.target.value as AyanamsaSystem })
              }
            >
              <option value="lahiri">Lahiri — India&apos;s official standard</option>
              <option value="true_chitra">True Chitra Paksha</option>
              <option value="raman">Raman</option>
              <option value="kp">Krishnamurti (KP)</option>
            </select>

            <label className="mb-1 mt-3 block text-xs" style={{ color: "var(--muted)" }}>
              UTC offset override — only for pre-1956 Indian births
            </label>
            <input
              className="field" type="number" step="any" placeholder="e.g. 4.85"
              value={override}
              onChange={(e) => setOverride(e.target.value)}
            />
          </div>
        )}

        <button type="submit" className="btn mt-5 w-full">
          Show my kundli
        </button>
      </form>

      <div>
        <div
          className="panel overflow-hidden"
          style={{ background: "var(--bg-tint)" }}
        >
          <div className="p-5 sm:p-6">
            <p className="eyebrow">No astrologer required</p>
            <h2 className="mt-1 text-2xl font-semibold" style={{ lineHeight: 1.2 }}>
              Your actual birth chart, explained like you&apos;ve never seen one.
            </h2>
            <p className="mt-2 text-sm" style={{ color: "var(--ink-soft)" }}>
              Same maths a jyotish acharya uses — planet positions from NASA&apos;s
              ephemeris, accurate to the arcsecond. The difference is that
              everything here comes with a plain explanation, and you can check
              exactly how it was calculated.
            </p>
          </div>

          <div
            className="grid gap-px sm:grid-cols-3"
            style={{ background: "var(--line)", borderTop: "1px solid var(--line)" }}
          >
            {[
              {
                title: "Your big three",
                body: "Rising sign, Moon sign and birth star — plus why your sign isn't the one you knew.",
              },
              {
                title: "What stands out",
                body: "Exalted planets, retrogrades, stelliums. Only what's actually in your chart.",
              },
              {
                title: "Your life chapters",
                body: "The dasha timeline — scrub to any year, past or future, and see what's running.",
              },
            ].map((item) => (
              <div key={item.title} className="p-4" style={{ background: "var(--panel)" }}>
                <p className="text-sm font-semibold">{item.title}</p>
                <p className="mt-1 text-xs" style={{ color: "var(--muted)" }}>
                  {item.body}
                </p>
              </div>
            ))}
          </div>
        </div>

        <p className="mt-3 px-1 text-xs" style={{ color: "var(--muted)" }}>
          Nothing is sent anywhere or stored on a server — charts are computed on
          demand, and saved people stay in this browser.
        </p>

        {profiles.length > 0 && (
          <div className="panel mt-6 p-5">
            <h2 className="text-base font-semibold">Saved people</h2>
            <ul className="mt-3 space-y-2">
              {profiles.map((p) => (
                <li key={p.id} className="flex items-center justify-between gap-3">
                  <button
                    type="button"
                    className="text-left text-sm underline"
                    onClick={() => {
                      setActiveProfileId(p.id);
                      router.push("/chart");
                    }}
                  >
                    {p.label}
                    <span className="ml-2 text-xs" style={{ color: "var(--muted)" }}>
                      {p.birth.birth_date}
                      {p.birth.time_known ? ` · ${p.birth.birth_time?.slice(0, 5)}` : " · time unknown"}
                    </span>
                  </button>
                  <button
                    type="button"
                    className="text-xs"
                    style={{ color: "var(--muted)" }}
                    onClick={() => {
                      deleteProfile(p.id);
                      setProfiles(loadProfiles());
                    }}
                  >
                    Remove
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
