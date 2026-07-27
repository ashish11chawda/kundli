"""Profiles for the 27 nakshatras.

The nakshatra is the most personal thing in a chart -- far more specific than a
sign, since it splits the sky 27 ways instead of 12 -- and it is also what most
newcomers have never heard of. Each entry keeps the traditional reference
(symbol, deity, ruling planet) next to a plain reading of what it actually feels
like to have that placement.

Written to describe tendencies, never fates.
"""

from __future__ import annotations

# name -> symbol, deity, ruling planet, one-line vibe, longer read
NAKSHATRA_PROFILES: dict[str, dict[str, str]] = {
    "Ashwini": {
        "symbol": "a horse's head",
        "deity": "the Ashwini Kumaras, twin healers",
        "lord": "Ketu",
        "vibe": "First out of the gate",
        "plain": "You start things fast and you'd rather move than deliberate. "
                 "There's a natural healing or fixing instinct here — you're the "
                 "person who jumps in when something's broken. The flip side is "
                 "impatience: you can be three steps ahead before anyone agrees "
                 "to go.",
    },
    "Bharani": {
        "symbol": "the yoni, a womb",
        "deity": "Yama, who governs endings",
        "lord": "Venus",
        "vibe": "All or nothing",
        "plain": "You do things at full intensity or not at all. This placement "
                 "carries a lot of creative and physical force, and a real "
                 "capacity to sit with hard things other people avoid. You learn "
                 "through extremes rather than moderation.",
    },
    "Krittika": {
        "symbol": "a blade, or a flame",
        "deity": "Agni, fire",
        "lord": "Sun",
        "vibe": "Cuts straight through",
        "plain": "You see what's actually going on and you say it. Sharp "
                 "perception, low tolerance for pretence, and a bluntness that "
                 "lands as either refreshing or brutal depending on the room. "
                 "There's a purifying quality here — you burn off what isn't real.",
    },
    "Rohini": {
        "symbol": "an ox cart",
        "deity": "Brahma, the creator",
        "lord": "Moon",
        "vibe": "Magnetic",
        "plain": "People are drawn to you and you have a strong pull toward beauty, "
                 "comfort and good things. This is considered one of the most "
                 "materially fortunate placements. The shadow is attachment — "
                 "wanting to hold on to what feels good past its time.",
    },
    "Mrigashira": {
        "symbol": "a deer's head",
        "deity": "Soma, the Moon",
        "lord": "Mars",
        "vibe": "Always searching",
        "plain": "You're curious in a restless way — constantly scanning for "
                 "something more interesting. Great at research and discovery, "
                 "less great at settling. You often find the thing and then "
                 "immediately wonder what else is out there.",
    },
    "Ardra": {
        "symbol": "a teardrop",
        "deity": "Rudra, the storm",
        "lord": "Rahu",
        "vibe": "Breakthrough after storm",
        "plain": "Your growth tends to come through upheaval rather than steady "
                 "progress. Sharp mind, strong emotions, and a knack for seeing "
                 "through comfortable illusions. Things break and then something "
                 "better gets built — that's the pattern.",
    },
    "Punarvasu": {
        "symbol": "a quiver of arrows",
        "deity": "Aditi, the boundless mother",
        "lord": "Jupiter",
        "vibe": "Always comes back",
        "plain": "You recover. Setbacks don't stick to you the way they stick to "
                 "others, and you have a talent for starting again without "
                 "bitterness. Generous, philosophical, and happiest with room to "
                 "roam.",
    },
    "Pushya": {
        "symbol": "a cow's udder, a lotus",
        "deity": "Brihaspati, teacher of the gods",
        "lord": "Saturn",
        "vibe": "The one who holds everyone",
        "plain": "Traditionally considered the most auspicious nakshatra. You "
                 "nourish and stabilise the people around you, and you're the one "
                 "others rely on. The cost is that you can end up carrying more "
                 "than your share and calling it normal.",
    },
    "Ashlesha": {
        "symbol": "a coiled serpent",
        "deity": "the Nagas, serpent spirits",
        "lord": "Mercury",
        "vibe": "Sees right through you",
        "plain": "Penetrating insight into people and their motives. You read "
                 "rooms fast and you're hard to fool. This can be used to protect "
                 "or to manipulate, and the placement asks you to be deliberate "
                 "about which.",
    },
    "Magha": {
        "symbol": "a throne",
        "deity": "the Pitris, the ancestors",
        "lord": "Ketu",
        "vibe": "Old soul, natural authority",
        "plain": "A strong sense of lineage, legacy and respect. You carry "
                 "yourself with a dignity people notice, and you care about "
                 "doing right by where you come from. Watch for pride hardening "
                 "into entitlement.",
    },
    "Purva Phalguni": {
        "symbol": "a hammock",
        "deity": "Bhaga, god of delight",
        "lord": "Venus",
        "vibe": "Rest is productive",
        "plain": "You understand pleasure, play and rest as real needs rather than "
                 "indulgences. Warm, charming, creative company. The work is in "
                 "not letting comfort quietly become avoidance.",
    },
    "Uttara Phalguni": {
        "symbol": "a bed",
        "deity": "Aryaman, god of contracts",
        "lord": "Sun",
        "vibe": "Keeps their word",
        "plain": "You're reliable in a way that becomes your reputation. Strong "
                 "instinct for fairness, friendship and honouring agreements. You "
                 "do best in partnership and can feel unmoored without one.",
    },
    "Hasta": {
        "symbol": "an open hand",
        "deity": "Savitar, the Sun's creative power",
        "lord": "Moon",
        "vibe": "Good with their hands",
        "plain": "Skill, dexterity and craft. Whatever you take up, you tend to "
                 "get genuinely good at the doing of it. Clever, quick, sometimes "
                 "a little too aware of how to work a situation.",
    },
    "Chitra": {
        "symbol": "a bright jewel",
        "deity": "Tvashtar, the cosmic architect",
        "lord": "Mars",
        "vibe": "Built for aesthetics",
        "plain": "A strong eye for design, form and how things are put together. "
                 "You want what you make and how you appear to be beautiful, and "
                 "you notice detail others miss. The shadow is caring about "
                 "surface more than you'd admit.",
    },
    "Swati": {
        "symbol": "a young shoot bending in wind",
        "deity": "Vayu, the wind",
        "lord": "Rahu",
        "vibe": "Independent to the core",
        "plain": "You need your own space and your own terms. Adaptable, "
                 "self-directed, allergic to being controlled. You bend rather "
                 "than break — but you'll leave before you'll submit.",
    },
    "Vishakha": {
        "symbol": "an archway",
        "deity": "Indra and Agni",
        "lord": "Jupiter",
        "vibe": "Goal-locked",
        "plain": "Once you decide what you want, you're relentless about it. "
                 "Strong ambition and real staying power. The catch is arriving "
                 "and immediately setting a new target without noticing you got "
                 "there.",
    },
    "Anuradha": {
        "symbol": "a lotus",
        "deity": "Mitra, god of friendship",
        "lord": "Saturn",
        "vibe": "Loyal, builds real bonds",
        "plain": "You make deep friendships and you keep them. Good at working "
                 "with people, comfortable with devotion, and willing to stay "
                 "through difficulty. You thrive far from where you started.",
    },
    "Jyeshtha": {
        "symbol": "an earring, an umbrella",
        "deity": "Indra, king of the gods",
        "lord": "Mercury",
        "vibe": "The eldest, whether or not you are",
        "plain": "You end up responsible, protective and slightly apart. Capable "
                 "and often carrying weight for others. There's a loneliness in "
                 "this placement, and a real strength.",
    },
    "Mula": {
        "symbol": "a bundle of tied roots",
        "deity": "Nirriti, goddess of dissolution",
        "lord": "Ketu",
        "vibe": "Digs to the root",
        "plain": "You're not satisfied with surface answers — you want the actual "
                 "cause. Strong investigative and philosophical bent. Life tends "
                 "to pull up your roots at least once so you can choose them "
                 "consciously.",
    },
    "Purva Ashadha": {
        "symbol": "a winnowing fan",
        "deity": "Apas, the waters",
        "lord": "Venus",
        "vibe": "Unshakeable conviction",
        "plain": "You believe in what you believe in, and you're persuasive about "
                 "it. Called 'the invincible' in the tradition. Confidence is the "
                 "gift; refusing to be talked out of a bad idea is the risk.",
    },
    "Uttara Ashadha": {
        "symbol": "an elephant's tusk",
        "deity": "the Vishvadevas, the universal gods",
        "lord": "Sun",
        "vibe": "Wins slowly, keeps it",
        "plain": "Your victories are the durable kind. You'd rather do it properly "
                 "than quickly, and people trust your integrity. Late bloomer "
                 "energy — what you build tends to outlast you.",
    },
    "Shravana": {
        "symbol": "an ear",
        "deity": "Vishnu, the preserver",
        "lord": "Moon",
        "vibe": "Listens more than talks",
        "plain": "You learn by hearing and you're the person people tell things "
                 "to. Strong pull toward knowledge, teaching and tradition. You "
                 "can be more affected by what others say than you let on.",
    },
    "Dhanishta": {
        "symbol": "a drum",
        "deity": "the Vasus, gods of abundance",
        "lord": "Mars",
        "vibe": "Sets the rhythm",
        "plain": "Natural sense of timing, music and momentum. Associated with "
                 "wealth and group success — you're good in a team and often the "
                 "one setting its pace. Can struggle to sit still.",
    },
    "Shatabhisha": {
        "symbol": "an empty circle",
        "deity": "Varuna, keeper of cosmic law",
        "lord": "Rahu",
        "vibe": "The healer who keeps secrets",
        "plain": "Drawn to what's hidden — healing, research, systems, the things "
                 "behind the curtain. Fiercely private, somewhat solitary, and "
                 "unusually good at fixing what others gave up on.",
    },
    "Purva Bhadrapada": {
        "symbol": "the front of a funeral cot",
        "deity": "Aja Ekapada, the one-footed goat",
        "lord": "Jupiter",
        "vibe": "Intense idealist",
        "plain": "You feel things at a scale that can be uncomfortable, and you're "
                 "pulled toward big questions. Passionate, unconventional, "
                 "sometimes extreme. Transformation is a recurring theme rather "
                 "than a one-off.",
    },
    "Uttara Bhadrapada": {
        "symbol": "the back of a funeral cot",
        "deity": "Ahir Budhnya, the serpent of the deep",
        "lord": "Saturn",
        "vibe": "Deep, calm, hard to rattle",
        "plain": "A settled inner depth that other people find steadying. Wise "
                 "beyond your circumstances, comfortable with solitude, and "
                 "generous without needing credit for it.",
    },
    "Revati": {
        "symbol": "a fish",
        "deity": "Pushan, protector of travellers",
        "lord": "Mercury",
        "vibe": "Gets everyone home safe",
        "plain": "The last nakshatra, associated with completion and safe passage. "
                 "Kind, imaginative and quietly protective of the people around "
                 "you. You finish things, and you help others finish theirs.",
    },
}
