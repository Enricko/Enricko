"""The one who lives in the room: half cat, half fox, after Enricko's picture.

White fur, a grey scarf, sleepy amber eyes, and a fox's big dark-tipped ears
and tail. By day it sits on the warm server and watches; at night it sleeps.
W fur, S shaded fur, O outline, T dark tips, D/d scarf, P ears, L eyelid,
E eye, K pupil, N nose, H light in the eye, B red cheek.
"""

import math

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


# ---- the same cat on its feet, from behind, and with other faces ------------
def _grid(w: int, h: int) -> list[list[str]]:
    return [["."] * w for _ in range(h)]


def _walk(step: int) -> list[str]:
    """Walking to the right, the face to the viewer: one of four steps, 54 x 40."""
    w, h, bob = 54, 40, step % 2
    g = _grid(w, h)
    swing = ((-2, 2), (0, 0), (2, -2), (0, 0))[step]

    def put(x: int, y: int, ch: str) -> None:
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = ch

    def leg(x: int, dx: int, ch: str, lift: int) -> None:
        for j in range(8 - lift):
            for i in range(5):
                put(x + i + math.floor(dx * j / 7 + 0.5), 30 + j, ch)
        for i in range(6):
            put(x + i + dx, 37 - lift, ch)

    # the far legs in shade, the body, the near legs
    leg(17, swing[1], "S", step == 1), leg(32, swing[0], "S", step == 3)
    for y in range(20, 34):
        for x in range(12, 42):
            if ((x + 0.5 - 27) / 15) ** 2 + ((y + 0.5 - 27) / 6.6) ** 2 < 1:
                put(x, y + bob, "S" if y > 30 else "W")
    leg(14, swing[0], "W", step == 3), leg(29, swing[1], "W", step == 1)
    solid = {(x, y) for y in range(h) for x in range(w) if g[y][x] != "."}
    for y in range(h):
        for x in range(w):
            if (x, y) not in solid and {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} & solid:
                put(x, y, "O")
    # the tail behind, the head with the scarf in front
    for j, row in enumerate(TAILS[(0, 1, 2, 1)[step]]):
        for i, ch in enumerate(reversed(row)):
            if ch != "." and i and g[j + 7 + bob][i - 1] == ".":
                put(i - 1, j + 7 + bob, ch)
    for j, row in enumerate(SIT[:26]):
        for i, ch in enumerate(row):
            if ch != "." and (j < 24 or ch in "Dd"):
                put(i + 25, j + 4 + bob, ch)
    return ["".join(r) for r in g]


def _back() -> list[str]:
    """Sitting, seen from behind: no face, and no end of the scarf."""
    g = [list(r) for r in SIT]
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if j < 20 and (ch in "LEKNPS" or (j > 13 and ch == "O" and 6 < i < 21)):
                row[i] = "W"
            if 23 <= j < 33 and 4 < i < 23 and not (j < 25 and ch in "Dd"):
                row[i] = "W"
    for x, y in ((14, 5), (12, 6), (15, 6), (6, 13), *((13, y) for y in range(26, 32))):
        if g[y][x] == "W":
            g[y][x] = "S"
    return ["".join(r) for r in g]


def _face(eyes: tuple[str, ...]) -> list[str]:
    """SIT with other eyes, red cheeks and a mouth that goes up at the ends."""
    g = [list(r) for r in SIT]
    for y in range(10, 15):
        for x0 in (5, 17):
            for x in range(x0, x0 + 6):
                if g[y][x] in "LEKS":
                    g[y][x] = "W"
    for x0 in (6, 18):
        for j, row in enumerate(eyes):
            for i, ch in enumerate(row):
                if ch != ".":
                    g[10 + j][x0 + i] = ch
    for x in (3, 4, 5, 22, 23, 24):
        g[15][x] = "B"
    for x in (11, 12, 15, 16):
        g[16][x] = "W"
    for x, y in ((13, 16), (14, 16), (12, 17), (15, 17), (11, 16), (16, 16)):
        g[y][x] = "O"
    return ["".join(r) for r in g]


WALK = [_walk(step) for step in range(4)]
BACK = _back()
HAPPY = _face(("....", ".KK.", "K..K", "K..K", "...."))
AWE = _face((".KK.", "KHKK", "KKEK", "KEEK", ".KK."))
