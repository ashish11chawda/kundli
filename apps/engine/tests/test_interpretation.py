"""The insight layer: coverage, correctness and tone."""

from __future__ import annotations

from datetime import date, datetime, time, timezone

import pytest

from jyotish.adapters.jyotishganit_adapter import GRAHAS, JyotishganitAdapter
from jyotish.astronomy import SIGNS, retrograde_states, sidereal_longitudes
from jyotish.dignity import DEBILITATION, EXALTATION, OWN_SIGNS, dignity_of
from jyotish.interpretation import (
    PLANET_FUNCTION,
    SIGN_STYLE,
    big_three,
    highlights,
    interpret,
    nakshatra_profile,
    western_bridge,
)
from jyotish.models import BirthData
from jyotish.nakshatras import NAKSHATRA_PROFILES
from jyotish.astronomy import NAKSHATRAS
from jyotish.timeplace.timezone import resolve_time

REF_UTC = datetime(1990, 3, 13, 22, 55, tzinfo=timezone.utc)
BIRTH = BirthData(
    birth_date=date(1990, 3, 14), birth_time=time(4, 25),
    latitude=26.9124, longitude=75.7873,
)


@pytest.fixture(scope="module")
def chart():
    return JyotishganitAdapter().compute_chart(BIRTH, resolve_time(BIRTH))


# --- coverage: a gap here means blank text reaches a reader ---------------

def test_all_27_nakshatras_have_profiles():
    assert set(NAKSHATRA_PROFILES) == set(NAKSHATRAS)
    for name, profile in NAKSHATRA_PROFILES.items():
        assert profile["symbol"] and profile["deity"] and profile["lord"], name
        assert len(profile["plain"]) > 100, name
        assert profile["vibe"], name


def test_every_planet_and_sign_can_be_composed():
    assert set(PLANET_FUNCTION) == set(GRAHAS)
    assert set(SIGN_STYLE) == set(SIGNS)


def test_nakshatra_lords_follow_the_vimshottari_cycle():
    """Nakshatra lords repeat Ketu..Mercury every nine, and drive dasha timing."""
    from jyotish.dasha import _LORD_ORDER

    for index, name in enumerate(NAKSHATRAS):
        expected = _LORD_ORDER[index % 9]
        assert NAKSHATRA_PROFILES[name]["lord"] == expected, name


# --- dignity --------------------------------------------------------------

def test_debilitation_is_opposite_exaltation():
    for planet, (exalt_sign, _) in EXALTATION.items():
        debil_sign, _ = DEBILITATION[planet]
        gap = (SIGNS.index(debil_sign) - SIGNS.index(exalt_sign)) % 12
        assert gap == 6, planet


@pytest.mark.parametrize("planet,sign,expected", [
    ("Sun", "Aries", "exalted"),
    ("Sun", "Libra", "debilitated"),
    ("Sun", "Leo", "own sign"),
    ("Saturn", "Libra", "exalted"),
    ("Saturn", "Aries", "debilitated"),
    ("Jupiter", "Cancer", "exalted"),
    ("Venus", "Virgo", "debilitated"),
    ("Mars", "Capricorn", "exalted"),
])
def test_known_dignities(planet, sign, expected):
    assert dignity_of(planet, sign, 10.0)["status"] == expected


def test_own_signs_are_ruled_by_their_planet():
    from jyotish.dignity import SIGN_LORDS

    for planet, signs in OWN_SIGNS.items():
        for sign in signs:
            assert SIGN_LORDS[sign] == planet


def test_every_dignity_has_a_plain_reading():
    for sign in SIGNS:
        for planet in GRAHAS:
            d = dignity_of(planet, sign, 15.0)
            assert d["plain"] and d["label"] and d["tone"]


# --- retrograde -----------------------------------------------------------

def test_luminaries_are_never_retrograde():
    states = retrograde_states(REF_UTC)
    assert states["Sun"] is False
    assert states["Moon"] is False


def test_nodes_are_always_retrograde():
    states = retrograde_states(REF_UTC)
    assert states["Rahu"] is True and states["Ketu"] is True


def test_retrograde_detected_for_verified_windows():
    """Mercury's 1990 retrograde windows, swept day by day from the ephemeris.

    Asserting a date from memory is how this test failed the first time. These
    bounds were read off a full-year sweep instead.
    """
    retro = datetime(1990, 5, 5, tzinfo=timezone.utc)   # inside 24 Apr - 18 May
    direct = datetime(1990, 3, 15, tzinfo=timezone.utc)  # between windows

    assert retrograde_states(retro)["Mercury"] is True
    assert retrograde_states(direct)["Mercury"] is False


@pytest.mark.parametrize("planet,min_days,max_days", [
    # Textbook annual retrograde totals -- a broken detector misses these badly.
    ("Mercury", 60, 100),   # ~3-4 windows of ~21 days
    ("Mars", 60, 85),       # one long window, roughly every two years
    ("Saturn", 125, 155),   # ~140 days a year
])
def test_annual_retrograde_duration_is_astronomically_plausible(
    planet, min_days, max_days,
):
    from datetime import timedelta

    days = 0
    day = datetime(1990, 1, 1, tzinfo=timezone.utc)
    while day < datetime(1991, 1, 1, tzinfo=timezone.utc):
        if retrograde_states(day)[planet]:
            days += 1
        day += timedelta(days=1)

    assert min_days <= days <= max_days, f"{planet} retrograde {days} days in 1990"


def test_retrograde_flags_are_plain_bools():
    """numpy bools break JSON serialisation only at the API boundary."""
    for value in retrograde_states(REF_UTC).values():
        assert type(value) is bool


def test_no_numpy_types_escape_into_the_response(chart):
    """Skyfield returns numpy scalars, and they propagate silently.

    A numpy float survives most handling and then fails only when FastAPI tries
    to serialise it -- far from where it entered. This walks the whole response
    so the failure surfaces here instead.
    """
    import numpy as np

    offenders: list[str] = []

    def walk(value, path=""):
        if isinstance(value, dict):
            for k, v in value.items():
                walk(v, f"{path}.{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(v, f"{path}[{i}]")
        elif isinstance(value, (np.generic, np.ndarray)):
            offenders.append(f"{path} ({type(value).__name__})")

    full = {**chart, "insight": interpret(chart, chart["retrogrades"])}
    walk(full)

    assert not offenders, "numpy types in response: " + ", ".join(offenders[:10])


def test_retrograde_covers_every_graha():
    assert set(retrograde_states(REF_UTC)) == set(GRAHAS)


# --- composed readings ----------------------------------------------------

def test_big_three_is_present_and_grounded(chart):
    items = big_three(chart)
    assert len(items) == 3
    assert items[0]["value"] == chart["ascendant"]["sign"]
    assert items[1]["value"] == chart["planets"]["Moon"]["sign"]
    assert chart["planets"]["Moon"]["nakshatra"] in items[2]["value"]
    for item in items:
        assert item["sanskrit"] and len(item["why"]) > 60


def test_big_three_handles_unknown_birth_time():
    birth = BirthData(
        birth_date=date(1990, 3, 14), birth_time=None, time_known=False,
        latitude=26.9124, longitude=75.7873,
    )
    c = JyotishganitAdapter().compute_chart(birth, resolve_time(birth))
    assert "Unknown" in big_three(c)[0]["value"]


def test_western_bridge_names_the_vedic_sun(chart):
    bridge = western_bridge(chart)
    assert bridge["vedic_sun"] == chart["planets"]["Sun"]["sign"]
    assert bridge["vedic_sun"] in bridge["note"]


def test_planet_readings_cover_every_graha(chart):
    insight = interpret(chart, chart["retrogrades"])
    readings = insight["planet_readings"]

    assert {r["planet"] for r in readings} == set(GRAHAS)
    for r in readings:
        assert r["headline"] and len(r["body"]) > 50
        assert r["dignity"]["status"]
        # The reading must name the sign the engine actually computed.
        assert r["sign"] == chart["planets"][r["planet"]]["sign"]
        assert r["sign"] in r["headline"]


def test_highlights_only_report_real_patterns(chart):
    found = highlights(chart, chart["retrogrades"])
    kinds = {h["kind"] for h in found}

    # This chart genuinely has three planets in Capricorn.
    assert "stellium" in kinds
    stellium = next(h for h in found if h["kind"] == "stellium")
    assert "Capricorn" in stellium["title"]

    for h in found:
        assert h["title"] and len(h["body"]) > 40


def test_highlights_do_not_invent_a_stellium():
    """A chart with planets spread out must not report a concentration."""
    spread = {
        "planets": {
            name: {"sign": SIGNS[i], "sign_degrees": 10.0,
                   "nakshatra": "Ashwini", "pada": 1}
            for i, name in enumerate(GRAHAS)
        },
        "houses": [{"number": n, "sign": SIGNS[n - 1], "occupants": []}
                   for n in range(1, 13)],
    }
    found = highlights(spread, {g: False for g in GRAHAS})
    assert "stellium" not in {h["kind"] for h in found}


def test_nakshatra_profile_matches_the_moon(chart):
    profile = nakshatra_profile(chart)
    assert profile is not None
    assert profile["name"] == chart["planets"]["Moon"]["nakshatra"]
    assert profile["symbol"] and profile["deity"]


def test_interpret_returns_every_section(chart):
    insight = interpret(chart, chart["retrogrades"])
    assert set(insight) == {
        "big_three", "western_bridge", "highlights",
        "nakshatra", "planet_readings",
    }


# --- tone -----------------------------------------------------------------

def test_no_fatalistic_or_medical_language(chart):
    """Readings must describe tendencies, not fates or diagnoses."""
    insight = interpret(chart, chart["retrogrades"])

    corpus = " ".join([
        *(r["body"] for r in insight["planet_readings"]),
        *(note for r in insight["planet_readings"] for note in r["notes"]),
        *(h["body"] for h in insight["highlights"]),
        *(p["plain"] for p in NAKSHATRA_PROFILES.values()),
    ]).lower()

    for phrase in ["will die", "death", "disease", "cancer", "guaranteed",
                   "doomed", "you must", "diagnos"]:
        assert phrase not in corpus, f"found {phrase!r}"


def test_difficult_placements_are_framed_constructively():
    """A debilitated planet should not read as a verdict."""
    d = dignity_of("Sun", "Libra", 10.0)
    assert d["status"] == "debilitated"
    assert "growing" in d["plain"] or "deliberate" in d["plain"]
