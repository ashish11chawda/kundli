"""Sidereal longitudes of the nine grahas, computed against our own ayanamsa.

We compute Sun and Moon here rather than reading them from the chart library
because Panchanga and Vimshottari both hang off them, and the library's ayanamsa
path is defective (see docs/ayanamsa-findings.md). Computing all nine also gives
the golden tests an independent cross-check against the library's own output.
"""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from typing import Iterable

from skyfield.framelib import ecliptic_frame

from .ayanamsa import ayanamsa_for
from .ephemeris import ephemeris, timescale
from .models import Ayanamsa

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
    "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
    "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

NAKSHATRA_SPAN = 360.0 / 27.0  # 13 deg 20 min
PADA_SPAN = NAKSHATRA_SPAN / 4.0

# Skyfield ephemeris keys. Rahu/Ketu are not bodies -- they are the lunar nodes,
# handled separately below.
_BODY_KEYS = {
    "Sun": "sun",
    "Moon": "moon",
    "Mars": "mars barycenter",
    "Mercury": "mercury barycenter",
    "Jupiter": "jupiter barycenter",
    "Venus": "venus barycenter",
    "Saturn": "saturn barycenter",
}


@lru_cache(maxsize=1)
def _eph():
    return ephemeris()


@lru_cache(maxsize=1)
def _timescale():
    return timescale()


def to_skyfield_time(utc: datetime):
    ts = _timescale()
    return ts.utc(
        utc.year, utc.month, utc.day, utc.hour, utc.minute,
        utc.second + utc.microsecond / 1e6,
    )


def tropical_longitude(body_key: str, t) -> float:
    """Apparent geocentric ecliptic longitude in the ecliptic of date.

    Cast to a plain float here: Skyfield returns numpy scalars, and numpy types
    propagate silently all the way to the API boundary, where `numpy.bool` in
    particular is not JSON-serialisable. Converting once at the source keeps
    every downstream module in plain Python.
    """
    eph = _eph()
    apparent = eph["earth"].at(t).observe(eph[body_key]).apparent()
    _, lon, _ = apparent.frame_latlon(ecliptic_frame)
    return float(lon.degrees % 360)


def mean_lunar_node(t) -> float:
    """Mean ascending lunar node (Rahu), degrees in the ecliptic of date.

    Vedic practice uses the *mean* node rather than the osculating true node, so
    we use the standard polynomial (Meeus, Astronomical Algorithms, ch. 47)
    rather than deriving it from the ephemeris.
    """
    T = float(t.tt - 2451545.0) / 36525.0
    omega = (
        125.0445479
        - 1934.1362891 * T
        + 0.0020754 * T**2
        + T**3 / 467441.0
        - T**4 / 60616000.0
    )
    return float(omega % 360)


def retrograde_states(utc: datetime) -> dict[str, bool]:
    """Which planets appear to move backwards, seen from Earth.

    Retrograde is apparent, not real: it happens when Earth overtakes an outer
    planet (or is overtaken by an inner one), making it seem to reverse against
    the stars. Detected by sampling longitude a day either side of the instant.

    The Sun and Moon are never retrograde. Rahu and Ketu are always retrograde --
    the lunar nodes genuinely do move backwards, by about 19 degrees a year.
    """
    from datetime import timedelta

    before = to_skyfield_time(utc - timedelta(days=1))
    after = to_skyfield_time(utc + timedelta(days=1))

    states: dict[str, bool] = {"Sun": False, "Moon": False}

    for name, key in _BODY_KEYS.items():
        if name in ("Sun", "Moon"):
            continue
        # Signed shortest angular difference, so a 0/360 wrap isn't read as motion.
        delta = (tropical_longitude(key, after) - tropical_longitude(key, before) + 180) % 360 - 180
        # Cast off numpy's bool -- it is not JSON-serialisable and would only
        # surface at the API boundary, far from here.
        states[name] = bool(delta < 0)

    states["Rahu"] = True
    states["Ketu"] = True
    return states


def sidereal_longitudes(
    utc: datetime, system: Ayanamsa = Ayanamsa.LAHIRI
) -> dict[str, float]:
    """Sidereal longitude of each graha, in degrees [0, 360)."""
    t = to_skyfield_time(utc)
    ayan = ayanamsa_for(system, t)

    result = {
        name: (tropical_longitude(key, t) - ayan) % 360
        for name, key in _BODY_KEYS.items()
    }

    rahu = (mean_lunar_node(t) - ayan) % 360
    result["Rahu"] = rahu
    result["Ketu"] = (rahu + 180.0) % 360
    return result


def mean_obliquity(t) -> float:
    """Mean obliquity of the ecliptic in degrees (IAU 1980 polynomial).

    Nutation in obliquity is omitted; it peaks near 9 arcseconds and moves the
    ascendant by only a few arcseconds, well inside our tolerance.
    """
    T = (t.tt - 2451545.0) / 36525.0
    seconds = 21.448 - T * (46.8150 + T * (0.00059 - T * 0.001813))
    return 23.0 + (26.0 + seconds / 60.0) / 60.0


def ascendant(utc: datetime, latitude: float, longitude: float,
              system: Ayanamsa = Ayanamsa.LAHIRI) -> float:
    """Sidereal ascendant (lagna) in degrees.

    The rising degree of the ecliptic for a place and instant. This is the single
    most time-sensitive quantity in the chart -- it advances roughly one degree
    every four minutes, which is why an unknown birth time invalidates every
    house-based reading.
    """
    import math

    t = to_skyfield_time(utc)

    # Right ascension of the midheaven, from local apparent sidereal time.
    lst_hours = (t.gast + longitude / 15.0) % 24.0
    ramc = math.radians(lst_hours * 15.0)

    eps = math.radians(mean_obliquity(t))
    phi = math.radians(latitude)

    y = math.cos(ramc)
    x = -(math.sin(ramc) * math.cos(eps) + math.tan(phi) * math.sin(eps))
    tropical = math.degrees(math.atan2(y, x)) % 360

    return (tropical - ayanamsa_for(system, t)) % 360


def sign_of(longitude: float) -> tuple[str, float]:
    """(sign name, degrees within that sign)."""
    idx = int(longitude // 30) % 12
    return SIGNS[idx], longitude % 30.0


def nakshatra_of(longitude: float) -> tuple[str, int, float]:
    """(nakshatra name, pada 1-4, fraction of the nakshatra already traversed)."""
    idx = int(longitude // NAKSHATRA_SPAN) % 27
    offset = longitude % NAKSHATRA_SPAN
    pada = int(offset // PADA_SPAN) + 1
    return NAKSHATRAS[idx], pada, offset / NAKSHATRA_SPAN


def describe(longitude: float) -> dict[str, object]:
    """Full positional breakdown used across responses."""
    sign, deg = sign_of(longitude)
    nak, pada, frac = nakshatra_of(longitude)
    return {
        "longitude": round(longitude, 6),
        "sign": sign,
        "sign_degrees": round(deg, 6),
        "nakshatra": nak,
        "pada": pada,
        "nakshatra_fraction": round(frac, 6),
    }
