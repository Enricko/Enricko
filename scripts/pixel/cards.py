"""The cards under the room, on the same pixel grid, in a dark and a light set."""

from __future__ import annotations

import datetime as dt
import random

from . import portrait
from . import trophies as cups
from .canvas import Canvas, Motion, document, mix
from .font import BODY, MINI, width, wrap
from .room import GREEN, LANGUAGES

W = 320
HALF = 158

THEMES = {
    "dark": {
        "card": "#14252b", "edge": "#2d5257", "lift": "#1d343b", "drop": "#0c171b", "ink": "#eef4ee",
        "soft": "#a9c4bd", "dim": "#7e9c96", "accent": "#4ade80", "chip": "#1d343b", "chip_edge": "#35595d",
        "star": "#ffc857", "sky": ["#0f1b3a", "#16264b", "#1e325c", "#28406d"], "tower": ["#33466f", "#2a3b61"],
        "lit": "#ffd27a", "unlit": "#22315a", "best": "#4ade80", "ground": "#0c171b",
    },
    "light": {
        "card": "#fbf4e4", "edge": "#cbb88f", "lift": "#fffdf6", "drop": "#dccba4", "ink": "#2b2833",
        "soft": "#5a5563", "dim": "#756e68", "accent": "#137a3d", "chip": "#f1e5c8", "chip_edge": "#d3bf93",
        "star": "#b26a00", "sky": ["#8ccbea", "#a6d8ef", "#c0e4f2", "#dbf0f4"], "tower": ["#5f86ad", "#517aa3"],
        "lit": "#fff1b8", "unlit": "#456a91", "best": "#16834a", "ground": "#4c8f63",
    },
}


def sheet(w: int, h: int, t: dict) -> Canvas:
    c = Canvas(w, h)
    c.rrect(0, 0, w, h, t["edge"], 2).rrect(1, 1, w - 2, h - 2, t["card"], 2)
    c.rect(3, 1, w - 6, 1, t["lift"]).rect(3, h - 3, w - 6, 2, t["drop"])
    return c


def chip(c: Canvas, x: int, y: int, label: str, t: dict, dot: str | None = None) -> int:
    """A tag; returns the x after it."""
    w = width(label) + 8 + (6 if dot else 0)
    c.rrect(x, y, w, 13, t["chip_edge"], 1).rrect(x + 1, y + 1, w - 2, 11, t["chip"], 1)
    if dot:
        c.rect(x + 4, y + 5, 3, 3, dot)
    c.text(x + 4 + (6 if dot else 0), y + 3, label, t["ink"])
    return x + w + 3


def star(c: Canvas, x: int, y: int, label: str, t: dict) -> int:
    x = c.text(x, y, "\u2605", t["star"])
    return c.text(x + 1, y, label, t["ink"])


def fits(s: str, w: int, scale: int = 1) -> str:
    if width(s) * scale > w:
        raise SystemExit(f"text too wide ({width(s) * scale} > {w}): {s!r}")
    return s


# -------------------------------------------------------------------- about ---
def streak(days: list[dict]) -> int:
    """Days in a row with a contribution, up to today, or to yesterday if today is still empty."""
    i = len(days) - 1
    if i >= 0 and not days[i]["count"]:
        i -= 1
    n = 0
    while i >= 0 and days[i]["count"]:
        n, i = n + 1, i - 1
    return n


def about(t: dict, cfg: dict, data: dict) -> str:
    h = 129
    c, m = sheet(W, h, t), Motion()
    # the profile picture, pixel for pixel, with a blink now and then
    left, top, size = portrait.HEAD
    colors = portrait.PALETTES[cfg.get("portrait", "color")]
    x0, y0 = 8, 8
    c.rrect(x0 - 1, y0 - 1, size + 2, size + 2, t["edge"], 1)
    c.sprite(x0, y0, [row[left:left + size] for row in portrait.ROWS[top:top + size]], colors)
    blink = Canvas(W, h)
    for row, col, pixels in portrait.BLINK:
        blink.sprite(x0 + col - left, y0 + row - top, [pixels], colors)
    cls = m.add("wink", [(0, "opacity:0"), (52, "opacity:1"), (55, "opacity:0"), (100, "opacity:0")], 5.5, "step-end")

    x = 90
    c.text(x, 16, fits(cfg["full_name"], W - x - 8, 2), t["ink"], BODY, 2)
    c.text(x, 40, fits(cfg["role"], W - x - 8), t["accent"])
    for j, line in enumerate(wrap(cfg["about"], W - x - 8, 2)):
        c.text(x, 56 + 10 * j, line, t["soft"])

    days = data["days"]
    total = sum(d["count"] for d in days)
    cells = [(f"{total:,}", "contributions"), (str(sum(1 for d in days if d["count"])), "active days"),
             (str(streak(days)), "days in a row"), (f"{data['repos'].get('RAST', {}).get('stars', 0):,}", "stars on RAST")]
    c.rect(8, 88, W - 16, 1, t["edge"])
    for i, (n, label) in enumerate(cells):
        x = 10 + i * 77
        if i:
            c.rect(x - 6, 94, 1, 25, t["edge"])
        c.text(x, 94, n, t["accent"] if i == 0 else t["ink"], BODY, 2)
        c.text(x, 112, fits(label, 69), t["dim"])
    title = (f"{cfg['full_name']}. {cfg['role']}. {cfg['about']} {total:,} contributions in the last year, "
             f"{cells[1][0]} active days, {cells[2][0]} days in a row, {cells[3][0]} stars on RAST.")
    return document(W, h, c.svg() + f'<g class="{cls}" opacity="0">{blink.svg()}</g>', m, title)


# ----------------------------------------------------------------- trophies ---
def trophies(t: dict, cfg: dict, data: dict) -> str:
    """Cups on a shelf, ranked from public numbers. See trophies.py for the scale."""
    h, shelf = 92, 45
    c, m = sheet(W, h, t), Motion()
    won = cups.cabinet(data["tally"])
    slot = (W - 10) / max(1, len(won))
    c.rect(4, shelf, W - 8, 4, "#c98f58").rect(4, shelf, W - 8, 1, "#e6b67e").rect(4, shelf + 3, W - 8, 1, "#7d4d2c")
    c.rect(4, shelf + 4, W - 8, 1, t["drop"])
    shine = [Canvas(W, h) for _ in range(3)]
    for i, cup in enumerate(won):
        mid = 5 + slot * (i + 0.5)
        x, y, letters = round(mid - 12), shelf - len(cups.CUP), cup["rank"]
        light, middle, dark, line = cups.METAL[letters[0]]
        metal = {"L": light, "H": middle, "M": dark, "O": line, "B": mix(line, "#000000", 0.25)}
        c.ctext(mid, 8, fits(cup["label"], int(slot) - 2), t["ink"])
        if letters[0] in "SA":  # laurels for the two best kinds
            c.sprite(x - 8, y + 2, cups.LAUREL, {"G": "#6fae55", "g": "#4f8a45"})
            c.sprite(x + 21, y + 2, cups.LAUREL, {"G": "#6fae55", "g": "#4f8a45"}, flip=True)
        c.sprite(x, y, cups.CUP, metal)
        if len(letters) > 1:  # AA has a small cup beside it, AAA one on each side
            c.sprite(x + 18, shelf - len(cups.SMALL), cups.SMALL, metal)
        if len(letters) > 2:
            c.sprite(x - 5, shelf - len(cups.SMALL), cups.SMALL, metal)
        # the plate with the letters
        if len(letters) == 1:
            c.rrect(x + 7, y + 1, 10, 11, line, 2).rrect(x + 8, y + 2, 8, 9, "#fffaf0", 1)
            c.ctext(x + 12, y + 3, letters, "#2b2833")
        else:
            w = width(letters, MINI) + 4
            left = x + 12 - w // 2
            c.rrect(left - 1, y + 2, w + 2, 9, line, 1).rect(left, y + 3, w, 7, "#fffaf0")
            c.text(left + 2, y + 4, letters, "#2b2833", MINI)
        if letters[0] == "S":
            for g, (dx, dy) in enumerate(((3, 2), (20, 8), (9, 15))):
                shine[(g + i) % 3].rect(x + dx - 1, y + dy, 3, 1, "#ffffff").rect(x + dx, y + dy - 1, 1, 3, "#ffffff")
        c.ctext(mid, shelf + 9, fits(cup["name"], int(slot) - 1), t["accent"])
        c.ctext(mid, shelf + 20, cup["shown"], t["ink"])
        x = round(mid - 20)  # how far it is to the next rank
        c.rect(x, shelf + 33, 40, 4, t["edge"]).rect(x, shelf + 33, max(1, round(40 * cup["next"])), 4, t["star"])
    out = c.svg()
    for g, s in enumerate(shine):
        cls = m.add(f"glint{g}", [(0, "opacity:0"), (30, "opacity:1"), (42, "opacity:0"), (100, "opacity:0")], [3.1, 4.3, 5.7][g], "step-end", -g * 1.4)
        out += f'<g class="{cls}" opacity="0">{s.svg()}</g>'
    title = "GitHub trophies from public activity: " + ", ".join(f"{cup['label']} {cup['rank']} ({cup['shown']})" for cup in won) + "."
    return document(W, h, out, m, title)


# ----------------------------------------------------------------- projects ---
def desktop_art(x: int, y: int, m: Motion) -> tuple[Canvas, str]:
    """A little web desktop: a window is picked up and moved, over and over."""
    c = Canvas(W, 120)
    c.rrect(x, y, 116, 74, "#2b303d", 1).rect(x + 1, y, 114, 1, "#4c556b")
    c.rect(x + 3, y + 3, 110, 68, "#27566a").rect(x + 3, y + 25, 110, 20, "#2f6a74").rect(x + 3, y + 45, 110, 19, "#3b8079")
    for i in range(3):
        c.rect(x + 7, y + 8 + i * 11, 6, 6, ["#ffc857", "#7fd9a4", "#8fb8ff"][i]).rect(x + 7, y + 8 + i * 11, 6, 1, "#ffffff")
    c.rect(x + 3, y + 64, 110, 7, "#14202c").rect(x + 5, y + 66, 4, 3, GREEN)
    for i, color in enumerate(("#35b9dc", "#e8c93d", "#e0608d")):
        c.rect(x + 13 + i * 6, y + 66, 4, 3, color)

    def window(c: Canvas, wx: int, wy: int, w: int, h: int, bar: str) -> None:
        c.rect(wx + 1, wy + 1, w, h, "#122028").rect(wx, wy, w, h, "#0f1722").rect(wx, wy, w, 5, bar)
        c.rect(wx + w - 4, wy + 2, 2, 1, "#ffffff")

    window(c, x + 20, y + 8, 44, 30, "#4b8bc4")
    for i in range(8):
        c.rect(x + 24 + (i % 4) * 10, y + 17 + (i // 4) * 10, 6, 5, "#ffc857" if i % 3 else "#e9dcc3")
        c.rect(x + 24 + (i % 4) * 10, y + 16 + (i // 4) * 10, 3, 1, "#ffc857" if i % 3 else "#e9dcc3")
    window(c, x + 70, y + 12, 38, 25, "#a675f0")
    for i, v in enumerate((3, 5, 4, 8, 6, 10, 9, 13, 11)):
        c.rect(x + 73 + i * 4 - (i == 9), y + 34 - v, 3, v, GREEN if i % 2 == 0 else "#2f8f58")
    move = Canvas(W, 120)
    window(move, x + 33, y + 32, 46, 26, "#2f8f58")
    for i, (w, color) in enumerate(((16, GREEN), (30, "#9fb0cc"), (22, "#9fb0cc"), (26, "#ffc857"))):
        move.rect(x + 36, y + 40 + i * 4, w, 2, color)
    move.rect(x + 39 + 26, y + 52, 2, 2, "#ffffff")
    hand = Canvas(W, 120)
    hx, hy = x + 56, y + 34
    arrow = ["K.....", "KK....", "KWK...", "KWWK..", "KWWWK.", "KWWWWK", "KWWKK.", "KWK...", "KK...."]
    hand.sprite(hx, hy, arrow, {"K": "#10131c", "W": "#ffffff"})
    drag = [(0, "transform:translate(0,0)"), (18, "transform:translate(0,0)"), (36, "transform:translate(26px,-7px)"),
            (60, "transform:translate(26px,-7px)"), (78, "transform:translate(0,0)"), (100, "transform:translate(0,0)")]
    a = m.add("drag", drag, 9, "steps(26)")
    b = m.add("hand", [(0, "transform:translate(0,0)"), (18, "transform:translate(0,0)"), (36, "transform:translate(26px,-7px)"),
                       (44, "transform:translate(34px,12px)"), (52, "transform:translate(34px,12px)"), (60, "transform:translate(26px,-7px)"),
                       (78, "transform:translate(0,0)"), (88, "transform:translate(-9px,10px)"), (100, "transform:translate(0,0)")], 9, "steps(26)")
    clip = f'<clipPath id="desk"><rect x="{x + 3}" y="{y + 3}" width="110" height="61"/></clipPath>'
    return c, f'{clip}<g clip-path="url(#desk)"><g class="{a}">{move.svg()}</g><g class="{b}">{hand.svg()}</g></g>'


def flagship(t: dict, cfg: dict, data: dict) -> str:
    h = 92
    c, m = sheet(W, h, t), Motion()
    p = cfg["projects"]["RAST"]
    repo = data["repos"].get("RAST", {})
    end = c.text(10, 10, "RAST", t["ink"], BODY, 3)
    star(c, end + 4, 24, f"{repo.get('stars', 0):,}", t)
    c.text(10, 37, fits(p["line"], 180), t["accent"])
    for j, line in enumerate(wrap(p["about"], 178, 2)):
        c.text(10, 49 + 9 * j, line, t["soft"])
    x = 10
    for tag in p["tags"]:
        x = chip(c, x, 72, tag, t, LANGUAGES.get(tag, (None,))[0])
    art, moving = desktop_art(195, 9, m)
    c.paste(art)
    title = f"RAST, {repo.get('stars', 0)} stars. {p['line']}. {p['about']}"
    return document(W, h, c.svg() + moving, m, title)


def remote_art(c: Canvas, m: Motion, x: int, y: int) -> str:
    """A phone steering the pointer on a PC."""
    c.rrect(x, y, 38, 25, "#2b303d", 1).rect(x + 2, y + 2, 34, 20, "#2f6a74").rect(x + 2, y + 2, 34, 6, "#27566a")
    c.rect(x + 15, y + 25, 8, 3, "#3b4152").rect(x + 11, y + 28, 16, 1, "#4a5166")
    c.rrect(x + 43, y + 9, 11, 20, "#2b303d", 1).rect(x + 45, y + 11, 7, 14, "#8fb8ff").rect(x + 47, y + 26, 3, 1, "#8c95a8")
    a, b = Canvas(W, 120), Canvas(W, 120)
    a.sprite(x + 9, y + 6, ["W...", "WW..", "WWW.", "WWWW", "WW..", "W..."], {"W": "#ffffff"})
    b.rect(x + 46, y + 14, 2, 2, "#2f5db8")
    k1 = m.add("point", [(0, "transform:translate(0,0)"), (30, "transform:translate(14px,8px)"), (50, "transform:translate(14px,8px)"),
                         (80, "transform:translate(4px,9px)"), (100, "transform:translate(0,0)")], 5, "steps(14)")
    k2 = m.add("thumb", [(0, "transform:translate(0,0)"), (30, "transform:translate(4px,6px)"), (50, "transform:translate(4px,6px)"),
                         (80, "transform:translate(1px,7px)"), (100, "transform:translate(0,0)")], 5, "steps(7)")
    return f'<g class="{k1}">{a.svg()}</g><g class="{k2}">{b.svg()}</g>'


def monitor_art(c: Canvas, m: Motion, x: int, y: int) -> str:
    """The server's pulse, running across a small screen."""
    c.rrect(x, y, 54, 29, "#2b303d", 1).rect(x + 2, y + 2, 50, 25, "#0b1220")
    for gx in range(x + 9, x + 52, 8):
        c.rect(gx, y + 2, 1, 25, "#14233a")
    c.rect(x + 2, y + 14, 50, 1, "#14233a")
    beat = [14] * 6 + [13, 12, 13, 14, 14, 17, 9, 4, 11, 20, 23, 17, 14, 14, 13, 12, 12, 13] + [14] * 1
    trace, prev = Canvas(W, 120), 14
    for k in range(4):
        for i, v in enumerate(beat):
            px = x + 2 + k * len(beat) + i
            for yy in range(min(prev, v), max(prev, v) + 1):
                trace.dot(px, y + yy, GREEN)
            prev = v
    n = len(beat)
    cls = m.add("pulse", [(0, "transform:translate(0,0)"), (100, f"transform:translate(-{n}px,0)")], 2.2, f"steps({n})")
    return (f'<clipPath id="scope"><rect x="{x + 2}" y="{y + 2}" width="50" height="25"/></clipPath>'
            f'<g clip-path="url(#scope)"><g class="{cls}">{trace.svg()}</g></g>')


def project(t: dict, cfg: dict, data: dict, name: str) -> str:
    h = 88
    c, m = sheet(HALF, h, t), Motion()
    p = cfg["projects"][name]
    repo = data["repos"].get(name, {})
    art = {"desktop-remote": remote_art, "lufria-monitor": monitor_art}[name]
    moving = art(c, m, 9, 9)
    lang = repo.get("language") or p["tags"][0]
    c.rtext(HALF - 9, 10, lang, t["soft"])
    c.rect(HALF - 9 - width(lang) - 6, 12, 3, 3, LANGUAGES.get(lang, ("#9aa3b2",))[0])
    if repo.get("stars", 0) >= 5:  # a handful says less than none
        s = str(repo["stars"])
        star(c, HALF - 9 - width(s) - 9, 22, s, t)
    c.text(9, 45, fits(name, HALF - 18, 1 if width(name) * 2 > HALF - 18 else 2), t["ink"], BODY, 1 if width(name) * 2 > HALF - 18 else 2)
    for j, line in enumerate(wrap(p["about"], HALF - 18, 3)):
        c.text(9, 63 + 9 * j, line, t["soft"])
    return document(HALF, h, c.svg() + moving, m, f"{name}. {p['about']}")


# ----------------------------------------------------------------- skyline ---
def skyline(t: dict, cfg: dict, data: dict) -> str:
    """A street of twelve buildings: the taller the month, the taller the house."""
    h = 108
    c, m = sheet(W, h, t), Motion()
    months: dict[str, int] = {}
    for d in data["days"]:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["count"]
    keys = sorted(months)[-12:]
    top = max(months[k] for k in keys) or 1
    x0, y0, w, hh = 6, 20, W - 12, 72
    for i, color in enumerate(t["sky"]):
        c.rect(x0, y0 + i * 18, w, 18, color)
    rnd = random.Random(4)
    if t is THEMES["dark"]:
        for _ in range(46):
            c.dot(rnd.randrange(x0, x0 + w), rnd.randrange(y0, y0 + 40), rnd.choice(["#dfe6ff", "#8496c8"]))
    else:
        for cx, cy, cw in ((26, 28, 26), (92, 36, 20), (150, 27, 30)):
            c.rect(cx, cy, cw, 3, "#ffffff").rect(cx + 4, cy - 2, cw - 12, 2, "#ffffff")
    c.text(9, 8, "My year on GitHub, a building a month", t["ink"])
    c.rtext(W - 9, 8, "contributions", t["dim"])
    ground = y0 + hh - 3
    c.rect(x0, ground, w, 3, t["ground"])
    lamps = [Canvas(W, h) for _ in range(3)]
    slot = 25.4
    for i, k in enumerate(keys):
        v = months[k]
        tall = 7 + round(43 * v / top)
        bx, bw = round(x0 + 3 + i * slot), 21
        by = ground - tall
        best = v == top
        wall = t["tower"][i % 2]
        c.rect(bx, by, bw, tall, wall).rect(bx + bw - 3, by, 3, tall, mix(wall, "#000000", 0.18))
        roof = t["best"] if best else mix(wall, "#ffffff", 0.18)
        c.rect(bx - 1, by - 1, bw + 2, 1, roof)
        if best:
            c.rect(bx + 9, by - 9, 1, 8, "#e9dcc3").rect(bx + 10, by - 9, 7, 4, t["best"])
        rows = max(1, (tall - 4) // 5)
        lit = round(rows * 3 * min(1, v / top * 0.55 + 0.4))
        cells = [(r, q) for r in range(rows) for q in range(3)]
        rnd.shuffle(cells)
        for n, (r, q) in enumerate(cells):
            wx, wy = bx + 3 + q * 5, by + 3 + r * 5
            if wy + 3 > ground:
                continue
            on = n < lit and v
            c.rect(wx, wy, 3, 3, t["lit"] if on else t["unlit"])
            if on and rnd.random() < 0.14:
                lamps[rnd.randrange(3)].rect(wx, wy, 3, 3, t["unlit"])
        label = f"{v:,}"
        ly = by - 9 if not best else by - 18
        c.ctext(bx + bw / 2, ly, label, "#ffffff" if t is THEMES["dark"] else "#1d2b44", MINI)
        c.ctext(bx + bw / 2, h - 14, dt.date(int(k[:4]), int(k[5:]), 1).strftime("%b"), t["accent"] if best else t["dim"])
    out = c.svg()
    for g, lc in enumerate(lamps):
        if lc.px:
            cls = m.add(f"lamp{g}", [(0, "opacity:0"), (50, "opacity:1"), (72, "opacity:0"), (100, "opacity:0")], [7, 9.5, 12][g], "step-end", -g * 2)
            out += f'<g class="{cls}" opacity="0">{lc.svg()}</g>'
    title = "GitHub contributions by month: " + ", ".join(f"{dt.date(int(k[:4]), int(k[5:]), 1):%B} {months[k]:,}" for k in keys) + "."
    return document(W, h, out, m, title)


# -------------------------------------------------------------------- stack ---
def stack(t: dict, cfg: dict, data: dict) -> str:
    rows = cfg["stack"]
    h = 14 + 17 * len(rows)
    c = sheet(W, h, t)
    for r, (label, items) in enumerate(rows.items()):
        y = 8 + r * 17
        c.text(10, y + 3, label, t["dim"])
        x = 62
        for item in items:
            x = chip(c, x, y, item, t, LANGUAGES.get(item, (None,))[0])
        if x - 3 > W - 8:
            raise SystemExit(f"stack row {label} is too wide: {x - 3}")
    return document(W, h, c.svg(), None, "Stack. " + ". ".join(f"{k}: {', '.join(v)}" for k, v in rows.items()) + ".")


CARDS = {
    "about": about,
    "trophies": trophies,
    "rast": flagship,
    "desktop-remote": lambda t, cfg, data: project(t, cfg, data, "desktop-remote"),
    "lufria-monitor": lambda t, cfg, data: project(t, cfg, data, "lufria-monitor"),
    "skyline": skyline,
    "stack": stack,
}


def draw(name: str, theme: str, cfg: dict, data: dict) -> str:
    return CARDS[name](THEMES[theme], cfg, data)
