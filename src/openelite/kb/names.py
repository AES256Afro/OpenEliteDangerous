"""Display names for journal symbols: ships, ranks, suits. Kept here, not in the page, so
every export and brief uses the same words."""

from __future__ import annotations

SHIP_NAMES: dict[str, str] = {
    "adder": "Adder",
    "typex_3": "Alliance Challenger",
    "typex": "Alliance Chieftain",
    "typex_2": "Alliance Crusader",
    "anaconda": "Anaconda",
    "asp": "Asp Explorer",
    "asp_scout": "Asp Scout",
    "belugaliner": "Beluga Liner",
    "cobramkiii": "Cobra Mk III",
    "cobramkiv": "Cobra Mk IV",
    "cobramkv": "Cobra Mk V",
    "corsair": "Corsair",
    "diamondback": "Diamondback Scout",
    "diamondbackxl": "Diamondback Explorer",
    "dolphin": "Dolphin",
    "eagle": "Eagle",
    "empire_courier": "Imperial Courier",
    "empire_eagle": "Imperial Eagle",
    "empire_trader": "Imperial Clipper",
    "cutter": "Imperial Cutter",
    "explorer_nx": "Caspian Explorer",
    "federation_corvette": "Federal Corvette",
    "federation_dropship": "Federal Dropship",
    "federation_dropship_mkii": "Federal Assault Ship",
    "federation_gunship": "Federal Gunship",
    "ferdelance": "Fer-de-Lance",
    "hauler": "Hauler",
    "independant_trader": "Keelback",
    "krait_mkii": "Krait Mk II",
    "krait_light": "Krait Phantom",
    "lakonminer": "Type-11 Prospector",
    "mediumsmuggler01": "Copperhead",
    "mediumtransport01": "Lynx Highliner",
    "smallcombat01_nx": "Kestrel Mk II",
    "anacondamkii": "Anaconda Mk II",
    "mamba": "Mamba",
    "mandalay": "Mandalay",
    "orca": "Orca",
    "panthermkii": "Panther Clipper Mk II",
    "python": "Python",
    "python_nx": "Python Mk II",
    "sidewinder": "Sidewinder",
    "type6": "Type-6 Transporter",
    "type7": "Type-7 Transporter",
    "type8": "Type-8 Transporter",
    "type9": "Type-9 Heavy",
    "type9_military": "Type-10 Defender",
    "viper": "Viper Mk III",
    "viper_mkiv": "Viper Mk IV",
    "vulture": "Vulture",
}

RANK_NAMES: dict[str, list[str]] = {
    "Combat": ["Harmless", "Mostly Harmless", "Novice", "Competent", "Expert", "Master", "Dangerous",
               "Deadly", "Elite", "Elite I", "Elite II", "Elite III", "Elite IV", "Elite V"],
    "Trade": ["Penniless", "Mostly Penniless", "Peddler", "Dealer", "Merchant", "Broker", "Entrepreneur",
              "Tycoon", "Elite", "Elite I", "Elite II", "Elite III", "Elite IV", "Elite V"],
    "Explore": ["Aimless", "Mostly Aimless", "Scout", "Surveyor", "Trailblazer", "Pathfinder", "Ranger",
                "Pioneer", "Elite", "Elite I", "Elite II", "Elite III", "Elite IV", "Elite V"],
    "Soldier": ["Defenceless", "Mostly Defenceless", "Rookie", "Soldier", "Gunslinger", "Warrior",
                "Gladiator", "Deadeye", "Elite", "Elite I", "Elite II", "Elite III", "Elite IV", "Elite V"],
    "Exobiologist": ["Directionless", "Mostly Directionless", "Compiler", "Collector", "Cataloguer",
                     "Taxonomist", "Ecologist", "Geneticist", "Elite", "Elite I", "Elite II", "Elite III",
                     "Elite IV", "Elite V"],
    "Empire": ["None", "Outsider", "Serf", "Master", "Squire", "Knight", "Lord", "Baron", "Viscount",
               "Count", "Earl", "Marquis", "Duke", "Prince", "King"],
    "Federation": ["None", "Recruit", "Cadet", "Midshipman", "Petty Officer", "Chief Petty Officer",
                   "Warrant Officer", "Ensign", "Lieutenant", "Lieutenant Commander", "Post Commander",
                   "Post Captain", "Rear Admiral", "Vice Admiral", "Admiral"],
    "CQC": ["Helpless", "Mostly Helpless", "Amateur", "Semi Professional", "Professional", "Champion",
            "Hero", "Legend", "Elite", "Elite I", "Elite II", "Elite III", "Elite IV", "Elite V"],
}

SUIT_NAMES: dict[str, str] = {
    "utilitysuit": "Maverick",
    "tacticalsuit": "Dominator",
    "explorationsuit": "Artemis",
    "flightsuit": "Flight Suit",
}


def ship_name(symbol: str, localised: str = "") -> str:
    key = (symbol or "").lower()
    if key in SHIP_NAMES:
        return SHIP_NAMES[key]
    if localised and not localised.startswith("$"):
        return localised
    return symbol or "Unknown ship"


def rank_name(kind: str, level: int) -> str:
    names = RANK_NAMES.get(kind)
    if not names:
        return str(level)
    return names[level] if 0 <= level < len(names) else str(level)


def suit_name(symbol: str) -> str:
    key = (symbol or "").lower().lstrip("$")
    for k, v in SUIT_NAMES.items():
        if key.startswith(k):
            grade = ""
            if "_class" in key:
                try:
                    grade = f" grade {int(key.split('_class')[1].split('_')[0])}"
                except ValueError:
                    pass
            return v + grade
    return symbol
