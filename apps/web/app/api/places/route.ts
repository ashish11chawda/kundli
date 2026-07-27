import { NextResponse } from "next/server";

import { EngineError, engine } from "@/lib/engine";
import type { Place } from "@/lib/types";

export async function GET(request: Request) {
  const query = new URL(request.url).searchParams.get("q") ?? "";
  if (query.trim().length < 2) return NextResponse.json([]);

  try {
    const places = await engine.get<Place[]>(
      `/v1/places?q=${encodeURIComponent(query)}&limit=8`,
    );
    return NextResponse.json(places);
  } catch (error) {
    if (error instanceof EngineError) {
      return NextResponse.json({ error: error.message }, { status: error.status });
    }
    return NextResponse.json({ error: "Unexpected error" }, { status: 500 });
  }
}
