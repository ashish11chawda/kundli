"""Planetary dignity: how comfortable a planet is in the sign it landed in.

This is classical, computable, and it is what separates "you have Mars in
Capricorn" from "you have Mars in Capricorn, which is the single best place it
can be." Dignity is most of what makes a reading feel specific rather than
generic, so it is worth getting exactly right.

Ranked strongest to weakest: exalted, own sign, friendly, neutral, enemy,
debilitated.
"""

from __future__ import annotations

from .astronomy import SIGNS

# Sign a planet rules. Two each except the luminaries.
OWN_SIGNS: dict[str, list[str]] = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
    "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"],
    "Saturn": ["Capricorn", "Aquarius"],
}

# Sign of exaltation, and the exact degree of deepest exaltation.
EXALTATION: dict[str, tuple[str, float]] = {
    "Sun": ("Aries", 10.0),
    "Moon": ("Taurus", 3.0),
    "Mars": ("Capricorn", 28.0),
    "Mercury": ("Virgo", 15.0),
    "Jupiter": ("Cancer", 5.0),
    "Venus": ("Pisces", 27.0),
    "Saturn": ("Libra", 20.0),
    # The nodes are handled differently across schools; this is the common one.
    "Rahu": ("Taurus", 20.0),
    "Ketu": ("Scorpio", 20.0),
}

# Debilitation is the sign opposite exaltation.
DEBILITATION: dict[str, tuple[str, float]] = {
    planet: (SIGNS[(SIGNS.index(sign) + 6) % 12], degree)
    for planet, (sign, degree) in EXALTATION.items()
}

# Natural friendships, from Parashara.
FRIENDS: dict[str, set[str]] = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}

ENEMIES: dict[str, set[str]] = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
}

SIGN_LORDS: dict[str, str] = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}

# How each dignity reads in plain language, and whether it is a strength.
DIGNITY_MEANING: dict[str, dict[str, str]] = {
    "exalted": {
        "label": "Exalted",
        "tone": "strong",
        "plain": "The best possible placement for this planet — it works here "
                 "with unusual clarity and force. Treat this as a genuine "
                 "strength you can lean on.",
    },
    "own sign": {
        "label": "Own sign",
        "tone": "strong",
        "plain": "This planet rules the sign it's sitting in, so it's at home — "
                 "comfortable, stable and self-sufficient here.",
    },
    "friendly": {
        "label": "Friendly sign",
        "tone": "good",
        "plain": "A supportive placement. The planet gets on well with its host "
                 "and can do its job without much friction.",
    },
    "neutral": {
        "label": "Neutral sign",
        "tone": "neutral",
        "plain": "Neither helped nor hindered — this planet expresses itself "
                 "fairly plainly here.",
    },
    "enemy": {
        "label": "Difficult sign",
        "tone": "hard",
        "plain": "This planet is working against the grain here. Not a verdict — "
                 "it usually means the area takes conscious effort rather than "
                 "coming naturally.",
    },
    "debilitated": {
        "label": "Debilitated",
        "tone": "hard",
        "plain": "The most awkward placement for this planet. Classically read "
                 "as a weak spot, but very often it's the area where someone "
                 "does their most deliberate growing — the struggle is the point.",
    },
}


def dignity_of(planet: str, sign: str, degree: float) -> dict[str, object]:
    """Where this planet stands in this sign, with a plain reading."""
    exalt_sign, exalt_degree = EXALTATION.get(planet, ("", 0.0))
    debil_sign, _ = DEBILITATION.get(planet, ("", 0.0))

    if sign == exalt_sign:
        status = "exalted"
    elif sign == debil_sign:
        status = "debilitated"
    elif sign in OWN_SIGNS.get(planet, []):
        status = "own sign"
    else:
        lord = SIGN_LORDS[sign]
        if lord in FRIENDS.get(planet, set()):
            status = "friendly"
        elif lord in ENEMIES.get(planet, set()):
            status = "enemy"
        else:
            status = "neutral"

    meaning = DIGNITY_MEANING[status]
    result: dict[str, object] = {
        "status": status,
        "label": meaning["label"],
        "tone": meaning["tone"],
        "plain": meaning["plain"],
        "sign_lord": SIGN_LORDS[sign],
    }

    # How close to the exact degree of deepest exaltation or fall.
    if status in ("exalted", "debilitated"):
        result["exact_degree"] = exalt_degree
        result["near_exact"] = abs(degree - exalt_degree) <= 3.0

    return result
