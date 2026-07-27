"""Resolve a local wall-clock birth time to UTC, historically correctly.

The single most common silent error in kundli software is treating India as a
permanent UTC+5:30. It was not:

  * 1942-09-01 .. 1945-10-15  wartime DST put India at +6:30.
  * Before 1906, `Asia/Kolkata` carries local mean time transitions.
  * Bombay Time (+4:51) was in civil use in Mumbai until 1955 and Calcutta Time
    (+5:53:20) until 1948 -- and tzdata models NEITHER, because it maps all of
    India to the single `Asia/Kolkata` zone. A 1950 Mumbai birth certificate may
    therefore record a time that is ~39 minutes away from what tzdata assumes.

The first two we get right for free by asking tzdata for the offset *at the birth
instant*. The third cannot be inferred -- it depends on which clock the hospital
read -- so we detect the ambiguity and surface an advisory plus an override field.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from timezonefinder import TimezoneFinder

from ..models import BirthData, TimeResolution

# Instantiated once: it memory-maps a ~50MB polygon index, so construction is the
# expensive part and lookups afterwards are cheap.
_tf = TimezoneFinder()

# Civil times used in British India that tzdata does not represent.
BOMBAY_TIME_HOURS = 4 + 51 / 60          # UTC+04:51
CALCUTTA_TIME_HOURS = 5 + 53 / 60 + 20 / 3600  # UTC+05:53:20
MADRAS_TIME_HOURS = 5 + 21 / 60 + 14 / 3600    # UTC+05:21:14

# Rough bounding boxes (lat_min, lat_max, lon_min, lon_max) for the metros whose
# local civil time survived after IST was defined.
_BOMBAY_BOX = (18.7, 19.4, 72.6, 73.2)
_CALCUTTA_BOX = (22.3, 22.8, 88.2, 88.6)

BOMBAY_TIME_ABANDONED = 1955
CALCUTTA_TIME_ABANDONED = 1948


def _in_box(lat: float, lon: float, box: tuple[float, float, float, float]) -> bool:
    lat_min, lat_max, lon_min, lon_max = box
    return lat_min <= lat <= lat_max and lon_min <= lon <= lon_max


def resolve_timezone_name(latitude: float, longitude: float) -> str:
    """IANA zone for a coordinate, offline.

    Falls back to a longitude-derived fixed offset for ocean coordinates, which
    `timezonefinder` returns None for.
    """
    tz = _tf.timezone_at(lat=latitude, lng=longitude)
    if tz is None:
        tz = _tf.certain_timezone_at(lat=latitude, lng=longitude)
    if tz is None:
        # Nautical time: 15 degrees of longitude per hour.
        offset = round(longitude / 15.0)
        sign = "+" if offset <= 0 else "-"  # Etc/GMT signs are inverted
        tz = f"Etc/GMT{sign}{abs(offset)}"
    return tz


def _historical_advisories(birth: BirthData, tz_name: str) -> list[str]:
    """Flag cases where tzdata is confidently wrong or the record is ambiguous."""
    advisories: list[str] = []
    year = birth.birth_date.year
    lat, lon = birth.latitude, birth.longitude

    if tz_name == "Asia/Kolkata":
        if _in_box(lat, lon, _BOMBAY_BOX) and year <= BOMBAY_TIME_ABANDONED:
            advisories.append(
                f"Born in the Bombay area in {year}, when Bombay Time (UTC+4:51) was "
                "still in civil use alongside IST. tzdata has no Bombay zone and has "
                "assumed IST (+5:30). If the recorded time came from a Bombay Time "
                "clock, set tz_offset_override to 4.85 -- a 39-minute difference that "
                "will change the ascendant by roughly 10 degrees."
            )
        if _in_box(lat, lon, _CALCUTTA_BOX) and year <= CALCUTTA_TIME_ABANDONED:
            advisories.append(
                f"Born in the Calcutta area in {year}, when Calcutta Time "
                "(UTC+5:53:20) was still in use. tzdata has assumed IST (+5:30). "
                "If the recorded time came from a Calcutta Time clock, set "
                "tz_offset_override to 5.8889."
            )
        if 1942 <= year <= 1945:
            advisories.append(
                "Born during the 1942-1945 wartime period, when India observed "
                "+6:30 daylight saving. The offset below is taken from tzdata for "
                "the exact birth instant -- confirm it against the birth record."
            )

    return advisories


def resolve_time(birth: BirthData) -> TimeResolution:
    """Turn a local wall-clock birth time into UTC with a full audit trail."""
    tz_name = birth.tz_name or resolve_timezone_name(birth.latitude, birth.longitude)
    naive_local = birth.local_datetime()
    advisories = _historical_advisories(birth, tz_name)

    if birth.tz_offset_override is not None:
        offset_hours = birth.tz_offset_override
        tzinfo = timezone(timedelta(hours=offset_hours))
        aware = naive_local.replace(tzinfo=tzinfo)
        return TimeResolution(
            tz_name=tz_name,
            utc_offset_hours=offset_hours,
            utc_datetime=aware.astimezone(timezone.utc),
            source="override",
            is_dst=False,
            advisories=advisories,
        )

    zone = ZoneInfo(tz_name)
    aware = naive_local.replace(tzinfo=zone)

    utcoffset = aware.utcoffset()
    assert utcoffset is not None  # ZoneInfo always resolves one
    offset_hours = utcoffset.total_seconds() / 3600.0

    dst = aware.dst() or timedelta(0)

    # A local time inside a DST fall-back happens twice; fold picks which pass.
    # Warn rather than silently choosing, because the two differ by an hour.
    alt = naive_local.replace(tzinfo=zone, fold=1 - birth.dst_fold)
    if alt.utcoffset() != utcoffset:
        advisories.append(
            "This local time occurs twice due to a daylight-saving change. Using "
            f"fold={birth.dst_fold} (UTC{offset_hours:+.2f}); the other reading is "
            f"UTC{(alt.utcoffset().total_seconds() / 3600.0):+.2f}."
        )

    return TimeResolution(
        tz_name=tz_name,
        utc_offset_hours=offset_hours,
        utc_datetime=aware.astimezone(timezone.utc),
        source="tzdata",
        is_dst=dst != timedelta(0),
        advisories=advisories,
    )
