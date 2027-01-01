"""The one who lives in the room: half cat, half fox, after Enricko's picture.

White fur, messy hair, a grey scarf, and a fox's dark-tipped ears and tail,
with big amber eyes and a small smile. Every letter is a pixel:
W fur, S shaded fur, O outline, T dark tips, D/d scarf, P ears, K eye, E/e its
amber light, H its shine, L shut eyes, N nose, M mouth, B red cheek.
"""

import math

_HEAD = [  # without a face
    "...OO..................OO...",
    "..OTTO................OTTO..",
    "..OTTTO....O..O......OTTTO..",
    "..OTPTWO..OWOOWO....OWTPTO..",
    "..OWPPWWOOWWWWWWOOOOWWPPWO..",
    "..OWPPPWWWWWWSWWWWWWWPPPWO..",
    "..OWWPPWWWWWSWWWSWWWWPPWWO..",
    "..OWWWWWWWWSWWWSWSWWWWWWWO..",
    ".OWWWWWWWSSWWWSWWWSWWWWWWWO.",
    ".OWWWWWWWWWWWWWWWWWSWWWWWWO.",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    "OWWWWWWWWWWWWWWWWWWWWWWWWWWO",
    ".OWWWWWWWWWWWWWWWWWWWWWWWWO.",
    ".OSWWWWWWWWWWWWWWWWWWWWWWSO.",
    "..OSSWWWWWWWWWWWWWWWWWWSSO..",
    "...OOSSSWWWWWWWWWWWWSSSOO...",
]
_BODY = [  # the left half; the right one mirrors it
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
_SCARF_END = {24: (16, "ODDDDO"), 25: (16, "ODdDDO"), 26: (17, "ODdDDO"), 27: (17, "ODdDDO"), 28: (17, "ODDdDO"), 29: (18, "ODDDO"), 30: (18, "ODDDO"), 31: (19, "OOO")}

_SMILE = (15, ["M..MM..M", ".MM..MM."])
_EYES = {
    "open": [".KK.", "KHHK", "KHKK", "KKEK", "KEeK", ".KK."],
    "shut": ["....", "....", "....", "L..L", ".LL.", "...."],
    "happy": ["....", "....", ".KK.", "K..K", "K..K", "...."],
    "awe": [".KK.", "KHHK", "KHHK", "KKKK", "KHeK", ".KK."],
    "tight": ["....", "K...", ".KK.", ".KK.", "K...", "...."],  # > <, more funny than cross
}


def _put(row: str, x: int, pixels: str) -> str:
    return row[:x] + "".join(new if new != "." else old for new, old in zip(pixels, row[x:])) + row[x + len(pixels):]


def _sit(eyes: str, mouth: tuple[int, list[str]] = _SMILE) -> list[str]:
    """Sitting, seen from the front."""
    rows = _HEAD + [half + half[::-1] for half in _BODY]
    for j, pixels in enumerate(_EYES[eyes]):
        rows[10 + j] = _put(_put(rows[10 + j], 6, pixels), 18, pixels[::-1] if eyes == "tight" else pixels)
    rows[14] = _put(rows[14], 13, "NN")
    for j, pixels in enumerate(mouth[1]):
        rows[mouth[0] + j] = _put(rows[mouth[0] + j], 14 - len(pixels) // 2, pixels)
    rows[16] = _put(_put(rows[16], 3, "BBB"), 22, "BBB")
    for j, (x, pixels) in _SCARF_END.items():
        rows[j] = _put(rows[j], x, pixels)
    return rows


SIT = _sit("open")
SIT_BLINK = {j: row for j, row in enumerate(_sit("shut")) if row != SIT[j]}
HAPPY = _sit("happy", (15, ["M.MMMM.M", ".MBBBBM.", "..MMMM.."]))
AWE = _sit("awe", (16, [".MM.", ".MM."]))
TIGHT = _sit("tight", (16, ["MMMM"]))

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
    "..OWWWWWWSWWSWWWWDWWWWWWWWWWWWWWWWWWWWO...",
    "..OWWWWWWWWWWSWWWDDWWWWWWWWWWWWWWWWWWWSO..",
    ".OWWWWWWWWWWWWWWWDdDWWWWWWWWWWWWWWWWWWWSO.",
    ".OWWLWWLWWWLWWLWWDDdDWWWWWWWWWWWWWWWWWWSO.",
    ".OWWWLLWWNNWLLWWDDdDDWWWWWWWWWWWWWWWWWWSSO",
    "..OBBWWWWWWWWWBBDdDDOOOOOOOOOOWWWWWWWWSSSO",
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
    g = [list(r) for r in _sit("open")]
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if j < 20 and ch not in "OTW." and not (j > 15 and ch == "S"):
                row[i] = "W"
            if 23 <= j < 33 and 4 < i < 23 and not (j < 25 and ch in "Dd"):
                row[i] = "W"
    for x, y in ((11, 5), (12, 6), (16, 5), (15, 6), (15, 7), (13, 9), (14, 10), *((13, y) for y in range(26, 32))):
        g[y][x] = "S"
    return ["".join(r) for r in g]


WALK = [_walk(step) for step in range(4)]
BACK = _back()
