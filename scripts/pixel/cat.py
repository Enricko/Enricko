"""The one who lives in the room: half cat, half fox, after Enricko's picture.

White fur, a grey scarf, sleepy amber eyes, and a fox's big dark-tipped ears
and tail. By day it sits on the warm server and watches; at night it sleeps.
W fur, S shaded fur, O outline, T dark tips, D/d scarf, P ears, L eyelid,
E eye, K pupil, N nose.
"""

_HALF = [  # the left half; the right one mirrors it
    "...TT.........",
    "...TTO........",
    "..OTTWO.......",
    "..OTPWWO......",
    "..OWPPWWO.....",
    "..OWPPPWWOOOWO",
    "..OWPPPWWWWWWW",
    "..OWWPPWWWWWWW",
    "...OWWWWWWWWWW",
    "..OWWWWWWWWWWW",
    ".OWWWWWWWWWWWW",
    "OWWWWLLLLLLWWW",
    ".OWWWWEKKEWWWW",
    "OWWWWWEKKEWWWW",
    ".OWWWWSSSSWWNN",
    "OWWSWWWWWWWWWN",
    ".OWSWSWWWWWOOW",
    "..OSWSWWWWWWWW",
    "...OOSSWWWWWWW",
    ".....OOSSSWWWW",
    "...OOODDDDDDDD",
    "..ODDDdDDDDDDD",
    "..ODdDDDDdDDDD",
    "...ODDDDDDDDDD",
    "...OWOODDDDDDD",
    "...OWWWWOOOOOO",
    "..OSWWWWWWWWWW",
    "..OSWWWWWWWWWW",
    ".OSWWWWWWWWWWW",
    ".OSWWWWWOWWWWW",
    ".OSWWWWWOWWWWW",
    ".OSSWWWWOWWWWO",
    "..OSSWWWOWWWWO",
    "...OOOOOOOOOOO",
]
_FRINGE = {  # row: (column, pixels); hair falls to one side, as in the picture
    4: [(12, "O")], 5: [(13, "S")], 6: [(12, "S"), (15, "S")], 7: [(11, "S"), (16, "S")], 8: [(9, "S"), (13, "S"), (17, "S")],
    9: [(7, "S"), (11, "S"), (14, "S"), (19, "S")], 10: [(5, "SS"), (9, "SS"), (15, "S"), (17, "S"), (20, "SS")],
    11: [(4, "S"), (15, "S"), (23, "S")], 12: [(14, "S"), (24, "S")], 13: [(12, "SS")],
}
_SCARF_END = {24: (16, "ODDDDO"), 25: (16, "ODdDDO"), 26: (17, "ODdDDO"), 27: (17, "ODdDDO"), 28: (17, "ODDdDO"), 29: (18, "ODDDO"), 30: (18, "ODDDO"), 31: (19, "OOO")}


def _put(row: str, x: int, pixels: str) -> str:
    return row[:x] + pixels + row[x + len(pixels):]


def _sit() -> list[str]:
    rows = [half + half[::-1] for half in _HALF]
    for j, marks in _FRINGE.items():
        for x, pixels in marks:
            rows[j] = _put(rows[j], x, pixels)
    for j, (x, pixels) in _SCARF_END.items():
        rows[j] = _put(rows[j], x, pixels)
    return rows


SIT = _sit()
SIT_BLINK = {  # rows 11 to 13 with the eyes shut
    11: "OWWWSWWWWWWWWWWSWWWWWWWSWWWO",
    12: ".OWWWWWWWWWWWWSWWWWWWWWWSWO.",
    13: "OWWWWLLLLLLWSSWWWLLLLLLWWWWO",
}

_TAIL = [
    ".......OO.........",
    "......OTTO........",
    ".....OTTTTO.......",
    "....OTTTTTTO......",
    "....OTTTTTTTO.....",
    "...OTTTTTTTTO.....",
    "...OTTWTTTWTTO....",
    "...OTWWWTWWWTO....",
    "...OWWWWWWWWWSO...",
    "....OWWWWWWWWSO...",
    "....OWWWWWWWWSO...",
    ".....OWWWWWWWSO...",
    ".....OWWWWWWSSO...",
    "....OWWWWWWWSO....",
    "...OWWWWWWWSSO....",
    ".OOWWWWWWWSSO.....",
    "OWWWWWWWSSSO......",
    "WWWWWWSSSOO.......",
    "WWSSSSOOO.........",
    "OOOOOO............",
]


def _swayed(rows: list[str], reach: float) -> list[str]:
    """The tail leaning sideways, the tip the most."""
    out = []
    for j, row in enumerate(rows):
        by = round(reach * ((len(rows) - 1 - j) / len(rows)) ** 1.6)
        out.append(("." * by + row)[:len(row)] if by >= 0 else (row + "." * -by)[-by:])
    return out


TAILS = [_TAIL, _swayed(_TAIL, 2), _swayed(_TAIL, 4)]

SLEEP = [
    ".....TT......TT...........................",
    "....OTTO....OTTO........OOOOOOOO..........",
    "....OWPWO..OWPWO....OOOOWWWWWWWWOOO.......",
    "....OWPPWOOWPPWO..OOWWWWWWWWWWWWWWWOO.....",
    "...OWWWWWWSWWWWWOOWWWWWWWWWWWWWWWWWWWO....",
    "..OWWWWWSWWWSWWWWDWWWWWWWWWWWWWWWWWWWWO...",
    "..OWWWSWWWSWWSWWWDDWWWWWWWWWWWWWWWWWWWSO..",
    ".OWWWWWWWWWWWWWWWDdDWWWWWWWWWWWWWWWWWWWSO.",
    ".OWWLWWLWWWLWWLWWDDdDWWWWWWWWWWWWWWWWWWSO.",
    ".OWWWLLWWWWWLLWWDDdDDWWWWWWWWWWWWWWWWWWSSO",
    "..OWWWWWNNWWWWWWDdDDOOOOOOOOOOWWWWWWWWSSSO",
    "...OWWWWWWWWWWDDDDOOWWWWWWWWWWOOWWWWWWSSSO",
    "...OOOOOOOOOOOOOOTTWWWWWWWWWWWWWOWWWWWSSSO",
    "..OTTTTTTTTTTTTTTWTWWWWWWWWWWWWWWWWWWSSSSO",
    "..OTTTTTTTTTTTTTTTWWWWWWWWWSSSSSWWWWSSSSO.",
    "...OTTTTTTTTTTTTTWTWWWSSSSSSSSSSSSSSSSOO..",
    "....OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO....",
]


def breathing(rows: list[str], from_col: int = 21, below: int = 9) -> list[str]:
    """SLEEP with the back one pixel higher, as when breathing in."""
    blank = "." * len(rows[0])
    tall = [blank] + rows
    out = []
    for j in range(len(tall)):
        up = rows[j] if j <= below else tall[j]
        out.append(tall[j][:from_col] + up[from_col:])
    return out
