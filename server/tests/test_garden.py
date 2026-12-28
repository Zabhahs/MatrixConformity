"""The login days, GET /api/me/garden and scene.garden. With UPROFILE_TEST_PG set the same run is repeated with
both stores in PostgreSQL. Run from server/: python -m unittest tests.test_garden -v"""
import datetime as dt
import json
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import garden
from examrunner.app import App
from garden import cultivation

BIRTH = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}


def at(text):
    return dt.datetime.fromisoformat(text + "+00:00")


class Garden(unittest.TestCase):
    pg = False

    def setUp(self):
        cfg = H.config(H.tempdir(self))
        if self.pg:
            cfg.db_path = cfg.profile_db_path = H.pg_database("examrunner_garden")
        cfg.astrolog = None
        self.app = App(cfg, http=H.FakeHTTP())
        self.app.quiet = True
        self.addCleanup(self.app.db.close)
        self.auth = {"Authorization": "Bearer " + self.call("POST", "/api/auth/dev", {"subject": "g"}, {})["token"]}

    def call(self, method, path, body=None, auth=None):
        st, out = self.app.dispatch(method, path, {}, self.auth if auth is None else auth,
                                    b"" if body is None else json.dumps(body).encode(), "application/json")
        self.assertEqual(st, 200, out)
        return out

    def account(self):
        return self.app.db.one("SELECT * FROM account")

    def rows(self):
        return [r["day"] for r in self.app.db.q("SELECT day FROM login_day ORDER BY day")]

    def test_one_row_for_each_local_day(self):
        self.assertEqual(self.rows(), [])  # signing in is not yet a signed-in request
        self.call("GET", "/api/me")
        self.call("GET", "/api/me")
        self.assertEqual(self.rows(), [dt.datetime.now(dt.timezone.utc).date().isoformat()])
        a = self.account()
        for t in ("2026-03-01T00:10:00", "2026-03-01T23:50:00", "2026-03-02T00:10:00"):
            garden.record(self.app.db, a, at(t))
        self.assertEqual(self.rows()[:2], ["2026-03-01", "2026-03-02"])
        self.assertEqual(len(self.rows()), 3)

    def test_local_date_follows_the_account_zone(self):
        now = at("2026-03-01T03:00:00")
        self.assertEqual(garden.local_date({"id": 1}, now).isoformat(), "2026-03-01")
        self.assertEqual(garden.local_date({"tz": "America/Los_Angeles"}, now).isoformat(), "2026-02-28")
        for tz in (None, "Not/AZone", "x" * 300):
            self.assertEqual(garden.local_date({"tz": tz}, now).isoformat(), "2026-03-01")

    def test_a_zone_stored_after_the_first_request(self):
        db = self.app.db
        if "tz" not in self.account().keys():
            db.x("ALTER TABLE account ADD COLUMN tz TEXT")
        garden.record(db, self.account(), at("2026-03-02T03:00:00"))  # no zone yet: the UTC date
        db.x("UPDATE account SET tz = ?", ("America/Los_Angeles",))
        a = self.account()
        garden.zone_set(db, a["id"], a["tz"])
        garden.record(db, a, at("2026-03-02T03:01:00"))
        lines = ["one", "two", "three", "four", "five"]
        five = dict(cultivation.load_maxims(), maxims=lines, counted_from="first_day")
        with mock.patch.object(cultivation, "load_maxims", return_value=five):
            m = garden.meters_and_maxim(db, a, at("2026-03-02T03:01:00"))
        self.assertEqual((self.rows(), m["meters"]["total"]["days"], m["maxim"]), (["2026-03-01"], 1, "one"))
        garden.record(db, a, at("2026-03-02T18:00:00"))
        self.assertEqual(self.rows(), ["2026-03-01", "2026-03-02"])

    def test_re_dating_leaves_a_row_whose_new_date_is_taken(self):
        a = self.account()
        for t in ("2026-03-01T12:00:00", "2026-03-02T03:00:00"):
            garden.record(self.app.db, a, at(t))
        garden.zone_set(self.app.db, a["id"], "America/Los_Angeles")
        self.assertEqual(self.rows(), ["2026-03-01", "2026-03-02"])

    def test_re_dating_keeps_a_run_of_days(self):
        a = self.account()
        for tz, hour, after in (("Asia/Tokyo", "20", ["02", "03", "04"]), ("America/Los_Angeles", "03", ["28", "01", "02"])):
            self.app.db.x("DELETE FROM login_day")
            for d in ("01", "02", "03"):
                garden.record(self.app.db, a, at("2026-03-%sT%s:00:00" % (d, hour)))
            garden.zone_set(self.app.db, a["id"], tz)
            days = garden.scene_input(self.app.db, a)["days"]
            self.assertEqual([d[-2:] for d in days], after, tz)
            self.assertEqual(cultivation.streak(days, days[-1]), 3, tz)

    def test_the_maxim_day_count_is_never_negative(self):
        data = {"maxims": ["one", "two", "three"], "counted_from": "first_day"}
        self.assertEqual(cultivation.maxim(data, "2026-03-02", "2026-03-01"), "one")

    def test_the_streak_breaks_and_the_total_stays(self):
        self.call("GET", "/api/me")
        a = self.account()
        self.app.db.x("DELETE FROM login_day")
        for d in ("01", "02", "03"):
            garden.record(self.app.db, a, at("2026-03-%sT10:00:00" % d))
        m = garden.meters_and_maxim(self.app.db, a, at("2026-03-03T12:00:00"))
        self.assertEqual([m["meters"][k]["days"] for k in ("total", "streak")], [3, 3])
        garden.record(self.app.db, a, at("2026-03-07T10:00:00"))
        m = garden.meters_and_maxim(self.app.db, a, at("2026-03-07T12:00:00"))
        self.assertEqual([m["meters"][k]["days"] for k in ("total", "streak")], [4, 1])
        self.assertEqual(m["meters"]["streak"]["words"], "1 day in a row")

    def test_the_route(self):
        out = self.call("GET", "/api/me/garden")  # works before there is any profile
        self.assertEqual(sorted(out), ["garden", "level", "maxim", "meters"])
        self.assertEqual(out["meters"]["total"], {"days": 1, "words": "1 day in the garden"})
        self.assertEqual((out["level"]["score"], out["level"]["number"], out["level"]["name"]), (1, 0, None))
        self.assertEqual(out["level"]["next"]["days"], 7)
        self.assertEqual((out["garden"]["days"], len(out["garden"]["plants"])), (1, 1))

    def test_today_carries_the_garden_and_tells_it_the_first_zone(self):
        """GET /api/me/today (examrunner/daily.py) with the real garden module, not a stand-in."""
        aid = self.account()["id"]
        self.app.db.x("INSERT INTO login_day(account_id, day, first_at) VALUES (?,?,?)",  # dated before a zone was known
                      (aid, "2026-03-02", "2026-03-02T03:00:00+00:00"))               # still 1 March in Los Angeles
        st, t = self.app.dispatch("GET", "/api/me/today", {"tz": "America/Los_Angeles"}, self.auth, b"", "application/json")
        self.assertEqual(st, 200, t)
        self.assertEqual((self.rows()[0], len(self.rows())), ("2026-03-01", 2))  # re-dated; and today's own row
        self.assertEqual(sorted(t["garden"]), ["level", "maxim", "meters"])
        self.assertEqual(t["garden"]["meters"]["total"]["days"], 2)
        self.assertEqual(t["garden"], garden.meters_and_maxim(self.app.db, self.account()))

    def test_no_maxim_is_made_up(self):
        empty = dict(cultivation.load_maxims(), maxims=[])
        with mock.patch.object(cultivation, "load_maxims", return_value=empty):
            self.assertIsNone(self.call("GET", "/api/me/garden")["maxim"])
        with mock.patch.object(cultivation, "load_maxims", return_value=dict(empty, maxims=["one", "two"])):
            self.assertEqual(self.call("GET", "/api/me/garden")["maxim"], "one")

    def test_the_scene_carries_the_garden(self):
        self.call("PUT", "/api/me/birth", BIRTH)
        sc = self.call("GET", "/api/me/scene")
        self.assertEqual(sc["garden"], self.call("GET", "/api/me/garden")["garden"])
        self.assertEqual(sc["garden"]["newest"]["day"], 1)


@unittest.skipUnless(H.PG, "UPROFILE_TEST_PG is not set (a PostgreSQL server URL)")
class GardenPostgres(Garden):
    pg = True


if __name__ == "__main__":
    unittest.main()
