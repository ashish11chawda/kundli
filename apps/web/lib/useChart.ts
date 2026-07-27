"use client";

import { useEffect, useState } from "react";

import { getActiveProfile } from "./profiles";
import type { Chart, DashaResponse, Profile } from "./types";

interface ChartState {
  profile: Profile | null;
  chart: Chart | null;
  dasha: DashaResponse | null;
  loading: boolean;
  error: string | null;
}

/** Loads the active profile's chart and dasha together.
 *
 * Both come from the same birth data, and every screen needs at least one of
 * them, so they are fetched as a pair rather than screen by screen.
 */
export function useChart(): ChartState {
  const [state, setState] = useState<ChartState>({
    profile: null,
    chart: null,
    dasha: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    const profile = getActiveProfile();

    if (!profile) {
      setState({
        profile: null, chart: null, dasha: null, loading: false, error: null,
      });
      return;
    }

    let cancelled = false;

    (async () => {
      try {
        const [chartRes, dashaRes] = await Promise.all([
          fetch("/api/chart", {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify(profile.birth),
          }),
          fetch("/api/dasha", {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify(profile.birth),
          }),
        ]);

        if (!chartRes.ok) {
          throw new Error((await chartRes.json()).error ?? "Could not build the chart");
        }

        const chart = (await chartRes.json()) as Chart;
        const dasha = dashaRes.ok ? ((await dashaRes.json()) as DashaResponse) : null;

        if (!cancelled) {
          setState({ profile, chart, dasha, loading: false, error: null });
        }
      } catch (error) {
        if (!cancelled) {
          setState({
            profile,
            chart: null,
            dasha: null,
            loading: false,
            error: error instanceof Error ? error.message : "Something went wrong",
          });
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
