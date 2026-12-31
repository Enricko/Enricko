"""Trophies for public GitHub numbers.

The ranks, and the number each one takes, are the scale of
github-profile-trophy (https://github.com/ryo-ma/github-profile-trophy),
Copyright (c) 2020 ryo-ma, MIT License: see licenses/github-profile-trophy.txt.
The drawings and the names are our own. Only public activity is counted.
"""

from __future__ import annotations

RANKS = ["SSS", "SS", "S", "AAA", "AA", "A", "B", "C"]

# label, what each rank takes from SSS down to C, and a name for each
SCALE = {
    "stars": ("Stars", [2000, 700, 200, 100, 50, 30, 10, 1],
              ["Supernova", "Galaxy", "Star maker", "Bright star", "Shining", "Rising star", "Twinkle", "First star"]),
    "commits": ("Commits", [4000, 2000, 1000, 500, 200, 100, 10, 1],
                ["Unstoppable", "Tireless", "Relentless", "On fire", "Steady", "Warmed up", "Under way", "First one"]),
    "pulls": ("Pulls", [1000, 500, 200, 100, 50, 20, 10, 1],
              ["Merge king", "Merge pro", "Merge fan", "Reviewed", "Regular", "Helper", "Joining in", "First pull"]),
    "repos": ("Repos", [50, 45, 40, 35, 30, 20, 10, 1],
              ["Worldmaker", "Architect", "Builder", "Maker", "Workshop", "Collector", "Starter", "First repo"]),
    "followers": ("Followers", [1000, 400, 200, 100, 50, 20, 10, 1],
                  ["Superstar", "Celebrity", "Famous", "Well known", "Popular", "Good crowd", "Friends", "First fan"]),
    "issues": ("Issues", [1000, 500, 200, 100, 50, 20, 10, 1],
               ["Bug hunter", "Detective", "Inspector", "Sharp eye", "Watchful", "Curious", "Noticed", "First find"]),
    # days on GitHub, in hundreds
    "days": ("Years", [70, 55, 40, 28, 18, 11, 6, 2],
             ["Ancient", "Elder", "Veteran", "Expert", "Seasoned", "Settled in", "Growing", "Newcomer"]),
}
ORDER = ["stars", "commits", "pulls", "repos", "followers", "issues", "days"]


def rank(kind: str, count: int) -> tuple[str, str, float] | None:
    """(rank, name, how far to the next rank from 0 to 1), or None with nothing to show."""
    score = count // 100 if kind == "days" else count
    _, steps, names = SCALE[kind]
    for i, need in enumerate(steps):
        if score >= need:
            return RANKS[i], names[i], 1.0 if i == 0 else (score - need) / (steps[i - 1] - need)
    return None


def cabinet(tally: dict[str, int], places: int = 6) -> list[dict]:
    """The trophies to show: whatever has none is left out and the next one takes its place."""
    out = []
    for kind in ORDER:
        got = rank(kind, tally.get(kind, 0))
        if got:
            count = tally[kind]
            years = int(count / 365.25)
            shown = f"{count:,}" if kind != "days" else f"{years} years" if years > 1 else f"{count} days"
            out.append({"kind": kind, "label": SCALE[kind][0], "rank": got[0], "name": got[1], "next": got[2], "shown": shown})
    return out[:places]


CUP = [
    "....OOOOOOOOOOOOOOOO....",
    "....OLLLHHHHHHHHMMMO....",
    ".OOOOLLHHHHHHHHHMMMOOOO.",
    "OHHOOLLHHHHHHHHMMMMOOMMO",
    "OHO.OLLHHHHHHHHMMMMO.OMO",
    "OHO.OLLHHHHHHHHMMMMO.OMO",
    "OHO.OLLHHHHHHHHMMMMO.OMO",
    ".OHOOLLHHHHHHHHMMMMOOMO.",
    ".OHHOLLHHHHHHHHMMMMOMMO.",
    "..OOOOLLHHHHHHMMMMOOOO..",
    ".....OLLHHHHHHMMMMO.....",
    "......OLLHHHHMMMMO......",
    ".......OLHHHHMMMO.......",
    "........OOLHHMOO........",
    ".........OLHHMO.........",
    ".........OLHHMO.........",
    "........OLHHHMMO........",
    ".......OLHHHHMMMO.......",
    "......OBBBBBBBBBBO......",
    ".....OBBBBBBBBBBBBO.....",
    ".....OOOOOOOOOOOOOO.....",
]
SMALL = [
    ".OOOOOOOOO.",
    "OOLHHHHMOOO",
    "O.OLHHHMO.O",
    "OOOLHHHMOOO",
    "..OOLHMOO..",
    "...OLHMO...",
    "....OHO....",
    "....OHO....",
    "...OHHMO...",
    "..OBBBBBO..",
    "..OOOOOOO..",
]
LAUREL = [
    ".......gG..",
    "......gGG..",
    "..gG..GG...",
    ".gGG.gG....",
    ".gGgg......",
    "....g.gGG..",
    "gGG.g.GGg..",
    "gGGGggGG...",
    ".gGGg......",
    "....g.gGG..",
    ".gGG.gGGG..",
    ".gGGGgGG...",
    "..gGGg.gGG.",
    "......ggGGG",
    "..gGGGggGG.",
    "...gGGGgg..",
    ".......ggg.",
    "........gg.",
]
METAL = {  # light, middle, dark, outline
    "S": ("#fff0b0", "#f6bf45", "#d18f2b", "#7a4a1c"),
    "A": ("#c9f6ef", "#55c2c0", "#2f9198", "#1d4f5c"),
    "B": ("#eed2ff", "#b98af0", "#8a5fc7", "#4a3178"),
    "C": ("#ffffff", "#bcc3cf", "#8d96a8", "#4b5365"),
}
