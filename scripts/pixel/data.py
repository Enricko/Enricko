"""What the pixel page shows, and where it comes from.

Everything here is public already: public repositories and their commit
titles, the public contribution calendar, and the weather over the city named
in pixel.config.json. Private repositories are never asked for, and anything
marked private is dropped a second time before it is used.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG = ROOT / "pixel.config.json"
STORE = ROOT / "data" / "pixel.json"

API = "https://api.github.com"
FORECAST = "https://api.open-meteo.com/v1/forecast"
GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
MIRROR = "https://github-contributions-api.jogruber.de/v4/{user}?y=last"

# Not programming languages, so no book of their own.
NO_BOOK = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Blade", "Dockerfile", "Makefile", "CMake", "TeX", "Batchfile"}
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(url: str, params: dict | None = None, body: dict | None = None, timeout: float = 20):
    """JSON from url, or None when it can't be had."""
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {"Accept": "application/json", "User-Agent": "pixel-readme"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(API + "/"):
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=timeout) as res:
            return json.load(res)
    except Exception as err:  # noqa: BLE001: the caller keeps the last good data
        print(f"warn: {url.split('?')[0]}: {err}", file=sys.stderr)
        return None


def config() -> dict:
    return json.loads(CONFIG.read_text())


def zone(cfg: dict) -> dt.tzinfo:
    return dt.timezone(dt.timedelta(hours=cfg.get("utc_offset", 0)))


# ------------------------------------------------------------------ github ---
def public_repos(user: str, get=fetch) -> list[dict] | None:
    """The account's public repositories. Private ones are not in this list by
    design of the endpoint, and are filtered again here."""
    repos, page = [], 1
    while True:
        batch = get(f"{API}/users/{user}/repos", {"type": "owner", "sort": "pushed", "per_page": 100, "page": page})
        if not isinstance(batch, list):
            return None if page == 1 else repos
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    return [r for r in repos if r.get("private") is False and r.get("visibility", "public") == "public"]


def books(repos: list[dict], hide: tuple | list = ()) -> list[list]:
    """[language, how many public repositories are written in it], most first."""
    count: dict[str, int] = {}
    for r in repos:
        lang = r.get("language")
        if lang and lang not in NO_BOOK and lang not in hide and not r.get("fork"):
            count[lang] = count.get(lang, 0) + 1
    return [[k, v] for k, v in sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))]


def tidy(message: str) -> str:
    """The title line of a commit, without the pull request number."""
    title = message.strip().splitlines()[0] if message.strip() else ""
    return re.sub(r"\s*\(#\d+\)\s*$", "", title)


def commits(user: str, repos: list[dict], hide: list[str], tz: dt.tzinfo, get=fetch, want: int = 7) -> list[dict]:
    """The newest commits the user wrote themselves, from public repositories."""
    found = []
    skip = {h.lower() for h in hide} | {user.lower()}  # the profile repo only holds redraws
    active = [r for r in repos if not r.get("fork") and not r.get("archived") and r["name"].lower() not in skip]
    for r in sorted(active, key=lambda r: r.get("pushed_at") or "", reverse=True)[:6]:
        for c in get(f"{API}/repos/{user}/{r['name']}/commits", {"author": user, "per_page": want}) or []:
            info = c["commit"]
            title = tidy(info["message"])
            if len(c.get("parents") or []) > 1 or not title:
                continue
            when = dt.datetime.fromisoformat(info["author"]["date"].replace("Z", "+00:00")).astimezone(tz)
            found.append({"at": when.isoformat(), "date": f"{when.day} {when:%b}", "repo": r["name"],
                          "language": r.get("language"), "message": title})
    found.sort(key=lambda c: c["at"], reverse=True)
    return found[:want]


def contributions(user: str, get=fetch) -> list[dict] | None:
    """A year of days from GitHub's calendar, or from the public mirror."""
    if os.environ.get("GITHUB_TOKEN"):
        query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
                 "weeks{contributionDays{date contributionCount contributionLevel}}}}}}")
        res = get(f"{API}/graphql", None, {"query": query, "variables": {"u": user}})
        try:
            weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            return [{"date": d["date"], "count": d["contributionCount"], "level": LEVELS.get(d["contributionLevel"], 0)}
                    for w in weeks for d in w["contributionDays"]]
        except (TypeError, KeyError):
            pass
    res = get(MIRROR.format(user=user))
    return res.get("contributions") if isinstance(res, dict) else None


def tally(user: str, repos: list[dict], now: dt.datetime, get=fetch) -> dict[str, int]:
    """The public numbers behind the trophies. One that can't be had is left out."""
    own = [r for r in repos if not r.get("fork")]
    out = {"stars": sum(r.get("stargazers_count", 0) for r in own), "repos": len(own)}
    since = (now - dt.timedelta(days=365)).date().isoformat()
    for kind, what, query in (("pulls", "issues", f"author:{user} type:pr is:public"), ("issues", "issues", f"author:{user} type:issue is:public"),
                              ("commits", "commits", f"author:{user} is:public author-date:>={since}")):  # the last 12 months, as in the scale
        found = get(f"{API}/search/{what}", {"q": query, "per_page": 1})
        if isinstance(found, dict) and isinstance(found.get("total_count"), int) and not found.get("incomplete_results"):
            out[kind] = found["total_count"]
    who = get(f"{API}/users/{user}")
    if isinstance(who, dict) and who.get("created_at"):
        out["followers"] = int(who.get("followers", 0))
        out["days"] = (now - dt.datetime.fromisoformat(who["created_at"].replace("Z", "+00:00"))).days
    return out


# ----------------------------------------------------------------- weather ---
def kind_of(code: int) -> str:
    """The WMO weather code, as one of the seven skies the window can show."""
    if code in (0, 1):
        return "clear"
    if code == 2:
        return "partly"
    if code == 3:
        return "cloudy"
    if code in (45, 48):
        return "fog"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if code >= 95:
        return "storm"
    if 51 <= code <= 82:
        return "rain"
    return "cloudy"


def moon_phase(now: dt.datetime) -> float:
    """0 new, 0.5 full. Counted from the new moon of 6 January 2000."""
    known = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
    return ((now - known).total_seconds() / 86400 / 29.530588853) % 1


def forecast(cfg: dict, get=fetch) -> dict | None:
    """Open-Meteo's answer for the configured city: now, and hour by hour for the next days."""
    lat, lon = cfg.get("latitude"), cfg.get("longitude")
    if lat is None or lon is None:
        found = get(GEOCODE, {"name": cfg["city"], "count": 1, "format": "json"})
        if not found or not found.get("results"):
            return None
        lat, lon = found["results"][0]["latitude"], found["results"][0]["longitude"]
    return get(FORECAST, {"latitude": lat, "longitude": lon, "current": "weather_code", "hourly": "weather_code",
                          "daily": "sunrise,sunset", "timezone": "UTC", "past_days": 1, "forecast_days": 4})


def sky(cfg: dict, res: dict | None, now: dt.datetime) -> dict | None:
    """The sky at the moment `now` in a forecast, which may be some hours or
    days old, or None when it says nothing about that moment."""
    def at(text: str) -> dt.datetime:
        return dt.datetime.fromisoformat(text).replace(tzinfo=dt.timezone.utc)

    try:
        # the hour closest to now, unless the measured one is closer still
        codes = [*zip(res.get("hourly", {}).get("time", []), res.get("hourly", {}).get("weather_code", [])),
                 (res["current"]["time"], res["current"]["weather_code"])]
        time, code = min(reversed(codes), key=lambda tc: abs(now - at(tc[0])))
        edges = sorted((at(t), part) for key, part in (("sunrise", "day"), ("sunset", "night")) for t in res["daily"][key])
        if abs(now - at(time)) > dt.timedelta(hours=1) or not edges[0][0] <= now <= edges[-1][0] + dt.timedelta(hours=10):
            return None
        part = [part for t, part in edges if t <= now][-1]
        if any(abs(now - t) <= dt.timedelta(minutes=40) for t, _ in edges):
            part = "golden"
        local = [(t.astimezone(now.tzinfo), part) for t, part in edges]
        sun = {part: t.hour + t.minute / 60 for t, part in local if t.date() == now.date()}
        return {"kind": kind_of(int(code)), "part": part, "city": cfg["city"], "rise": sun.get("day", 6.0), "set": sun.get("night", 18.0)}
    except (TypeError, KeyError, ValueError, IndexError, AttributeError):
        return None


def without_city(now: dt.datetime) -> dict:
    """No city set, or no forecast at all: a clear sky that only follows the clock."""
    h = now.hour + now.minute / 60
    part = "golden" if 5.2 <= h < 6.4 or 17.2 <= h < 18.4 else "day" if 6.4 <= h < 17.2 else "night"
    return {"kind": "clear", "part": part, "city": "", "rise": 5.8, "set": 17.8}


# --------------------------------------------------------------- together ----
def load() -> dict:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def refresh(cfg: dict, get=fetch, had: dict | None = None, cups: bool = True) -> dict:
    """Fresh data over the last good data: whatever can't be had stays as it was.
    Without cups the numbers behind the trophies, which the room doesn't show, are not asked for."""
    data = dict(load() if had is None else had)
    user = cfg["user"]
    repos = public_repos(user, get)
    if repos:
        data["books"] = books(repos, cfg.get("hide_languages", []))
        data["repos"] = {r["name"]: {"stars": r.get("stargazers_count", 0), "language": r.get("language")}
                         for r in repos if r["name"] in cfg["projects"]}
        if cups:
            data["tally"] = data.get("tally", {}) | tally(user, repos, dt.datetime.now(dt.timezone.utc), get)
        log = commits(user, repos, cfg.get("hide_repos", []), zone(cfg), get)
        if log:
            data["commits"] = log
    days = contributions(user, get)
    if days:
        data["days"] = days
    return data


def save(data: dict) -> None:
    STORE.parent.mkdir(exist_ok=True)
    STORE.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n")
