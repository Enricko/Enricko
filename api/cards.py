"""Vercel entry point: Vercel runs the `handler` class for /api/cards, and
vercel.json rewrites /live/<card>.svg here."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from cards import Handler  # noqa: E402


class handler(Handler):  # noqa: N801: Vercel looks for a class of this name, written out here
    pass
