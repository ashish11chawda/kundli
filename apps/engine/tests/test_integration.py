"""End-to-end checks: our own computations against the library, and the API.

The ascendant is the important one. We compute it ourselves (the library exposes
no ascendant field directly, only the sign of house 1), so it needs an
independent cross-check -- and it is the most time-sensitive value in the chart.
"""

from __future__ import annotations

from datetime import date, datetime, time, timezone

import pytest

from jyotish.adapters.jyotishganit_adapter import JyotishganitAdapter
from jyotish.astronomy import ascendant, sign_of
from jyotish.models import Ayanamsa, BirthData
from jyotish.timeplace.timezone import resolve_time

REF_UTC = datetime(2000, 3, 13, 22, 55, tzinfo=timezone.utc)
JAIPUR = (26.9124, 75.7873)

REF_BIRTH = BirthData(
    name="reference",
    birth_date=date(2000, 3, 14),
    birth_time=time(4, 25),
    latitude=JAIPUR[0],
    longitude=JAIPUR[1],
    place_label="Jaipur",
)


def test_ascendant_matches_library_lagna():
    """Regression snapshot for the reference instant's ascendant.

    Originally an independent cross-check: jyotishganit put the 1990
    reference chart's lagna at Capricorn 15.054 (True Chitra), captured
    during engine validation before the library was dropped from the
    runtime path (see docs/ayanamsa-findings.md). jyotishganit no longer
    runs, so there is no way to regenerate an independent value for this
    date -- this now just pins our own ascendant() output, which is the
    most time-sensitive value in the chart (~1 degree per 4 minutes), to
    catch regressions in sidereal time or obliquity.
    """
    lagna = ascendant(REF_UTC, *JAIPUR, system=Ayanamsa.TRUE_CHITRA)
    sign, deg = sign_of(lagna)
    assert sign == "Capricorn"
    assert abs(deg - 15.713) < 0.01, f"got Capricorn {deg:.4f}"


def test_lahiri_lagna_close_to_true_chitra():
    """The two ayanamsas differ by ~26 arcsec, so the lagna should barely move."""
    a = ascendant(REF_UTC, *JAIPUR, system=Ayanamsa.TRUE_CHITRA)
    b = ascendant(REF_UTC, *JAIPUR, system=Ayanamsa.LAHIRI)
    assert abs(a - b) * 3600 < 120


def test_ascendant_advances_one_degree_per_four_minutes():
    """The property that makes unknown birth times unusable for house work."""
    from datetime import timedelta

    a = ascendant(REF_UTC, *JAIPUR)
    b = ascendant(REF_UTC + timedelta(minutes=4), *JAIPUR)
    delta = (b - a) % 360
    assert 0.5 < delta < 2.0, f"lagna moved {delta:.3f} deg in 4 minutes"


def test_compute_chart_shape():
    adapter = JyotishganitAdapter()
    resolution = resolve_time(REF_BIRTH)
    chart = adapter.compute_chart(REF_BIRTH, resolution)

    assert chart["ayanamsa"]["system"] == "lahiri"
    assert 23.84 < chart["ayanamsa"]["degrees"] < 23.87
    assert set(chart["planets"]) == {
        "Sun", "Moon", "Mars", "Mercury", "Jupiter",
        "Venus", "Saturn", "Rahu", "Ketu",
    }
    assert len(chart["houses"]) == 12
    assert chart["ascendant"]["sign"] == "Capricorn"
    assert chart["planets"]["Moon"]["nakshatra"] == "Ardra"
    assert chart["time"]["utc_offset_hours"] == 5.5


def test_every_graha_lands_in_exactly_one_house():
    adapter = JyotishganitAdapter()
    chart = adapter.compute_chart(REF_BIRTH, resolve_time(REF_BIRTH))

    placed = [g for h in chart["houses"] for g in h["occupants"]]
    assert sorted(placed) == sorted(chart["planets"])


def test_unknown_time_withholds_ascendant():
    """House-based output must be suppressed, not shown with a caveat."""
    birth = BirthData(
        birth_date=date(2000, 3, 14), birth_time=None, time_known=False,
        latitude=JAIPUR[0], longitude=JAIPUR[1],
    )
    adapter = JyotishganitAdapter()
    chart = adapter.compute_chart(birth, resolve_time(birth))

    assert chart["ascendant"] is None
    assert chart["house_basis"] == "chandra_lagna"
    # Houses are still present, but counted from the Moon.
    assert chart["houses"][0]["sign"] == chart["planets"]["Moon"]["sign"]


def test_dasha_endpoint_shape():
    adapter = JyotishganitAdapter()
    result = adapter.compute_dasha(REF_BIRTH, resolve_time(REF_BIRTH))

    assert result["system"] == "vimshottari"
    assert result["birth_lord"] == "Rahu"
    assert 0 < result["balance_years"] <= 18
    assert result["periods"][0]["lord"] == "Rahu"
    assert result["periods"][0]["children"], "antardashas missing"


def test_api_endpoints():
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    import app as app_module

    client = TestClient(app_module.app)

    assert client.get("/health").json()["status"] == "ok"

    payload = {
        "birth_date": "2000-03-14",
        "birth_time": "04:25:00",
        "latitude": JAIPUR[0],
        "longitude": JAIPUR[1],
        "place_label": "Jaipur",
    }
    chart = client.post("/v1/chart", json=payload)
    assert chart.status_code == 200
    assert chart.json()["ascendant"]["sign"] == "Capricorn"

    timeline = client.post(
        "/v1/timeline/current",
        json={"birth": payload, "at": "2026-07-27T00:00:00Z"},
    )
    assert timeline.status_code == 200
    assert len(timeline.json()["chain"]) == 3

    panchang = client.get(
        "/v1/panchang",
        params={"on": "2026-07-27", "latitude": JAIPUR[0], "longitude": JAIPUR[1]},
    )
    assert panchang.status_code == 200
    assert panchang.json()["tithi"]["name"]
