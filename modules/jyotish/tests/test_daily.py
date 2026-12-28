"""jyotish.daily on the stub driver, with "today" pinned to 2026-12-10 (the date test_jyotish reads the charts for)."""
import contextlib, io, subprocess, sys, unittest
from datetime import date, datetime, timedelta

from jyotish.daily import GRAHAS, counts_from, grahas_at, periods_at
from jyotish.jyotish import jd, main
from jyotish.readings import to_date
from jyotish.tests.test_jyotish import CHARTS, STUB, run

TODAY = "2026-12-10"
JD = jd(datetime(2026, 12, 10, 20))


def drv(*a):
    return subprocess.run([sys.executable, STUB, "unused", *map(str, a)], capture_output=True, text=True,
                          check=True).stdout


class Periods(unittest.TestCase):
    def test_today_matches_the_engine(self):
        r = run("seattle"); p = periods_at(r["mahadashas"], TODAY)
        for level in ("mahadasha", "antardasha", "pratyantardasha"):
            self.assertEqual(p[level]["lord"], r["current"][level])
            self.assertEqual(p[level]["days_remaining"], (to_date(p[level]["end"]) - date(2026, 12, 10)).days)
        self.assertEqual(p["next"]["start"], p["pratyantardasha"]["end"])

    def test_stored_lists_give_the_engine_dates(self):
        r = run("seattle")
        p = periods_at(r["mahadashas"], TODAY, r["antardashas_in_current_md"], r["pratyantardashas_in_current_ad"])
        self.assertEqual([p["pratyantardasha"]["start"], p["pratyantardasha"]["end"]],
                         r["current"]["pratyantardasha_window"])

    def test_period_boundary(self):
        mds = run("seattle")["mahadashas"]
        before = periods_at(mds, TODAY)
        turn = to_date(before["next"]["start"])
        last = periods_at(mds, turn - timedelta(days=1))
        self.assertEqual((last["pratyantardasha"]["lord"], last["pratyantardasha"]["days_remaining"]),
                         (before["pratyantardasha"]["lord"], 1))
        first = periods_at(mds, turn)
        self.assertEqual((first["pratyantardasha"]["lord"], first["pratyantardasha"]["start"]),
                         (before["next"]["lord"], turn.isoformat()))

    def test_beyond_the_stored_lists(self):
        r = run("seattle")
        d = to_date(r["antardashas_in_current_md"][-1]["end"]) + timedelta(days=400)  # in the next mahadasha
        p = periods_at(r["mahadashas"], d)
        self.assertNotEqual(p["mahadasha"]["lord"], r["current"]["mahadasha"])
        for level in ("mahadasha", "antardasha", "pratyantardasha"):
            self.assertTrue(to_date(p[level]["start"]) <= d < to_date(p[level]["end"]), level)

    def test_every_day_of_the_tree_has_its_periods(self):
        for name in CHARTS:
            mds = run(name)["mahadashas"]
            d, end = to_date(mds[0]["start"]), to_date(mds[-1]["end"])
            while d < end:
                p = periods_at(mds, d)
                self.assertIsNotNone(p, (name, d))
                d = to_date(p["pratyantardasha"]["end"]) if to_date(p["pratyantardasha"]["end"]) > d else None
            self.assertIsNone(periods_at(mds, end))
            self.assertIsNone(periods_at(mds, to_date(mds[0]["start"]) - timedelta(days=1)))
            # each side of every mahadasha change, where day rounding can leave a day uncovered
            for m in mds[:-1]:
                for d in (to_date(m["end"]) - timedelta(days=1), to_date(m["end"])):
                    self.assertIsNotNone(periods_at(mds, d), (name, d))


class Grahas(unittest.TestCase):
    def test_today(self):
        g = grahas_at(drv, JD)
        self.assertEqual(tuple(g), GRAHAS)
        self.assertEqual((g["Sun"]["sign"], g["Sun"]["nakshatra"], g["Sun"]["pada"], g["Sun"]["retro"]),
                         ("Vrischika", "Jyeshtha", 3, False))
        self.assertTrue(g["Saturn"]["retro"])
        self.assertFalse(g["RahuMean"]["retro"])
        self.assertAlmostEqual((g["KetuMean"]["lon"] - g["RahuMean"]["lon"]) % 360, 180, places=3)

    def test_counts(self):
        g = grahas_at(drv, JD)
        c = counts_from("Vrischika", None, g)
        self.assertEqual(c["Sun"], {"from_moon": 1, "from_lagna": None})
        self.assertEqual(counts_from("Dhanu", "Tula", g)["Sun"], {"from_moon": 12, "from_lagna": 2})


if __name__ == "__main__":
    unittest.main()
