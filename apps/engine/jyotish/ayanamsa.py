"""Ayanamsa computation, owned by us rather than by the chart library.

Two reasons this lives here instead of being delegated:

1. `jyotishganit` exposes no ayanamsa parameter at all -- it hardcodes True Chitra
   Paksha -- so Lahiri, the Government of India standard that AstroSage and JHora
   display, has to come from somewhere.

2. Its exposed `calculate_ayanamsa()` does not satisfy True Chitra's own defining
   property (Spica at exactly 180 deg sidereal). See `docs/ayanamsa-findings.md`.

Definitions implemented:

  True Chitra Paksha -- ayanamsa such that Spica's apparent longitude is exactly
      180 deg. Tracks Spica's real proper motion.

  Lahiri -- the official standard: a fixed value at a reference epoch, carried
      forward by accumulated general precession only (no proper motion). Swiss
      Ephemeris anchors it at JD 2415020.0 = 22.460148 deg, which we reuse so our
      numbers line up with the ecosystem users cross-check against.
"""

from __future__ import annotations

from functools import lru_cache

from skyfield.api import Star
from skyfield.framelib import ecliptic_frame

from .ephemeris import ephemeris, timescale
from .models import Ayanamsa

# Spica (Alpha Virginis / Chitra), HIP 65474 in the Hipparcos catalogue (CDS I/239).
# It is the only star we need, so its row lives here instead of in a 51MB download.
_SPICA_POSITION = {
    "ra_hours": 201.29835230 / 15.0,
    "dec_degrees": -11.16124491,
    "epoch": 1721045.0 + 1991.25 * 365.25,  # J1991.25, as Skyfield computes it
}
_SPICA_MOTION = {
    "ra_mas_per_year": -42.50,
    "dec_mas_per_year": -31.73,
    "parallax_mas": 12.44,
}

# Swiss Ephemeris anchor for the official Lahiri ayanamsa.
LAHIRI_T0_JD = 2415020.0
LAHIRI_T0_VALUE = 22.460148

# Offsets of other systems from Lahiri, in arcseconds. Raman and KP are both
# defined as fixed displacements from the Lahiri zero point.
_LAHIRI_OFFSETS_ARCSEC: dict[Ayanamsa, float] = {
    Ayanamsa.RAMAN: -1155.0,  # Raman runs ~19'15" behind Lahiri
    Ayanamsa.KP: -19.7,       # Krishnamurti runs ~19.7" behind Lahiri
}


@lru_cache(maxsize=1)
def _load_ephemeris():
    return ephemeris()


@lru_cache(maxsize=1)
def _load_spica() -> Star:
    return Star(**_SPICA_POSITION, **_SPICA_MOTION)


@lru_cache(maxsize=1)
def _load_spica_fixed() -> Star:
    """Spica with proper motion zeroed out.

    Used as an arbitrary but stable ICRF direction for measuring accumulated
    general precession -- the quantity the official Lahiri definition advances by.
    """
    return Star(**_SPICA_POSITION)


def _ecliptic_longitude(target, t) -> float:
    """Apparent geocentric ecliptic longitude, in the ecliptic of date.

    Cast to a plain float -- see the note in astronomy.tropical_longitude.
    """
    eph = _load_ephemeris()
    apparent = eph["earth"].at(t).observe(target).apparent()
    _, lon, _ = apparent.frame_latlon(ecliptic_frame)
    return float(lon.degrees % 360)


def true_chitra_ayanamsa(t) -> float:
    """Ayanamsa placing Spica at exactly 180 degrees sidereal."""
    return (_ecliptic_longitude(_load_spica(), t) - 180.0) % 360


def lahiri_ayanamsa(t) -> float:
    """Official Lahiri: anchored value plus accumulated general precession."""
    t0 = timescale().tt_jd(LAHIRI_T0_JD)
    reference = _load_spica_fixed()
    precession = _ecliptic_longitude(reference, t) - _ecliptic_longitude(reference, t0)
    return (LAHIRI_T0_VALUE + precession) % 360


def ayanamsa_for(system: Ayanamsa, t) -> float:
    """Ayanamsa in degrees for the requested system at time `t`."""
    if system is Ayanamsa.TRUE_CHITRA:
        return true_chitra_ayanamsa(t)

    base = lahiri_ayanamsa(t)
    offset_arcsec = _LAHIRI_OFFSETS_ARCSEC.get(system, 0.0)
    return (base + offset_arcsec / 3600.0) % 360
