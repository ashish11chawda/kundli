import { NextResponse } from "next/server";

import { EngineError, engine } from "@/lib/engine";
import type { PanchangResponse } from "@/lib/types";

export async function GET(request: Request) {
  const params = new URL(request.url).searchParams;
  const on = params.get("on");
  const latitude = params.get("latitude");
  const longitude = params.get("longitude");

  if (!on || !latitude || !longitude) {
    return NextResponse.json(
      { error: "on, latitude and longitude are required" },
      { status: 400 },
    );
  }

  try {
    const panchang = await engine.get<PanchangResponse>(
      `/v1/panchang?on=${on}&latitude=${latitude}&longitude=${longitude}`,
    );
    return NextResponse.json(panchang);
  } catch (error) {
    if (error instanceof EngineError) {
      return NextResponse.json({ error: error.message }, { status: error.status });
    }
    return NextResponse.json({ error: "Unexpected error" }, { status: 500 });
  }
}
