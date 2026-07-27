"use client";

/** Saved people, kept in localStorage.
 *
 * The plan has these in Supabase eventually, but multiple profiles are worth
 * supporting from day one -- everybody immediately wants to check a parent's or
 * partner's chart, and retrofitting a single-profile app is painful. Keeping the
 * shape identical to the future DB row makes that migration a straight copy.
 */

import type { BirthInput, Profile } from "./types";

const KEY = "kundli.profiles.v1";
const ACTIVE_KEY = "kundli.activeProfile.v1";

export function loadProfiles(): Profile[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.localStorage.getItem(KEY);
    return raw ? (JSON.parse(raw) as Profile[]) : [];
  } catch {
    return [];
  }
}

function persist(profiles: Profile[]) {
  window.localStorage.setItem(KEY, JSON.stringify(profiles));
}

export function saveProfile(birth: BirthInput): Profile {
  const profiles = loadProfiles();
  const label = birth.name?.trim() || birth.place_label || "Unnamed";

  const profile: Profile = {
    id: crypto.randomUUID(),
    label,
    birth,
    createdAt: Date.now(),
  };

  // Replace an existing entry with identical birth data rather than duplicating.
  const duplicate = profiles.findIndex(
    (p) =>
      p.birth.birth_date === birth.birth_date &&
      p.birth.birth_time === birth.birth_time &&
      p.birth.latitude === birth.latitude &&
      p.birth.longitude === birth.longitude,
  );

  if (duplicate >= 0) {
    profiles[duplicate] = { ...profile, id: profiles[duplicate].id };
    persist(profiles);
    setActiveProfileId(profiles[duplicate].id);
    return profiles[duplicate];
  }

  profiles.unshift(profile);
  persist(profiles);
  setActiveProfileId(profile.id);
  return profile;
}

export function deleteProfile(id: string) {
  persist(loadProfiles().filter((p) => p.id !== id));
  if (getActiveProfileId() === id) window.localStorage.removeItem(ACTIVE_KEY);
}

export function getActiveProfileId(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(ACTIVE_KEY);
}

export function setActiveProfileId(id: string) {
  window.localStorage.setItem(ACTIVE_KEY, id);
}

export function getActiveProfile(): Profile | null {
  const id = getActiveProfileId();
  const profiles = loadProfiles();
  return profiles.find((p) => p.id === id) ?? profiles[0] ?? null;
}
