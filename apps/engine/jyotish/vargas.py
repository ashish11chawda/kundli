"""Divisional charts (varga chakra).

Each varga subdivides a sign and maps the part onto a new sign; only the mapping
rule differs between them. All are pure functions of sidereal longitude, so they
need no ephemeris and inherit whatever ayanamsa produced the longitude.

Implemented here rather than delegated because the library we had planned to use
for them is unusable at runtime (see docs/ayanamsa-findings.md).
"""

from __future__ import annotations

from .astronomy import SIGNS

# Sign qualities drive several varga rules.
MOVABLE = {0, 3, 6, 9}    # Aries, Cancer, Libra, Capricorn
FIXED = {1, 4, 7, 10}     # Taurus, Leo, Scorpio, Aquarius
# remaining four are dual/common


def _sign_index(longitude: float) -> int:
    return int(longitude // 30) % 12


def _part(longitude: float, divisions: int) -> int:
    """Which subdivision of the sign the longitude falls in, 0-based."""
    within = longitude % 30
    return int(within / (30.0 / divisions))


def d1_rasi(longitude: float) -> int:
    return _sign_index(longitude)


def d2_hora(longitude: float) -> int:
    """Wealth. Odd signs: first half Leo, second half Cancer; even signs reversed."""
    sign = _sign_index(longitude)
    first_half = (longitude % 30) < 15
    odd = sign % 2 == 0  # Aries (index 0) is the first odd sign
    if odd:
        return 4 if first_half else 3   # Leo : Cancer
    return 3 if first_half else 4       # Cancer : Leo


def d3_drekkana(longitude: float) -> int:
    """Siblings and courage. Thirds map to the sign, the 5th, and the 9th from it."""
    sign = _sign_index(longitude)
    return (sign + [0, 4, 8][_part(longitude, 3)]) % 12


def d7_saptamsa(longitude: float) -> int:
    """Children. Odd signs count from themselves, even signs from the 7th."""
    sign = _sign_index(longitude)
    start = sign if sign % 2 == 0 else (sign + 6) % 12
    return (start + _part(longitude, 7)) % 12


def d9_navamsa(longitude: float) -> int:
    """Marriage and dharma -- the most consulted varga after the rasi chart.

    The continuous form below is equivalent to the classical element rule
    (movable signs start from themselves, fixed from the 9th, dual from the 5th).
    """
    return int(longitude * 9 / 30) % 12


def d10_dasamsa(longitude: float) -> int:
    """Career. Odd signs count from themselves, even signs from the 9th."""
    sign = _sign_index(longitude)
    start = sign if sign % 2 == 0 else (sign + 8) % 12
    return (start + _part(longitude, 10)) % 12


def d12_dwadasamsa(longitude: float) -> int:
    """Ancestral karma. Twelfths counted from the sign itself."""
    sign = _sign_index(longitude)
    return (sign + _part(longitude, 12)) % 12


VARGAS = {
    "D1": d1_rasi,
    "D2": d2_hora,
    "D3": d3_drekkana,
    "D7": d7_saptamsa,
    "D9": d9_navamsa,
    "D10": d10_dasamsa,
    "D12": d12_dwadasamsa,
}


def varga_chart(
    varga: str, longitudes: dict[str, float], reference: float
) -> list[dict]:
    """Whole-sign houses for one divisional chart.

    `reference` is the lagna longitude (or the Moon's, when the birth time is
    unknown); its varga sign becomes house 1.
    """
    fn = VARGAS[varga]
    first = fn(reference)

    houses = []
    for i in range(12):
        sign_index = (first + i) % 12
        houses.append({
            "number": i + 1,
            "sign": SIGNS[sign_index],
            "occupants": [
                name for name, lon in longitudes.items() if fn(lon) == sign_index
            ],
        })
    return houses


def all_vargas(longitudes: dict[str, float], reference: float) -> dict[str, list[dict]]:
    return {name: varga_chart(name, longitudes, reference) for name in VARGAS}
