"""The plain-English layer must cover everything the UI can render.

A missing entry shows up as a blank explanation for a beginner -- the exact
audience this layer exists for -- so coverage is asserted rather than assumed.
"""

from __future__ import annotations

from datetime import date, time

import pytest

from jyotish.adapters.jyotishganit_adapter import GRAHAS as ENGINE_GRAHAS
from jyotish.adapters.jyotishganit_adapter import JyotishganitAdapter
from jyotish.astronomy import SIGNS
from jyotish.dasha import DASHA_SEQUENCE
from jyotish.glossary import (
    DASHA_THEMES,
    GRAHAS,
    HOUSES,
    SIGNS as GLOSSARY_SIGNS,
    TERMS,
    VARGA_MEANINGS,
    house_occupants_plain,
    plain_summary,
)
from jyotish.models import BirthData
from jyotish.timeplace.timezone import resolve_time
from jyotish.vargas import VARGAS

BIRTH = BirthData(
    birth_date=date(2000, 3, 14), birth_time=time(4, 25),
    latitude=26.9124, longitude=75.7873,
)


def test_every_graha_has_an_explanation():
    assert set(GRAHAS) == set(ENGINE_GRAHAS)
    for name, entry in GRAHAS.items():
        assert entry["plain"] and entry["governs"] and entry["sanskrit"], name


def test_every_sign_has_an_explanation():
    assert set(GLOSSARY_SIGNS) == set(SIGNS)
    for name, entry in GLOSSARY_SIGNS.items():
        assert entry["traits"] and entry["lord"] in GRAHAS, name


def test_all_twelve_houses_described():
    assert set(HOUSES) == set(range(1, 13))
    for n, entry in HOUSES.items():
        assert entry["name"] and entry["plain"], n


def test_every_dasha_lord_has_a_theme():
    lords = {lord for lord, _ in DASHA_SEQUENCE}
    assert set(DASHA_THEMES) == lords


def test_every_computed_varga_is_explained():
    """A varga the engine produces but the glossary omits renders unlabelled."""
    assert set(VARGA_MEANINGS) == set(VARGAS)


def test_summary_is_readable_and_grounded():
    chart = JyotishganitAdapter().compute_chart(BIRTH, resolve_time(BIRTH))
    summary = plain_summary(chart)

    assert len(summary) == 3
    for section in summary:
        assert section["heading"] and len(section["body"]) > 80

    joined = " ".join(s["body"] for s in summary)
    # Must reference the actual computed placements, not generic filler.
    assert chart["ascendant"]["sign"] in joined
    assert chart["planets"]["Moon"]["nakshatra"] in joined


def test_summary_handles_unknown_birth_time():
    birth = BirthData(
        birth_date=date(2000, 3, 14), birth_time=None, time_known=False,
        latitude=26.9124, longitude=75.7873,
    )
    chart = JyotishganitAdapter().compute_chart(birth, resolve_time(birth))
    summary = plain_summary(chart)

    assert "unknown" in summary[0]["heading"].lower()
    # It must say what is being withheld, not silently drop it.
    assert "birth time" in summary[0]["body"].lower()


def test_house_explanations_cover_all_twelve():
    chart = JyotishganitAdapter().compute_chart(BIRTH, resolve_time(BIRTH))
    rows = house_occupants_plain(chart)

    assert len(rows) == 12
    for r in rows:
        assert r["area"] and r["plain"] and r["note"]

    # Empty houses get a reassuring note rather than a blank cell.
    empties = [r for r in rows if not r["occupants"]]
    assert all("normal" in r["note"] for r in empties)


def test_key_beginner_terms_are_defined():
    """Terms the UI marks up as hoverable must exist, or the tooltip is empty."""
    required = [
        "kundli", "lagna", "nakshatra", "dasha", "antardasha", "panchanga",
        "tithi", "yoga", "karana", "vaara", "rahu kalam", "abhijit muhurat",
        "ayanamsa", "varga",
    ]
    for term in required:
        assert term in TERMS, term
        assert len(TERMS[term]) > 30, term


def test_no_fatalistic_or_medical_language():
    """Tone constraint from the plan: tendencies, not fates or diagnoses."""
    banned = ["will die", "death", "disease", "cancer", "guaranteed", "must not",
              "you will suffer", "doomed"]
    corpus = " ".join([
        *(e["plain"] for e in GRAHAS.values()),
        *DASHA_THEMES.values(),
        *(h["plain"] for h in HOUSES.values()),
        *TERMS.values(),
    ]).lower()
    for phrase in banned:
        assert phrase not in corpus, f"found {phrase!r}"
