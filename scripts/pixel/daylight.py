"""The light of a whole day, as CSS that runs for 24 hours.

A README picture is fetched once and may stay open for hours. So nothing here
is drawn for one moment: each color carries the values it has at eight looks,
from night over dawn and noon to dusk, and a `.day` animation of 86,400
seconds takes it from one to the next. Started with a negative delay of the
seconds since midnight, the whole room is at the right time of day, and stays
there.
"""

from __future__ import annotations

from .canvas import mix, mul

NIGHT, DAWN, SUNRISE, MORNING, DAY, AFTERNOON, SUNSET, DUSK = LOOKS = range(8)
WORDS = ("at night", "at dawn", "at sunrise", "in the morning", "by day", "in the late afternoon", "at sunset", "at dusk")

# How the room's own colors, the white fur and the land outside take the light.
TONE = ((.44, .47, .66), (.62, .57, .78), (1.0, .84, .78), (.99, .97, .92), (1, 1, 1), (1.0, .93, .82), (1.0, .80, .70), (.72, .57, .74))
SOFT = ((.76, .79, .95), (.86, .82, .95), (1.0, .91, .85), (.98, .96, .94), (.96, .96, .97), (1.0, .95, .88), (1.0, .88, .78), (.90, .80, .92))
LAND = ((.24, .29, .46), (.40, .36, .56), (.90, .70, .70), (.97, .95, .92), (1, 1, 1), (1.0, .88, .76), (.86, .62, .60), (.48, .34, .50))

SKY = {  # top to horizon: night, day, sunset
    "clear": (["#0c1433", "#121d45", "#1a2957", "#243767"], ["#5db4ea", "#7cc6f0", "#9dd7f4", "#c3e8f7"], ["#6a5f9e", "#b56f97", "#ee8d72", "#fbc274"]),
    "partly": (["#111936", "#182344", "#202e54", "#2a3a62"], ["#6fb6e2", "#8cc6e8", "#a9d5ee", "#c9e5f3"], ["#6f6799", "#ab7391", "#dd8a74", "#efb67c"]),
    "cloudy": (["#1b2238", "#222a42", "#29324c", "#313b56"], ["#9fb2c0", "#aebfca", "#bccad3", "#cbd6dc"], ["#7b7c94", "#92868f", "#ab938b", "#c1a28a"]),
    "fog": (["#2b3345", "#323b4d", "#3a4355", "#424c5d"], ["#c3cccf", "#cbd3d5", "#d3dadb", "#dbe0e0"], ["#a99fa5", "#b6a8a6", "#c3b2a8", "#cfbdab"]),
    "rain": (["#111a2b", "#172234", "#1e2a3e", "#263348"], ["#71879a", "#7f94a5", "#8fa2b0", "#9fb0bb"], ["#565f78", "#656a7f", "#777686", "#89838a"]),
    "storm": (["#0c1120", "#121829", "#192032", "#21293c"], ["#414b60", "#4e596e", "#5c687c", "#6c788a"], ["#363a52", "#44455b", "#545164", "#655e6b"]),
    "snow": (["#2a3450", "#333e5b", "#3d4966", "#485471"], ["#b3c1ce", "#bfccd7", "#ccd7df", "#dae2e8"], ["#9793ab", "#a9a0af", "#bbafb4", "#ccbfb9"]),
}
# The looks between those three: a clear sky of their own, and for the other
# skies a place between two of the three, with a little of the clear one in it.
BETWEEN = {
    DAWN: (["#1d2a5e", "#4a4a86", "#a06e98", "#f0a58c"], 0, 2, .5),
    SUNRISE: (["#5d7fb8", "#9a9cc4", "#eab0a6", "#ffd592"], 2, 1, .3),
    MORNING: (["#58a9e2", "#82c4ee", "#b4dcf2", "#e6ecdf"], 2, 1, .85),
    AFTERNOON: (["#5f9fd6", "#90b8d8", "#c9cdc8", "#f6d7a2"], 1, 2, .4),
    DUSK: (["#2b2458", "#5a3670", "#a84c78", "#ef8a62"], 2, 0, .5),
}
CLEAR_IN = {"clear": 1, "partly": .6, "cloudy": .2, "fog": .15, "rain": .1, "storm": .05, "snow": .2}


def sky(kind: str, look: int) -> list[str]:
    """The four bands of the sky, top to horizon."""
    three = SKY[kind]
    if look not in BETWEEN:
        return three[{NIGHT: 0, DAY: 1, SUNSET: 2}[look]]
    own, a, b, t = BETWEEN[look]
    return [mix(mix(p, q, t), c, CLEAR_IN[kind]) for p, q, c in zip(three[a], three[b], own)]


class Day:
    """Hands out colors and opacities that follow the day, and keeps their CSS."""

    def __init__(self, rise: float, fall: float, hour: float) -> None:
        # a day in which every look finds its place, whatever the latitude
        self.rise = rise = min(9.0, max(3.0, rise))
        self.fall = fall = max(rise + 7.5, min(21.5, max(15.5, fall)))
        self.stops = [(0, NIGHT), (rise - 1.1, NIGHT), (rise - .45, DAWN), (rise + .15, SUNRISE), (rise + 1.4, MORNING), (rise + 4, DAY),
                      (fall - 3, DAY), (fall - 1.4, AFTERNOON), (fall - .25, SUNSET), (fall + .35, DUSK), (fall + 1.1, NIGHT), (24, NIGHT)]
        self.hour = hour
        self.look = min(self.stops, key=lambda s: abs(s[0] - hour))[1]
        self.rules: dict[tuple, str] = {}

    def _rule(self, frames: list[tuple[float, str]], digits: int = 1) -> str:
        """The class for a day of (hour, declaration), shared by all who ask for the
        same. One digit is good to a minute and a half, four to a tenth of a second."""
        same: dict[str, list[str]] = {}
        for h, css in frames:
            same.setdefault(css, []).append("0%" if h <= 0 else "to" if h >= 24 else f"{round(h / .24, digits):g}%" if digits < 3 else f"{h / .24:.{digits}f}".rstrip("0").rstrip(".") + "%")
        key = tuple((css, tuple(at)) for css, at in same.items())
        return self.rules.setdefault(key, f"d{len(self.rules)}")

    def hue(self, at) -> str:
        """at(look) is the color at that look. Returns what Canvas takes for a color:
        the one of this moment, and the class that moves it on."""
        colors = [at(look) for look in LOOKS]
        if len(set(colors)) == 1:
            return colors[0]
        return f"{colors[self.look]} {self._rule([(h, f'fill:{colors[look]}') for h, look in self.stops])}"

    def fade(self, *opacity: float) -> str:
        """Attributes for a group: one opacity for each look."""
        name = self._rule([(h, f"opacity:{opacity[look]:g}") for h, look in self.stops])
        return f'class="day {name}" opacity="{opacity[self.look]:g}"'

    def during(self, *spans: tuple[float, float]) -> str:
        """Attributes for a group that is there in some parts of the day, given as
        (start, end) in hours and maybe past midnight; they may not overlap."""
        marks: dict[float, bool] = {}
        for start, end in spans:
            start, end = start % 24, end % 24
            marks[end] = marks.get(end, False)
            marks[start] = True
        hours = sorted(marks)
        before = marks[hours[-1]]  # at midnight it is as the evening left it
        frames = [(0, marks.get(0, before)), *((h, marks[h]) for h in hours if h), (24, before)]
        there = [on for h, on in frames if h <= self.hour][-1]
        return f'class="day cut {self._rule([(h, f"opacity:{int(on)}") for h, on in frames], 4)}" opacity="{int(there)}"'

    def only(self, start: float, end: float) -> str:
        """Attributes for a group that is there from one hour to another, maybe past midnight."""
        return self.during((start, end))

    def path(self, start: float, end: float, where, every: float = .2) -> str:
        """Attributes for a group that travels: where(0..1) gives whole pixels (x, y)."""
        hours = (end - start) % 24
        n = round(hours / every)
        spots = [((start + hours * i / n) % 24, where(i / n)) for i in range(n + 1)]
        spots.sort()
        # at midnight it is where the last stop of the evening left it
        frames = [(0, spots[-1][1])] + [s for i, s in enumerate(spots) if not i or s[1] != spots[i - 1][1]] + [(24, spots[-1][1])]
        here = [p for h, p in frames if h <= self.hour][-1]
        name = self._rule([(h, f"transform:translate({x}px,{y}px)") for h, (x, y) in frames])
        return f'class="day cut {name}" transform="translate({here[0]} {here[1]})"'

    def css(self) -> str:
        body = "".join(f".{name}{{animation-name:{name}}}@keyframes {name}{{{''.join(','.join(at) + '{' + css + '}' for css, at in key)}}}" for key, name in self.rules.items())
        return ".day{animation:86400s steps(20) infinite}.cut{animation-timing-function:step-end}" + body


__all__ = ["Day", "LOOKS", "WORDS", "TONE", "SOFT", "LAND", "sky", "mix", "mul"]
