#!/usr/bin/env python3
"""The pixel room, drawn for whoever opens the profile, with a clock that runs.

    GET /live/room.svg     (any address gives the room)

A README picture can't run scripts, so it can't find out the time. It can run
CSS though: this server writes the time into the picture as it is sent, and
the digits go on from there by themselves (see live_clock in pixel/room.py).

What the room shows comes from the `room` branch, where pixel-room.yml leaves
the latest commits, contributions and a forecast for the next days. The
weather is asked for here as well. When neither can be had, the last good
answer and the data committed to this repository still make a whole room.

Runs as a Vercel function (api/room.py), or on any box:

    python3 server/live_room.py --port 8788

Only the Python standard library is needed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "scripts")]
import render_pixel  # noqa: E402
from cached import Cached  # noqa: E402
from pixel import data, room  # noqa: E402

CFG = data.config()
RAW = render_pixel.raw_room(CFG["user"])
NEEDED = ("commits", "books", "days")


def quick(url: str, params: dict | None = None, body: dict | None = None):
    """GitHub gives up on a picture after a few seconds, so nothing here may take long."""
    return data.fetch(url, params, body, timeout=2)


def fetch_store() -> dict | None:
    store = quick(RAW + "data.json")
    return store if isinstance(store, dict) and all(store.get(k) for k in NEEDED) else None


STORE = Cached(fetch_store, ttl=600, initial=data.load())
WEATHER = Cached(lambda: data.forecast(CFG, quick) if CFG.get("city") else None, ttl=600)
POOL = ThreadPoolExecutor(4)

_drawn: tuple | None = None
_lock = threading.Lock()


def picture(now: dt.datetime) -> str:
    """The room at the moment `now`. Everything but the clock is drawn once and
    kept until the day, the sky or the data changes."""
    global _drawn
    weather = POOL.submit(WEATHER.get)
    store = STORE.get()
    sky = data.sky(CFG, weather.result(), now) or data.sky(CFG, store.get("forecast"), now) or data.without_city(now)
    key = (now.date(), sky["kind"], sky["part"], id(store))
    with _lock:
        if _drawn is None or _drawn[0] != key:
            _drawn = (key, render_pixel.draw_room(CFG, store, sky, now, live=True).split(room.CLOCK))
        before, after = _drawn[1]
    return before + room.live_clock(now) + after


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802: http.server's naming
        try:
            body = picture(dt.datetime.now(data.zone(CFG))).encode()
        except Exception as err:  # noqa: BLE001: the last drawn room is better than a broken picture
            print(f"error: {err!r}", file=sys.stderr)
            self.send_response(302)
            self.send_header("Location", RAW + "room.svg")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        # GitHub's image proxy and browsers ask again on every view
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate, max-age=0")
        self.send_header("Expires", "0")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_HEAD = do_GET  # noqa: N815


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8788)
    args = ap.parse_args()
    print(f"the room is on http://{args.host}:{args.port}/live/room.svg")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
