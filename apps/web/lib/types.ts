/** Response shapes from the engine service. Mirrors apps/engine/jyotish/models.py. */

export type AyanamsaSystem = "lahiri" | "true_chitra" | "raman" | "kp";

export interface BirthInput {
  name?: string | null;
  birth_date: string;
  birth_time?: string | null;
  time_known: boolean;
  latitude: number;
  longitude: number;
  place_label?: string | null;
  tz_offset_override?: number;
  ayanamsa: AyanamsaSystem;
}

export interface Position {
  longitude: number;
  sign: string;
  sign_degrees: number;
  nakshatra: string;
  pada: number;
  nakshatra_fraction: number;
  retrograde: boolean;
}

export interface Dignity {
  status: string;
  label: string;
  tone: "strong" | "good" | "neutral" | "hard";
  plain: string;
  sign_lord: string;
  exact_degree?: number;
  near_exact?: boolean;
}

export interface PlanetReading {
  planet: string;
  headline: string;
  body: string;
  notes: string[];
  dignity: Dignity;
  retrograde: boolean;
  sign: string;
  house: number | null;
  nakshatra: string;
}

export interface Insight {
  big_three: {
    label: string;
    sanskrit: string;
    value: string;
    why: string;
  }[];
  western_bridge: { vedic_sun: string; note: string };
  highlights: { kind: string; title: string; body: string }[];
  nakshatra: {
    name: string;
    symbol: string;
    deity: string;
    lord: string;
    vibe: string;
    plain: string;
  } | null;
  planet_readings: PlanetReading[];
}

export interface House {
  number: number;
  sign: string;
  occupants: string[];
}

export interface HouseExplained extends House {
  area: string;
  plain: string;
  note: string;
}

export interface TimeResolution {
  tz_name: string;
  utc_offset_hours: number;
  utc_datetime: string;
  source: "override" | "tzdata";
  is_dst: boolean;
  advisories: string[];
}

export interface Panchanga {
  tithi: { index: number; name: string; paksha: string; fraction_elapsed: number };
  nakshatra: { name: string; pada: number; fraction_elapsed: number };
  yoga: { index: number; name: string; fraction_elapsed: number };
  karana: { index: number; name: string };
  vaara: string;
  sunrise: string | null;
  sunset: string | null;
  rahu_kalam: { start: string; end: string } | null;
  abhijit_muhurat: { start: string; end: string } | null;
}

export interface SummarySection {
  heading: string;
  body: string;
}

export interface Chart {
  engine: { name: string; version: string };
  ayanamsa: { system: AyanamsaSystem; degrees: number };
  time: TimeResolution;
  planets: Record<string, Position>;
  ascendant: Position | null;
  houses: House[];
  house_basis?: "chandra_lagna";
  vargas: Record<string, House[]>;
  panchanga: Panchanga;
  retrogrades: Record<string, boolean>;
  summary?: SummarySection[];
  houses_explained?: HouseExplained[];
  insight?: Insight;
}

export interface DashaPeriod {
  lord: string;
  level: number;
  start: string;
  end: string;
  duration_days: number;
  children: DashaPeriod[];
}

export interface DashaResponse {
  system: string;
  ayanamsa: AyanamsaSystem;
  birth_lord: string;
  balance_years: number;
  periods: DashaPeriod[];
}

export interface Glossary {
  grahas: Record<string, { sanskrit: string; governs: string; plain: string }>;
  houses: Record<string, { name: string; plain: string }>;
  signs: Record<string, { sanskrit: string; traits: string; lord: string }>;
  dasha_themes: Record<string, string>;
  terms: Record<string, string>;
  vargas: Record<string, { name: string; plain: string }>;
}

export interface Place {
  label: string;
  name: string;
  latitude: number;
  longitude: number;
}

export interface PanchangResponse extends Panchanga {
  date: string;
  tz_name: string;
  utc_offset_hours: number;
}

/** A saved person. Stored client-side for now; Supabase-backed later. */
export interface Profile {
  id: string;
  label: string;
  birth: BirthInput;
  createdAt: number;
}

export const GRAHA_ORDER = [
  "Sun", "Moon", "Mars", "Mercury", "Jupiter",
  "Venus", "Saturn", "Rahu", "Ketu",
] as const;

export const GRAHA_ABBR: Record<string, string> = {
  Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju",
  Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke",
};

export const SIGNS = [
  "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
  "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
] as const;
