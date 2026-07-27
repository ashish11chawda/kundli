"""The seam between our product logic and whichever jyotish library computes charts.

Everything downstream -- rules, interpretation, API responses, golden tests --
depends only on this protocol and on the plain dicts it returns. `jyotishganit`
is young (~39 GitHub stars), so the plan requires that swapping it for
`libephemeris` or pyswisseph stays a one-file change. Keeping the seam honest is
the whole point: no jyotishganit types may escape an adapter module.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from ..models import BirthData, TimeResolution


@runtime_checkable
class ChartEngine(Protocol):
    """Computes raw chart data for a birth.

    Implementations must return JSON-serialisable primitives only, and must apply
    the ayanamsa requested in `birth.ayanamsa` rather than their own default.
    """

    name: str
    version: str

    def compute_chart(
        self, birth: BirthData, resolution: TimeResolution
    ) -> dict[str, Any]:
        """Natal chart: planets, houses, vargas, panchanga, ashtakavarga, strengths."""
        ...

    def compute_dasha(
        self, birth: BirthData, resolution: TimeResolution, levels: int = 3
    ) -> dict[str, Any]:
        """Vimshottari periods from birth, nested to `levels` deep."""
        ...
