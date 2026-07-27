"""Canonical request/response models shared by every engine endpoint.

`BirthData` is deliberately the single input shape for all chart endpoints so that
caching keys, golden-test fixtures and the adapter interface all agree on one
representation of "a birth".
"""

from __future__ import annotations

from datetime import date, datetime, time
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Ayanamsa(str, Enum):
    """Sidereal offset systems.

    LAHIRI is the Government of India standard (Calendar Reform Committee, 1956)
    and what AstroSage/JHora display, so it is our default -- users cross-check
    against those. TRUE_CHITRA is the library's own default and differs by
    30-60 arcseconds, which is negligible for planetary positions but can move
    Vimshottari dasha boundaries by up to ~12 days.
    """

    LAHIRI = "lahiri"
    TRUE_CHITRA = "true_chitra"
    RAMAN = "raman"
    KP = "kp"


class ChartStyle(str, Enum):
    NORTH_INDIAN = "north"
    SOUTH_INDIAN = "south"


class BirthData(BaseModel):
    """A birth event, resolved enough to compute a chart from."""

    name: str | None = None
    birth_date: date
    birth_time: time | None = Field(
        default=None,
        description="Local clock time as recorded at the birth place. Null when unknown.",
    )
    time_known: bool = Field(
        default=True,
        description=(
            "False triggers Chandra-lagna mode: house-dependent output is suppressed "
            "because the ascendant moves ~1 degree every 4 minutes."
        ),
    )

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    place_label: str | None = None

    tz_name: str | None = Field(
        default=None,
        description="IANA zone. Resolved offline from coordinates when omitted.",
    )
    tz_offset_override: float | None = Field(
        default=None,
        description=(
            "Manual UTC offset in hours. Needed for pre-1956 Indian births where the "
            "recorded time may be Bombay Time (+4:51) or Calcutta Time (+5:53:20), "
            "neither of which tzdata models -- it maps all of India to Asia/Kolkata."
        ),
    )
    dst_fold: Literal[0, 1] = Field(
        default=0,
        description="Which pass to take when a local time occurs twice at a DST fall-back.",
    )

    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI

    @model_validator(mode="after")
    def _check_time_consistency(self) -> "BirthData":
        if self.time_known and self.birth_time is None:
            raise ValueError("birth_time is required when time_known is true")
        return self

    def local_datetime(self) -> datetime:
        """Naive local wall-clock datetime.

        When the time is unknown we anchor to 12:00 local. Noon minimises the error
        on the Moon's position (and therefore nakshatra) across the day's span,
        while every house-dependent value is discarded downstream anyway.
        """
        t = self.birth_time if self.time_known and self.birth_time else time(12, 0)
        # datetime.combine() takes no fold argument; set it on the result.
        return datetime.combine(self.birth_date, t).replace(fold=self.dst_fold)


class TimeResolution(BaseModel):
    """Audit trail for how a local wall-clock time became UTC.

    Surfaced in the API response and shown in the UI -- the plan calls for accuracy
    transparency, and an unexplained offset is the most common source of
    "your app is wrong" reports.
    """

    tz_name: str
    utc_offset_hours: float
    utc_datetime: datetime
    source: Literal["override", "tzdata"]
    is_dst: bool = False
    advisories: list[str] = Field(default_factory=list)
