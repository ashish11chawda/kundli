"""The default chart engine -- now fully self-contained.

Named for `jyotishganit` because that was the intended backing library, but two
independent defects removed it from the runtime path (see
docs/ayanamsa-findings.md):

  1. its exposed ayanamsa does not accumulate precession, drifting up to ~3500
     arcseconds and corrupting the Panchanga and Vimshottari built on it;
  2. it calls `location.longitude.hours` on a degrees-valued Skyfield angle,
     which current Skyfield rejects -- so `calculate_birth_chart()` raises for
     *every* input on a fresh install. It pins only `skyfield>=1.45`.

Its planetary longitudes were accurate, but we had already replaced those, and
the divisional charts it was left supplying are pure functions of longitude that
`vargas.py` now computes directly. Nothing is lost by dropping it, and we no
longer inherit its bugs.

Shadbala and Ashtakavarga are the one genuine gap this leaves; both are planned
for the rules layer and neither is on a screen yet.
"""

from __future__ import annotations

from typing import Any

from ..astronomy import (
    ascendant,
    describe,
    retrograde_states,
    sidereal_longitudes,
    to_skyfield_time,
)
from ..ayanamsa import ayanamsa_for
from ..dasha import compute_vimshottari
from ..models import BirthData, TimeResolution
from ..panchanga import compute_panchanga
from ..vargas import all_vargas

GRAHAS = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn", "Rahu", "Ketu",
]


class JyotishganitAdapter:
    """Default engine implementation. Satisfies `ChartEngine`."""

    name = "kundli-native"
    version = "0.2.0"

    def compute_chart(
        self, birth: BirthData, resolution: TimeResolution
    ) -> dict[str, Any]:
        utc = resolution.utc_datetime
        t = to_skyfield_time(utc)
        ayan = ayanamsa_for(birth.ayanamsa, t)

        # Positions come from our own astronomy, verified to <1 arcsec.
        longitudes = sidereal_longitudes(utc, birth.ayanamsa)
        retrogrades = retrograde_states(utc)
        planets = {
            name: {**describe(longitudes[name]), "retrograde": retrogrades[name]}
            for name in GRAHAS
        }

        lagna = ascendant(utc, birth.latitude, birth.longitude, birth.ayanamsa)
        houses = self._whole_sign_houses(lagna, longitudes)

        result: dict[str, Any] = {
            "engine": {"name": self.name, "version": self.version},
            "ayanamsa": {
                "system": birth.ayanamsa.value,
                "degrees": round(ayan, 6),
            },
            "time": resolution.model_dump(mode="json"),
            "planets": planets,
            "panchanga": compute_panchanga(
                utc, birth.latitude, birth.longitude,
                resolution.utc_offset_hours, birth.ayanamsa,
            ),
        }

        if birth.time_known:
            result["ascendant"] = describe(lagna)
            result["houses"] = houses
            result["vargas"] = all_vargas(longitudes, lagna)
        else:
            # Chandra lagna: houses counted from the Moon instead, and the
            # ascendant withheld entirely rather than shown with a caveat.
            result["ascendant"] = None
            result["houses"] = self._whole_sign_houses(
                longitudes["Moon"], longitudes
            )
            result["vargas"] = all_vargas(longitudes, longitudes["Moon"])
            result["house_basis"] = "chandra_lagna"

        result["retrogrades"] = retrogrades
        return result

    @staticmethod
    def _whole_sign_houses(
        reference_longitude: float, longitudes: dict[str, float]
    ) -> list[dict[str, Any]]:
        """Whole-sign houses: house 1 is the entire sign holding the reference point."""
        from ..astronomy import SIGNS

        first_sign = int(reference_longitude // 30) % 12
        houses = []
        for i in range(12):
            sign_index = (first_sign + i) % 12
            occupants = [
                name for name, lon in longitudes.items()
                if int(lon // 30) % 12 == sign_index
            ]
            houses.append({
                "number": i + 1,
                "sign": SIGNS[sign_index],
                "occupants": occupants,
            })
        return houses

    def compute_dasha(
        self, birth: BirthData, resolution: TimeResolution, levels: int = 3
    ) -> dict[str, Any]:
        utc = resolution.utc_datetime
        moon = sidereal_longitudes(utc, birth.ayanamsa)["Moon"]

        periods = compute_vimshottari(utc, moon, years_span=120, max_level=levels)
        from ..dasha import balance_at_birth

        lord, remaining = balance_at_birth(moon)
        return {
            "system": "vimshottari",
            "ayanamsa": birth.ayanamsa.value,
            "birth_lord": lord,
            "balance_years": round(remaining, 6),
            "periods": [p.to_dict() for p in periods],
        }
