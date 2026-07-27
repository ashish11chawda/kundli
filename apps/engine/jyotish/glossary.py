"""Plain-English meanings for every technical term the app shows.

The product promise is insight for someone who knows nothing about Jyotish, so
every Sanskrit term on screen needs a everyday-language gloss sitting next to it
-- not replacing it. Someone should be able to read their chart cold and also
come away knowing what "nakshatra" means.

This is the first slice of the curated corpus the plan calls for
(`packages/content`). It is deliberately plain text, written once, and is also
the grounding material the interpretation layer will later hand to the model so
its narration stays consistent with what the UI teaches.

Tone rules, applied throughout: describe tendencies rather than fates, never
predict death or disease, and avoid anything that reads as medical, legal or
financial instruction.
"""

from __future__ import annotations

# --- the nine grahas -------------------------------------------------------
# "Graha" means "the one that grasps" -- influences, not literal planets.
GRAHAS: dict[str, dict[str, str]] = {
    "Sun": {
        "sanskrit": "Surya",
        "governs": "core self, confidence, father, authority",
        "plain": "Your sense of who you are, and how comfortably you take charge.",
    },
    "Moon": {
        "sanskrit": "Chandra",
        "governs": "mind, emotions, mother, sense of safety",
        "plain": "Your inner emotional weather — what makes you feel secure. In "
                 "Indian astrology this matters more than your Sun sign.",
    },
    "Mars": {
        "sanskrit": "Mangal",
        "governs": "energy, courage, drive, conflict, siblings",
        "plain": "Your fight and drive — how you push, compete and defend yourself.",
    },
    "Mercury": {
        "sanskrit": "Budh",
        "governs": "communication, intellect, business, learning",
        "plain": "How you think, talk, learn and handle information.",
    },
    "Jupiter": {
        "sanskrit": "Guru",
        "governs": "wisdom, growth, luck, teachers, children",
        "plain": "Where life tends to expand and where guidance finds you.",
    },
    "Venus": {
        "sanskrit": "Shukra",
        "governs": "love, beauty, comfort, money, partnership",
        "plain": "What you find beautiful, and how you relate and enjoy life.",
    },
    "Saturn": {
        "sanskrit": "Shani",
        "governs": "discipline, patience, hard work, delay, endurance",
        "plain": "The slow teacher — where things take longer but last, and where "
                 "you are asked to grow up. Difficult, not evil.",
    },
    "Rahu": {
        "sanskrit": "Rahu",
        "governs": "ambition, obsession, the foreign and unconventional",
        "plain": "A hunger for something new. Drives big leaps, and restlessness "
                 "with what you already have. Not a physical planet — a point "
                 "where the Moon's path crosses the Sun's.",
    },
    "Ketu": {
        "sanskrit": "Ketu",
        "governs": "detachment, spirituality, instinctive skill, letting go",
        "plain": "Where you already have deep instinct and where you lose interest "
                 "in worldly reward. The opposite point to Rahu.",
    },
}

# --- the twelve bhavas (houses): areas of life ----------------------------
HOUSES: dict[int, dict[str, str]] = {
    1: {"name": "Self", "plain": "Your body, personality and first impression — how you come across."},
    2: {"name": "Money & family", "plain": "Savings, possessions, speech, and your immediate family."},
    3: {"name": "Courage & siblings", "plain": "Initiative, communication, short journeys, brothers and sisters."},
    4: {"name": "Home & mother", "plain": "Your home, property, mother, and inner sense of peace."},
    5: {"name": "Creativity & children", "plain": "Romance, children, education, creative work and good fortune."},
    6: {"name": "Work & obstacles", "plain": "Daily routine, service, competition, debts and things you overcome."},
    7: {"name": "Partnership", "plain": "Marriage, close relationships and business partners."},
    8: {"name": "Change & depth", "plain": "Sudden turns, shared resources, inheritance, research and hidden things."},
    9: {"name": "Luck & belief", "plain": "Higher learning, philosophy, father, long travel and good fortune."},
    10: {"name": "Career", "plain": "Profession, status, reputation and public achievement."},
    11: {"name": "Gains & friends", "plain": "Income, networks, hopes fulfilled and elder siblings."},
    12: {"name": "Release & retreat", "plain": "Expenses, foreign lands, solitude, sleep, and spiritual life."},
}

# --- the twelve rashis (signs) --------------------------------------------
SIGNS: dict[str, dict[str, str]] = {
    "Aries": {"sanskrit": "Mesha", "traits": "bold, direct, impatient", "lord": "Mars"},
    "Taurus": {"sanskrit": "Vrishabha", "traits": "steady, comfort-loving, stubborn", "lord": "Venus"},
    "Gemini": {"sanskrit": "Mithuna", "traits": "curious, talkative, restless", "lord": "Mercury"},
    "Cancer": {"sanskrit": "Karka", "traits": "caring, sensitive, protective", "lord": "Moon"},
    "Leo": {"sanskrit": "Simha", "traits": "proud, generous, wants to be seen", "lord": "Sun"},
    "Virgo": {"sanskrit": "Kanya", "traits": "precise, practical, self-critical", "lord": "Mercury"},
    "Libra": {"sanskrit": "Tula", "traits": "charming, fair-minded, indecisive", "lord": "Venus"},
    "Scorpio": {"sanskrit": "Vrishchika", "traits": "intense, private, all-or-nothing", "lord": "Mars"},
    "Sagittarius": {"sanskrit": "Dhanu", "traits": "optimistic, blunt, freedom-loving", "lord": "Jupiter"},
    "Capricorn": {"sanskrit": "Makara", "traits": "disciplined, ambitious, serious", "lord": "Saturn"},
    "Aquarius": {"sanskrit": "Kumbha", "traits": "unconventional, principled, detached", "lord": "Saturn"},
    "Pisces": {"sanskrit": "Meena", "traits": "imaginative, compassionate, dreamy", "lord": "Jupiter"},
}

# --- dasha lords: what a life chapter ruled by each tends to be about ------
DASHA_THEMES: dict[str, str] = {
    "Ketu": "A stripping-back period. Interests fall away, attention turns inward, "
            "and things you clung to loosen. Often confusing at first, clarifying later.",
    "Venus": "The longest chapter, at 20 years. Relationships, comfort, money, "
             "creativity and pleasure come to the foreground.",
    "Sun": "A short, bright chapter about authority and recognition — stepping "
           "forward, and questions of ego, confidence and father figures.",
    "Moon": "Emotional life, home, mother and public connection. Moods and "
            "circumstances change more than usual.",
    "Mars": "Energy, competition and bold moves. Good for action and property; "
            "impatience and conflict need watching.",
    "Rahu": "Ambition and unconventional paths. Rapid, sometimes disorienting "
            "change — foreign places, new fields, big swings.",
    "Jupiter": "Expansion, learning and guidance. Often associated with teaching, "
               "children, and a broader outlook on life.",
    "Saturn": "The long apprenticeship, at 19 years. Slow, demanding, and "
              "structural — what you build here tends to last.",
    "Mercury": "Communication, business, study and networks. A busy, mentally "
               "active chapter with lots of movement.",
}

# --- panchanga and other terms --------------------------------------------
TERMS: dict[str, str] = {
    "kundli": "Your birth chart — a map of where the planets were, from your "
              "birthplace, at the moment you were born.",
    "lagna": "Also called the ascendant or rising sign: the zodiac sign coming up "
             "over the eastern horizon when you were born. It sets the whole "
             "layout of your chart, and it changes roughly every two hours — "
             "which is why your birth time matters so much.",
    "rashi": "A zodiac sign — one of twelve 30-degree slices of the sky.",
    "bhava": "A house — one of twelve areas of life, like career or marriage.",
    "graha": "A planet, in the astrological sense. Literally 'the one that grasps'.",
    "nakshatra": "A lunar mansion: the sky split into 27 star groups rather than "
                 "12 signs. Your Moon's nakshatra is one of the most personal "
                 "details in the chart, and it decides your dasha sequence.",
    "pada": "A quarter of a nakshatra. Each nakshatra divides into four padas.",
    "dasha": "A planetary period — a chapter of life ruled by one planet. Indian "
             "astrology's main timing tool.",
    "mahadasha": "A major life chapter, lasting 6 to 20 years depending on which "
                 "planet rules it.",
    "antardasha": "A sub-chapter inside a mahadasha, usually months to a couple of "
                  "years — the finer texture within the big period.",
    "vimshottari": "The 120-year cycle these chapters follow. Which one you are "
                   "born into depends on your Moon's exact position.",
    "panchanga": "The Indian almanac — five qualities ('five limbs') describing "
                 "any given day.",
    "tithi": "The lunar day: how far the Moon has moved away from the Sun. Thirty "
             "of them make one lunar month, waxing then waning.",
    "paksha": "The fortnight — Shukla is the bright, waxing half; Krishna is the "
              "dark, waning half.",
    "yoga": "A quality of the day worked out from the Sun and Moon together. "
            "(Confusingly, 'yoga' also means a planetary combination elsewhere.)",
    "karana": "Half of a tithi — a finer slice of the lunar day.",
    "vaara": "The weekday. In Indian reckoning a day runs sunrise to sunrise, not "
             "midnight to midnight — so a pre-dawn birth belongs to the previous day.",
    "rahu kalam": "A roughly 90-minute window each day traditionally avoided for "
                  "starting anything important. Its timing shifts with sunrise.",
    "abhijit muhurat": "A short, traditionally auspicious window around midday — "
                       "considered a good time to begin things.",
    "varga": "A divisional chart: the main chart zoomed in on one area of life.",
    "navamsa": "The D9 chart, the most important one after your main chart. "
               "Traditionally read for marriage, and for your inner strength.",
    "ayanamsa": "The gap between the Western zodiac and the Indian one. The two "
                "systems have drifted about 24 degrees apart, which is why your "
                "Indian sign is often one back from your Western sign.",
    "sidereal": "The zodiac measured against the actual stars — what Indian "
                "astrology uses. Western astrology uses the seasons instead.",
}

# --- divisional charts -----------------------------------------------------
VARGA_MEANINGS: dict[str, dict[str, str]] = {
    "D1": {"name": "Rasi", "plain": "Your main birth chart — everything, overall."},
    "D2": {"name": "Hora", "plain": "Wealth and how you accumulate it."},
    "D3": {"name": "Drekkana", "plain": "Siblings, courage and initiative."},
    "D7": {"name": "Saptamsa", "plain": "Children and creative offspring."},
    "D9": {"name": "Navamsa", "plain": "Marriage, partnership and your inner strength. "
                                       "The most important chart after your main one."},
    "D10": {"name": "Dasamsa", "plain": "Career, profession and public standing."},
    "D12": {"name": "Dwadasamsa", "plain": "Parents and inherited family patterns."},
}


def plain_summary(chart: dict) -> list[dict[str, str]]:
    """A few sentences of everyday language describing this specific chart.

    Deterministic and derived only from computed facts -- no model involved, so
    it cannot invent a placement. The interpretation layer will later expand on
    this; the point here is that a first-time visitor gets something readable
    immediately.
    """
    out: list[dict[str, str]] = []
    planets = chart["planets"]

    asc = chart.get("ascendant")
    if asc:
        s = SIGNS[asc["sign"]]
        out.append({
            "heading": f"You come across as {asc['sign']}",
            "body": (
                f"Your rising sign (lagna) is {asc['sign']} — {s['sanskrit']} — "
                f"ruled by {s['lord']}. People tend to first read you as "
                f"{s['traits']}. This is the mask more than the person: it shapes "
                f"first impressions and sets how every other part of the chart "
                f"gets arranged."
            ),
        })
    else:
        out.append({
            "heading": "Your rising sign is unknown",
            "body": (
                "Without a birth time we cannot work out your rising sign, so "
                "anything about houses — career, marriage, home — is left out "
                "rather than guessed. Your Moon and most planets below are still "
                "reliable."
            ),
        })

    moon = planets["Moon"]
    ms = SIGNS[moon["sign"]]
    out.append({
        "heading": f"Emotionally you are {moon['sign']}",
        "body": (
            f"Your Moon sits in {moon['sign']} in the nakshatra {moon['nakshatra']} "
            f"(quarter {moon['pada']}). In Indian astrology the Moon matters more "
            f"than the Sun — it describes your inner life, what settles you and "
            f"what unsettles you. {ms['traits'].capitalize()} is the flavour it "
            f"gives. This Moon position is also what sets the timing of your life "
            f"chapters below."
        ),
    })

    sun = planets["Sun"]
    out.append({
        "heading": f"Your core self is {sun['sign']}",
        "body": (
            f"The Sun is in {sun['sign']}. This is your sense of identity and "
            f"purpose. If you know your Western star sign and this looks one "
            f"place behind it, that is expected — the two systems measure the "
            f"zodiac differently."
        ),
    })

    return out


def house_occupants_plain(chart: dict) -> list[dict]:
    """Each house paired with its life area and what is sitting in it."""
    rows = []
    for h in chart["houses"]:
        meta = HOUSES[h["number"]]
        occupants = h["occupants"]
        rows.append({
            "number": h["number"],
            "area": meta["name"],
            "plain": meta["plain"],
            "sign": h["sign"],
            "occupants": occupants,
            "note": (
                "Nothing here — read through the sign's ruler instead. An empty "
                "house is normal and not a bad sign; there are more houses than "
                "planets."
                if not occupants else
                ", ".join(f"{g} ({GRAHAS[g]['governs'].split(',')[0]})"
                          for g in occupants)
            ),
        })
    return rows


def as_dict() -> dict:
    """The whole glossary, for the UI to render tooltips from."""
    return {
        "grahas": GRAHAS,
        "houses": HOUSES,
        "signs": SIGNS,
        "dasha_themes": DASHA_THEMES,
        "terms": TERMS,
        "vargas": VARGA_MEANINGS,
    }
