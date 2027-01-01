"""A pixel canvas that turns into a small, sharp, animated SVG.

Everything is drawn on a grid of whole pixels. Pixels of one color are merged
into rectangles and written as one path per color, so a drawing stays sharp at
any size and needs no picture files. Movement is plain CSS keyframes, which
GitHub leaves running in a README image (scripts, by contrast, do not run).
"""

from __future__ import annotations

from .font import BODY, width


def rgb(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def hexc(t) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in t)


def mix(a: str, b: str, t: float) -> str:
    """a moved t of the way to b."""
    return hexc(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))


def mul(a: str, m: tuple[float, float, float]) -> str:
    return hexc(x * k for x, k in zip(rgb(a), m))


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w, self.h = w, h
        self.px: dict[tuple[int, int], str] = {}

    # -- drawing ----------------------------------------------------------
    def dot(self, x: int, y: int, c: str | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None:
                self.px.pop((x, y), None)
            else:
                self.px[x, y] = c

    def rect(self, x: int, y: int, w: int, h: int, c: str | None) -> "Canvas":
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)
        return self

    def frame(self, x: int, y: int, w: int, h: int, c: str) -> "Canvas":
        self.rect(x, y, w, 1, c).rect(x, y + h - 1, w, 1, c)
        return self.rect(x, y, 1, h, c).rect(x + w - 1, y, 1, h, c)

    def rrect(self, x: int, y: int, w: int, h: int, c: str, r: int = 1) -> "Canvas":
        """A rectangle with r pixels stepped off each corner."""
        for j in range(h):
            k = max(0, r - j, r - (h - 1 - j))
            self.rect(x + k, y + j, w - 2 * k, 1, c)
        return self

    def disc(self, cx: float, cy: float, r: float, c: str) -> "Canvas":
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                    self.dot(x, y, c)
        return self

    def line(self, x0: int, y0: int, x1: int, y1: int, c: str) -> "Canvas":
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if (x0, y0) == (x1, y1):
                return self
            e2 = 2 * err
            if e2 >= dy:
                err, x0 = err + dy, x0 + sx
            if e2 <= dx:
                err, y0 = err + dx, y0 + sy

    def sprite(self, x: int, y: int, rows: list[str], colors: dict[str, str], flip: bool = False) -> "Canvas":
        for j, row in enumerate(rows):
            for i, ch in enumerate(reversed(row) if flip else row):
                if ch in colors:
                    self.dot(x + i, y + j, colors[ch])
        return self

    def text(self, x: int, y: int, s: str, c: str, font: dict = BODY, scale: int = 1, gap: int = 1) -> int:
        """Draw s with its top left at (x, y); returns the x after it."""
        for ch in s:
            glyph = font[ch]
            for j, row in enumerate(glyph):
                for i, bit in enumerate(row):
                    if bit == "#":
                        self.rect(x + i * scale, y + j * scale, scale, scale, c)
            x += (len(glyph[0]) + gap) * scale
        return x

    def rtext(self, x: int, y: int, s: str, c: str, font: dict = BODY, scale: int = 1) -> None:
        self.text(x - width(s, font) * scale, y, s, c, font, scale)

    def ctext(self, x: float, y: int, s: str, c: str, font: dict = BODY, scale: int = 1) -> None:
        self.text(round(x - width(s, font) * scale / 2), y, s, c, font, scale)

    # -- combining --------------------------------------------------------
    def paste(self, other: "Canvas", dx: int = 0, dy: int = 0) -> "Canvas":
        for (x, y), c in other.px.items():
            self.dot(x + dx, y + dy, c)
        return self

    def recolor(self, fn) -> "Canvas":
        cache: dict[str, str] = {}
        for k, c in self.px.items():
            if c not in cache:
                cache[c] = fn(c)
            self.px[k] = cache[c]
        return self

    # -- output -----------------------------------------------------------
    def rects(self) -> dict[str, list[tuple[int, int, int, int]]]:
        """Merge same-colored pixels into rectangles, taking the bigger of the
        wide-first and the tall-first one at each corner."""
        left = dict(self.px)
        out: dict[str, list] = {}
        for y, x in sorted((y, x) for x, y in left):
            c = left.get((x, y))
            if c is None:
                continue
            w = 1
            while left.get((x + w, y)) == c:
                w += 1
            h = 1
            while all(left.get((x + i, y + h)) == c for i in range(w)):
                h += 1
            h2 = 1
            while left.get((x, y + h2)) == c:
                h2 += 1
            w2 = 1
            while all(left.get((x + w2, y + j)) == c for j in range(h2)):
                w2 += 1
            if w2 * h2 > w * h:
                w, h = w2, h2
            for j in range(h):
                for i in range(w):
                    del left[x + i, y + j]
            out.setdefault(c, []).append((x, y, w, h))
        return out

    def svg(self, dx: int = 0, dy: int = 0) -> str:
        parts = []
        for c, rs in self.rects().items():
            d, px, py = [], None, None
            for x, y, w, h in rs:
                x, y = x + dx, y + dy
                # relative moves are shorter; after z the pen is back at the corner
                d.append(f"M{x} {y}" if px is None else f"m{x - px} {y - py}")
                d.append(f"h{w}v{h}h-{w}z")
                px, py = x, y
            color, _, moves = c.partition(" ")  # a color may bring the class that changes it during the day
            parts.append(f'<path fill="{color}"{f" class={chr(34)}day {moves}{chr(34)}" if moves else ""} d="{"".join(d).replace(" -", "-")}"/>')
        return "".join(parts)


class Motion:
    """Collects the CSS for one drawing. Every rule is `.name{animation:...}`."""

    def __init__(self) -> None:
        self.rules: list[str] = []
        self.names: set[str] = set()

    def add(self, name: str, frames: list[tuple[float, str]], dur: float,
            timing: str = "linear", delay: float = 0) -> str:
        """frames: (percent, declarations). Returns the class name to use."""
        if name in self.names:
            raise ValueError(f"animation {name} defined twice")
        self.names.add(name)
        body = "".join(f"{round(p, 3):g}%{{{css}}}" for p, css in frames)
        wait = f" {delay:g}s" if delay else ""
        self.rules.append(f".{name}{{animation:{name} {dur:g}s {timing}{wait} infinite}}@keyframes {name}{{{body}}}")
        return name

    def cycle(self, name: str, groups: list[str], times: list[float], order: list[int] | None = None) -> str:
        """Flip-book: groups[i] shows in the steps where order says i.

        times are the seconds each step of order lasts. The first group is the
        one that stays when a viewer has asked for reduced motion.
        """
        order = order or list(range(len(groups)))
        total = sum(times)
        out = []
        for g, body in enumerate(groups):
            frames, t, prev = [], 0.0, None
            for step, secs in zip(order, times):
                on = step == g
                if on != prev:
                    frames.append((100 * t / total, f"opacity:{int(on)}"))
                    prev = on
                t += secs
            frames.append((100, f"opacity:{int(prev)}"))
            cls = self.add(f"{name}{g}", frames, total, "step-end")
            out.append(f'<g class="{cls}"{"" if g == 0 else " opacity=" + chr(34) + "0" + chr(34)}>{body}</g>')
        return "".join(out)

    def css(self) -> str:
        return "".join(self.rules) + "@media (prefers-reduced-motion:reduce){:not(.lcd):not(.day){animation:none!important}}"


def document(w: int, h: int, body: str, motion: Motion | None, title: str) -> str:
    esc = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    css = motion.css() if motion and motion.rules else ""
    style = f"<style>{css}</style>" if css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges" role="img"><title>{esc}</title>{style}{body}</svg>\n'
    )
