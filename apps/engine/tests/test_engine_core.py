"""Correctness gates for the parts of the engine we own.

These are the tests that would have caught the jyotishganit ayanamsa defect, so
they are written as properties of the definitions rather than as snapshots of
whatever our code happens to output today.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

import pytest

from jyotish.astronomy import nakshatra_of, sidereal_longitudes, sign_of
from jyotish.ayanamsa import ayanamsa_for, lahiri_ayanamsa, true_chitra_ayanamsa
from jyotish.dasha import (
    DAYS_PER_DASHA_YEAR,
    TOTAL_CYCLE_YEARS,
    balance_at_birth,
    compute_vimshottari,
    find_at,
)
from jyotish.models import Ayanamsa, BirthData
from jyotish.panchanga import (
    _sun_events,
    compute_panchanga,
    karana_of,
    tithi_of,
    yoga_of,
)
from jyotish.timeplace.timezone import resolve_time, resolve_timezone_name

# Reference instant used throughout: 2000-03-14 04:25 IST = 2000-03-13 22:55 UTC
REF_UTC = datetime(2000, 3, 13, 22, 55, tzinfo=timezone.utc)
JAIPUR = (26.9124, 75.7873)


# --------------------------------------------------------------------------
# Ayanamsa -- tested against its defining property, not a stored number
# --------------------------------------------------------------------------

@pytest.mark.parametrize("year", [1930, 1950, 1970, 1990, 2000, 2010, 2026, 2050])
def test_true_chitra_places_spica_at_180(year):
    """True Chitra is DEFINED by Spica sitting at exactly 180 degrees sidereal.

    This is the exact assertion jyotishganit's calculate_ayanamsa() fails, by up
    to 3504 arcseconds. One arcsecond of tolerance is generous.
    """
    from skyfield.api import load

    from jyotish.ayanamsa import _load_spica, _ecliptic_longitude

    t = load.timescale().utc(year, 6, 15, 12, 0, 0)
    spica_sidereal = (_ecliptic_longitude(_load_spica(), t) - true_chitra_ayanamsa(t)) % 360
    assert abs(spica_sidereal - 180.0) * 3600 < 1.0


def test_ayanamsa_advances_with_precession():
    """~50.3 arcsec/year. A frozen ayanamsa is precisely the upstream bug."""
    from skyfield.api import load

    ts = load.timescale()
    a1970 = lahiri_ayanamsa(ts.utc(1970, 1, 1))
    a2020 = lahiri_ayanamsa(ts.utc(2020, 1, 1))

    arcsec_per_year = (a2020 - a1970) * 3600 / 50.0
    assert 49.5 < arcsec_per_year < 51.5, f"got {arcsec_per_year:.2f} arcsec/year"


def test_lahiri_and_true_chitra_stay_close():
    """The two definitions should agree to well under two arcminutes.

    A large gap means one of them is wrong -- this is the cross-check that
    exposed the upstream defect in the first place.
    """
    from skyfield.api import load

    t = load.timescale().utc(2000, 3, 13, 22, 55)
    gap_arcsec = abs(true_chitra_ayanamsa(t) - lahiri_ayanamsa(t)) * 3600
    assert gap_arcsec < 120, f"gap {gap_arcsec:.1f} arcsec"


def test_lahiri_matches_published_value_2000():
    """Lahiri on 2000-03-14 is ~23 deg 51 min in published tables."""
    from skyfield.api import load

    t = load.timescale().utc(2000, 3, 13, 22, 55)
    value = lahiri_ayanamsa(t)
    assert 23.84 < value < 23.87, f"got {value:.5f}"


# --------------------------------------------------------------------------
# Positions
# --------------------------------------------------------------------------

def test_sidereal_longitudes_cover_all_nine_grahas():
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    assert set(lons) == {
        "Sun", "Moon", "Mars", "Mercury", "Jupiter",
        "Venus", "Saturn", "Rahu", "Ketu",
    }
    assert all(0 <= v < 360 for v in lons.values())


def test_ketu_is_opposite_rahu():
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    separation = (lons["Ketu"] - lons["Rahu"]) % 360
    assert abs(separation - 180.0) < 1e-9


def test_reference_chart_moon_in_ardra():
    """Regression snapshot for the reference instant's Moon placement.

    Previously cross-checked against jyotishganit's real output for the 1990
    reference date; jyotishganit can no longer run (see
    docs/ayanamsa-findings.md), so this now pins our own computed value.
    """
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    sign, deg = sign_of(lons["Moon"])
    nak, pada, _ = nakshatra_of(lons["Moon"])
    assert sign == "Gemini"
    assert nak == "Ardra"
    assert abs(deg - 8.54) < 0.05


def test_sign_boundaries():
    assert sign_of(0.0)[0] == "Aries"
    assert sign_of(29.999)[0] == "Aries"
    assert sign_of(30.0)[0] == "Taurus"
    assert sign_of(359.999)[0] == "Pisces"


# --------------------------------------------------------------------------
# Panchanga
# --------------------------------------------------------------------------

def test_panchanga_reference_values():
    """Limbs cross-checked against jyotishganit's panchanga output."""
    p = compute_panchanga(REF_UTC, *JAIPUR, utc_offset_hours=5.5)
    assert p["tithi"]["name"] == "Shukla Navami"
    assert p["nakshatra"]["name"] == "Ardra"
    assert p["yoga"]["name"] == "Ayushman"
    assert p["karana"]["name"] == "Balava"


def test_vaara_follows_sunrise_not_midnight():
    """The Vedic day runs sunrise to sunrise, not midnight to midnight.

    2000-03-14 was a Tuesday, but the 04:25 IST birth falls before sunrise
    (~06:37 IST), so its vaara is still Monday. jyotishganit reports the plain
    Gregorian weekday here and gets Tuesday -- a divergence affecting every
    birth between midnight and sunrise, roughly a quarter of all births.
    """
    before_sunrise = compute_panchanga(REF_UTC, *JAIPUR, utc_offset_hours=5.5)
    assert before_sunrise["vaara"] == "Monday"

    # Same calendar day, but after sunrise.
    after_sunrise = compute_panchanga(
        datetime(2000, 3, 14, 6, 0, tzinfo=timezone.utc),  # 11:30 IST
        *JAIPUR, utc_offset_hours=5.5,
    )
    assert after_sunrise["vaara"] == "Tuesday"


def test_tithi_boundaries():
    assert tithi_of(0.0, 0.0)["name"] == "Shukla Pratipada"
    assert tithi_of(0.0, 180.0)["name"] == "Krishna Pratipada"  # just past full
    assert tithi_of(0.0, 174.0)["name"] == "Shukla Purnima"
    assert tithi_of(0.0, 354.0)["name"] == "Krishna Amavasya"


def test_karana_sequence_covers_sixty_half_tithis():
    names = {karana_of(0.0, n * 6.0 + 3.0)["name"] for n in range(60)}
    assert "Kimstughna" in names and "Shakuni" in names and "Naga" in names
    assert len(names) == 11


def test_yoga_uses_sidereal_sum():
    y = yoga_of(0.0, 0.0)
    assert y["name"] == "Vishkambha" and y["index"] == 1


def test_vaara_correct_where_sunrise_precedes_the_utc_day():
    """Regression: a real birth record exposed a UTC-vs-local day window bug.

    At 81 deg E in May, sunrise is ~05:26 IST = 23:56 UTC the *previous* date.
    Searching a UTC-day window missed it and returned the next morning's
    sunrise, so a 13:30 birth was judged pre-dawn and the weekday came out a day
    early. 15 May 1977 was a Sunday, and 13:30 is comfortably after sunrise.
    """
    utc = datetime(1977, 5, 15, 8, 0, tzinfo=timezone.utc)  # 13:30 IST
    p = compute_panchanga(utc, 21.2167, 81.4333, utc_offset_hours=5.5)

    assert p["vaara"] == "Sunday"
    # Sunrise must belong to the birth's own local day, not the next one.
    assert p["sunrise"] < utc.isoformat()
    assert p["sunrise"] < p["sunset"]


def test_sunrise_belongs_to_the_requested_local_day():
    """Across a spread of longitudes, sunrise must land on the right local date."""
    from zoneinfo import ZoneInfo

    cases = [
        (21.2167, 81.4333, 5.5, "Asia/Kolkata"),   # central India, early sunrise
        (26.9124, 75.7873, 5.5, "Asia/Kolkata"),   # Jaipur
        (-33.8688, 151.2093, 11.0, "Australia/Sydney"),
        (40.7128, -74.0060, -4.0, "America/New_York"),
    ]

    for lat, lon, offset, tz in cases:
        day = date(2026, 5, 15)
        sunrise, _ = _sun_events(day, lat, lon, offset)
        assert sunrise is not None, tz
        local = sunrise + timedelta(hours=offset)
        assert local.date() == day, f"{tz}: sunrise fell on {local.date()}"
        assert 3 <= local.hour <= 9, f"{tz}: implausible sunrise {local}"


def test_rahu_kalam_present_and_ordered():
    p = compute_panchanga(REF_UTC, *JAIPUR, utc_offset_hours=5.5)
    rk = p["rahu_kalam"]
    assert rk is not None and rk["start"] < rk["end"]
    assert p["sunrise"] < p["sunset"]


# --------------------------------------------------------------------------
# Vimshottari dasha
# --------------------------------------------------------------------------

def test_dasha_lord_periods_sum_to_120_years():
    from jyotish.dasha import DASHA_SEQUENCE

    assert sum(years for _, years in DASHA_SEQUENCE) == TOTAL_CYCLE_YEARS


def test_balance_at_birth_within_lord_period():
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    lord, remaining = balance_at_birth(lons["Moon"])
    # Moon in Ardra -> Rahu-ruled nakshatra, Rahu mahadasha is 18 years
    assert lord == "Rahu"
    assert 0 < remaining <= 18


def test_dasha_periods_are_contiguous_and_start_at_birth():
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    periods = compute_vimshottari(REF_UTC, lons["Moon"], years_span=120)

    assert periods[0].start == REF_UTC
    for a, b in zip(periods, periods[1:]):
        assert a.end == b.start, "gap or overlap between mahadashas"


def test_antardashas_tile_their_mahadasha():
    """The classic bug: compressing nine antardashas into a partial first period."""
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    periods = compute_vimshottari(REF_UTC, lons["Moon"], years_span=60)

    for maha in periods[1:4]:  # skip the clipped first period
        assert maha.children, "mahadasha has no antardashas"
        assert maha.children[0].start == maha.start
        assert maha.children[-1].end == maha.end
        assert maha.children[0].lord == maha.lord, "antardasha starts with own lord"

        total = sum(c.duration_days for c in maha.children)
        assert abs(total - maha.duration_days) < 1e-6


def test_antardasha_proportions_follow_the_cycle():
    from jyotish.dasha import _LORD_YEARS

    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    periods = compute_vimshottari(REF_UTC, lons["Moon"], years_span=60)
    maha = periods[1]

    for child in maha.children:
        expected = maha.duration_days * (_LORD_YEARS[child.lord] / TOTAL_CYCLE_YEARS)
        assert abs(child.duration_days - expected) < 1e-6


def test_find_at_returns_three_level_chain():
    lons = sidereal_longitudes(REF_UTC, Ayanamsa.LAHIRI)
    periods = compute_vimshottari(REF_UTC, lons["Moon"], years_span=80)

    chain = find_at(periods, datetime(2026, 7, 27, tzinfo=timezone.utc))
    assert len(chain) == 3
    assert [p.level for p in chain] == [1, 2, 3]


# --------------------------------------------------------------------------
# Timezone resolution -- the historical-correctness gate
# --------------------------------------------------------------------------

def _birth(y, m, d, hh, mm, lat, lon, **kw) -> BirthData:
    return BirthData(
        birth_date=date(y, m, d), birth_time=time(hh, mm),
        latitude=lat, longitude=lon, **kw,
    )


def test_resolves_indian_coordinates_to_kolkata():
    assert resolve_timezone_name(*JAIPUR) == "Asia/Kolkata"


def test_modern_indian_birth_is_plus_5_30():
    r = resolve_time(_birth(2000, 3, 14, 4, 25, *JAIPUR))
    assert r.utc_offset_hours == 5.5
    assert r.utc_datetime == REF_UTC


def test_wartime_dst_is_honoured():
    """India observed +6:30 during 1942-1945 -- tzdata knows this; a hardcoded
    +5:30 would silently shift the chart by a full hour."""
    r = resolve_time(_birth(1943, 6, 15, 10, 0, *JAIPUR))
    assert r.utc_offset_hours == 6.5
    assert any("1942" in a for a in r.advisories)


def test_pre_1956_bombay_birth_raises_advisory():
    """tzdata has no Bombay zone, so it silently assumes IST. We must warn."""
    r = resolve_time(_birth(1950, 4, 10, 9, 30, 19.076, 72.877))
    assert r.utc_offset_hours == 5.5
    assert any("Bombay Time" in a for a in r.advisories)


def test_offset_override_wins():
    r = resolve_time(
        _birth(1950, 4, 10, 9, 30, 19.076, 72.877, tz_offset_override=4.85)
    )
    assert r.source == "override"
    assert r.utc_offset_hours == 4.85
    # 09:30 at +4:51 is 04:39 UTC
    assert r.utc_datetime == datetime(1950, 4, 10, 4, 39, tzinfo=timezone.utc)


def test_southern_hemisphere_birth_resolves():
    r = resolve_time(_birth(1985, 12, 1, 6, 0, -33.8688, 151.2093))
    assert r.tz_name == "Australia/Sydney"
    assert r.utc_offset_hours == 11.0  # AEDT in December
    assert r.is_dst


def test_unknown_time_anchors_to_noon():
    b = BirthData(
        birth_date=date(2000, 3, 14), birth_time=None, time_known=False,
        latitude=JAIPUR[0], longitude=JAIPUR[1],
    )
    assert b.local_datetime().hour == 12


def test_time_required_when_known():
    with pytest.raises(ValueError):
        BirthData(
            birth_date=date(2000, 3, 14), birth_time=None, time_known=True,
            latitude=JAIPUR[0], longitude=JAIPUR[1],
        )
