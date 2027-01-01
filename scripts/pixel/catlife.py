"""What the cat does all day.

It sleeps on the warm server at night, looks out of the window when it wakes,
and wanders about the room from seven to nine. After that nobody knows: plan()
deals out a new day for every date, of work at the computer, a ball of yarn, a
cardboard box, the window, walks and naps. Every scene is a loop with its own
places, pauses and moods, and Day.during() shows one of them at a time.
"""

from __future__ import annotations

import datetime as dt
import random
import re

from . import cat
from .canvas import Canvas, Motion, mul
from .daylight import SOFT, TONE, Day

W, H = 320, 152
FLOOR_Y = 147  # where its feet are when it walks about

DOES = {"sleep": "sleeps on the server", "window": "sits on the server by the window", "walk": "walks around the room",
        "work": "works at the computer", "yarn": "chases a ball of yarn", "box": "plays in a cardboard box"}
# how often, and for how many minutes
AFTER_NINE = {"work": (34, 9, 22), "yarn": (19, 3, 8), "box": (14, 3, 7), "window": (14, 4, 10), "walk": (13, 3, 6), "sleep": (6, 10, 20)}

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
}
FACES = {"love": cat.HAPPY, "song": cat.HAPPY, "star": cat.HAPPY, "fish": cat.HAPPY, "oh": cat.AWE, "what": cat.AWE, "idea": cat.AWE, "hmpf": cat.TIGHT}


def plan(date: dt.date, rise: float, fall: float) -> list[tuple[float, float, str]]:
    """The cat's day as (start, end, what) in hours. It begins when the cat wakes
    and ends with a night past midnight; the same date always gives the same day."""
    rnd = random.Random(f"the cat on {date}")
    wake, bed = round((rise + .1) * 60), round((fall + 1.1) * 60)
    day = [(wake, max(wake, 420), "window")] if wake < 420 else []
    day.append((max(wake, 420), 540, "walk"))
    now, last = 540, "walk"
    while now < bed:
        rest = [k for k in AFTER_NINE if k != last and (k != "sleep" or 720 <= now < 1020)]
        last = rnd.choices(rest, [AFTER_NINE[k][0] for k in rest])[0]
        end = now + rnd.randint(*AFTER_NINE[last][1:])
        end = bed if end > bed - 3 else end
        day.append((now, end, last))
        now = end
    return [(a / 60, b / 60, what) for a, b, what in day] + [(bed / 60, wake / 60 + 24, "sleep")]


def doing(date: dt.date, rise: float, fall: float, hour: float) -> str:
    day = plan(date, rise, fall)
    return next((what for a, b, what in day if a <= hour < b or a <= hour + 24 < b), "sleep")


class Life:
    """Draws all of a day's scenes."""

    def __init__(self, date: dt.date, m: Motion, day: Day) -> None:
        self.m, self.day = m, day
        self.rnd = random.Random(f"the scenes of {date}")
        self.plan = plan(date, day.rise, day.fall)
        # white fur catches whatever light there is, so it is toned more gently
        fur = {"W": "#fcf8f3", "S": "#d0cee2", "O": "#464860", "D": "#5a5f74", "d": "#7d8399", "T": "#74738f", "P": "#f0b0ad", "L": "#4a4260", "K": "#2b2438", "N": "#4a3546", "M": "#85606e", "B": "#f6b0b5"}
        self.fur = {k: day.hue(lambda look, v=v: mul(v, SOFT[look])) for k, v in fur.items()}
        self.fur |= {"E": "#ffb347", "e": "#ffd78a", "H": "#ffffff"}
        self.pieces: dict[str, int] = {}
        self.art: dict[tuple[str, ...], str] = {}

    def toned(self, color: str) -> str:
        return self.day.hue(lambda look: mul(color, TONE[look]))

    def piece(self, art: str, dx: int, dy: int) -> str:
        """Something drawn at (0, 0), moved to (dx, dy). draw() puts it there, and
        what comes more than once is written only once."""
        return f"<piece {self.pieces.setdefault(art, len(self.pieces))} {dx} {dy}>"

    def sprite(self, rows: list[str], dx: int = 0, dy: int = 0) -> str:
        """A pose with its top left at (dx, dy), which may be outside of the picture."""
        key = tuple(rows)
        if key not in self.art:
            self.art[key] = Canvas(len(rows[0]), len(rows)).sprite(0, 0, rows, self.fur).svg()
        return self.piece(self.art[key], dx, dy)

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
        scenes = {"sleep": self.sleep, "window": self.window, "walk": self.walk, "work": self.work, "yarn": self.yarn, "box": self.box}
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
        for spots in (((0, 0, 9), (-9, 5, 6), (9, 4, 7)), ((0, -2, 11), (-13, 4, 7), (13, 2, 8), (3, 9, 6)), ((-15, -5, 4), (14, -8, 5), (-9, 9, 3), (16, 7, 3), (1, -14, 4))):
            c = Canvas(60, 60)
            for dx, dy, r in spots:
                c.disc(30 + dx, 30 + dy, r, "#f4f1ee").disc(30 + dx + 1, 31 + dy, r - 2.5, "#ffffff")
            frames.append(self.piece(c.svg(), x - 30, y - 30))
        return f'<g {self.day.during(*starts)}>{self.m.cycle(f"puff{what}", frames, [.3, .4, .5])}</g>'

    # ---- moods ----------------------------------------------------------
    def moods(self, kinds: list[str], x: int, y: int, name: str, face: tuple[int, int] | None = None, every: float = 8, left: bool = False) -> str:
        """Bubbles that come up now and then, one after the other at odd moments. (x, y)
        is the tip of the bubble; face is where a front face is drawn, to change with it."""
        total, out = every * len(kinds), []
        for i, kind in enumerate(kinds):
            start = i * every + self.rnd.uniform(.6, every - 3.4)
            a, b = 100 * start / total, 100 * (start + self.rnd.uniform(2.2, 2.9)) / total
            cls = self.m.add(f"{name}{i}", [(0, "opacity:0"), (a, "opacity:1"), (b, "opacity:0"), (100, "opacity:0")], total, "step-end")
            out.append(f'<g class="{cls}" opacity="0">{self.face(kind, *face) if face and kind in FACES else ""}{self.bubble(kind, x, y, left)}</g>')
        return "".join(out)

    def face(self, kind: str, x: int, y: int) -> str:
        """The eyes and the mouth of another face, over SIT or its blink at (x, y)."""
        rows = ["".join(ch if 3 <= i <= 24 else "." for i, ch in enumerate(row)) if 10 <= j < 18 else "." * 28 for j, row in enumerate(FACES[kind])]
        return self.sprite(rows, x, y)

    def some(self, kinds: str, n: int) -> list[str]:
        return self.rnd.sample(kinds.split(), n)

    # ---- on the server ----------------------------------------------------
    def sleep(self) -> str:
        x, base = 250, 89
        frames = [self.sprite(rows, x - 8, base - len(rows)) for rows in (cat.SLEEP, cat.breathing(cat.SLEEP))]
        out = self.m.cycle("breath", frames, [2.0, 1.5])
        for i, (zx, zy, rows) in enumerate(((x - 6, 66, ["###", ".#.", "###"]), (x - 13, 58, ["####", "..#.", ".#..", "####"]), (x - 21, 47, ["#####", "...#.", "..#..", ".#...", "#####"]))):
            a, b = 12 + i * 22, 12 + i * 22 + 34
            cls = self.m.add(f"zz{i}", [(0, "opacity:0;transform:translate(0,2px)"), (a, "opacity:0;transform:translate(0,2px)"), (a + 6, "opacity:.95;transform:translate(0,0)"),
                                        (b, "opacity:.8;transform:translate(0,-2px)"), (b + 5, "opacity:0;transform:translate(0,-3px)"), (100, "opacity:0;transform:translate(0,-3px)")], 5.5)
            out += f'<g class="{cls}" opacity="{1 if i == 1 else .8}">{Canvas(W, H).sprite(zx, zy, rows, {"#": "#dfe6ff"}).svg()}</g>'
        return out + self.puff("sleep", 263, 78)

    def seated(self, x: int, y: int, name: str) -> str:
        """Sitting with its top left at (x, y), the tail swaying, blinking now and then."""
        tails = [self.sprite(rows, x + 23, y + 14) for rows in cat.TAILS]
        shut = [row if (row := cat.SIT_BLINK.get(j)) else "." * 28 for j in range(34)]
        cls = self.m.add(f"{name}blink", [(0, "opacity:0"), (46, "opacity:1"), (49, "opacity:0"), (93, "opacity:1"), (96, "opacity:0"), (100, "opacity:0")], 6.5, "step-end")
        return self.m.cycle(f"{name}tail", tails, [1.1, .35, .7, .35], [0, 1, 2, 1]) + self.sprite(cat.SIT, x, y) + f'<g class="{cls}" opacity="0">{self.sprite(shut, x, y)}</g>'

    def window(self) -> str:
        return self.seated(244, 55, "sill") + self.moods(self.some("love song oh what star fish dots", 5), 261, 53, "sillmood", (244, 55), 11) + self.puff("window", 259, 72)

    # ---- on the floor -----------------------------------------------------
    def roam(self, what: str, name: str, stops: list[tuple[int, float]], speed: float, pace: float, moods: list[str], hop: bool = False) -> tuple[str, list[tuple[float, float]], float]:
        """Walks from stop to stop and round again: stops are (x, seconds to sit there).
        Returns the drawing, when each leg begins and ends, and the length of the loop."""
        legs, t = [], 0.0
        for (x, wait), (to, _) in zip(stops, stops[1:] + stops[:1]):
            t += wait
            legs.append((t, t + abs(to - x) / speed, x, to))
            t = legs[-1][1]
        total = t
        move, turn, up, feet = [(0, f"transform:translate({stops[0][0]}px,0);animation-timing-function:step-end")], [], [(0, "opacity:0")], [(0, "transform:none")]
        for a, b, x, to in legs:
            p, q = 100 * a / total, 100 * b / total
            move += [(p, f"transform:translate({x}px,0);animation-timing-function:steps({abs(to - x)})"), (q, f"transform:translate({to}px,0);animation-timing-function:step-end")]
            turn.append((p, f"transform:scaleX({1 if to > x else -1})"))
            up += [(p, "opacity:1"), (q, "opacity:0")]
            if hop:  # a wiggle before it goes, a leap at the end
                s = 100 / total
                feet += [(p - .8 * s, "transform:translate(1px,0)"), (p - .6 * s, "transform:translate(-1px,0)"), (p - .4 * s, "transform:translate(1px,0)"), (p - .2 * s, "transform:translate(-1px,0)"), (p, "transform:none"),
                         (q - .36 * s, "transform:translate(0,-4px)"), (q - .28 * s, "transform:translate(0,-8px)"), (q - .16 * s, "transform:translate(0,-9px)"), (q - .08 * s, "transform:translate(0,-5px)"), (q, "transform:none")]
        turn = [(0, turn[-1][1])] + turn + [(100, turn[-1][1])]
        down = [(p, "opacity:0" if css.endswith("1") else "opacity:1") for p, css in up]
        move.append((100, move[-1][1].split(";")[0])), up.append((100, "opacity:0")), down.append((100, "opacity:1")), feet.append((100, "transform:none"))
        # the last leg ends where the first began, so its end and the end of the loop are one
        move, up, down, feet = (_last_wins(f) for f in (move, up, down, feet))
        steps = self.m.cycle(f"{name}leg", [self.sprite(rows, -27, FLOOR_Y - 39) for rows in cat.WALK], [pace] * 4)
        shadow = Canvas(W, 4).rect(3, 0, 26, 1, "#101425").rect(0, 1, 32, 2, "#101425").svg(-16, FLOOR_Y - 2)
        body = (f'<g class="{self.m.add(f"{name}up", up, total, "step-end")}" opacity="0">{steps}</g>'
                f'<g class="{self.m.add(f"{name}down", down, total, "step-end")}">{self.seated(-14, FLOOR_Y - 34, name)}</g>')
        if hop:
            body = f'<g class="{self.m.add(f"{name}hop", feet, total, "step-end")}">{body}</g>'
        # its moods come while it sits, and are not turned round with it
        bubbles = []
        for i, (kind, (_, wait), (a, _, _, _)) in enumerate(zip(moods, stops, legs)):
            if kind and wait > 2.4:
                start = a - wait + self.rnd.uniform(.3, max(.31, wait - 3.2 - hop))
                frames = [(0, "opacity:0"), (100 * start / total, "opacity:1"), (100 * min(a - .9 * hop - .05, start + 2.6) / total, "opacity:0"), (100, "opacity:0")]
                cls = self.m.add(f"{name}mood{i}", frames, total, "step-end")
                bubbles.append((cls, kind))
        faces = "".join(f'<g class="{cls}" opacity="0">{self.face(kind, -14, FLOOR_Y - 34)}</g>' for cls, kind in bubbles if kind in FACES)
        signs = "".join(f'<g class="{cls}" opacity="0">{self.bubble(kind, 3, FLOOR_Y - 36)}</g>' for cls, kind in bubbles)
        out = (f'<g class="{self.m.add(f"{name}x", move, total)}" transform="translate({stops[0][0]} 0)"><g opacity=".18">{shadow}</g>'
               f'<g class="{self.m.add(f"{name}turn", turn, total, "step-end")}">{body}{faces}</g>{signs}{self.puff(what, 0, FLOOR_Y - 17)}</g>')
        return out, [(a, b) for a, b, _, _ in legs], total

    def walk(self) -> str:
        """Up and down the room, sitting down here and there."""
        places = [160] + self.rnd.sample(range(34, 286, 18), 8)
        for i in range(1, len(places)):  # no stop right next to the last one
            if abs(places[i] - places[i - 1]) < 50:
                places[i] = places[i - 1] + (90 if places[i - 1] < 160 else -90)
        stops = [(x, self.rnd.choice((.7, 1.4, 4.2, 5.6, 7.0))) for x in places]
        stops[0] = (places[0], 4.5)
        return self.roam("walk", "walk", stops, 27, .17, self.rnd.choices("love song oh what star fish dots hmpf".split(), k=9))[0]

    def yarn(self) -> str:
        """After the ball: it rolls off, the cat wiggles, runs and leaps."""
        xs = [62, self.rnd.randrange(210, 270), self.rnd.randrange(120, 160), self.rnd.randrange(250, 280), self.rnd.randrange(150, 190)]
        stops = [(x, self.rnd.uniform(3.6, 5.6)) for x in xs]
        runner, legs, total = self.roam("yarn", "run", stops, 84, .075, self.some("love star oh song hmpf what", 5), hop=True)
        red, dark, light = (self.toned(c) for c in ("#d2504b", "#9c3238", "#f08a80"))
        looks = []
        for lines in (((-4, 1, 1, -4), (-3, 4, 4, -3)), ((-5, -1, 5, -1), (-4, 2, 4, 2)), ((-1, -5, 4, 1), (-4, -3, 3, 4)), ((-1, -5, -1, 5), (2, -4, 2, 4))):
            c = Canvas(12, 12).disc(6, 6, 5.5, red)
            for x0, y0, x1, y1 in lines:
                for (x, y) in Canvas(12, 12).line(x0 + 6, y0 + 6, x1 + 6, y1 + 6, dark).px:
                    if (x, y) in c.px:
                        c.dot(x, y, dark)
            c.dot(4, 2, light)
            looks.append(c.svg(-6, FLOOR_Y - 12))
        # the ball lies at the cat's nose, and is off a moment before the cat is
        spots = [x + (26 if to > x else -26) for x, to in zip(xs, xs[1:] + xs[:1])]
        move, spin = [(0, f"transform:translate({spots[0]}px,0);animation-timing-function:step-end")], [(0, "opacity:0")]
        for i, (a, b) in enumerate(legs):
            here, there = spots[i], spots[(i + 1) % len(spots)]
            go, stop = 100 * (a - .75) / total, 100 * min(b + .12, total) / total
            move += [(go, f"transform:translate({here}px,0);animation-timing-function:steps({max(1, abs(there - here))})"), (stop, f"transform:translate({there}px,0);animation-timing-function:step-end")]
            spin += [(go, "opacity:1"), (stop, "opacity:0")]
        move.append((100, move[-1][1].split(";")[0])), spin.append((100, "opacity:0"))
        move, spin = _last_wins(move), _last_wins(spin)
        ball = (f'<g class="{self.m.add("ballx", move, total)}" transform="translate({spots[0]} 0)">{looks[0]}'
                f'<g class="{self.m.add("ballspin", spin, total, "step-end")}" opacity="0">{self.m.cycle("ball", looks, [.07] * 4)}</g></g>')
        return runner + ball

    def box(self) -> str:
        """Up and down in a cardboard box."""
        x, top, w, h = 168, 128, 38, 19
        side, lite, dark, deep = (self.toned(c) for c in ("#cf9a62", "#e6b680", "#a87443", "#6d4526"))
        behind, front = Canvas(W, H), Canvas(W, H)
        behind.rect(x + 1, top - 3, w - 2, 4, deep).rect(x + 3, top - 5, w - 6, 2, dark)
        front.rect(x, top, w, h, side).rect(x, top, w, 1, lite).rect(x, top + h - 1, w, 1, dark).rect(x + w - 2, top, 2, h, dark)
        for j in range(5):  # the flaps, folded out
            front.rect(x - 6 + j, top + 1 + j, 3, 1, lite), front.rect(x + w + 3 - j, top + 1 + j, 3, 1, dark)
        for dx, dy, pw, ph in ((16, 10, 5, 4), (14, 7, 2, 2), (17, 6, 3, 2), (21, 7, 2, 2)):  # a paw on the side
            front.rect(x + dx, top + dy, pw, ph, dark)
        t, low, frames = 0.0, 0, [(0, "transform:translate(0,2px)")]
        for down in (26, 12, 2, 12, 26, 3, 9, 2):
            t += self.rnd.uniform(1.0, 2.0) if down not in (2, 3) else self.rnd.uniform(.5, .8)
            frames.append((t, f"transform:translate(0,{down}px)"))
        total = t + self.rnd.uniform(3, 4)
        rules = [(100 * s / total, css + ";animation-timing-function:step-end") for s, css in frames]
        glide = []
        for (p, css), (q, _) in zip(rules, rules[1:] + [(100, "")]):  # each move takes a quarter of a second
            glide += [(p, css), (max(p + .01, q - 25 / total), css.replace("step-end", "steps(4)"))]
        glide.append((100, rules[-1][1]))
        cx, cy = x + w // 2 - 14, top - 23
        cls = self.m.add("boxcat", glide, total)
        # a face and a bubble while it is up for long, at the end of the loop
        mood = self.rnd.choice(("love", "star", "song", "oh"))
        cheer = self.m.add("boxmood", [(0, "opacity:0"), (100 * (t + .4) / total, "opacity:1"), (100 * (total - .4) / total, "opacity:0"), (100, "opacity:0")], total, "step-end")
        head = self.sprite(cat.SIT[:26], cx, cy) + f'<g class="{cheer}" opacity="0">{self.face(mood, cx, cy)}</g>'
        return (f'<clipPath id="inbox"><rect x="{x}" y="60" width="{w - 2}" height="{top - 60}"/></clipPath><path fill="#101425" opacity=".2" d="M{x - 3} {top + h}h{w + 6}v2h-{w + 6}z"/>'
                f'{behind.svg()}<g clip-path="url(#inbox)"><g class="{cls}" transform="translate(0 2)">{head}</g></g>{front.svg()}<g class="{cheer}" opacity="0">{self.bubble(mood, cx + 17, cy - 1)}</g>{self.puff("box", 187, 122)}')

    # ---- at the computer ----------------------------------------------------
    def work(self) -> str:
        """In the chair, seen from behind: the head over the backrest, the paws on the keys."""
        x, y, back = 108, 71, 93
        keys = Canvas(W, H).rect(100, 89, 46, 3, self.toned("#39404f")).rect(100, 89, 46, 1, self.toned("#6a7490"))
        for i in range(101, 145, 3):
            keys.rect(i, 90, 2, 1, self.toned("#aab4cc"))
        head = self.sprite(cat.BACK[:back - y], x, y)
        nod = self.m.add("nod", [(0, "transform:none"), (22, "transform:translate(0,1px)"), (27, "transform:none"), (58, "transform:translate(0,1px)"), (61, "transform:none"),
                                 (64, "transform:translate(0,1px)"), (67, "transform:none"), (100, "transform:none")], 3.7, "step-end")
        out = [keys.svg(), f'<clipPath id="chairtop"><rect x="90" y="50" width="70" height="{back - 50}"/></clipPath><g clip-path="url(#chairtop)"><g class="{nod}">{head}</g></g>']
        paw = ["..OO..", ".OWWO.", "OWWWWO", "OSWWSO", ".OOOO."]
        for i, (px, dur, name) in enumerate(((103, .46, "left"), (135, .38, "right"))):
            # bursts of typing, with a pause to think
            taps = [(0, "transform:none")]
            for k in range(7):
                taps += [(k * 9 + 3 * i, "transform:translate(0,-2px)"), (k * 9 + 4 + 3 * i, f"transform:translate({(k * 5 + i) % 3}px,0)")]
            cls = self.m.add(f"{name}paw", _last_wins(taps + [(100, "transform:none")]), 7 * dur + .9, "step-end")
            out.append(f'<g class="{cls}">{self.sprite(paw, px, 87)}</g>')
        tails = [self.sprite(rows, 138, 103) for rows in cat.TAILS]
        out.append(self.m.cycle("worktail", tails, [1.6, .3, .5, .3], [0, 1, 2, 1]))
        out.append(self.moods(self.some("idea bug what song dots hmpf star fish love oh", 6), 139, 88, "workmood", every=9, left=True))
        out.append(self.puff("work", 122, 84))
        return "".join(out)


def _last_wins(frames: list[tuple[float, str]]) -> list[tuple[float, str]]:
    """In order of time, one frame for each moment."""
    return sorted({round(max(0.0, min(100.0, p)), 3): css for p, css in frames}.items())

