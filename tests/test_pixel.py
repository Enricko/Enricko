"""python3 -m unittest discover tests"""

import datetime as dt
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pixel import cards, data, font, portrait, room, trophies  # noqa: E402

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
    def reply(self, code, is_day):
        return lambda *a, **k: {"current": {"weather_code": code, "is_day": is_day},
                                "daily": {"sunrise": ["2026-01-01T22:30", "2026-01-02T22:30"], "sunset": ["2026-01-02T11:00", "2026-01-03T11:00"]}}

    def test_kinds(self):
        for code, kind in ((0, "clear"), (2, "partly"), (3, "cloudy"), (45, "fog"), (55, "rain"), (67, "rain"), (75, "snow"), (82, "rain"), (86, "snow"), (95, "storm"), (99, "storm")):
            self.assertEqual(data.kind_of(code), kind, code)

    def test_parts(self):
        noon = dt.datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
        dusk = dt.datetime(2026, 1, 2, 18, 20, tzinfo=WIB)  # 20 minutes after sunset
        late = dt.datetime(2026, 1, 2, 23, 0, tzinfo=WIB)
        self.assertEqual(data.weather(CFG, noon, self.reply(3, 1))["part"], "day")
        self.assertEqual(data.weather(CFG, dusk, self.reply(0, 0))["part"], "golden")
        self.assertEqual(data.weather(CFG, late, self.reply(61, 0)), {"kind": "rain", "part": "night", "city": "Testville"})

    def test_no_answer_is_no_weather(self):
        now = dt.datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
        for bad in (None, {}, {"error": True}, {"current": {}}):
            self.assertIsNone(data.weather(CFG, now, lambda *a, bad=bad, **k: bad))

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
        for part, kind in room.SKY:
            for view in ("volcano", "city"):
                ET.fromstring(room.draw({**base, "view": view, "weather": {"kind": kind, "part": part, "moon": 0.2}}))


if __name__ == "__main__":
    unittest.main()
