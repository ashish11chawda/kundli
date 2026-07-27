"use client";

import { useEffect, useState } from "react";

import type { Glossary } from "./types";

/** The glossary is static, so fetch it once per session and share it. */
let cache: Glossary | null = null;
let inflight: Promise<Glossary> | null = null;
const subscribers = new Set<(g: Glossary) => void>();

function fetchGlossary(): Promise<Glossary> {
  if (cache) return Promise.resolve(cache);
  inflight ??= fetch("/api/glossary")
    .then((r) => r.json())
    .then((g: Glossary) => {
      cache = g;
      subscribers.forEach((fn) => fn(g));
      return g;
    })
    .catch(() => {
      inflight = null;
      throw new Error("glossary unavailable");
    });
  return inflight;
}

export function useGlossary(): Glossary | null {
  const [glossary, setGlossary] = useState<Glossary | null>(cache);

  useEffect(() => {
    if (cache) {
      setGlossary(cache);
      return;
    }
    subscribers.add(setGlossary);
    void fetchGlossary().catch(() => undefined);
    return () => {
      subscribers.delete(setGlossary);
    };
  }, []);

  return glossary;
}
