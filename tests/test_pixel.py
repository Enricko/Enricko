"""python3 -m unittest discover tests"""

import datetime as dt
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "server")]
import live_room  # noqa: E402
import render_pixel  # noqa: E402
from cached import Cached  # noqa: E402
from pixel import canvas, cards, catlife, data, daylight, font, lufria, portrait, room, trophies  # noqa: E402

WIB = dt.timezone(dt.timedelta(hours=7))
CFG = {"user": "me", "city": "Testville", "latitude": 1.0, "longitude": 2.0, "utc_offset": 7}


def repo(name, **kw):
    return {"name": name, "private": False, "visibility": "public", "fork": False, "archived": False, "language": "Rust",
            "stargazers_count": 1, "pushed_at": "2026-01-02T00:00:00Z", **kw}


def commit(message, date="2026-01-02T20:00:00Z", parents=1):
    return {"commit": {"message": message, "author": {"date": date}}, "parents": [{}] * parents}


class Commits(unittest.TestCase):
    def test_private_repos_never_get_in(self):
        rows = [repo("open"), repo("secret", private=True), repo("odd", visibility="private"), {"name": "unmarked"}]
        self.assertEqual([r["name"] for r in data.public_repos("me", lambda *a, **k: rows)], ["open"])

    def test_which_commits_show(self):
        asked = []

        def get(url, params=None, body=None):
            asked.append(url.split("/")[-2])
            self.assertEqual(params["author"], "me")
            return [commit("Fix the lock (#12)\n\nlong text"), commit("Merge branch 'x'", parents=2), commit("Older", "2025-12-01T00:00:00Z")]

        repos = [repo("a"), repo("a-fork", fork=True), repo("hidden"), repo("me")]
        log = data.commits("me", repos, ["Hidden"], WIB, get)
        self.assertEqual(asked, ["a"])
        self.assertEqual([c["message"] for c in log], ["Fix the lock", "Older"])
        self.assertEqual(log[0]["date"], "3 Jan")  # 20:00 UTC is the next day in WIB

    def test_books_are_languages_only(self):
        rows = [repo("a"), repo("b"), repo("c", language="HTML"), repo("d", language="Go"), repo("e", language="Go", fork=True), repo("f", language=None)]
        self.assertEqual(data.books(rows), [["Rust", 2], ["Go", 1]])


class Weather(unittest.TestCase):
    def reply(self, code, at="2026-01-02T05:00"):
        """Measured at `at`, with rain forecast for every hour of 2 and 3 January (UTC)."""
        return {"current": {"time": at, "weather_code": code},
                "hourly": {"time": [f"2026-01-0{d}T{h:02d}:00" for d in (2, 3) for h in range(24)], "weather_code": [61] * 48},
                "daily": {"sunrise": ["2026-01-01T22:30", "2026-01-02T22:30"], "sunset": ["2026-01-02T11:00", "2026-01-03T11:00"]}}

    def test_kinds(self):
        for code, kind in ((0, "clear"), (2, "partly"), (3, "cloudy"), (45, "fog"), (55, "rain"), (67, "rain"), (75, "snow"), (82, "rain"), (86, "snow"), (95, "storm"), (99, "storm")):
            self.assertEqual(data.kind_of(code), kind, code)

    def test_parts(self):
        noon = dt.datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
        dusk = dt.datetime(2026, 1, 2, 18, 20, tzinfo=WIB)  # 20 minutes after sunset
        late = dt.datetime(2026, 1, 2, 23, 0, tzinfo=WIB)
        self.assertEqual(data.sky(CFG, self.reply(3), noon), {"kind": "cloudy", "part": "day", "city": "Testville", "rise": 5.5, "set": 18.0})
        self.assertEqual(data.sky(CFG, self.reply(0), dusk)["part"], "golden")
        self.assertEqual(data.sky(CFG, self.reply(0), late), {"kind": "rain", "part": "night", "city": "Testville", "rise": 5.5, "set": 18.0})

    def test_an_old_forecast_still_knows_the_hour(self):
        old = self.reply(0, "2026-01-02T00:00")
        for day, hour, part in ((3, 5, "golden"), (3, 9, "day"), (3, 17, "day"), (3, 20, "night"), (4, 2, "night")):
            sky = data.sky(CFG, old, dt.datetime(2026, 1, day, hour, 15, tzinfo=WIB))
            self.assertEqual((sky["kind"], sky["part"]), ("rain", part), (day, hour))
        self.assertIsNone(data.sky(CFG, old, dt.datetime(2026, 1, 9, 12, tzinfo=WIB)))

    def test_no_answer_is_no_weather(self):
        now = dt.datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
        for bad in (None, {}, {"error": True}, {"current": {}}, {**self.reply(3), "daily": {}}, []):
            self.assertIsNone(data.sky(CFG, bad, now))

    def test_moon(self):
        full = dt.datetime(2024, 1, 25, 17, 54, tzinfo=dt.timezone.utc)
        self.assertAlmostEqual(data.moon_phase(full), 0.5, delta=0.03)


class Trophies(unittest.TestCase):
    def test_ranks_step_up_at_the_scale(self):
        for kind, (_, steps, names) in trophies.SCALE.items():
            self.assertEqual((len(steps), len(names)), (len(trophies.RANKS), len(trophies.RANKS)), kind)
            unit = 100 if kind == "days" else 1
            for name, need in zip(trophies.RANKS, steps):
                self.assertEqual(trophies.rank(kind, need * unit)[0], name, (kind, need))
            self.assertIsNone(trophies.rank(kind, steps[-1] * unit - 1), kind)
        self.assertEqual(trophies.rank("stars", 260), ("S", "Star maker", 0.12))
        self.assertEqual(trophies.rank("repos", 5000)[2], 1.0)

    def test_nothing_to_show_makes_room_for_the_next(self):
        full = dict(stars=1, commits=1, pulls=1, repos=1, followers=1, issues=0, days=800)
        self.assertEqual([c["label"] for c in trophies.cabinet(full)], ["Stars", "Commits", "Pulls", "Repos", "Followers", "Years"])
        self.assertEqual([c["label"] for c in trophies.cabinet({**full, "issues": 1})][-1], "Issues")
        self.assertEqual(trophies.cabinet({**full, "days": 400})[-1]["shown"], "400 days")

    def test_counts_are_public_and_a_failure_leaves_them_out(self):
        asked = []

        def get(url, params=None, body=None):
            if "/search/" in url:
                asked.append(params["q"])
                return None if "type:pr" in params["q"] else {"total_count": 7}
            return {"followers": 3, "created_at": "2025-01-02T00:00:00Z"}

        now = dt.datetime(2026, 1, 2, tzinfo=dt.timezone.utc)
        got = data.tally("me", [repo("a", stargazers_count=4), repo("b", fork=True, stargazers_count=9)], now, get)
        self.assertEqual(got, {"stars": 4, "repos": 1, "issues": 7, "commits": 7, "followers": 3, "days": 365})
        self.assertTrue(all("is:public" in q for q in asked) and len(asked) == 3)


class Drawing(unittest.TestCase):
    def test_every_rank_and_name_fits_its_card(self):
        cfg = data.config()
        for i in range(len(trophies.RANKS)):
            tally = {kind: steps[i] * (100 if kind == "days" else 1) for kind, (_, steps, _) in trophies.SCALE.items()}
            for without in ("issues", "stars"):
                for theme in cards.THEMES:
                    ET.fromstring(cards.draw("trophies", theme, cfg, {"tally": {**tally, without: 0}}))
        ET.fromstring(cards.draw("trophies", "dark", cfg, {"tally": {"repos": 1}}))

    def test_portrait_is_whole(self):
        used = set("".join(portrait.ROWS)) | set("".join(b[2] for b in portrait.BLINK))
        self.assertEqual({len(r) for r in portrait.ROWS}, {len(portrait.ROWS)})
        for colors in portrait.PALETTES.values():
            self.assertLessEqual(used, set(colors))

    def test_wrap_stays_inside(self):
        for text in ("short", "a longer line that has to be broken over several lines and then cut", "x" * 200):
            for line in font.wrap(text, 97, 3):
                self.assertLessEqual(font.width(line), 97)

    def test_plain(self):
        self.assertEqual(font.plain("Caf\u00e9 \u201cok\u201d \u2014 \u4f60\u597d done \U0001f680"), 'Cafe "ok" - done')

    def test_every_sky_is_valid_svg(self):
        base = {"name": "TEST", "title": "a <b> & c", "now": dt.datetime(2026, 1, 2, 3, 4, tzinfo=WIB), "days": [i % 5 for i in range(368)],
                "books": [["Rust", 3], ["Zig", 1]], "commits": [{"repo": "a", "date": "1 Jan", "language": None, "message": "<script>&"}]}
        for i, kind in enumerate(daylight.SKY):
            for view in ("volcano", "city"):
                now = base["now"].replace(hour=(i * 7 + len(view)) % 24)
                ET.fromstring(room.draw({**base, "now": now, "live": i % 2 == 0, "view": view, "weather": {"kind": kind, "moon": 0.2, "rise": 5.4, "set": 17.9}}))


class TheDay(unittest.TestCase):
    """What daylight.py writes, read back the way a browser plays it."""

    def frames(self, day, name):
        body = re.search(rf"@keyframes {name}\{{((?:[^{{}}]+\{{[^{{}}]*\}})+)\}}", day.css())[1]
        out = [(0 if at == "0%" else 24 if at == "to" else float(at[:-1]) * .24, css) for sel, css in re.findall(r"([^{}]+)\{([^{}]+)\}", body) for at in sel.split(",")]
        return sorted(out, key=lambda f: f[0])

    def test_every_look_has_its_hours_everywhere(self):
        for rise, fall in ((5.4, 17.9), (3.0, 21.9), (9.5, 15.2), (0, 0), (6, 6)):
            hours = [h for h, _ in daylight.Day(rise, fall, 12).stops]
            self.assertEqual(hours, sorted(set(hours)), (rise, fall))
            self.assertEqual((hours[0], hours[-1]), (0, 24))

    def test_the_look_of_an_hour(self):
        for hour, look in ((0, 0), (3, 0), (5, 1), (5.6, 2), (7, 3), (12, 4), (16.5, 5), (17.7, 6), (18.3, 7), (21, 0), (23.9, 0)):
            self.assertEqual(daylight.Day(5.4, 17.95, hour).look, look, hour)

    def test_a_color_moves_through_the_looks_and_ends_where_it_began(self):
        day = daylight.Day(5.4, 17.95, 12)
        color, name = day.hue(lambda look: f"#00000{look}").split(" ")
        self.assertEqual(color, "#000004")
        frames = self.frames(day, name)
        self.assertEqual([css[-1] for _, css in frames], list("001234456700"))
        for (h, _), (want, _) in zip(frames, day.stops):
            self.assertAlmostEqual(h, want, delta=.02)
        self.assertEqual(day.hue(lambda look: "#123456"), "#123456")  # nothing to move
        self.assertEqual(day.hue(lambda look: f"#00000{look}").split(" ")[1], name)  # shared

    def test_there_from_one_hour_to_another(self):
        for start, end, there, gone in ((6, 18, (6, 12, 17.9), (0, 5.9, 18, 23)), (19.5, 5.5, (20, 23.9, 0, 5), (6, 12, 19))):
            for hour in there + gone:
                day = daylight.Day(5.4, 17.95, hour)
                attrs = day.only(start, end)
                self.assertIn(f'opacity="{int(hour in there)}"', attrs, (start, end, hour))
                now = [css for h, css in self.frames(day, "d0") if h <= hour + .02][-1]
                self.assertEqual(now, f"opacity:{int(hour in there)}", (start, end, hour))

    def test_sun_and_moon_travel_one_way(self):
        for start, end in ((5.1, 18.2), (18.3, 5.2)):
            day = daylight.Day(5.4, 17.95, 12)
            day.path(start, end, lambda t: (round(100 * t), 3))
            frames = self.frames(day, "d0")
            self.assertEqual(frames[0][1], frames[-1][1])
            seen = [int(css.split("(")[1].split("px")[0]) for _, css in sorted(frames[1:-1], key=lambda f: (f[0] - start + .05) % 24)]
            self.assertEqual(seen, sorted(seen))

    def test_the_calendar_has_every_day_and_marks_today(self):
        for today, days, row, col in ((dt.date(2027, 1, 1), 31, 0, 5), (dt.date(2027, 2, 28), 28, 4, 0), (dt.date(2028, 2, 29), 29, 4, 2),
                                      (dt.date(2027, 5, 30), 31, 5, 0), (dt.date(2026, 2, 1), 28, 0, 0)):
            page = room.month(today)
            left, top = room.PAGE_AT[0] + 4, room.PAGE_AT[1] + 10
            cells = [page.px[x, y] for y in range(top, top + 18, 3) for x in range(left, left + 21, 3) if page.px.get((x, y), "#f6efe0") not in ("#f6efe0", "#cbbf9f")]
            self.assertEqual((len(cells), cells.count("#fff6ea")), (days, 1), today)
            self.assertEqual(page.px[left + 3 * col, top + 3 * row], "#fff6ea", today)

    def test_nothing_on_the_wall_hangs_over_something_else(self):
        clock, page, frame = ((x, y, x + w, y + h) for (x, y), w, h in ((room.CLOCK_AT, 29, 15), (room.PAGE_AT, 29, 28), (room.FRAME_AT, 33, 35)))
        for a, b in ((clock, page), (page, frame), (clock, frame)):
            self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b))
        for box in (clock, page, frame):  # below the shelf, above the panelling, left of the monitor
            self.assertTrue(box[1] >= 36 and box[3] <= 84 and 0 < box[0] and box[2] <= 74, box)
        ET.fromstring(f"<svg>{room.picture()}</svg>")

    def test_a_still_room_stands_still(self):
        scene = {"name": "T", "title": "t", "now": dt.datetime(2026, 1, 2, 9, 30, tzinfo=WIB), "days": [1] * 200, "books": [["Go", 1]], "commits": [],
                 "weather": {"kind": "clear", "moon": .2, "rise": 5.4, "set": 17.9}}
        still = room.draw(scene)
        self.assertIn("animation-delay:-34200s;animation-play-state:paused", still)
        self.assertNotIn(room.CLOCK, still)
        self.assertNotIn("play-state:paused", room.draw({**scene, "live": True}))

    def test_a_color_with_a_class(self):
        self.assertEqual(canvas.Canvas(2, 1).rect(0, 0, 2, 1, "#112233 d7").svg(), '<path fill="#112233" class="day d7" d="M0 0h2v1h-2z"/>')


class TheCat(unittest.TestCase):
    DATES = [dt.date(2027, 1, 1) + dt.timedelta(n) for n in range(0, 400, 7)]

    def test_night_morning_and_the_rest(self):
        for date in self.DATES:
            for rise, fall in ((5.4, 17.95), (7.6, 16.4), (4.2, 21.4)):
                day = catlife.plan(date, rise, fall)
                for (_, end, what), (start, _, then) in zip(day, day[1:]):
                    self.assertAlmostEqual(end, start)
                    self.assertTrue(what != then or start <= 9, (date, start))
                self.assertAlmostEqual(day[-1][1], day[0][0] + 24)  # the night ends where the day began
                self.assertEqual({what for a, b, what in day if b > a and a >= max(7, day[0][0]) and b <= 9}, {"walk"})
                self.assertTrue(all(b - a >= 3 / 60 - 1e-9 for a, b, _ in day), date)
                self.assertEqual([what for _, _, what in day[-2:]], ["read", "sleep"])  # a book is the last thing of the day
                meals = [a for a, _, what in day if what == "eat"]
                self.assertTrue(any(11.6 < a < 12.6 for a in meals), (date, meals))
                self.assertTrue(fall - .7 < max(meals) < fall, (date, meals))  # dinner, and nothing after it
                self.assertLess(len(meals), 9, (date, meals))
                for hour in (0, 2.5, rise - .1, fall + 1.2, 23.9):
                    self.assertEqual(catlife.doing(date, rise, fall, hour % 24), "sleep", hour)
                for hour in (max(7, rise + .2), 8, 8.99):
                    self.assertEqual(catlife.doing(date, rise, fall, hour), "walk", hour)

    def test_every_date_is_another_day(self):
        days = [tuple(catlife.plan(date, 5.4, 17.95)) for date in self.DATES]
        self.assertEqual(len(set(days)), len(days))
        self.assertEqual(days[0], tuple(catlife.plan(self.DATES[0], 5.4, 17.95)))
        self.assertEqual(set(catlife.DOES), {what for day in days for _, _, what in day})

    def test_there_is_always_exactly_one_cat(self):
        for date in self.DATES[:6]:
            day = daylight.Day(5.4, 17.95, 12)
            plan = catlife.plan(date, day.rise, day.fall)
            gates = {}
            for what in {w for _, _, w in plan}:
                name = re.search(r"cut (d\d+)", day.during(*((a, b) for a, b, w in plan if w == what)))[1]
                gates[what] = TheDay.frames(self, day, name)
            for minute in range(0, 1440, 2):
                hour = (minute + .5) / 60
                seen = [what for what, frames in gates.items() if [css for h, css in frames if h <= hour][-1] == "opacity:1"]
                self.assertEqual(seen, [catlife.doing(date, 5.4, 17.95, hour)], (date, hour))

    def test_it_stays_in_the_room_and_every_piece_is_there(self):
        for date in self.DATES[:20]:
            m = canvas.Motion()
            svg = catlife.Life(date, m, daylight.Day(5.4, 17.95, 12)).draw()
            ET.fromstring(f"<svg>{svg}</svg>")
            self.assertNotIn("<piece", svg)
            self.assertEqual(set(re.findall(r'href="#(cat\d+)"', svg)), set(re.findall(r'id="(cat\d+)"', svg)))
            for rule in m.rules:
                at = [float(p) for p in re.findall(r"([\d.]+)%\{", rule)]
                self.assertEqual((at, at[0], at[-1]), (sorted(at), 0, 100), rule[:60])
                if rule.startswith(".walkx{"):
                    xs = [int(x) for x in re.findall(r"translate\((-?\d+)px", rule)]
                    self.assertTrue(all(27 <= x <= 306 for x in xs), (date, xs))
                    self.assertEqual(xs[0], xs[-1])  # no jump where the loop begins again

    def test_poses_are_whole(self):
        for name, (rows, dx, dy) in lufria.POSES.items():
            self.assertEqual(len({len(r) for r in rows}), 1, name)
            self.assertLessEqual(set("".join(rows)), {".", *lufria.INK}, name)
            self.assertTrue(0 <= dy + len(rows) <= 3 and dx < -8 and dx + len(rows[0]) > 8, name)  # the feet are at (0, 0)
            whole = lufria._pixels(lufria.POSES[name])
            self.assertEqual({**lufria._pixels(lufria.part(name, above=-20)), **lufria._pixels(lufria.part(name, below=-20))}, whole, name)
        shut = {**lufria._pixels(lufria.POSES["stand"]), **lufria._pixels(lufria.changes("stand", "shut"))}
        self.assertEqual(shut, lufria._pixels(lufria.POSES["shut"]))
        for name in ("walk0", "walk2", "walk4", "walk6"):  # mirrored, the amber eye is on the left again
            turned = {**{(-x, y): ch for (x, y), ch in lufria._pixels(lufria.POSES[name]).items()}, **{(-x, y): ch for (x, y), ch in lufria._pixels(lufria.eyes_swapped(name)).items()}}
            at = [[x for (x, _), ch in turned.items() if ch == eye] for eye in "Ee"]
            self.assertLess(max(at[0]), min(at[1]), name)
        for name in ("play", "shy"):  # and so it is on those that look to the left
            at = [[x for (x, _), ch in lufria._pixels(lufria.turned(name)).items() if ch == eye] for eye in "Ee"]
            self.assertLess(max(at[0]), min(at[1]), name)
        for color, rows in catlife.MOODS.values():
            self.assertEqual(({len(r) for r in rows}, len(rows)), ({7}, 7))
        for name, (colors, rows) in catlife.THINGS.items():
            self.assertEqual((len({len(r) for r in rows}), set("".join(rows)) - {"."} - set(colors)), (1, set()), name)

    def test_the_mouth_is_shut_unless_it_sings_eats_or_is_surprised(self):
        def is_open(name):
            red = [sum(ch in "TDRr" for ch in row) for row in lufria.POSES[name].rows]
            scarf = next(i for i, n in enumerate(red) if n > 5)  # the mouth is in the rows above it
            return any(red[scarf - 5:scarf - 2])
        for name in lufria.POSES:
            if name.startswith(("stand", "shut", "walk", "wave", "edge", "doze", "hi", "play", "meal")):
                self.assertEqual(is_open(name), name in ("hi1", "hi2", "mealopen"), name)
        self.assertEqual({kind for kind, name in catlife.SHOWS.items() if name in ("laugh", "gasp", "leap", "hi1", "hi2")}, {"song", "oh"})


class Live(unittest.TestCase):
    def setUp(self):
        self.was = live_room.STORE, live_room.WEATHER
        live_room._drawn = None
        live_room.STORE = Cached(lambda: None, 600, initial=data.load())
        live_room.WEATHER = Cached(lambda: None, 600)

    def tearDown(self):
        live_room.STORE, live_room.WEATHER = self.was

    def test_the_clock_starts_at_the_moment_it_is_sent(self):
        """Works out each digit the way a browser does, at the start and later on."""
        now = dt.datetime(2026, 1, 2, 21, 3, 20, tzinfo=WIB)
        svg = room.live_clock(now)
        begun = float(re.search(r"step-end -([\d.]+)s", svg)[1])
        strips = {n: (int(d), int(s), int(px)) for n, d, s, px in
                  re.findall(r"animation-name:(lcd-\w);animation-duration:(\d+)s;animation-timing-function:steps\((\d+)\)\}@keyframes lcd-\w\{from\{transform:none\}to\{transform:translateY\(-(\d+)px\)", svg)}
        for later in (0, 39, 40, 41, 640, 3400, 10600, 86400, 200000):
            at = now + dt.timedelta(seconds=later)
            row = {n: int((begun + later) % d / d * s) for n, (d, s, _) in strips.items()}
            self.assertEqual((row["lcd-h"], row["lcd-t"], row["lcd-u"]), (at.hour, at.minute // 10, at.minute % 10), at)
        for n, (_, s, px) in strips.items():
            self.assertEqual(px, 6 * s, n)
            still = int(re.search(rf'class="lcd {n}" transform="translate\(0 -(\d+)\)"', svg)[1])
            self.assertEqual(still, 6 * {"lcd-h": 21, "lcd-t": 0, "lcd-u": 3}[n])

    def test_a_room_without_any_answer(self):
        now = dt.datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
        svg = live_room.picture(now)
        ET.fromstring(svg)
        self.assertNotIn(room.CLOCK, svg)
        self.assertIn("step-end -43200.1s", svg)

    def test_drawn_again_only_when_something_changed(self):
        drawn = []
        was, render_pixel.draw_room = render_pixel.draw_room, lambda *a, **k: drawn.append(1) or f"<svg>{room.CLOCK}</svg>"
        does, catlife.doing = catlife.doing, lambda *a: "work"
        try:
            for hour, minute, times in ((12, 0, 1), (12, 1, 1), (14, 30, 1), (17, 30, 2), (22, 0, 3), (22, 30, 3)):
                live_room.picture(dt.datetime(2026, 1, 2, hour, minute, tzinfo=WIB))
                self.assertEqual(len(drawn), times, (hour, minute))
            live_room.picture(dt.datetime(2026, 1, 3, 22, 30, tzinfo=WIB))
            self.assertEqual(len(drawn), 4)
            live_room.STORE.value = {**live_room.STORE.value, "commits": []}
            live_room.picture(dt.datetime(2026, 1, 3, 22, 31, tzinfo=WIB))
            self.assertEqual(len(drawn), 5)
            catlife.doing = lambda *a: "game"
            live_room.picture(dt.datetime(2026, 1, 3, 22, 32, tzinfo=WIB))
            self.assertEqual(len(drawn), 6)
        finally:
            render_pixel.draw_room, catlife.doing = was, does

    def test_the_server_keeps_its_data_fresh(self):
        """Commits every 30 minutes, the weather every 10, a look at the room every minute, and a failure changes nothing."""
        asked, turns, looks = [], [], []
        was = data.refresh, data.forecast, live_room.picture
        first = live_room.STORE.get()

        def refresh(cfg, had, cups):
            self.assertFalse(cups)
            asked.append(("commits", len(turns)))
            if len(turns) == 30:
                raise OSError("no network")
            return {**had, "commits": [{"n": len(turns)}]}

        def sleep(secs):
            turns.append(secs)
            if len(turns) == 65:
                raise KeyboardInterrupt

        data.refresh, data.forecast = refresh, lambda cfg, get=None: asked.append(("weather", len(turns)))
        live_room.picture = looks.append
        try:
            with self.assertRaises(KeyboardInterrupt):
                live_room.keep_fresh(sleep)
        finally:
            data.refresh, data.forecast, live_room.picture = was
        self.assertEqual(asked, [("commits", 0), ("weather", 10), ("weather", 20), ("commits", 30), ("weather", 40), ("weather", 50), ("commits", 60), ("weather", 60)])
        self.assertEqual((len(looks), set(turns)), (64, {60}))
        self.assertEqual(live_room.STORE.get(), {**first, "commits": [{"n": 60}]})

    def test_half_an_answer_is_not_used(self):
        was, live_room.quick = live_room.quick, lambda *a, **k: {"commits": [], "books": [["Go", 1]]}
        try:
            self.assertIsNone(live_room.fetch_store())
        finally:
            live_room.quick = was

    def test_readme_follows_the_setting(self):
        cfg, tally = data.config(), {"repos": 1}
        here = "https://example.test/live/room.svg"
        self.assertIn(f'src="{here}"', render_pixel.readme({**cfg, "live_room": here}, "1", tally))
        still = render_pixel.readme({**cfg, "live_room": ""}, "1", tally)
        self.assertIn(render_pixel.raw_room(cfg["user"]) + "room.svg", still)


if __name__ == "__main__":
    unittest.main()
