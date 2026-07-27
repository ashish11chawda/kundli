import { NextResponse } from "next/server";

import { EngineError, engine } from "@/lib/engine";
import type { Glossary } from "@/lib/types";

// The glossary is static content; cache it rather than re-fetching per visitor.
export const revalidate = 3600;

export async function GET() {
  try {
    const glossary = await engine.get<Glossary>("/v1/glossary");
    return NextResponse.json(glossary, {
      headers: { "cache-control": "public, max-age=3600" },
    });
  } catch (error) {
    if (error instanceof EngineError) {
      return NextResponse.json({ error: error.message }, { status: error.status });
    }
    return NextResponse.json({ error: "Unexpected error" }, { status: 500 });
  }
}
