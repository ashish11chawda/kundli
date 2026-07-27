"""Kundli engine service.

Private service: the Next.js app proxies it through its own route handlers, so it
is never called directly from a browser. Every response carries the ayanamsa used
and the resolved UTC offset, because accuracy transparency is the product's main
differentiator against the many low-quality apps in this category.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from jyotish import glossary as glossary_content
from jyotish import places
from jyotish.adapters.jyotishganit_adapter import JyotishganitAdapter
from jyotish.astronomy import sidereal_longitudes
from jyotish.dasha import compute_vimshottari, find_at
from jyotish.interpretation import interpret
from jyotish.models import Ayanamsa, BirthData
from jyotish.panchanga import compute_panchanga
from jyotish.timeplace.timezone import resolve_time, resolve_timezone_name

app = FastAPI(
    title="Kundli Engine",
    version="0.1.0",
    description="Vedic chart computation on NASA JPL ephemerides.",
)

engine = JyotishganitAdapter()

STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Preview UI. A stopgap until apps/web exists -- served from the engine so
    there is no build step between you and trying the features."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/v1/places", include_in_schema=True)
def search_places(q: str, limit: int = 10) -> list[dict]:
    """Typeahead over the bundled city index."""
    return places.search(q, limit=limit)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "engine": engine.name, "version": engine.version}


@app.get("/v1/glossary")
def glossary() -> dict:
    """Plain-English meanings for every term the UI shows."""
    return glossary_content.as_dict()


@app.post("/v1/chart")
def chart(birth: BirthData, explain: bool = True) -> dict:
    resolution = resolve_time(birth)
    result = engine.compute_chart(birth, resolution)

    if explain:
        # Deterministic, derived purely from the computed facts -- so a beginner
        # gets something readable without any model being able to invent a
        # placement that isn't in the chart.
        result["summary"] = glossary_content.plain_summary(result)
        result["houses_explained"] = glossary_content.house_occupants_plain(result)
        result["insight"] = interpret(result, result["retrogrades"])

    return result


@app.post("/v1/dasha")
def dasha(birth: BirthData, levels: int = 3) -> dict:
    if not 1 <= levels <= 3:
        raise HTTPException(400, "levels must be between 1 and 3")
    resolution = resolve_time(birth)
    return engine.compute_dasha(birth, resolution, levels=levels)


class TimelineQuery(BaseModel):
    birth: BirthData
    at: datetime | None = None


@app.post("/v1/timeline/current")
def timeline_current(query: TimelineQuery) -> dict:
    """The dasha chain active at a moment -- powers the timeline scrubber."""
    resolution = resolve_time(query.birth)
    when = query.at or datetime.now(timezone.utc)
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)

    moon = sidereal_longitudes(resolution.utc_datetime, query.birth.ayanamsa)["Moon"]
    periods = compute_vimshottari(resolution.utc_datetime, moon)

    chain = find_at(periods, when)
    if not chain:
        raise HTTPException(400, "requested moment falls outside the computed span")

    return {
        "at": when.isoformat(),
        "chain": [p.lord for p in chain],
        "periods": [
            {"level": p.level, "lord": p.lord,
             "start": p.start.isoformat(), "end": p.end.isoformat()}
            for p in chain
        ],
    }


@app.get("/v1/panchang")
def panchang(
    on: date,
    latitude: float,
    longitude: float,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
) -> dict:
    """Daily panchang for a place. Powers the Today screen."""
    tz_name = resolve_timezone_name(latitude, longitude)
    from zoneinfo import ZoneInfo

    local_noon = datetime(on.year, on.month, on.day, 12, 0, tzinfo=ZoneInfo(tz_name))
    utc = local_noon.astimezone(timezone.utc)
    offset = local_noon.utcoffset().total_seconds() / 3600.0

    return {
        "date": on.isoformat(),
        "tz_name": tz_name,
        "utc_offset_hours": offset,
        **compute_panchanga(utc, latitude, longitude, offset, ayanamsa),
    }
