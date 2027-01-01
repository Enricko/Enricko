"""The living pixel room at the top of the README.

A corner of a house with a view: the window shows the sky over a city, the
monitor scrolls the latest public commits, the lights on the server cabinet
are the last 20 weeks of contributions, and there is a book for every
language.

A README picture cannot know what time it is while someone looks. So the room
kept on the `room` branch shows when it was drawn, and the one that
server/live_room.py draws for each visitor is given the time, from which the
clock, the calendar and the light of the day (see daylight.py) run on.
"""

from __future__ import annotations

import calendar
import datetime as dt
import math
import random

from . import cat
from .canvas import Canvas, Motion, document, hexc, mix, mul
from .daylight import LAND, SOFT, TONE, Day, sky
from .font import BODY, MINI, plain, width, wrap

W, H = 320, 152
FLOOR = 118

LANGUAGES = {  # color, two letters for the spine
    "Dart": ("#22b8ae", "DA"), "Python": ("#4b8bc4", "PY"), "JavaScript": ("#e8c93d", "JS"),
    "TypeScript": ("#3f82d6", "TS"), "Rust": ("#d98a5b", "RS"), "Go": ("#35b9dc", "GO"),
    "PHP": ("#7a83c4", "PH"), "C++": ("#e0608d", "C+"), "C#": ("#4fa653", "CS"),
    "C": ("#8b95a5", "C"), "Shell": ("#8fd45e", "SH"), "Swift": ("#f0673f", "SW"),
    "Kotlin": ("#a675f0", "KT"), "Java": ("#c07a35", "JA"), "Ruby": ("#c0392f", "RB"),
    "Lua": ("#4a58c9", "LU"), "Vue": ("#46b883", "VU"),
}
HEAT = ["#1d2630", "#1f5a38", "#2b8a4e", "#3fc070", "#7df5a5"]
GREEN, GLINT = "#4ade80", "#9ff5bf"

FUR = {"W": "#faf6f1", "S": "#c9c8de", "O": "#464860", "D": "#5a5f74", "d": "#7d8399", "T": "#74738f",
       "P": "#eba9a6", "L": "#2c2a3e", "E": "#ffb347", "K": "#2a2233", "N": "#3a2a3c"}

# How much the weather takes from the light in the room by day.
GREY = {"cloudy": 0.93, "fog": 0.92, "rain": 0.84, "storm": 0.72, "snow": 0.95}
HAZE = {"clear": 0.0, "partly": 0.08, "cloudy": 0.25, "fog": 0.72, "rain": 0.42, "storm": 0.35, "snow": 0.4}

# the glass of the window
GX, GY, GW, GH = 210, 13, 100, 66


def pixel_disc(cx: float, cy: float, r: float) -> str:
    """A filled circle on the grid, as one path."""
    d = []
    for y in range(int(cy - r), int(cy + r) + 1):
        half = math.sqrt(max(0.0, r * r - (y + 0.5 - cy) ** 2))
        x0, x1 = round(cx - half), round(cx + half)
        if x1 > x0:
            d.append(f"M{x0} {y}h{x1 - x0}v1h-{x1 - x0}z")
    return "".join(d)


def glow(cx: float, cy: float, radii: list[int], color: str, strength: float) -> str:
    return "".join(f'<path fill="{color}" opacity="{strength:g}" d="{pixel_disc(cx, cy, r)}"/>' for r in radii)


# ------------------------------------------------------------------ window ---
def cloud(c: Canvas, x: int, y: int, size: int, top: str, base: str) -> None:
    lumps = {0: [(0, 3, 14), (3, 1, 7), (8, 2, 4)], 1: [(0, 4, 24), (4, 2, 14), (8, 0, 7), (15, 1, 4)],
             2: [(0, 5, 36), (4, 3, 28), (9, 1, 12), (22, 2, 8), (12, 0, 6)]}[size]
    bottom = lumps[0][1] + 2
    for dx, dy, w in lumps:
        c.rect(x + dx, y + dy, w, bottom - dy, top)
    c.rect(x + 2, y + bottom - 1, lumps[0][2] - 3, 1, base)


def moon(c: Canvas, cx: int, cy: int, r: int, phase: float) -> None:
    """The moon as it is that night. phase: 0 new, 0.5 full, 1 new again."""
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if (x * x + y * y) > (r + 0.3) ** 2:
                continue
            half = math.sqrt(max(0.0, (r + 0.3) ** 2 - y * y))
            edge = math.cos(2 * math.pi * phase) * half
            lit = x > edge if phase < 0.5 else x < -edge
            c.dot(cx + x, cy + y, "#f6efcf" if lit else "#2a3761")
    for x, y in ((-1, -2), (2, 1), (-2, 2)):
        if c.px.get((cx + x, cy + y)) == "#f6efcf":
            c.dot(cx + x, cy + y, "#ddd3ab")


def palm(x: int, y: int, h: int, trunk: str, leaf: str, sway: int) -> Canvas:
    c = Canvas(W, H)
    for j in range(h):
        c.dot(x + (1 if j > h // 2 else 0), y - j, trunk)
    tx, ty = x + 1 + sway, y - h
    for dx, dy in ((1, -1), (2, -2), (3, -2), (4, -1), (5, 0), (-1, -1), (-2, -2), (-3, -2), (-4, -1), (-5, 0),
                   (1, 0), (2, 0), (3, 1), (3, 2), (-1, 0), (-2, 0), (-3, 1), (-3, 2), (0, -1), (0, -2), (1, -3), (0, 0)):
        c.dot(tx + dx, ty + dy, leaf)
    return c


def landscape(kind: str, view: str, day: Day) -> tuple[Canvas, list[Canvas]]:
    """What stands outside: a volcano and roofs, or a row of towers. Then the
    windows with a light on, in three groups that keep different hours."""
    c, lit = Canvas(W, H), [Canvas(W, H) for _ in range(3)]
    haze = HAZE[kind]

    def far(color: str, depth: float) -> str:
        return day.hue(lambda look: mix(mul(color, LAND[look]), sky(kind, look)[3], min(0.94, depth + haze * (0.55 + depth))))

    bottom = GY + GH
    rnd = random.Random(7)
    if view == "volcano":
        peak, slope, dark = GX + 37, far("#7d94b5", 0.22), far("#64799c", 0.22)
        for x in range(GX, GX + GW):
            d = abs(x + 0.5 - peak)
            top = 31 * math.exp(-max(0, d - 2.5) / 23) + 6
            y = round(bottom - 12 - top)
            c.rect(x, y, 1, bottom - y, slope if x < peak + 1 else dark)
        for dx, dy, n in ((-3, 8, 7), (-7, 15, 9), (4, 10, 8), (9, 19, 9), (1, 4, 5)):
            base = bottom - 12 - 37
            for j in range(n):  # gullies down the cone
                x = peak + dx + (j // 3) * (1 if dx > 0 else -1)
                if c.px.get((x, base + dy + j)):
                    c.dot(x, base + dy + j, dark if dx <= 0 else far("#556a8d", 0.22))
    else:
        for i in range(11):
            w, h = rnd.randint(8, 13), rnd.randint(20, 42)
            x = GX - 3 + i * 10
            c.rect(x, bottom - h, w, h, far("#7f93ad" if i % 2 else "#6f83a0", 0.3))
    hill = far("#5f9a72", 0.1)
    for x in range(GX, GX + GW):
        h = 13 + 2.4 * math.sin(x / 9.0) + 1.6 * math.sin(x / 4.1 + 1)
        c.rect(x, round(bottom - h), 1, round(h) + 1, hill)
    # roofs with a steep middle and a flat skirt, and trees in front
    for x, y, w, color in ((213, 9, 17, "#c46a4a"), (233, 7, 14, "#a95a42"), (276, 8, 18, "#b9603f"), (297, 10, 16, "#c9744f")):
        y = bottom - y
        roof, shade = far(color, 0), far(mix(color, "#3a2430", 0.35), 0)
        c.rect(x + 2, y, w - 4, 11, far("#e9dcc0", 0))
        for j in range(3):
            c.rect(x + 1 - j // 2 + 1 - 1, y - 1 - j, w - 2 + (j // 2) * 0 - (j * 2) + 2, 1, roof)
        for j in range(4):
            c.rect(x + 5 + j, y - 4 - j, max(2, w - 10 - 2 * j), 1, roof)
        c.rect(x + w // 2, y - 7, w // 2 - 4, 3, shade) if w > 15 else None
        for wx in range(x + 4, x + w - 4, 5):
            c.rect(wx, y + 3, 2, 3, far("#6b5a55", 0))
            lit[(x + wx) % 3].rect(wx, y + 3, 2, 3, "#ffd27a")
    bush = far("#3f7d57", 0)
    for x in range(GX, GX + GW):
        h = 4 + 2 * math.sin(x / 3.3) + 1.5 * math.sin(x / 7.7 + 2)
        c.rect(x, round(bottom - h), 1, 8, bush)
    return c, lit


def view_out(w: dict, view: str, m: Motion, rnd: random.Random, day: Day) -> str:
    """Everything behind the glass, in the order it stands."""
    kind = w["kind"]
    out = []
    air = Canvas(W, H)
    bands = [day.hue(lambda look, i=i: sky(kind, look)[i]) for i in range(4)]
    hs = [18, 14, 13, GH - 45]
    y = GY
    for i, h in enumerate(hs):
        air.rect(GX, y, GW, h, bands[i])
        y += h
        if i < 3:  # a dithered row softens the step
            for x in range(GX, GX + GW, 2):
                air.dot(x, y - 1, bands[i + 1])
                air.dot(x + 1, y - 3, bands[i + 1])
    out.append(air.svg())

    if kind in ("clear", "partly"):
        night = []
        for g in range(3):
            stars = Canvas(W, H)
            for _ in range(12 if kind == "clear" else 6):
                sx, sy = rnd.randrange(GX + 2, GX + GW - 2), rnd.randrange(GY + 9, GY + 42)
                stars.dot(sx, sy, "#fff6d8" if g else "#9fb4e8")
                if g == 1 and rnd.random() < 0.4:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        stars.dot(sx + dx, sy + dy, "#5f74b0")
            cls = m.add(f"star{g}", [(0, "opacity:1"), (45, "opacity:1"), (50, "opacity:.25"), (62, "opacity:1"), (100, "opacity:1")],
                        [5.3, 4.1, 6.7][g], "step-end", -g * 1.3)
            night.append(f'<g class="{cls}">{stars.svg()}</g>')
        if kind == "clear":
            shot = Canvas(W, H).line(GX + 8, GY + 10, GX + 15, GY + 13, "#dfe9ff")
            shot.dot(GX + 15, GY + 13, "#ffffff")
            cls = m.add("shoot", [(0, "opacity:0;transform:translate(0,0)"), (92, "opacity:0;transform:translate(0,0)"),
                                  (92.1, "opacity:1;transform:translate(0,0)"), (95, "opacity:1;transform:translate(34px,15px)"),
                                  (95.1, "opacity:0;transform:translate(34px,15px)"), (100, "opacity:0;transform:translate(34px,15px)")], 17)
            night.append(f'<g class="{cls}" opacity="0">{shot.svg()}</g>')
        out.append(f'<g {day.fade(1, .45, 0, 0, 0, 0, 0, .3)}>{"".join(night)}</g>')

        # The moon and the sun come up on the right and go down on the flank of
        # the mountain, where they can be seen to the last. Both are drawn
        # around (0, 0) and carried.
        def arc(low: int, high: int, end: int):
            return lambda t: (GX + 90 - round(33 * t), GY + round((low + (end - low) * t) - ((low + (end - low) * t) - high) * math.sin(math.pi * t) ** 0.8))

        orb = Canvas(W, H)
        moon(orb, 20, 20, 6, w.get("moon", 0.5))
        out.append(f'<g {day.only(day.fall + .4, day.rise - .2)}><g {day.path(day.fall + .4, day.rise - .2, arc(50, 20, 38))}>'
                   f'{glow(0.5, 0.5, [9, 12], "#c9d6ff", 0.1)}{orb.svg(-20, -20)}</g></g>')
        core = day.hue(lambda look: ("#ffe9a8", "#ffe2a0", "#ffe9b0", "#fff3b8", "#fff3b0", "#ffefaa", "#ffd98a", "#ffb870")[look])
        rim = day.hue(lambda look: ("#ffcf70", "#ffb070", "#ffcf70", "#ffdc5c", "#ffd84d", "#ffd050", "#ffae58", "#f07a50")[look])
        sun = Canvas(W, H).disc(20, 20, 7, rim).disc(20, 20, 5.4, core)
        shine = Canvas(W, H).disc(20, 20, 11, rim)
        cls = m.add("sun", [(0, "opacity:.16"), (50, "opacity:.3"), (100, "opacity:.16")], 6, "ease-in-out")
        out.append(f'<g {day.only(day.rise - .3, day.fall + .3)}><g {day.path(day.rise - .3, day.fall + .3, arc(54, 19, 39))}>'
                   f'<g class="{cls}" opacity=".22">{shine.svg(-20, -20)}</g><g opacity=".12">{Canvas(W, H).disc(20, 20, 15, rim).svg(-20, -20)}</g>{sun.svg(-20, -20)}</g></g>')

    # clouds: two layers that drift past and come round again
    def light(look: int) -> tuple[str, str]:
        above, over = sky(kind, look)[:2]
        if kind == "storm":
            return mix(above, "#000000", 0.12), mix(above, "#000000", 0.35)
        if kind not in ("clear", "partly"):
            return mix(over, "#ffffff", 0.28 if look else 0.10), mix(above, "#000000", 0.10)
        return (("#4a5a86", "#3a4870"), ("#c08ba4", "#7f6796"), ("#ffdcc8", "#d8a4a8"), ("#ffffff", "#dde6ea"), ("#ffffff", "#dbe7ef"),
                ("#fff2dc", "#e2cdb8"), ("#ffd9b8", "#d99a8e"), ("#d8788c", "#8a4a7c"))[look]

    fluff = [day.hue(lambda look, i=i: light(look)[i]) for i in (0, 1)]
    amount = {"clear": 1, "partly": 3, "cloudy": 6, "fog": 3, "rain": 6, "storm": 7, "snow": 5}[kind]
    for layer in range(2):
        n = (amount + 1 - layer) // 2
        if not n:
            continue
        c = Canvas(3 * W, H)
        for i in range(n):
            size = 0 if kind == "clear" else rnd.choice([0, 1, 1, 2] if kind == "partly" else [1, 2, 2])
            cloud(c, GX + (i * 140) // n + rnd.randrange(12), GY + 9 + rnd.randrange(4, 20) + layer * 3, size, *fluff)
        body = c.svg()
        cls = m.add(f"cloud{layer}", [(0, "transform:translate(0,0)"), (100, "transform:translate(-140px,0)")],
                    70 if layer else 105, "steps(140)", -20 * layer)
        out.append(f'<g class="{cls}">{body}<g transform="translate(140 0)">{body}</g></g>')

    land, lit = landscape(kind, view, day)
    if view == "volcano" and kind in ("clear", "partly", "cloudy"):
        smoke = day.hue(lambda look: mix(sky(kind, look)[1], "#ffffff" if look else "#8fa2d0", 0.45))
        frames = []
        for f in range(4):
            c = Canvas(W, H)
            px, py = GX + 36, GY + 15
            for i, (dx, dy, w2, h2) in enumerate(((0, 0, 3, 2), (2, -3, 5, 3), (6, -6, 7, 3), (12, -8, 8, 2))):
                c.rect(px + dx + (f + i) % 4 // 2 + f // 2, py + dy - (f + i) % 2, w2 - (i == 3 and f == 3) * 3, h2, smoke)
            frames.append(c.svg())
        out.append('<g opacity=".8">' + m.cycle("smoke", frames, [0.9] * 4) + "</g>")
    out.append(land.svg())
    # lamps go on around sunset; most are out by midnight, one house stays up
    for c, start, end in zip(lit, (day.fall - .15, day.fall + .2, day.fall + .5), (23.4, day.rise - .1, 22.6)):
        out.append(f'<g {day.only(start, end)}>{c.svg()}</g>')
    trunk, leaf = (day.hue(lambda look, color=color: mix(mul(mul(color, LAND[look]), (.92, .9, .95)), sky(kind, look)[3], HAZE[kind] * 0.5)) for color in ("#7a5a48", "#3c8a55"))
    windy = kind in ("rain", "storm")
    out.append(m.cycle("palm", [palm(GX + 57, GY + GH, 24, trunk, leaf, s).svg() + palm(GX + 65, GY + GH, 17, trunk, leaf, s).svg()
                                for s in (0, 1)], [0.5, 0.45] if windy else [2.6, 1.7]))
    if kind in ("clear", "partly"):
        birds = []
        ink = day.hue(lambda look: mix(sky(kind, look)[0], "#26304a", 0.75))
        for wing in (0, 1):
            c = Canvas(W, H)
            for bx, by in ((14, 0), (8, -4), (6, 3), (0, -8)):
                for dx, dy in (((-1, -1), (0, 0), (1, -1)) if wing else ((-1, 1), (0, 0), (1, 1))):
                    c.dot(GX + 6 + bx + dx, GY + 22 + by + dy, ink)
            birds.append(c.svg())
        cls = m.add("birds", [(0, "transform:translate(-30px,6px)"), (55, "transform:translate(115px,-4px)"), (100, "transform:translate(115px,-4px)")], 26)
        out.append(f'<g {day.only(day.rise - .2, day.fall + .3)}><g class="{cls}">{m.cycle("wing", birds, [0.28, 0.28])}</g></g>')
    if kind == "fog":
        mist = day.hue(lambda look: mix(sky(kind, look)[3], "#ffffff", 0.35 if look else 0.08))
        for layer in range(2):
            c = Canvas(3 * W, H)
            for i in range(7):
                c.rrect(GX + i * 40 + rnd.randrange(14), GY + 26 + layer * 5 + (i % 3) * 9, rnd.randrange(24, 40), 4, mist, 1)
            body = c.svg()
            cls = m.add(f"fog{layer}", [(0, "transform:translate(0,0)"), (100, "transform:translate(-140px,0)")], 60 + layer * 24, "steps(140)")
            out.append(f'<g class="{cls}" opacity=".6">{body}</g>')
    out.append(falling(kind, m, rnd, day))
    return "".join(out)


def falling(kind: str, m: Motion, rnd: random.Random, day: Day) -> str:
    """Rain, snow and lightning."""
    out = []
    if kind in ("rain", "storm"):
        color = day.hue(lambda look: ("#7f9cc8", "#a8b0d0", "#d8cfd8", "#d5e2ec", "#d5e6f2", "#dcdcdc", "#d8cfd8", "#b0a4c8")[look])
        drop = day.hue(lambda look: "#e8f4fb" if look else "#a9c0e6")
        for layer, (n, length, dur, alpha) in enumerate(((26, 5, 0.75, 0.75), (22, 3, 1.05, 0.45))):
            n = n + 12 if kind == "storm" else n
            d = []
            for _ in range(n):
                x, y = rnd.randrange(GX - 4, GX + GW + 14), GY + rnd.randrange(GH)
                for j in range(length):
                    d.append((x - (j // 2), y + j))
            c = Canvas(W + 20, H * 3)
            for x, y in d:
                for k in (0, GH):
                    c.dot(x, y + k, color)
            cls = m.add(f"rain{layer}", [(0, f"transform:translate(6px,-{GH}px)"), (100, "transform:translate(0,0)")], dur)
            out.append(f'<g class="{cls}" opacity="{alpha}">{c.svg()}</g>')
        for i, (x, y) in enumerate(((GX + 17, GY + 16), (GX + 43, GY + 22), (GX + 71, GY + 14), (GX + 91, GY + 28))):
            bead = Canvas(W, H).rect(x, y, 1, 3, drop)
            run = [(0, "transform:translate(0,0);opacity:0"), (20, "transform:translate(0,0);opacity:.9"), (55, "transform:translate(0,3px);opacity:.9"),
                   (80, "transform:translate(0,30px);opacity:.9"), (81, "transform:translate(0,30px);opacity:0"), (100, "transform:translate(0,30px);opacity:0")]
            cls = m.add(f"bead{i}", run, 5.5 + i * 1.3, "linear", -i * 2.1)
            out.append(f'<g class="{cls}">{bead.svg()}</g>')
    if kind == "storm":
        bolt = Canvas(W, H)
        path = [(GX + 60, GY + 14), (GX + 55, GY + 24), (GX + 60, GY + 25), (GX + 53, GY + 38), (GX + 57, GY + 39), (GX + 51, GY + 50)]
        for a, b in zip(path, path[1:]):
            bolt.line(*a, *b, "#fff7c9")
            bolt.line(a[0] + 1, a[1], b[0] + 1, b[1], "#ffe27a")
        cls = m.add("bolt", [(0, "opacity:0"), (61, "opacity:1"), (62.5, "opacity:0"), (64, "opacity:1"), (66, "opacity:0"), (100, "opacity:0")], 8, "step-end")
        out.append(f'<g class="{cls}" opacity="0"><rect x="{GX}" y="{GY}" width="{GW}" height="{GH}" fill="#dfe8ff" opacity=".45"/>{bolt.svg()}</g>')
    if kind == "snow":
        flake = day.hue(lambda look: "#ffffff" if look else "#c9d5f0")
        for layer, (n, size, dur) in enumerate(((16, 2, 7.0), (26, 1, 10.0))):
            c = Canvas(W + 20, H * 3)
            for _ in range(n):
                x, y = rnd.randrange(GX, GX + GW + 8), GY + rnd.randrange(GH)
                for k in (0, GH):
                    c.rect(x, y + k, size, size, flake)
            cls = m.add(f"snow{layer}", [(0, f"transform:translate(0,-{GH}px)"), (25, f"transform:translate(-4px,-{GH * 3 // 4}px)"),
                                         (50, f"transform:translate(0,-{GH // 2}px)"), (75, f"transform:translate(-4px,-{GH // 4}px)"), (100, "transform:translate(0,0)")], dur)
            out.append(f'<g class="{cls}">{c.svg()}</g>')
    return "".join(out)


def window_frame(kind: str) -> Canvas:
    c = Canvas(W, H)
    wood, lite, dark = "#e9dcc3", "#f7eedb", "#bda98b"
    x, y, w, h = GX - 4, GY - 4, GW + 8, GH + 8
    c.rect(x, y, w, h, wood).frame(x, y, w, h, dark)
    c.rect(x + 1, y + 1, w - 2, 1, lite).rect(x + 1, y + 1, 1, h - 2, lite)
    c.frame(GX - 1, GY - 1, GW + 2, GH + 2, dark)
    c.rect(GX, GY, GW, GH, None)
    mid = GX + GW // 2
    c.rect(mid - 1, GY, 3, GH, wood).rect(mid + 1, GY, 1, GH, dark).rect(mid - 1, GY, 1, GH, lite)
    # rolled bamboo blind
    for j in range(8):
        c.rect(GX, GY + j, GW, 1, ["#d9b36c", "#c79c54"][j % 2])
    c.rect(GX, GY + 8, GW, 2, "#a87c3e").rect(GX, GY + 7, GW, 1, "#e8c98a")
    for sx in (GX + 14, GX + GW - 15):
        c.rect(sx, GY, 1, 10, "#7d5a2c")
    c.rect(GX + 14, GY + 10, 1, 9, "#e9dcc3").rect(GX + 13, GY + 19, 3, 3, "#c0674a")
    # sill
    c.rect(x - 3, y + h, w + 6, 2, lite).rect(x - 3, y + h + 2, w + 6, 2, dark)
    if kind == "snow":
        for i in range(GX, GX + GW):
            c.rect(i, GY + GH - 1 - (i % 7 in (2, 3, 4)) - (i % 13 in (5, 6)), 1, 3, "#ffffff")
        c.rect(mid - 1, GY + GH - 3, 3, 3, wood)
    return c


# -------------------------------------------------------------------- room ---
def shell() -> Canvas:
    """Wall, wainscot and the patterned tile floor."""
    c = Canvas(W, H)
    c.rect(0, 0, W, FLOOR, "#5f9f93")
    for x in range(0, W, 16):
        c.rect(x, 0, 8, 84, "#599689")
    c.rect(0, 0, W, 2, "#477e74")
    c.rect(0, 84, W, FLOOR - 84, "#3f756f")
    c.rect(0, 84, W, 2, "#e4d3b0").rect(0, 86, W, 1, "#33625d")
    for x in range(4, W, 26):
        c.frame(x, 90, 20, 21, "#376862")
        c.rect(x + 1, 110, 19, 1, "#4b857e").rect(x + 19, 91, 1, 20, "#4b857e")
    c.rect(0, 114, W, 4, "#e4d3b0").rect(0, 117, W, 1, "#a8956f")
    horizon, depth, across = 58, 640, 3.3
    for y in range(FLOOR, H):
        d = y - horizon
        for x in range(W):
            u, v = (x + 0.5 - 160) / d * across + 0.5, depth / d
            iu, iv = math.floor(u), math.floor(v)
            fu, fv = abs(u - iu - 0.5), abs(v - iv - 0.5)
            color = "#c97f5e" if (iu + iv) % 2 else "#c07352"
            if fu + fv < 0.17:
                color = "#f0dcb4"
            elif fu + fv < 0.31:
                color = "#4c8079"
            elif fu + fv > 0.83:
                color = "#e7cfa3"
            elif max(fu, fv) > 0.465:
                color = "#a9603f"
            c.dot(x, y, color)
    c.rect(0, FLOOR, W, 1, "#8f5038")
    return c


def shelf(c: Canvas, e: Canvas, books: list[tuple[str, int]]) -> None:
    """Left wall: a book for every language, and the clock."""
    x0, x1, y = 5, 68, 45
    c.rect(x0, y, x1 - x0, 3, "#c98f58").rect(x0, y, x1 - x0, 1, "#e0aa72").rect(x0, y + 3, x1 - x0, 1, "#7d4d2c")
    for bx in (x0 + 7, x1 - 10):
        c.rect(bx, y + 4, 3, 1, "#8d5930").rect(bx, y + 5, 2, 2, "#8d5930").rect(bx, y + 7, 1, 1, "#8d5930")
    x = x0 + 1
    most = max([n for _, n in books] or [1])
    for lang, n in books[:10]:
        color, tag = LANGUAGES.get(lang, ("#9aa3b2", lang[:2].upper()))
        h = 16 + round(9 * math.sqrt(n / most))
        top = y - h
        c.rect(x, top, 5, h, color).rect(x + 5, top, 1, h, mix(color, "#1a1c2b", 0.45))
        c.rect(x, top, 5, 1, mix(color, "#ffffff", 0.4))
        c.rect(x, top + 2, 5, 1, mix(color, "#1a1c2b", 0.25)).rect(x, y - 2, 5, 1, mix(color, "#1a1c2b", 0.25))
        ink = "#fffaf0" if sum(int(color[i:i + 2], 16) * k for i, k in ((1, .3), (3, .59), (5, .11))) < 160 else "#2a2230"
        for j, ch in enumerate(tag):
            c.text(x + 1, y - 14 + j * 6, ch if ch in MINI else "?", ink, MINI)
        x += 6
    if x < x1 - 6:  # a leaning book when there is room
        for j in range(15):
            c.rect(x + 1 + j // 4, y - 1 - j, 4, 1, "#b0584d" if j not in (3, 11) else "#e4d3b0")

    # clock
    qx, qy = 37, 60
    c.rrect(qx, qy, 29, 15, "#2c2a33", 1).rect(qx + 1, qy + 14, 27, 1, "#17161c").rect(qx + 2, qy, 25, 1, "#4a4754")
    e.rect(qx + 2, qy + 2, 25, 9, "#1a0f10")


def month(today: dt.date) -> Canvas:
    """The wall calendar: the month as a page of days, Sundays in red and a red
    square on today. Days that are over are pale."""
    c = Canvas(W, H)
    x, y, w, h = 6, 55, 28, 28
    c.rect(x, y, w, h, "#f6efe0").rect(x, y, w, 8, "#c8453c").rect(x, y + h - 1, w, 1, "#cbbf9f")
    c.rect(x + w, y + 1, 1, h - 1, "#2f5a55")
    for ring in (x + 6, x + w - 8):
        c.rect(ring, y - 1, 2, 2, "#d9d3c5")
    c.ctext(x + w / 2, y + 2, f"{today.day} {today:%b}".upper(), "#fff6ea", MINI)
    for row, week in enumerate(calendar.Calendar(6).monthdayscalendar(today.year, today.month)):
        for col, number in enumerate(week):
            if number:
                color = ("#eac6ba" if col == 0 else "#d8cfbd") if number < today.day else "#d0625a" if col == 0 else "#6f6a72"
                c.rect(x + 4 + 3 * col, y + 10 + 3 * row, 2, 2, color)
            if number == today.day:
                here = x + 4 + 3 * col, y + 10 + 3 * row
    c.rect(here[0] - 1, here[1] - 1, 4, 4, "#c8453c").rect(*here, 2, 2, "#fff6ea")
    return c


CLOCK = "<!--clock-->"  # where draw() leaves room for live_clock()


def live_clock(now) -> str:
    """Digits that go on from `now` for as long as someone looks.

    Each one is a strip of all its values behind a window one digit high. CSS
    moves it a step at a time, and a negative delay puts it where it should be
    at this moment. The line below the digits fills up once a minute.
    """
    # a moment late, as a start right on a minute is rounded down by some browsers
    t = now.hour * 3600 + now.minute * 60 + now.second + now.microsecond / 1e6 + .1
    css, out = [f".lcd,.sec,.blink{{animation:0s step-end -{t:.1f}s infinite}}.day,.date{{animation-delay:-{t:.1f}s}}"], []
    for name, x, values, each in (("lcd-h", 42, [f"{h:02d}" for h in range(24)], 3600), ("lcd-t", 54, "012345", 600), ("lcd-u", 58, "0123456789", 60)):
        n = len(values)
        strip = Canvas(7, 6 * n)
        for i, value in enumerate(values):
            strip.text(0, 6 * i, value, "#ffb454", MINI)
        css.append(f".{name}{{animation-name:{name};animation-duration:{n * each}s;animation-timing-function:steps({n})}}"
                   f"@keyframes {name}{{from{{transform:none}}to{{transform:translateY(-{6 * n}px)}}}}")
        # the attribute is for viewers without CSS animation
        out.append(f'<g class="lcd {name}" transform="translate(0 -{6 * (int(t) // each % n)})">{strip.svg(x, 64)}</g>')
    css.append(".sec{animation-name:sec;animation-duration:60s;animation-timing-function:steps(25)}@keyframes sec{from{transform:translateX(-25px)}to{transform:none}}"
               ".blink{animation-name:blink;animation-duration:2s}@keyframes blink{0%{opacity:1}50%,to{opacity:.15}}")
    return (f'<style>{"".join(css)}</style><clipPath id="lcd"><path d="M42 64h19v5h-19z"/></clipPath><clipPath id="sec"><path d="M39 70h25v1h-25z"/></clipPath>'
            f'<g clip-path="url(#lcd)">{"".join(out)}</g><g clip-path="url(#sec)"><path class="sec" fill="#b06f2c" d="M39 70h25v1h-25z" transform="translate(-{25 - int(t % 60 / 2.4)} 0)"/></g>'
            f'<path class="blink" fill="#ffb454" d="M51 65h1v1h-1zM51 67h1v1h-1z"/>')


def still_clock(m: Motion, now) -> str:
    """The time of the drawing. The digits stand still, and so does the light."""
    c = Canvas(W, H)
    hh, mm = f"{now.hour:02d}", f"{now.minute:02d}"
    c.text(42, 64, hh, "#ffb454", MINI)
    c.text(54, 64, mm, "#ffb454", MINI)
    colon = Canvas(W, H)
    colon.dot(51, 65, "#ffb454")
    colon.dot(51, 67, "#ffb454")
    cls = m.add("colon", [(0, "opacity:1"), (50, "opacity:.15"), (100, "opacity:.15")], 2, "step-end")
    t = now.hour * 3600 + now.minute * 60
    return f'<style>.day,.date{{animation-delay:-{t}s;animation-play-state:paused}}</style>{c.svg()}<g class="{cls}">{colon.svg()}</g>'


def leaf(c: Canvas, x: float, y: float, angle: float, length: int, fat: float, color: str) -> None:
    """One leaf with a lighter rib, drawn out from its stalk."""
    dx, dy = math.cos(angle), math.sin(angle)
    rib, shade = mix(color, "#f2ffd8", 0.35), mix(color, "#0d2a2a", 0.28)
    for step in range(length * 3):
        t = step / (length * 3)
        px, py = x + dx * length * t, y + dy * length * t + 5 * t * t
        half = fat * math.sin(math.pi * min(1, 0.12 + t * 0.92)) ** 0.8
        for k in range(-round(half * 2), round(half * 2) + 1):
            qx, qy = px - dy * k / 2, py + dx * k / 2
            c.dot(round(qx), round(qy), shade if k > half * 0.5 else color)
    for step in range(length * 2):
        t = step / (length * 2)
        c.dot(round(x + dx * length * t), round(y + dy * length * t + 5 * t * t), rib)


def plant() -> tuple[Canvas, Canvas, Canvas]:
    """The big plant on the left; one leaf is loose and moves."""
    still, a, b = Canvas(W, H), Canvas(W, H), Canvas(W, H)
    for px, py, ang, n, fat, color in ((22, 104, -2.55, 21, 4.0, "#3d8a57"), (24, 104, -0.75, 22, 4.2, "#378152"),
                                       (22, 100, -2.05, 20, 3.8, "#4a9a62"), (25, 100, -1.15, 23, 4.0, "#4fa468")):
        leaf(still, px, py, ang, n, fat, color)
    for c, ang in ((a, -1.62), (b, -1.54)):
        leaf(c, 23, 102, ang, 27, 4.4, "#5fb576")
    # white pot with a blue-green band
    still.rect(12, 106, 23, 4, "#f4ecdc").rect(12, 106, 23, 1, "#fffaf0").rect(12, 109, 23, 1, "#cdbf9f")
    for j in range(17):
        k = j // 5
        still.rect(13 + k, 110 + j, 21 - 2 * k, 1, "#f4ecdc").rect(30 - k, 110 + j, 4, 1, "#d8cbb0")
    for x in range(15, 32, 4):
        still.dot(x, 114, "#3f756f"), still.rect(x - 1, 115, 3, 1, "#3f756f"), still.dot(x, 116, "#3f756f")
    still.rect(14, 118, 19, 1, "#c0674a")
    return still, a, b


def desk(c: Canvas) -> None:
    top, lite, mid, dark = "#d9a066", "#edbb83", "#b87c45", "#7d4d2c"
    c.rect(62, 91, 144, 4, top).rect(62, 91, 144, 1, lite).rect(62, 95, 144, 1, dark)
    c.rect(66, 96, 4, 25, mid).rect(69, 96, 1, 25, dark)
    c.rect(166, 96, 36, 25, mid).rect(201, 96, 1, 25, dark).rect(166, 96, 36, 1, dark)
    for y in (98, 106, 114):
        c.rect(168, y, 32, 7 if y < 114 else 6, top).rect(168, y, 32, 1, lite)
        c.rect(181, y + 3, 6, 1, dark)
    c.rect(70, 97, 96, 3, dark)
    # monitor stand, keyboard, mouse
    c.rect(124, 84, 16, 5, "#3b4152").rect(124, 84, 3, 5, "#555d73").rect(114, 89, 36, 2, "#4a5166").rect(114, 89, 36, 1, "#666f88")
    c.rect(98, 89, 12, 2, "#e6dcc6")  # notebook
    c.rect(98, 88, 11, 1, "#c0674a")


def monitor(c: Canvas, e: Canvas) -> None:
    c.rrect(74, 22, 116, 62, "#2b303d", 1)
    c.rect(75, 22, 114, 1, "#4c556b").rect(74, 23, 1, 60, "#3d4558").rect(75, 83, 114, 1, "#1a1d26")
    e.rect(77, 25, 110, 56, "#0b1220")
    e.rect(77, 74, 110, 7, "#16233a").rect(77, 74, 110, 1, "#22365a")
    e.rect(79, 76, 4, 4, GREEN).rect(80, 77, 2, 2, "#0b1220")
    for i, color in enumerate(("#35b9dc", "#e8c93d", "#e0608d", "#a675f0")):
        e.rect(86 + i * 6, 76, 4, 4, color)
    e.rect(86, 80, 4, 1, GREEN)
    e.rect(177, 77, 1, 3, "#7f93b8").rect(179, 76, 1, 4, "#7f93b8").rect(181, 75, 1, 5, "#7f93b8").rect(184, 76, 2, 4, "#7f93b8")
    e.rect(188, 82, 1, 1, GREEN)


def commit_log(commits: list[dict], m: Motion, rnd: random.Random) -> str:
    """The scrolling log: one commit at a time slides up and waits to be read."""
    sx, sy, sw, sh = 77, 25, 110, 49
    inner = sw - 13
    strip = Canvas(W, 4000)
    stops, y = [], 0

    def prompt(y: int, text: str) -> None:
        x = strip.text(sx + 3, y, "$", GREEN)
        strip.text(x + 2, y, text, "#e7edf7")

    stops.append(0)
    prompt(2, "git log --all")
    y = 13
    blocks = []
    for item in commits:
        lines = wrap(plain(item["message"]), inner, 4)
        blocks.append((item, lines))
    for i, (item, lines) in enumerate(blocks):
        h = 9 + 9 * len(lines) + 3
        color = LANGUAGES.get(item.get("language") or "", ("#9fb0cc", ""))[0]
        strip.rect(sx + 4, y - 1, 1, h + 1, "#2c4168")
        strip.rect(sx + 3, y + 2, 3, 3, color).dot(sx + 4, y + 3, "#0b1220")
        name = plain(item["repo"])
        date = item["date"]
        while width(name) > inner - width(date) - 6:
            name = name[:-1]
        strip.text(sx + 10, y, name, mix(color, "#ffffff", 0.25))
        strip.rtext(sx + sw - 3, y, date, "#6d82a8")
        for j, line in enumerate(lines):
            strip.text(sx + 10, y + 9 + 9 * j, line, "#dbe6f7" if i % 2 == 0 else "#c5d3ea")
        if i:
            stops.append(y - 3)
        y += h
    end = y + 1
    # the first screen once more, so the loop has no jump
    head = Canvas(W, 4000)
    for (px, py), color in strip.px.items():
        if py < sh + 4:
            head.dot(px, py + end, color)
    strip.paste(head)
    stops.append(end)

    hold, slide = 3.8, 0.6
    total = (hold + slide) * (len(stops) - 1)
    frames, t = [], 0.0
    for a, b in zip(stops, stops[1:]):
        frames.append((100 * t / total, f"transform:translate(0,-{a}px);animation-timing-function:step-end"))
        t += hold
        frames.append((100 * t / total, f"transform:translate(0,-{a}px);animation-timing-function:steps({min(b - a, 24)})"))
        t += slide
    frames.append((100, f"transform:translate(0,-{stops[-1]}px)"))
    cls = m.add("log", frames, total)
    return (f'<clipPath id="screen"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}"/></clipPath>'
            f'<g clip-path="url(#screen)"><g transform="translate(0 {sy})"><g class="{cls}">{strip.svg()}</g></g></g>')


def neon(name: str, m: Motion, day: Day) -> tuple[Canvas, str]:
    """The name as a green tube sign, with a tired transformer."""
    text = plain(name).upper()
    scale = 2 if width(text) * 2 <= 104 else 1
    w = width(text) * scale
    x, y = 132 - w // 2, 4 if scale == 2 else 7
    board = Canvas(W, H)
    board.rrect(x - 5, y - 3, w + 10, 7 * scale + 6, "#26313a", 1)
    board.rect(x - 4, y - 3, w + 8, 1, "#40505c")
    for cx in (x + 6, x + w - 7):
        board.rect(cx, 0, 1, max(0, y - 3), "#d9d3c5")
    tube = Canvas(W, H)
    tube.text(x, y, text, GREEN, BODY, scale)
    if scale == 2:
        for (px, py) in list(tube.px):
            if (px, py - 1) not in tube.px:
                tube.dot(px, py, GLINT)
    halo = ""
    for grow, a in ((5, 0.16), (13, 0.08), (22, 0.05)):
        halo += (f'<path fill="{GREEN}" opacity="{a}" d="M{x - grow + 3} {y - grow}h{w + 2 * grow - 6}v3h3v{7 * scale + 2 * grow - 6}h-3v3h-{w + 2 * grow - 6}v-3h-3v-{7 * scale + 2 * grow - 6}h3z"/>')
    halo = f'<g {day.fade(1, .75, .15, 0, 0, 0, .25, .8)}>{halo}</g>'
    cls = m.add("neon", [(0, "opacity:1"), (71, "opacity:.35"), (71.6, "opacity:1"), (72.4, "opacity:.5"), (73, "opacity:1"),
                         (88, "opacity:.7"), (88.5, "opacity:1"), (100, "opacity:1")], 11, "step-end")
    return board, f'<g class="{cls}">{halo}{tube.svg()}</g>'


def lamp(c: Canvas) -> tuple[Canvas, Canvas]:
    """The stand goes on c. Returns the shade with the light off and on."""
    c.rect(194, 89, 11, 2, "#3b4152").rect(194, 89, 11, 1, "#5a6379")
    c.rect(200, 74, 1, 15, "#5a6379").rect(201, 74, 1, 15, "#3b4152")
    c.line(200, 74, 196, 68, "#5a6379")
    shade = "#e0705a"
    off, on = Canvas(W, H), Canvas(W, H)
    for target, side, edge, rim in ((off, shade, "#f0937c", "#a94a3a"), (on, mix(shade, "#ffd9a0", 0.35), "#ffc9a0", "#fff2c2")):
        for j in range(6):
            target.rect(195 - j, 63 + j, 5 + 2 * j - (j > 3), 1, side)
        target.rect(195, 63, 1, 5, edge).rect(191, 69, 12, 1, rim)
    return off, on


def mug(c: Canvas) -> None:
    x = 65
    c.rect(x, 83, 8, 8, "#f4ecdc").rect(x + 6, 83, 2, 8, "#d3c6aa").rect(x, 83, 8, 1, "#6b4023")
    c.rect(x - 2, 85, 2, 1, "#f4ecdc").rect(x - 3, 86, 1, 2, "#f4ecdc").rect(x - 2, 88, 2, 1, "#f4ecdc")
    for dx, dy in ((2, 86), (3, 87), (2, 88)):
        c.dot(x + dx, dy, "#2f8f58")


def steam(m: Motion, color: str) -> str:
    frames = []
    for f in range(4):
        c = Canvas(W, H)
        for j in range(10):
            k = (j + f) % 4
            if (j + f) % 7 != 6:
                c.dot(67 + (k in (1, 2)), 81 - j, color)
            if (j + f) % 6 != 5 and j < 8:
                c.dot(70 - (k in (0, 1)), 80 - j, color)
        frames.append(c.svg())
    return '<g opacity=".6">' + m.cycle("steam", frames, [0.4] * 4) + "</g>"


def cabinet(c: Canvas, e: Canvas) -> None:
    """The home server: an old laptop on a cabinet whose front is all lights."""
    x, y = 236, 93
    c.rect(x, y, 66, 28, "#474d60").rect(x, y, 66, 2, "#6a728a").rect(x + 65, y + 2, 1, 26, "#2f3342")
    c.rect(x, y + 27, 66, 1, "#2a2d3a").rect(x + 2, y + 28, 5, 2, "#2a2d3a").rect(x + 59, y + 28, 5, 2, "#2a2d3a")
    e.rect(x + 2, y + 3, 62, 23, "#0b0f16")
    # the laptop, shut
    c.rect(x + 4, 89, 56, 4, "#2b2f3c").rect(x + 4, 89, 56, 1, "#4a5166").rect(x + 4, 92, 56, 1, "#1b1e27")
    e.rect(x + 5, 91, 54, 1, "#0b0f16")
    # cable down the back
    c.rect(x + 66, 100, 2, 1, "#2a2d3a").rect(x + 68, 100, 1, 21, "#2a2d3a").rect(x + 68, 121, 14, 1, "#2a2d3a")


def lights(days: list[int], m: Motion, rnd: random.Random) -> str:
    """The last 20 weeks of contributions, a column a week, newest right."""
    x0, y0, weeks = 239, 97, 20
    levels = days[-(weeks * 7):]
    still = Canvas(W, H)
    twinkle = [Canvas(W, H) for _ in range(3)]
    for i, level in enumerate(levels):
        x, y = x0 + (i // 7) * 3, y0 + (i % 7) * 3
        still.rect(x, y, 2, 2, HEAT[level])
        if level and rnd.random() < 0.16:
            twinkle[rnd.randrange(3)].rect(x, y, 2, 2, HEAT[max(0, level - 2)])
    out = [still.svg()]
    for g, c in enumerate(twinkle):
        if c.px:
            cls = m.add(f"led{g}", [(0, "opacity:0"), (40, "opacity:1"), (47, "opacity:0"), (70, "opacity:1"), (82, "opacity:0"), (100, "opacity:0")],
                        [2.3, 3.1, 4.7][g], "step-end", -g * 0.8)
            out.append(f'<g class="{cls}" opacity="0">{c.svg()}</g>')
    sweep = Canvas(W, H)
    for j in range(7):
        sweep.rect(x0, y0 + 3 * j, 2, 2, "#ffffff")
    cls = m.add("sweep", [(0, "transform:translate(0,0);opacity:.28"), (40, f"transform:translate({weeks * 3}px,0);opacity:.28"),
                          (40.1, "transform:translate(0,0);opacity:0"), (100, "transform:translate(0,0);opacity:0")], 7, f"steps({weeks})")
    out.append(f'<clipPath id="leds"><rect x="{x0}" y="{y0 - 1}" width="{weeks * 3}" height="22"/></clipPath>'
               f'<g clip-path="url(#leds)"><g class="{cls}" opacity="0">{sweep.svg()}</g></g>')
    # the laptop's keyboard light, leaking out of the gap
    hues = ["#ff5f6d", "#ff9d5c", "#ffe066", "#4ade80", "#38d6e8", "#5b8cff", "#b57bff", "#ff6fc8", "#ff5f6d"]
    strip = Canvas(W * 2, H)
    for i in range(54 * 2 + 1):
        t = (i % 54) / 54 * 8
        strip.dot(241 + i, 91, mix(hues[int(t)], hues[int(t) + 1], round((t - int(t)) * 3) / 3))
    cls = m.add("rgb", [(0, "transform:translate(0,0)"), (100, "transform:translate(-54px,0)")], 9, "steps(54)")
    out.append(f'<clipPath id="gap"><rect x="241" y="91" width="54" height="1"/></clipPath><g clip-path="url(#gap)"><g class="{cls}">{strip.svg()}</g></g>')
    return "".join(out)


def parcels(c: Canvas) -> None:
    for x, y, w, h in ((209, 105, 23, 16), (212, 94, 17, 11)):
        c.rect(x, y, w, h, "#cf9a62").rect(x, y, w, 1, "#e6b680").rect(x + w - 2, y, 2, h, "#a87443").rect(x, y + h - 1, w, 1, "#96633a")
        c.rect(x + w // 2 - 2, y, 3, h, "#e9d3a4").rect(x + w // 2 - 2, y + h - 1, 3, 1, "#c4a872")
    c.rect(212, 110, 6, 5, "#f6efe0").rect(213, 111, 4, 1, "#7d6b57").rect(213, 113, 3, 1, "#7d6b57")


def chair(c: Canvas) -> None:
    seat, lite, dark, trim = "#38485e", "#4c607b", "#253244", "#2fae69"
    c.rrect(104, 93, 36, 25, seat, 2).rect(106, 93, 32, 1, lite).rect(104, 95, 1, 21, lite)
    c.rect(108, 96, 2, 20, trim).rect(134, 96, 2, 20, trim).rect(112, 99, 20, 1, dark).rect(112, 105, 20, 1, dark).rect(112, 111, 20, 1, dark)
    c.rect(99, 108, 4, 2, dark).rect(141, 108, 4, 2, dark).rect(100, 110, 2, 9, dark).rect(142, 110, 2, 9, dark)
    c.rrect(101, 118, 42, 5, seat, 1).rect(102, 118, 40, 1, lite).rect(102, 122, 40, 1, dark)
    c.rect(120, 123, 4, 7, "#8c95a8").rect(123, 123, 1, 7, "#5d6679")
    c.rect(106, 131, 32, 2, "#2c3342").rect(110, 130, 24, 1, "#4a5268").rect(120, 129, 4, 6, "#2c3342")
    for x in (105, 120, 135):
        c.rect(x, 133 + (x == 120) * 2, 4, 3, "#191c25")


def kitty(m: Motion, day: Day) -> str:
    """Asleep on the warm laptop from late evening to sunrise, sitting up by day."""
    # white fur catches whatever light there is, so it is toned more gently
    colors = {k: day.hue(lambda look, v=v: mul(v, SOFT[look])) for k, v in FUR.items()}
    colors["E"] = FUR["E"]
    bed, wake = day.fall + 1.6, day.rise + .1
    return f'<g {day.only(bed, wake)}>{asleep(colors, m)}</g><g {day.only(wake, bed)}>{awake(colors, m)}</g>'


def asleep(colors: dict[str, str], m: Motion) -> str:
    x, base = 250, 89
    lift = [cat.SLEEP, cat.breathing(cat.SLEEP)]
    frames = []
    for rows in lift:
        c = Canvas(W, H)
        c.sprite(x - 8, base - len(rows), rows, colors)
        frames.append(c.svg())
    out = m.cycle("breath", frames, [2.0, 1.5])
    for i, (zx, zy, scale) in enumerate(((x - 6, 66, 1), (x - 13, 58, 1), (x - 21, 47, 1))):
        c = Canvas(W, H)
        rows = [["###", ".#.", "###"], ["####", "..#.", ".#..", "####"], ["#####", "...#.", "..#..", ".#...", "#####"]][i]
        c.sprite(zx, zy, rows, {"#": "#dfe6ff"})
        a, b = 12 + i * 22, 12 + i * 22 + 34
        cls = m.add(f"zz{i}", [(0, "opacity:0;transform:translate(0,2px)"), (a, "opacity:0;transform:translate(0,2px)"), (a + 6, "opacity:.95;transform:translate(0,0)"),
                               (b, "opacity:.8;transform:translate(0,-2px)"), (b + 5, "opacity:0;transform:translate(0,-3px)"), (100, "opacity:0;transform:translate(0,-3px)")], 5.5)
        out += f'<g class="{cls}"{"" if i == 1 else " opacity=" + chr(34) + "0.8" + chr(34)}>{c.svg()}</g>'
    return out


def awake(colors: dict[str, str], m: Motion) -> str:
    x, base = 244, 89
    tails = []
    for rows in cat.TAILS:
        c = Canvas(W, H)
        c.sprite(x + 23, base - len(rows), rows, colors)
        tails.append(c.svg())
    out = m.cycle("tail", tails, [1.1, 0.35, 0.7, 0.35], [0, 1, 2, 1])
    body = Canvas(W, H)
    body.sprite(x, base - len(cat.SIT), cat.SIT, colors)
    out += body.svg()

    def part_of(rows: dict[int, str]) -> str:
        c = Canvas(W, H)
        for j, row in rows.items():
            for i, ch in enumerate(row):  # cover the open eyes or the upright ear
                old = cat.SIT[j][i]
                if ch != old and ch in colors:
                    c.dot(x + i, base - len(cat.SIT) + j, colors[ch])
        return c.svg()

    cls = m.add("blink", [(0, "opacity:0"), (46, "opacity:1"), (49, "opacity:0"), (93, "opacity:1"), (96, "opacity:0"), (100, "opacity:0")], 6.5, "step-end")
    return out + f'<g class="{cls}" opacity="0">{part_of(cat.SIT_BLINK)}</g>'


def draw(data: dict) -> str:
    w = data["weather"]
    kind, now = w["kind"], data["now"]
    rnd = random.Random(now.strftime("%Y-%m-%d"))
    m = Motion()
    day = Day(w["rise"], w["set"], now.hour + now.minute / 60)

    gloomy = kind in ("rain", "storm", "fog")  # the lamp stays on
    lamp_time = "" if gloomy else " " + day.only(day.fall - .6, day.rise + .5)
    e = Canvas(W, H)  # things that shine keep their color

    frame = window_frame(kind)
    room = Canvas(W, H)
    shelf(room, e, data["books"])
    monitor(room, e)
    desk(room)
    cabinet(room, e)
    parcels(room)
    lamp_off, lamp_on = lamp(room)
    board, sign = neon(data["name"], m, day)
    room.paste(board)
    room.paste(lamp_off)
    page = month(now.date()).svg()
    if data.get("live"):  # the next page comes up at midnight, when someone is still looking
        page = (f'<g class="date">{page}</g><g class="date next" opacity="0">{month(now.date() + dt.timedelta(1)).svg()}</g>'
                '<style>.date{animation:date 172800s step-end infinite}.next{animation-name:next}@keyframes date{50%,to{opacity:0}}@keyframes next{0%{opacity:0}50%,to{opacity:1}}</style>')
    front = Canvas(W, H)
    mug(front)
    chair(front)
    still, leaf_a, leaf_b = plant()

    out = [f'<clipPath id="glass"><rect x="{GX}" y="{GY}" width="{GW}" height="{GH}"/></clipPath>', shell().svg()]
    if kind in ("clear", "partly"):
        # a patch of sun on the floor, leaning away from the window
        beam = day.hue(lambda look: ("#ffb15e", "#ffb15e", "#ffc27e", "#ffeab0", "#fff0b8", "#ffdc90", "#ffb15e", "#ff8a5e")[look])
        patch = Canvas(W, H)
        for j in range(24):
            patch.rect(200 - 2 * j, 122 + j, 42, 1, beam).rect(247 - 2 * j, 122 + j, 42, 1, beam)
        out.append(f'<g {day.fade(0, 0, .22, .3, .3, .32, .24, 0)}>{patch.svg()}</g>')
    out.append(f'<g {day.fade(.28, .24, .18, .16, .16, .17, .18, .24)}><path fill="#101425" d="M62 121h146v3h-146zM234 121h70v4h-70zM8 119h30v3h-30zM98 136h48v2h-48zM208 121h26v2h-26z"/></g>')
    out.append(f'<g clip-path="url(#glass)">{view_out(w, data.get("view", "volcano"), m, rnd, day)}</g>')
    out += [frame.svg(), still.svg(), m.cycle("leaf", [leaf_a.svg(), leaf_b.svg()], [2.4, 1.6]), room.svg(), page, front.svg()]

    # The light in the room: one sheet of color over all that is painted so far,
    # except what is seen through the glass. Multiplied, it dims and tints.
    dim = GREY.get(kind, 1)  # clouds take from the daylight only
    light = Canvas(W, H).rect(0, 0, W, H, day.hue(lambda look: hexc(255 * v * (1 if look == 0 else dim) for v in TONE[look])))
    for x in range(GX, GX + GW):
        for y in range(GY, GY + GH):
            if (x, y) not in frame.px:
                light.dot(x, y, None)
    out.append(f'<g style="mix-blend-mode:multiply">{light.svg()}</g>')

    # and what shines by itself
    out.append(f'<g {day.fade(1, .6, 0, 0, 0, 0, 0, .6)}>{glow(132, 54, [104, 82, 66], "#5fa8ff", 0.05)}</g>')
    out.append(f'<g{lamp_time}><g {day.fade(1, .9, .6, .75, .75, .75, .7, .9)}>{glow(197, 72, [46, 34, 23], "#ffb45c", 0.09)}</g></g>')
    if kind == "storm":
        cls = m.add("flash", [(0, "opacity:0"), (61, "opacity:.2"), (62.5, "opacity:0"), (64, "opacity:.14"), (66, "opacity:0"), (100, "opacity:0")], 8, "step-end")
        out.append(f'<rect class="{cls}" width="{W}" height="{H}" fill="#cfe0ff" opacity="0"/>')
    cone = "".join(f"M{191 - j} {70 + j}h{12 + j}v1h-{12 + j}z" for j in range(20))
    out += [e.svg(), CLOCK if data.get("live") else still_clock(m, now), sign, commit_log(data["commits"], m, rnd), lights(data["days"], m, rnd)]
    out.append(f'<g{lamp_time}>{lamp_on.svg()}<path fill="#ffd98a" opacity=".17" d="{cone}"/><rect x="166" y="91" width="39" height="1" fill="#ffe3a3" opacity=".6"/></g>')
    out += [steam(m, day.hue(lambda look: "#ffffff" if look else "#b9c8e6")), kitty(m, day)]
    # rounded corners, cut on the grid
    corner = "M3 0H317V1H319V3H320V149H319V151H317V152H3V151H1V149H0V3H1V1H3Z"
    body = f'<style>{day.css()}</style><clipPath id="card"><path d="{corner}"/></clipPath><g clip-path="url(#card)">{"".join(out)}</g>'
    return document(W, H, body, m, data["title"])
