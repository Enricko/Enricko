"""What Lufria, the cat-fox, does all day.

It sleeps in its bed at night, sits on the edge of it by the window when it wakes,
and wanders about the room from seven to nine. After that nobody knows: plan()
deals out a new day for every date, of work at the computer, video games, books,
the window, walks and naps. Only lunch, dinner and a book before sleep come every
day. Every scene is a loop with its own places, pauses and moods, and Day.during()
shows one of them at a time.
"""

from __future__ import annotations

import datetime as dt
import math
import random
import re

from . import lufria
from .canvas import Canvas, Motion, mul
from .daylight import SOFT, TONE, Day

W, H = 320, 152
TV = (212, 90, 12, 10)  # the picture of the television: x, y, width, height
FLOOR_Y = 147  # where its feet are when it walks about

DOES = {"sleep": "sleeps in bed", "window": "sits on the bed by the window", "walk": "walks around the room", "work": "works at the computer",
        "game": "plays a video game", "eat": "eats a bowl of noodles", "read": "reads a book in bed"}
# how often, and for how many minutes
AFTER_NINE = {"work": (34, 9, 22), "game": (20, 7, 15), "window": (13, 4, 10), "walk": (13, 3, 6), "read": (11, 6, 14), "eat": (3, 5, 9), "sleep": (6, 10, 20)}

MOODS = {  # 7 by 7, what stands in the bubble
    "love": ("#e0554f", [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."]),
    "song": ("#4b6bb8", ["..#####", "..#...#", "..#...#", "..#...#", "###.###", "###.###", "......."]),
    "oh": ("#d8742e", ["..###..", "..###..", "..###..", "...#...", "...#...", ".......", "...#..."]),
    "what": ("#4b6bb8", ["..###..", ".#...#.", ".....#.", "...##..", "...#...", ".......", "...#..."]),
    "star": ("#e0a32e", ["...#...", "...#...", ".#####.", "#######", ".#####.", "...#...", "...#..."]),
    "fish": ("#3f8fb0", [".......", "#..###.", "##.####", ".#####.", "##.####", "#..###.", "......."]),
    "hmpf": ("#c8453c", [".#...#.", "##...##", ".......", ".......", "##...##", ".#...#.", "......."]),
    "dots": ("#6f6a72", [".......", ".......", "#..#..#", "#..#..#", ".......", ".......", "......."]),
    "idea": ("#e0a32e", ["..###..", ".#####.", ".#####.", ".#####.", "..###..", ".......", "..###.."]),
    "bug": ("#3f8a57", ["#.....#", ".#.#.#.", "..###..", "#######", "..###..", ".#####.", "#..#..#"]),
    "foe": ("#8a5fa8", [".#...#.", "..###..", ".#####.", "##.#.##", "#######", "#.#.#.#", "#.....#"]),
    "cup": ("#e0a32e", ["#.###.#", "#######", "#.###.#", "..###..", "...#...", "..###..", "......."]),
    "soup": ("#3f6fb0", ["..#.#..", "...#.#.", ".......", "#######", "#######", ".#####.", "..###.."]),
}
# the pose that goes with a mood; only to sing and to be surprised it opens its mouth
SHOWS = {"love": "heart", "song": "laugh", "star": "proud", "fish": "shy", "oh": "gasp", "what": "shy", "hmpf": "cross", "dots": "cross"}
HAPPY = {"love", "song", "star", "fish", "cup", "soup"}

THINGS = {  # what it holds and eats: the colors of the letters, and the rows
    "bowl": ({"O": "#26304f", "b": "#3f6fb0", "B": "#2f5590", "L": "#8fb4ea", "w": "#f4f7ff", "n": "#ffd873", "N": "#d99a35", "g": "#58b368", "e": "#fff8ec", "y": "#ffae2e", "m": "#a8583f"},
             ["....nn.nnn.gg.....", "..nnNnnNnneenm....", ".nNnnnNnnneyyenmn.", "OwwwwwwwwwwwwwwwwO", "OLbbwbbwbbwbbwbbBO", ".ObwbwbwbwbwbwbBO.", "..ObbbbbbbbbbbBO..", "...OBBBBBBBBBBO...", ".....OOOOOOOO....."]),
    "tea": ({"O": "#4a5670", "t": "#c4722e", "T": "#e39a4c", "i": "#f6d9a8", "s": "#ff6f7d", "S": "#ffffff"}, ["....s", "...S.", "O.s.O", "OiSiO", "OtitO", "OtTtO", "OtTtO", ".OOO."]),
    "pad": ({"O": "#20243a", "d": "#3d4560", "D": "#2e3550", "l": "#5a6485", "w": "#e8ecf6", "y": "#ffd24a", "r": "#ff5f6d", "g": "#5fd38a", "b": "#4aa8f0", "o": "#7df5ff"},
            ["...OOO.....OOO...", "..OlllOOOOOlllO..", ".OldwdlllllddydO.", "OldwwwddodddbdrdO", "OlddwddddddddgddO", "OlddddOOOOOddddDO", "OldddO.....OdddDO", ".OddO.......ODDO.", "..OO.........OO.."]),
    "book": ({"O": "#4a2c20", "P": "#fff6e0", "p": "#d9c9a0", "c": "#e0a33f", "C": "#b87d2c", "L": "#f2c066", "s": "#8a5520", "t": "#fff0c4"},
             ["OOOOOOOOO...OOOOOOOOO", "OPPPPPPPPOOOPPPPPPPPO", "OppppppppPPPppppppppO", "OLLLLLLLLLsLLLLLLLLLO", "OcccccccccscccccccccO", "OcccccccccscctcctcccO", "OcccccccccscccctccccO",
              "OcccccccccsccctttcccO", "OcccccccccscctttttccO", "OcccccccccscccccccccO", "OccccccccCsccccccccCO", "OCCCCCCCCCsCCCCCCCCCO", "OOOOOOOOOOOOOOOOOOOOO"]),
    "pile": ({"O": "#3a2430", "r": "#c9504c", "R": "#8f2f3a", "g": "#4f9a6a", "G": "#2f6a4a", "P": "#fff6e0", "p": "#d9c9a0"},
             [".OOOOOOOOOOO..", "OrrrrrrrrrrrO.", "ORPPPPPPPPPPO.", "OrrrrrrrrrrrO.", ".OggggggggggggO"[:14], ".OGpppppppppPO", ".OgggggggggggO"]),
}
PAW = (".OOO.", "OWWWO", "OWWSO", ".OOO.")


QUILT = ("#4f6fa6", "#6f8fc4", "#3b5584", "#f0dcb4")


def quilt(c: Canvas, tops: list[int], x0: int = 234, tone=lambda color: color) -> Canvas:
    """The blanket, from its upper edge in every column down over the side of the bed."""
    main, lite, dark, star = (tone(color) for color in QUILT)
    for i, top in enumerate(tops):
        x, low = x0 + i, 112 + ((i % 8) in (2, 3, 4, 5))
        c.rect(x, top, 1, low - top, main).rect(x, top, 1, 1, lite).rect(x, low - 1, 1, 1, dark)
        if i % 12 == 11:
            c.rect(x, top + 1, 1, low - top - 2, dark)
    for i in range(5, len(tops) - 3, 12):  # a little star in every field
        for dy in (4, 11):
            x, y = x0 + i, tops[i] + dy
            if y < 110:
                c.rect(x - 1, y, 3, 1, lite).rect(x, y - 1, 1, 3, lite).rect(x, y, 1, 1, star)
    end = len(tops)  # the sheet, folded over
    for k in range(4):
        c.rect(x0 + end - 4 + k, tops[end - 4 + k], 1, 112 - tops[end - 4 + k], tone("#f4ecdc" if k else "#cdbf9f"))
    return c


def steam(m: Motion, name: str, color: str, x: int, y: int) -> str:
    """Two thin wisps that rise from (x, y) and from a little to the right of it."""
    frames = []
    for f in range(4):
        c = Canvas(W, H)
        for j in range(10):
            k = (j + f) % 4
            if (j + f) % 7 != 6:
                c.dot(x + (k in (1, 2)), y - j, color)
            if (j + f) % 6 != 5 and j < 8:
                c.dot(x + 3 - (k in (0, 1)), y - 1 - j, color)
        frames.append(c.svg())
    return f'<g opacity=".6">{m.cycle(name, frames, [.4] * 4)}</g>'


def plan(date: dt.date, rise: float, fall: float) -> list[tuple[float, float, str]]:
    """Lufria's day as (start, end, what) in hours. It begins when it wakes and ends
    with a night past midnight; the same date always gives the same day."""
    rnd = random.Random(f"the cat on {date}")
    wake, bed = round((rise + .1) * 60), round((fall + 1.1) * 60)
    day = [(wake, max(wake, 420), "window")] if wake < 420 else []
    day.append((max(wake, 420), 540, "walk"))
    lunch, dinner = rnd.randint(700, 750), bed - rnd.randint(70, 105)
    now, last = 540, "walk"
    for start, end, what in ((lunch, lunch + rnd.randint(14, 22), "eat"), (dinner, dinner + rnd.randint(14, 22), "eat"), (bed - rnd.randint(18, 30), bed, "read")):
        while now < start:  # whatever comes up until then, but not the same thing twice in a row
            rest = [k for k, (_, _, long) in AFTER_NINE.items() if k != last and (k != what or now + long < start - 30)
                    and (k != "sleep" or 720 <= now < 1020) and (k != "eat" or what == "eat")]  # no more snacks after dinner
            last = rnd.choices(rest, [AFTER_NINE[k][0] for k in rest])[0]
            stop = now + rnd.randint(*AFTER_NINE[last][1:])
            stop = start if stop > start - 3 else stop
            day.append((now, stop, last))
            now = stop
        day.append((start, end, what))
        now, last = end, what
    return [(a / 60, b / 60, what) for a, b, what in day] + [(bed / 60, wake / 60 + 24, "sleep")]


def doing(date: dt.date, rise: float, fall: float, hour: float) -> str:
    day = plan(date, rise, fall)
    return next((what for a, b, what in day if a <= hour < b or a <= hour + 24 < b), "sleep")


class Life:
    """Draws all of a day's scenes."""

    def __init__(self, date: dt.date, m: Motion, day: Day, dim: float = 1) -> None:
        self.m, self.day, self.dim = m, day, dim  # dim: how much daylight the clouds let through
        self.rnd = random.Random(f"the scenes of {date}")
        self.plan = plan(date, day.rise, day.fall)
        # white fur catches whatever light there is, so it is toned more gently
        self.fur = {k: v if k in "Ee" else day.hue(lambda look, v=v: mul(v, SOFT[look])) for k, v in lufria.INK.items()}
        self.pieces: dict[str, int] = {}
        self.art: dict[tuple[str, ...], str] = {}

    def toned(self, color: str) -> str:
        return self.day.hue(lambda look: mul(color, tuple(v * (self.dim if look else 1) for v in TONE[look])))

    def piece(self, art: str, dx: int, dy: int) -> str:
        """Something drawn at (0, 0), moved to (dx, dy). draw() puts it there, and
        what comes more than once is written only once."""
        return f"<piece {self.pieces.setdefault(art, len(self.pieces))} {dx} {dy}>"

    def sprite(self, rows: tuple[str, ...], dx: int = 0, dy: int = 0) -> str:
        """Rows of letters with their top left at (dx, dy), which may be outside of the picture."""
        if rows not in self.art:
            self.art[rows] = Canvas(len(rows[0]), len(rows)).sprite(0, 0, list(rows), self.fur).svg()
        return self.piece(self.art[rows], dx, dy)

    def pose(self, what: str | lufria.Pose, x: int, y: int) -> str:
        """A pose, or a part of one, with the feet at (x, y)."""
        p = lufria.POSES[what] if isinstance(what, str) else what
        return self.sprite(p.rows, x + p.dx, y + p.dy)

    def thing(self, name: str, x: int, y: int) -> str:
        """One of the THINGS, with its top left at (x, y)."""
        colors, rows = THINGS[name]
        return self.piece(Canvas(len(rows[0]), len(rows)).sprite(0, 0, rows, {k: self.toned(v) for k, v in colors.items()}).svg(), x, y)

    def bubble(self, kind: str, x: int, y: int, left: bool = False) -> str:
        """A speech bubble whose tip is at (x, y): above it, or with left to its right."""
        color, rows = MOODS[kind]
        c = Canvas(20, 20)
        bx = 3 if left else 0
        c.rrect(bx, 0, 13, 12, "#464860", 2).rrect(bx + 1, 1, 11, 10, "#fffaf2", 1)
        if left:
            c.rect(1, 8, 3, 1, "#464860").rect(0, 9, 2, 1, "#464860").rect(2, 9, 3, 1, "#fffaf2").rect(1, 10, 4, 1, "#464860")
        else:
            c.rect(3, 11, 3, 1, "#fffaf2").rect(2, 11, 1, 2, "#464860").rect(3, 12, 2, 1, "#fffaf2").rect(5, 12, 1, 1, "#464860").rect(3, 13, 2, 1, "#464860")
        c.sprite(bx + 3, 2, rows, {"#": color})
        return self.piece(c.svg(), x if left else x - 3, y - 9 if left else y - 14)

    def draw(self) -> str:
        scenes = {"sleep": self.sleep, "window": self.window, "walk": self.walk, "work": self.work, "game": self.game, "eat": self.eat, "read": self.read}
        out = []
        for what, scene in scenes.items():
            spans = [(a, b) for a, b, w in self.plan if w == what]
            if spans:
                out.append(f"<g {self.day.during(*spans)}>{scene()}</g>")
        svg, pieces, kept = "".join(out), list(self.pieces), {}
        often = {n for n in re.findall(r"<piece (\d+) ", svg) if svg.count(f"<piece {n} ") > 1}

        def put(found: re.Match) -> str:
            n, x, y = found.groups()
            if n not in often:
                return f'<g transform="translate({x} {y})">{pieces[int(n)]}</g>'
            kept[n] = f'<g id="cat{n}">{pieces[int(n)]}</g>'
            return f'<use href="#cat{n}" x="{x}" y="{y}"/>'

        svg = re.sub(r"<piece (\d+) (-?\d+) (-?\d+)>", put, svg)
        return f"<defs>{''.join(kept.values())}</defs>{svg}"

    def puff(self, what: str, x: int, y: int) -> str:
        """A little cloud around the cat, for the second in which it turns up to do this."""
        starts = [(a, a + 1.2 / 3600) for a, _, w in self.plan if w == what]
        frames = []
        for spots in (((0, -8, 10), (-8, 6, 9), (8, 8, 9)), ((0, -12, 12), (-12, 2, 9), (12, 0, 10), (2, 13, 10)), ((-15, -12, 4), (14, -15, 5), (-11, 12, 4), (16, 10, 3), (1, -24, 4))):
            c = Canvas(60, 66)
            for dx, dy, r in spots:
                c.disc(30 + dx, 33 + dy, r, "#f4f1ee").disc(30 + dx + 1, 34 + dy, r - 2.5, "#ffffff")
            frames.append(self.piece(c.svg(), x - 30, y - 33))
        return f'<g {self.day.during(*starts)}>{self.m.cycle(f"puff{what}", frames, [.3, .4, .5])}</g>'

    # ---- moods ----------------------------------------------------------
    def moods(self, kinds: list[str], x: int, y: int, name: str, with_it: str = "", every: float = 8, left: bool = False) -> str:
        """Bubbles that come up now and then, one after the other at odd moments. (x, y)
        is the tip of the bubble; with_it is drawn along with the happy ones."""
        total, out = every * len(kinds), []
        for i, kind in enumerate(kinds):
            start = i * every + self.rnd.uniform(.6, every - 3.4)
            a, b = 100 * start / total, 100 * (start + self.rnd.uniform(2.2, 2.9)) / total
            cls = self.m.add(f"{name}{i}", [(0, "opacity:0"), (a, "opacity:1"), (b, "opacity:0"), (100, "opacity:0")], total, "step-end")
            out.append(f'<g class="{cls}" opacity="0">{with_it if kind in HAPPY else ""}{self.bubble(kind, x, y, left)}</g>')
        return "".join(out)

    def some(self, kinds: str, n: int) -> list[str]:
        return self.rnd.sample(kinds.split(), n)

    # ---- in bed -----------------------------------------------------------
    def sleep(self) -> str:
        """The head on the pillow, the rest below the blanket, and a tail that has found its way out."""
        x, chin = 300, 104
        pillow = Canvas(W, H).rrect(272, 84, 41, 20, self.toned("#fffaf0"), 3).rect(275, 102, 35, 1, self.toned("#d8cbb0")).rect(312, 87, 1, 14, self.toned("#d8cbb0"))
        out = pillow.svg() + f'<g class="{self.m.add("breath", [(0, "transform:none"), (50, "transform:translate(0,1px)"), (100, "transform:none")], 3.6, "step-end")}">{self.pose(lufria.part("doze", above=-27), x, chin + 27)}</g>'
        beds = []
        for up in (1, 0):  # the blanket goes up and down with the breath
            tops = [102] * 6
            for i in range(6, 76):
                feet, side = 5 * math.exp(-((i - 13) / 5) ** 2), (8.5 + up) * math.exp(-((i - 36) / 14) ** 4)
                tops.append(round(103 - max(feet, side) if i < 58 else 104))
            beds.append(quilt(Canvas(W, H), tops, tone=self.toned).svg())
        out += self.m.cycle("blanket", beds, [1.8, 1.8])
        tail = ("OSWWWWSO.", "OSWWWWWSO", "OSWWWWWSO", ".OSWWWWSO", "..OSWWWSO", "...OSWSO.", "....OOO..")
        out += f'<g class="{self.m.add("tip", [(0, "transform:none"), (70, "transform:translate(1px,0)"), (85, "transform:none"), (100, "transform:none")], 5.2, "step-end")}">{self.sprite(tail, 245, 112)}</g>'
        for i, (zx, zy, rows) in enumerate(((x - 23, 74, ["###", ".#.", "###"]), (x - 31, 64, ["####", "..#.", ".#..", "####"]), (x - 41, 51, ["#####", "...#.", "..#..", ".#...", "#####"]))):
            a, b = 12 + i * 22, 12 + i * 22 + 34
            cls = self.m.add(f"zz{i}", [(0, "opacity:0;transform:translate(0,2px)"), (a, "opacity:0;transform:translate(0,2px)"), (a + 6, "opacity:.95;transform:translate(0,0)"),
                                        (b, "opacity:.8;transform:translate(0,-2px)"), (b + 5, "opacity:0;transform:translate(0,-3px)"), (100, "opacity:0;transform:translate(0,-3px)")], 5.5)
            out += f'<g class="{cls}" opacity="{1 if i == 1 else .8}">{Canvas(W, H).sprite(zx, zy, rows, {"#": "#dfe6ff"}).svg()}</g>'
        return out + self.puff("sleep", 290, 96)

    def read(self) -> str:
        """Sitting up against the pillow, the legs under the blanket, with a good book."""
        x, feet, lap = 291, 121, -19
        pillow = Canvas(W, H).rrect(292, 79, 21, 25, self.toned("#fffaf0"), 3).rect(312, 82, 1, 19, self.toned("#d8cbb0"))
        tops = []
        for i in range(70):
            toes, legs = 6 * math.exp(-((i - 25) / 7) ** 4), 4 * math.exp(-((i - 48) / 20) ** 4)
            tops.append(round(103 - max(toes, legs)))
        bx, by = x - 9, feet - 26  # the book
        cream, shade, turns = self.toned("#fff6e0"), self.toned("#d9c9a0"), []
        for dx, rows in ((9, ("......PP", "....PPPp", "..PPPPpp")), (9, ("..PP", "..Pp", "..Pp", "..Pp")), (2, ("PP......", "pPPP....", "ppPPPP.."))):  # a paw takes a page over
            page = self.piece(Canvas(len(rows[0]), len(rows)).sprite(0, 0, rows, {"P": cream, "p": shade}).svg(), bx + dx, by + 1 - len(rows))
            turns.append(page + self.sprite(PAW, bx + (16, 10, 3)[len(turns)], by - 3))
        times = [5.3, .2, .18, .2]
        smile = self.pose(lufria.turned(lufria.changes("shy", "shyshut")), x, feet)
        return (pillow.svg() + self.pose(lufria.turned(lufria.part("shy", above=lap)), x, feet) + self.blink("shy", "shyshut", x, feet, "read", west=True)
                + self.moods(self.some("idea oh love what star dots", 4), x - 1, feet - 51, "readmood", smile, 11)
                + quilt(Canvas(W, H), tops, tone=self.toned).svg() + self.thing("pile", 237, 96) + self.m.cycle("page", ["", *turns], times) + self.thing("book", bx, by)
                + self.sprite(PAW, bx - 2, by + 7) + self.m.cycle("hand", [self.sprite(PAW, bx + 18, by + 7), ""], times, [0, 1, 1, 1]) + self.puff("read", x, 92))

    def blink(self, a: str, b: str, x: int, y: int, name: str, west: bool = False) -> str:
        shut = lufria.changes(a, b)
        cls = self.m.add(f"{name}blink", [(0, "opacity:0"), (46, "opacity:1"), (49, "opacity:0"), (93, "opacity:1"), (96, "opacity:0"), (100, "opacity:0")], 6.5, "step-end")
        return f'<g class="{cls}" opacity="0">{self.pose(lufria.turned(shut) if west else shut, x, y)}</g>'

    def window(self) -> str:
        """On the edge of the bed, swinging its legs."""
        x, y, knee = 263, 116, -9
        happy = self.pose(lufria.changes("edge", "edgejoy"), x, y)
        legs = self.m.cycle("kick", [self.pose(lufria.part(p, below=knee), x, y) for p in ("edge1", "edge", "edge2", "edge")], [.7, .5, .7, .5])
        return (legs + self.pose(lufria.part("edge", above=knee), x, y) + self.blink("edge", "edgeshut", x, y, "sill")
                + self.moods(self.some("love song oh what star fish dots", 5), x + 1, y - 43, "sillmood", happy, 11) + self.puff("window", x, 92))

    # ---- on the floor -----------------------------------------------------
    def walk(self) -> str:
        """Up and down the room, with a stop here and there, and round again."""
        places = [160] + self.rnd.sample(range(34, 286, 18), 8)
        for i in range(1, len(places)):  # no stop right next to the last one
            if abs(places[i] - places[i - 1]) < 50:
                places[i] = places[i - 1] + (90 if places[i - 1] < 160 else -90)
        stops = [(x, self.rnd.choice((.7, 1.4, 4.2, 5.6, 7.0))) for x in places]  # (x, seconds to stand there)
        stops[0] = (places[0], 4.5)
        moods = self.rnd.choices("love song oh what star fish dots".split(), k=9)
        speed, pace = 27, .26
        legs, t = [], 0.0
        for (x, wait), (to, _) in zip(stops, stops[1:] + stops[:1]):
            t += wait
            legs.append((t, t + abs(to - x) / speed, x, to))
            t = legs[-1][1]
        total = t
        move, turn, up = [(0, f"transform:translate({stops[0][0]}px,0);animation-timing-function:step-end")], [], [(0, "opacity:0")]
        for a, b, x, to in legs:
            p, q = 100 * a / total, 100 * b / total
            move += [(p, f"transform:translate({x}px,0);animation-timing-function:steps({abs(to - x)})"), (q, f"transform:translate({to}px,0);animation-timing-function:step-end")]
            turn.append((p, f"transform:scaleX({1 if to > x else -1})"))
            up += [(p, "opacity:1"), (q, "opacity:0")]
        turn = [(0, turn[-1][1])] + turn + [(100, turn[-1][1])]
        down = [(p, "opacity:0" if css.endswith("1") else "opacity:1") for p, css in up]
        move.append((100, move[-1][1].split(";")[0])), up.append((100, "opacity:0")), down.append((100, "opacity:1"))
        # the last leg ends where the first began, so its end and the end of the loop are one
        move, up, down = (_last_wins(f) for f in (move, up, down))
        feet = [f"walk{i}" for i in (0, 2, 4, 6)]
        steps = self.m.cycle("walkleg", [self.pose(p, 0, FLOOR_Y) for p in feet], [pace] * 4)
        # mirrored to go left, the eyes change over, so that the amber one stays where it is
        west = _last_wins([(p, "opacity:1" if css.endswith("(-1)") else "opacity:0") for p, css in turn])
        steps += f'<g class="{self.m.add("walkwest", west, total, "step-end")}" opacity="0">{self.m.cycle("walkeye", [self.pose(lufria.eyes_swapped(p), 0, FLOOR_Y) for p in feet], [pace] * 4)}</g>'
        shadow = Canvas(W, 4).rect(3, 0, 26, 1, "#101425").rect(0, 1, 32, 2, "#101425").svg(-16, FLOOR_Y - 2)
        # its moods come while it stands still: another pose, and a bubble
        bubbles = []
        for i, (kind, (_, wait), (a, _, _, _)) in enumerate(zip(moods, stops, legs)):
            if wait > 2.4:
                start = a - wait + self.rnd.uniform(.3, max(.31, wait - 3.2))
                bubbles.append((i, kind, 100 * start / total, 100 * min(a - .05, start + 2.6) / total))
        still = [(0, "opacity:1")] + [f for _, _, p, q in bubbles for f in ((p, "opacity:0"), (q, "opacity:1"))] + [(100, "opacity:1")]
        idle = self.m.cycle("walktail", [self.pose(p, 0, FLOOR_Y) for p in ("stand", "stand1")], [1.3, .7]) + self.blink("stand", "shut", 0, FLOOR_Y, "walk")
        body = (f'<g class="{self.m.add("walkturn", turn, total, "step-end")}"><g class="{self.m.add("walkup", up, total, "step-end")}" opacity="0">{steps}</g></g>'
                f'<g class="{self.m.add("walkdown", down, total, "step-end")}"><g class="{self.m.add("walkstill", _last_wins(still), total, "step-end")}">{idle}</g></g>')
        signs = ""
        for i, kind, p, q in bubbles:
            cls = self.m.add(f"walkmood{i}", [(0, "opacity:0"), (p, "opacity:1"), (q, "opacity:0"), (100, "opacity:0")], total, "step-end")
            signs += f'<g class="{cls}" opacity="0">{self.pose(SHOWS[kind], 0, FLOOR_Y)}{self.bubble(kind, 3, FLOOR_Y - 50)}</g>'
        return (f'<g class="{self.m.add("walkx", move, total)}" transform="translate({stops[0][0]} 0)"><g opacity=".18">{shadow}</g>'
                f'{body}{signs}{self.puff("walk", 0, FLOOR_Y - 22)}</g>')

    def eat(self) -> str:
        """On the carpet at a low table: noodles, bite by bite, and iced tea."""
        x, feet, top = 70, 145, 134
        wood, lite, dark, noodle, shade, stick = (self.toned(c) for c in ("#b5754f", "#d99a68", "#7d4630", "#ffd873", "#d99a35", "#7a3b22"))
        table = Canvas(W, H).rect(x - 23, top, 47, 4, wood).rect(x - 23, top, 47, 1, lite).rect(x - 23, top + 4, 47, 2, dark)
        for leg in (x - 21, x + 19):
            table.rect(leg, top + 6, 3, 8, wood).rect(leg + 2, top + 6, 1, 8, dark)
        # into the bowl, up, in the mouth, in, shut, down again, and a while to chew
        times, bites = [1.0, .16, .5, .3, .25, .16, 2.7], []
        for px, py, tx, ty, hangs in ((5, 19, -4, 17, 0), (5, 22, -3, 20, 14), (6, 24, 2, 27, 20), (6, 24, 2, 27, 5), (6, 24, 3, 27, 0), (5, 22, -2, 20, 0), (5, 19, -4, 17, 0)):
            c = Canvas(W, H)
            for j in range(min(hangs, ty - 17 + (hangs > 13) * 2)):
                for i in range(3):
                    c.dot(x + tx - 1 + i, feet - ty + j, shade if (i + j) % 3 == 0 else noodle)
            c.line(x + px, feet - py, x + tx, feet - ty, stick).line(x + px, feet - py - 2, x + tx + 1, feet - ty - 1, stick)
            bites.append(c.svg())
        arms = self.m.cycle("arm", [self.pose(lufria.changes("meal", f"meal{k}"), x, feet) for k in range(3)], times, [0, 1, 2, 2, 2, 1, 0])
        happy = self.pose(lufria.changes("meal", "mealjoy"), x, feet)
        chews = self.m.cycle("chew", ["", self.sprite(("WWWWW", "WllWW"), x - 1, feet - 29)], [.22, .2])
        face = self.m.cycle("bite", ["", self.pose(lufria.changes("meal", "mealopen"), x, feet), happy + chews], times, [0, 0, 1, 1, 0, 0, 2])
        return (f'<path fill="#101425" opacity=".2" d="M{x - 25} {top + 13}h51v2h-51z"/>{self.pose("meal", x, feet)}{face}{arms}{table.svg()}{self.thing("bowl", x - 12, top - 8)}{self.thing("tea", x + 14, top - 6)}'
                + self.m.cycle("sticks", bites, times) + steam(self.m, "soup", self.day.hue(lambda look: "#ffffff" if look else "#b9c8e6"), x - 13, top - 9)
                + self.moods(self.some("love song star fish soup", 4), x + 2, feet - 48, "mealmood", every=9) + self.puff("eat", x, 120))

    def game(self) -> str:
        """On a cushion by the bed with the controller, and the television is on."""
        x, feet = 264, 145
        who = lambda name: self.pose(lufria.turned(name), x, feet)  # noqa: E731  it looks to the left
        main, dark, lite, cable = (self.toned(c) for c in ("#8a5fa8", "#5f3f7c", "#a97fc6", "#2c3048"))
        seat = Canvas(W, H).rrect(x - 30, feet - 5, 52, 9, main, 3).rect(x - 27, feet - 5, 46, 1, lite).rect(x - 27, feet + 3, 46, 1, dark).rect(x - 30, feet - 2, 1, 3, lite).rect(x + 21, feet - 2, 1, 3, dark)
        for a, b in (((218, 118), (218, 124)), ((218, 124), (225, 131)), ((225, 131), (234, 135)), ((234, 135), (250, 135))):  # on behind the tail
            seat.line(*a, *b, cable)
        paws = []
        for name, px, dur in (("left", x - 10, .5), ("right", x + 8, .34)):
            taps = [(0, "transform:none")]
            for k in range(8):
                taps += [(k * 10 + 2, f"transform:translate({(k % 3) - 1 if name == 'left' else 0}px,{-1 if k % 2 or name == 'right' else 0}px)"), (k * 10 + 7, "transform:none")]
            paws.append(f'<g class="{self.m.add(f"{name}thumb", _last_wins(taps + [(100, "transform:none")]), 8 * dur + 1.1, "step-end")}">{self.sprite(PAW, px, feet - 17)}</g>')
        lean = self.m.add("lean", [(0, "transform:none"), (18, "transform:translate(-1px,0)"), (31, "transform:none"), (52, "transform:translate(1px,0)"), (60, "transform:none"), (78, "transform:translate(-1px,0)"), (84, "transform:none"), (100, "transform:none")], 6.7, "step-end")
        return (f'{self.screen()}{seat.svg()}<g class="{lean}">{who("play")}{self.blink("play", "playshut", x, feet, "play", west=True)}'
                f'{self.moods(self.some("star song love oh hmpf foe cup", 5), x - 1, feet - 48, "playmood", self.pose(lufria.turned(lufria.changes("play", "playjoy")), x, feet))}'
                f'{self.thing("pad", x - 7, feet - 20)}{"".join(paws)}</g>{self.puff("game", x, 120)}')

    def screen(self) -> str:
        """What runs on the television: somebody small and white, who jumps over things."""
        x, y, w, h, ground = *TV, TV[1] + TV[3] - 2
        still = Canvas(W, H).rect(x, y, w, h, "#7cc7f2").rect(x + 7, y + 1, 4, 1, "#ffffff").rect(x + 1, y + 2, 3, 1, "#ffffff").rect(x, ground, w, 2, "#58b05c").rect(x, ground, w, 1, "#9be08a")
        turf, pipe, coin, hero = (Canvas(W, H) for _ in range(4))
        for i in range(x, x + w + 6, 4):
            turf.rect(i, ground + 1, 2, 1, "#3c8446")
        pipe.rect(x + w, ground - 3, 2, 3, "#2f8a4a").rect(x + w - 1, ground - 3, 4, 1, "#7be08a")
        coin.rect(x + w + 5, ground - 6, 1, 2, "#ffd24a")
        hero.rect(x + 3, ground - 3, 2, 3, "#ffffff").rect(x + 3, ground - 2, 2, 1, "#e0433f")
        jump = [(0, 0), (34, -2), (39, -4), (46, -5), (58, -4), (64, -2), (69, 0), (100, 0)]
        past = self.m.add("pipe", [(0, "transform:none"), (100, f"transform:translate(-{w + 6}px,0)")], 1.7, f"steps({w + 6})")
        glow = self.m.add("tvglow", [(0, "opacity:.14"), (17, "opacity:.08"), (30, "opacity:.16"), (48, "opacity:.1"), (66, "opacity:.17"), (81, "opacity:.07"), (100, "opacity:.14")], 2.9, "step-end")
        return (f'<path class="{glow}" fill="#a9dcff" opacity=".12" d="M206 121h26l40 29h-74z"/><clipPath id="tv"><path d="M{x} {y}h{w}v{h}h-{w}z"/></clipPath><g clip-path="url(#tv)">{still.svg()}'
                f'<g class="{self.m.add("turf", [(0, "transform:none"), (100, "transform:translate(-4px,0)")], .38, "steps(4)")}">{turf.svg()}</g><g class="{past}">{pipe.svg()}{coin.svg()}</g>'
                f'<g class="{self.m.add("hero", [(p, f"transform:translate(0,{dy}px)") for p, dy in jump], 1.7, "step-end")}">{hero.svg()}</g></g>')

    # ---- at the computer ----------------------------------------------------
    def work(self) -> str:
        """In the chair, seen from behind: the head over the backrest, the tail beside it, the paws on the keys."""
        x, feet, back = 122, 114, 93
        keys = Canvas(W, H).rect(100, 89, 46, 3, self.toned("#39404f")).rect(100, 89, 46, 1, self.toned("#6a7490"))
        for i in range(101, 145, 3):
            keys.rect(i, 90, 2, 1, self.toned("#aab4cc"))
        nod = self.m.add("nod", [(0, "transform:none"), (22, "transform:translate(0,1px)"), (27, "transform:none"), (58, "transform:translate(0,1px)"), (61, "transform:none"),
                                 (64, "transform:translate(0,1px)"), (67, "transform:none"), (100, "transform:none")], 3.7, "step-end")
        out = [keys.svg(), f'<clipPath id="chair"><path d="M90 50h80v{back - 50}h-80zM140 {back}h30v40h-30z"/></clipPath><g clip-path="url(#chair)">{self.pose(lufria.part("back", below=-18), x, feet)}<g class="{nod}">{self.pose(lufria.part("back", above=-18), x, feet)}</g></g>']
        paw = ("..OO..", ".OWWO.", "OWWWWO", "OSWWSO", ".OOOO.")
        for i, (px, dur, name) in enumerate(((103, .46, "left"), (135, .38, "right"))):
            # bursts of typing, with a pause to think
            taps = [(0, "transform:none")]
            for k in range(7):
                taps += [(k * 9 + 3 * i, "transform:translate(0,-2px)"), (k * 9 + 4 + 3 * i, f"transform:translate({(k * 5 + i) % 3}px,0)")]
            cls = self.m.add(f"{name}paw", _last_wins(taps + [(100, "transform:none")]), 7 * dur + .9, "step-end")
            out.append(f'<g class="{cls}">{self.sprite(paw, px, 87)}</g>')
        out.append(self.moods(self.some("idea bug what song dots hmpf star fish love oh", 6), 139, 83, "workmood", every=9, left=True))
        out.append(self.puff("work", 122, 82))
        return "".join(out)


def _last_wins(frames: list[tuple[float, str]]) -> list[tuple[float, str]]:
    """In order of time, one frame for each moment."""
    return sorted({round(max(0.0, min(100.0, p)), 3): css for p, css in frames}.items())

