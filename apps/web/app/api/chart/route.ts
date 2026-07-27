import { NextResponse } from "next/server";

import { EngineError, engine } from "@/lib/engine";
import type { Chart } from "@/lib/types";

export async function POST(request: Request) {
  try {
    const birth = await request.json();
    const chart = await engine.post<Chart>("/v1/chart?explain=true", birth);
    return NextResponse.json(chart);
  } catch (error) {
    if (error instanceof EngineError) {
      return NextResponse.json({ error: error.message }, { status: error.status });
    }
    return NextResponse.json({ error: "Unexpected error" }, { status: 500 });
  }
}
