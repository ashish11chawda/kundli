import { NextResponse } from "next/server";

import { EngineError, engine } from "@/lib/engine";
import type { DashaResponse } from "@/lib/types";

export async function POST(request: Request) {
  try {
    const birth = await request.json();
    const dasha = await engine.post<DashaResponse>("/v1/dasha?levels=3", birth);
    return NextResponse.json(dasha);
  } catch (error) {
    if (error instanceof EngineError) {
      return NextResponse.json({ error: error.message }, { status: error.status });
    }
    return NextResponse.json({ error: "Unexpected error" }, { status: 500 });
  }
}
