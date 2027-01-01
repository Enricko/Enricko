"""Vercel entry point for the live room: vercel.json rewrites /live/room.svg here."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from live_room import Handler  # noqa: E402


class handler(Handler):  # noqa: N801: Vercel looks for a class of this name, written out here
    pass
