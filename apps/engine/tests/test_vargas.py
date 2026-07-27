"""Divisional chart rules, checked against their classical definitions."""

from __future__ import annotations

import pytest

from jyotish.astronomy import SIGNS
from jyotish.vargas import (
    VARGAS,
    all_vargas,
    d2_hora,
    d3_drekkana,
    d9_navamsa,
    d10_dasamsa,
    d12_dwadasamsa,
    varga_chart,
)


def sign(name: str) -> int:
    return SIGNS.index(name)


def deg(sign_name: str, within: float) -> float:
    return sign(sign_name) * 30.0 + within


# --- D9 Navamsa: the continuous formula must reproduce the element rule -----

@pytest.mark.parametrize("sign_name,expected", [
    ("Aries", "Aries"),        # movable -> starts from itself
    ("Cancer", "Cancer"),
    ("Libra", "Libra"),
    ("Capricorn", "Capricorn"),
    ("Taurus", "Capricorn"),   # fixed -> starts from the 9th
    ("Leo", "Aries"),
    ("Scorpio", "Cancer"),
    ("Aquarius", "Libra"),
    ("Gemini", "Libra"),       # dual -> starts from the 5th
    ("Virgo", "Capricorn"),
    ("Sagittarius", "Aries"),
    ("Pisces", "Cancer"),
])
def test_navamsa_first_pada_follows_element_rule(sign_name, expected):
    assert SIGNS[d9_navamsa(deg(sign_name, 0.1))] == expected


def test_navamsa_advances_one_sign_per_pada():
    """Each navamsa spans 3 deg 20 min."""
    base = deg("Aries", 0)
    for i in range(9):
        assert d9_navamsa(base + i * (30 / 9) + 0.01) == i % 12


# --- other vargas ----------------------------------------------------------

def test_hora_alternates_between_leo_and_cancer():
    assert SIGNS[d2_hora(deg("Aries", 5))] == "Leo"       # odd, first half
    assert SIGNS[d2_hora(deg("Aries", 20))] == "Cancer"   # odd, second half
    assert SIGNS[d2_hora(deg("Taurus", 5))] == "Cancer"   # even, first half
    assert SIGNS[d2_hora(deg("Taurus", 20))] == "Leo"     # even, second half


def test_drekkana_thirds_map_to_1st_5th_9th():
    assert SIGNS[d3_drekkana(deg("Aries", 5))] == "Aries"
    assert SIGNS[d3_drekkana(deg("Aries", 15))] == "Leo"
    assert SIGNS[d3_drekkana(deg("Aries", 25))] == "Sagittarius"


def test_dasamsa_even_sign_starts_from_ninth():
    assert SIGNS[d10_dasamsa(deg("Aries", 1))] == "Aries"
    assert SIGNS[d10_dasamsa(deg("Taurus", 1))] == "Capricorn"


def test_dwadasamsa_counts_from_the_sign_itself():
    """Twelve parts of 2 deg 30 min each, starting from the sign itself."""
    assert SIGNS[d12_dwadasamsa(deg("Aries", 1))] == "Aries"       # part 0
    assert SIGNS[d12_dwadasamsa(deg("Aries", 6))] == "Gemini"      # part 2
    assert SIGNS[d12_dwadasamsa(deg("Aries", 26))] == "Aquarius"   # part 10
    assert SIGNS[d12_dwadasamsa(deg("Aries", 29))] == "Pisces"     # part 11


# --- chart assembly --------------------------------------------------------

def test_varga_chart_has_twelve_houses_starting_at_reference():
    longitudes = {"Sun": deg("Leo", 10), "Moon": deg("Virgo", 27.5)}
    houses = varga_chart("D9", longitudes, reference=deg("Capricorn", 15))

    assert len(houses) == 12
    assert houses[0]["sign"] == SIGNS[d9_navamsa(deg("Capricorn", 15))]
    assert [h["number"] for h in houses] == list(range(1, 13))


def test_every_graha_appears_exactly_once_in_each_varga():
    longitudes = {
        "Sun": 12.3, "Moon": 177.5, "Mars": 287.9, "Mercury": 324.5,
        "Jupiter": 67.6, "Venus": 294.1, "Saturn": 269.5,
        "Rahu": 290.8, "Ketu": 110.8,
    }
    charts = all_vargas(longitudes, reference=285.05)

    assert set(charts) == set(VARGAS)
    for name, houses in charts.items():
        placed = [g for h in houses for g in h["occupants"]]
        assert sorted(placed) == sorted(longitudes), f"{name} misplaced a graha"
