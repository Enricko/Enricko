#!/usr/bin/env python3
"""The pixel room, drawn for whoever opens the profile, with a clock that runs.

    GET /room.svg     (any address gives the room)

A README picture can't run scripts, so it can't find out the time. It can run
CSS though: this server writes the time into the picture as it is sent, and
the digits go on from there by themselves (see live_clock in pixel/room.py).

On a box that is always on, it asks GitHub for the latest commits every half
hour and for the weather every 10 minutes, so a visitor never waits for either:

    python3 server/live_room.py --port 8788

As a Vercel function (api/room.py) it takes them from data.json on the `room`
branch, where pixel-room.yml leaves them. Whenever something can't be had, the
last good answer or the data committed to this repository still makes a whole
room. Only the Python standard library is needed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "scripts")]
import render_pixel  # noqa: E402
from cached import Cached  # noqa: E402
from pixel import catlife, data, daylight, room  # noqa: E402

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


def keep_fresh(sleep=time.sleep) -> None:
    """Runs for as long as the server does. GitHub allows 60 questions an hour
    without a token, and one look at the commits takes about 8. Looks at the
    room once a minute, so it is drawn before a visitor would have to wait:
    GitHub's image proxy gives up after about 4 seconds."""
    WEATHER.get()
    store = STORE.get()
    STORE.ttl = WEATHER.ttl = float("inf")  # from here on only this thread asks
    minute = 0
    while True:
        try:
            if minute % 30 == 0:
                STORE.value = store = data.refresh(CFG, had=store, cups=False)
            if minute and minute % 10 == 0 and CFG.get("city"):
                WEATHER.value = data.forecast(CFG) or WEATHER.value
            picture(dt.datetime.now(data.zone(CFG)))
        except Exception as err:  # noqa: BLE001: try again next time
            print(f"error: {err!r}", file=sys.stderr)
        minute += 1
        sleep(60)


def picture(now: dt.datetime) -> str:
    """The room at the moment `now`. Everything but the clock is drawn once and
    kept until the date, the weather or the data changes. The light runs on by
    itself; it is drawn again at each look, and whenever the cat does something else,
    for viewers without animation."""
    global _drawn
    weather = POOL.submit(WEATHER.get)
    store = STORE.get()
    sky = data.sky(CFG, weather.result(), now) or data.sky(CFG, store.get("forecast"), now) or data.without_city(now)
    day = daylight.Day(sky["rise"], sky["set"], now.hour + now.minute / 60)
    key = (now.date(), sky["kind"], day.look, catlife.doing(now.date(), day.rise, day.fall, day.hour), sky["rise"], sky["set"], [store[k] for k in NEEDED])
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
        # GitHub's image proxy and browsers ask again on every view. Without
        # "private" the proxy lets visitors of the same moment in one by one.
        self.send_header("Cache-Control", "private, no-cache, no-store, must-revalidate, max-age=0")
        self.send_header("Expires", "0")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_HEAD = do_GET  # noqa: N815

    def log_request(self, code="-", size="-") -> None:
        """Only errors are worth a line."""


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the usual 5 turns visitors away when many come at once


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8788)
    args = ap.parse_args()
    threading.Thread(target=keep_fresh, daemon=True).start()
    print(f"the room is on http://{args.host}:{args.port}/room.svg", flush=True)
    Server((args.host, args.port), Handler).serve_forever()
