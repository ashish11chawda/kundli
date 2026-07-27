"""Panchanga -- the five limbs, plus the day windows the "Today" screen needs.

Owned here for the same reason as dasha: the chart library derives these from a
defective ayanamsa (docs/ayanamsa-findings.md), which misreports the nakshatra
whenever the Moon sits within ~0.37 degrees of a boundary.

Note which quantities the ayanamsa actually affects:
  * tithi and karana depend on (Moon - Sun), so the ayanamsa cancels out;
  * nakshatra and yoga do not cancel and must use sidereal longitudes.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from skyfield import almanac
from skyfield.api import wgs84

from .astronomy import (
    NAKSHATRA_SPAN,
    _eph,
    _timescale,
    nakshatra_of,
    sidereal_longitudes,
)
from .models import Ayanamsa

TITHI_NAMES = [
    "Pratipada", "Dvitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi",
    "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi", "Dvadashi",
    "Trayodashi", "Chaturdashi",
]

YOGA_NAMES = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
    "Sukarman", "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata",
    "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti",
]

# Seven repeating (chara) karanas, then three fixed ones close the lunar month.
CHARA_KARANAS = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti"]

VAARA_NAMES = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]

# Which eighth of the daytime span Rahu Kalam occupies, by weekday.
_RAHU_KALAM_SEGMENT = {
    "Sunday": 8, "Monday": 2, "Tuesday": 7, "Wednesday": 5,
    "Thursday": 6, "Friday": 4, "Saturday": 3,
}


def tithi_of(sun_long: float, moon_long: float) -> dict:
    """Lunar day. 30 tithis of 12 degrees of Moon-Sun elongation each."""
    elongation = (moon_long - sun_long) % 360
    index = int(elongation // 12)  # 0..29
    fraction = (elongation % 12) / 12.0

    if index < 15:
        paksha, name = "Shukla", (
            "Purnima" if index == 14 else TITHI_NAMES[index]
        )
    else:
        paksha, name = "Krishna", (
            "Amavasya" if index == 29 else TITHI_NAMES[index - 15]
        )

    return {
        "index": index + 1,
        "name": f"{paksha} {name}",
        "paksha": paksha,
        "fraction_elapsed": round(fraction, 4),
    }


def yoga_of(sun_long: float, moon_long: float) -> dict:
    """Sum of sidereal longitudes divided into 27 parts."""
    total = (sun_long + moon_long) % 360
    index = int(total // NAKSHATRA_SPAN)
    return {
        "index": index + 1,
        "name": YOGA_NAMES[index],
        "fraction_elapsed": round((total % NAKSHATRA_SPAN) / NAKSHATRA_SPAN, 4),
    }


def karana_of(sun_long: float, moon_long: float) -> dict:
    """Half-tithi. 60 per lunar month: one opening fixed, 56 cyclic, three closing."""
    elongation = (moon_long - sun_long) % 360
    n = int(elongation // 6)  # 0..59

    if n == 0:
        name = "Kimstughna"
    elif n <= 56:
        name = CHARA_KARANAS[(n - 1) % 7]
    else:
        name = {57: "Shakuni", 58: "Chatushpada", 59: "Naga"}[n]

    return {"index": n + 1, "name": name}


def _sun_events(
    day: date, latitude: float, longitude: float, utc_offset_hours: float = 0.0
):
    """(sunrise, sunset) as UTC datetimes for the *local* civil day.

    The search window must bracket the local day, not the UTC day. At 81 deg E
    sunrise is around 05:26 IST, which is 23:56 UTC on the *previous* date -- a
    UTC-day window misses it entirely and returns the following morning's
    sunrise instead, pushing every sunrise-derived value out by a day.

    This stayed hidden for a while because it only bites where local sunrise is
    earlier than the UTC offset. Jaipur in March (sunrise 06:37 IST, i.e. 01:07
    UTC) sits safely inside the UTC day; central India in May does not.
    """
    ts = _timescale()
    eph = _eph()
    place = wgs84.latlon(latitude, longitude)

    offset = timedelta(hours=utc_offset_hours)
    start = datetime(day.year, day.month, day.day) - offset
    end = start + timedelta(days=1)

    t0 = ts.utc(start.year, start.month, start.day, start.hour, start.minute)
    t1 = ts.utc(end.year, end.month, end.day, end.hour, end.minute)

    times, is_rise = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, place))

    sunrise = sunset = None
    for t, rising in zip(times, is_rise):
        if rising and sunrise is None:
            sunrise = t.utc_datetime()
        elif not rising and sunset is None:
            sunset = t.utc_datetime()

    return sunrise, sunset


def _day_windows(sunrise: datetime | None, sunset: datetime | None, vaara: str) -> dict:
    """Rahu Kalam and Abhijit Muhurat, derived from the daytime span."""
    if sunrise is None or sunset is None:
        return {"rahu_kalam": None, "abhijit_muhurat": None}

    daylight = sunset - sunrise

    segment = _RAHU_KALAM_SEGMENT[vaara]
    eighth = daylight / 8
    rahu_start = sunrise + eighth * (segment - 1)

    # Abhijit is the 8th of 15 muhurtas -- the one straddling local noon.
    muhurta = daylight / 15
    abhijit_start = sunrise + muhurta * 7

    return {
        "rahu_kalam": {
            "start": rahu_start.isoformat(),
            "end": (rahu_start + eighth).isoformat(),
        },
        "abhijit_muhurat": {
            "start": abhijit_start.isoformat(),
            "end": (abhijit_start + muhurta).isoformat(),
        },
    }


def compute_panchanga(
    utc: datetime,
    latitude: float,
    longitude: float,
    utc_offset_hours: float,
    system: Ayanamsa = Ayanamsa.LAHIRI,
) -> dict:
    """Five limbs at an instant, plus the day's Rahu Kalam and Abhijit windows."""
    longitudes = sidereal_longitudes(utc, system)
    sun, moon = longitudes["Sun"], longitudes["Moon"]

    nak_name, pada, fraction = nakshatra_of(moon)

    local_date = (utc + timedelta(hours=utc_offset_hours)).date()
    sunrise, sunset = _sun_events(local_date, latitude, longitude, utc_offset_hours)

    # The Vedic day runs sunrise to sunrise, so an instant before sunrise still
    # belongs to the previous weekday.
    vaara_date = local_date
    if sunrise is not None and utc < sunrise:
        vaara_date = local_date - timedelta(days=1)
    vaara = VAARA_NAMES[vaara_date.weekday()]

    return {
        "tithi": tithi_of(sun, moon),
        "nakshatra": {
            "name": nak_name,
            "pada": pada,
            "fraction_elapsed": round(fraction, 4),
        },
        "yoga": yoga_of(sun, moon),
        "karana": karana_of(sun, moon),
        "vaara": vaara,
        "sunrise": sunrise.isoformat() if sunrise else None,
        "sunset": sunset.isoformat() if sunset else None,
        **_day_windows(sunrise, sunset, vaara),
    }
