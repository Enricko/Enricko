"""Lufria, half human and half cat-fox, in every pose: lufria.json, made from
Enricko's own drawings by `python3 tools/lufria.py <this lufria.json>` in
Enricko/Profile, where the same one walks over lufria.tech. Every letter is a
pixel and stands for a color in INK.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

_DATA = json.loads(Path(__file__).with_suffix(".json").read_text())
INK: dict[str, str] = _DATA["colors"]


class Pose(NamedTuple):
    """Rows of letters, and where their top left is, seen from the feet."""
    rows: tuple[str, ...]
    dx: int
    dy: int


POSES = {name: Pose(tuple(p["rows"]), p["x"], p["y"]) for name, p in _DATA["poses"].items()}


def _pixels(pose: Pose) -> dict[tuple[int, int], str]:
    return {(pose.dx + i, pose.dy + j): ch for j, row in enumerate(pose.rows) for i, ch in enumerate(row) if ch != "."}


def _pose(px: dict[tuple[int, int], str]) -> Pose:
    x0, x1, y0, y1 = min(x for x, _ in px), max(x for x, _ in px), min(y for _, y in px), max(y for _, y in px)
    return Pose(tuple("".join(px.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)), x0, y0)


@lru_cache(None)
def changes(a: str, b: str) -> Pose:
    """Only what has to be drawn over pose a to turn it into b: shut eyes, for example."""
    was = _pixels(POSES[a])
    return _pose({p: ch for p, ch in _pixels(POSES[b]).items() if was.get(p) != ch})


@lru_cache(None)
def eyes_swapped(name: str) -> Pose:
    """The eyes with their colors changed over. Somebody who is mirrored to walk to
    the left wears them, so that the amber one stays where it is."""
    return _pose({p: ch.swapcase() for p, ch in _pixels(POSES[name]).items() if ch in "Ee"})


@lru_cache(None)
def turned(what: str | Pose) -> Pose:
    """Looking to the left, with the amber eye still on the left."""
    return _pose({(-x, y): ch.swapcase() if ch in "Ee" else ch for (x, y), ch in _pixels(POSES[what] if isinstance(what, str) else what).items()})


@lru_cache(None)
def part(name: str, above: int | None = None, below: int | None = None) -> Pose:
    """What lies above, or from there on below, a height seen from the feet."""
    return _pose({(x, y): ch for (x, y), ch in _pixels(POSES[name]).items() if (above is None or y < above) and (below is None or y >= below)})
