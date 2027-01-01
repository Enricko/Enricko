#!/usr/bin/env python3
"""Draw the pixel profile: the living room, the cards and README.md.

    python scripts/render_pixel.py --refresh          cards, README and data
    python scripts/render_pixel.py --room OUT_DIR     only the room, with the weather now

Only the Python standard library is needed. Settings are in pixel.config.json.

The cards change once a day and are committed to pixel/ on the main branch.
The room changes all day, so its workflow keeps it on a branch of its own
(`room`, always a single commit) and the main history stays readable. Beside it
goes data.json, from which server/live_room.py draws the room for each visitor.
README.md shows that one when `live_room` in pixel.config.json has its address.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixel import cards, catlife, data, daylight, room, trophies  # noqa: E402

ROOT = data.ROOT
OUT = ROOT / "pixel"

SKY_WORDS = {"clear": "a clear sky", "partly": "a few clouds", "cloudy": "an overcast sky", "fog": "fog",
             "rain": "rain", "storm": "a thunderstorm", "snow": "snow"}

FOOTER = """<p align="center">
  <b>Enricko Putra Hartono</b> · <a href="https://lufria.tech">lufria.tech</a> ·
  <a href="https://www.linkedin.com/in/enricko-putra-hartono-744646233/">LinkedIn</a> ·
  <a href="https://instagram.com/enricko_putra_h">Instagram</a> ·
  <a href="https://www.youtube.com/@ENRICKOPUTRAHARTONO">YouTube</a> ·
  <a href="mailto:enricko.putra028@gmail.com">Email</a> ·
  <a href="https://saweria.co/Lufria">Saweria</a>
</p>"""


def raw_room(user: str) -> str:
    """Where the files of the `room` branch can be fetched."""
    return f"https://raw.githubusercontent.com/{user}/{user}/room/"


def draw_room(cfg: dict, store: dict, sky: dict, now: dt.datetime, live: bool = False) -> str:
    """The room as an SVG. A live one has room.CLOCK where its clock has to go."""
    where = f" over {cfg['city']}" if cfg.get("city") else ""
    day = daylight.Day(sky["rise"], sky["set"], now.hour + now.minute / 60)
    title = (f"{cfg['full_name']}'s pixel room {daylight.WORDS[day.look]}, with {SKY_WORDS[sky['kind']]}{where} in the window. "
             f"A monitor scrolls the latest public commits, Lufria, a white cat-fox in a red scarf, {catlife.DOES[catlife.doing(now.date(), day.rise, day.fall, day.hour)]}, "
             f"a framed portrait hangs on the wall, and the shelf holds books for {', '.join(b[0] for b in store['books'][:10])}." + ("" if live else f" Redrawn {now:%d %b %Y, %H:%M}."))
    return room.draw({
        "name": cfg["sign"], "title": title, "now": now, "view": cfg.get("view", "volcano"),
        "commits": store["commits"], "books": store["books"], "days": [d["level"] for d in store["days"]],
        "weather": {**sky, "moon": data.moon_phase(now)}, "live": live,
    })


def readme(cfg: dict, rev: str, tally: dict) -> str:
    def card(name: str, alt: str, href: str = "", width: str = "100%") -> str:
        img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./pixel/{name}-dark.svg?v={rev}">'
               f'<img src="./pixel/{name}-light.svg?v={rev}" alt="{alt}" width="{width}"></picture>')
        return f'<a href="{href}">{img}</a>' if href else img

    p, user = cfg["projects"], f"https://github.com/{cfg['user']}"
    city, live = cfg.get("city"), cfg.get("live_room")
    room_src = live or raw_room(cfg["user"]) + "room.svg"
    if live:
        sky = (f"The clock, the calendar and the light follow the day in {city}, from dawn to night, and the window shows the weather there. Lufria, the cat-fox, sleeps at night, wanders about from seven to nine, and then works, plays games, reads or naps as the day goes, with noodles at noon and in the evening. " if city
               else "The clock, the calendar and the light follow the day. ")
    else:
        sky = (f"The window shows the sky over {city} and is redrawn a few times a day; the clock on the wall shows when. " if city
               else "The clock on the wall shows when the room was last redrawn. ")
    credit = ' Weather by <a href="https://open-meteo.com/">Open-Meteo</a>.' if city else ""
    half = "49.5%"
    won = "; ".join(f"{cup['label']} {cup['rank']}, {cup['shown']}" for cup in trophies.cabinet(tally))
    return f"""<p align="center">
  <a href="https://lufria.tech"><img src="{room_src}" alt="{cfg['full_name']}'s pixel room: a window with the weather, a monitor with the latest commits, a shelf of languages, a framed portrait, and Lufria, a white cat-fox in a red scarf, who works, eats, plays games, reads and sleeps there" width="100%"></a>
</p>

<p align="center"><sub>{sky}The monitor scrolls my latest public commits, each light on the server is a day of contributions, and the shelf has a book for every language I publish in.{credit}</sub></p>

<p align="center">
  {card("about", f"{cfg['full_name']}, {cfg['role']}. {cfg['about']}", "https://lufria.tech")}
</p>

<p align="center">
  {card("trophies", f"Trophies for public GitHub activity. {won}")}
</p>

<p align="center"><sub>Public activity only. Ranks go up to SSS, on the scale of <a href="https://github.com/ryo-ma/github-profile-trophy">github-profile-trophy</a> by ryo-ma.</sub></p>

<p align="center">
  {card("rast", f"RAST: {p['RAST']['line']}. {p['RAST']['about']}", user + "/RAST")}
</p>

<p align="center">
  {card("desktop-remote", f"desktop-remote: {p['desktop-remote']['about']}", user + "/desktop-remote", half)}{card("lufria-monitor", f"lufria-monitor: {p['lufria-monitor']['about']}", user + "/lufria-monitor", half)}
</p>

<p align="center">
  {card("skyline", "GitHub contributions over the last 12 months, drawn as a street with a building for each month")}
</p>

<p align="center">
  {card("stack", "Stack: " + "; ".join(", ".join(v) for v in cfg["stack"].values()))}
</p>

{FOOTER}
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="fetch fresh data first")
    ap.add_argument("--room", metavar="DIR", type=Path, help="draw only the room, with fresh data, into DIR")
    ap.add_argument("--rev", default=dt.datetime.now().strftime("%Y%m%d"), help="added to image addresses so caches let go")
    args = ap.parse_args()

    cfg = data.config()
    now = dt.datetime.now(data.zone(cfg))
    store = data.refresh(cfg) if args.refresh or args.room else data.load()
    missing = [k for k in ("books", "repos", "commits", "days", "tally") if not store.get(k)]
    if missing:
        print(f"no data for {', '.join(missing)}: nothing drawn", file=sys.stderr)
        return 1

    if args.room:
        store["forecast"] = data.forecast(cfg) if cfg.get("city") else None
        sky = data.sky(cfg, store["forecast"], now) if cfg.get("city") else data.without_city(now)
        if sky is None:
            # The last drawing stays up, and its clock still tells how old it is.
            print("the weather can't be had right now: the last room stays", file=sys.stderr)
            return 0
        args.room.mkdir(parents=True, exist_ok=True)
        (args.room / "data.json").write_text(json.dumps(store, separators=(",", ":"), ensure_ascii=False) + "\n")
        (args.room / "room.svg").write_text(draw_room(cfg, store, sky, now))
        print(f"room.svg: {sky['kind']}, {sky['part']}")
        return 0

    if args.refresh:
        data.save(store)
    OUT.mkdir(exist_ok=True)
    for name in cards.CARDS:
        for theme in cards.THEMES:
            (OUT / f"{name}-{theme}.svg").write_text(cards.draw(name, theme, cfg, store))
    (ROOT / "README.md").write_text(readme(cfg, args.rev, store["tally"]))
    print(f"README.md and {2 * len(cards.CARDS)} cards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
