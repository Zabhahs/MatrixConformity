"""The two day cards, GET /api/me/sky/{babylonian,jyotish} (docs/modules/server.md, The day), on the stub drivers'
recorded day 2026-12-10. Run from server/: python -m unittest tests.test_sky"""
import json
import threading
import unittest
from unittest import mock

from examrunner.app import App
from tests import helpers as H
from tests.test_daily import LA, Day

KEYS = {"kind", "local_date", "title", "summary", "computed_for", "sections", "insights", "birth_version"}
SEATTLE = {"name": "Seattle", "lat": 47.6, "lon": -122.3}
SYDNEY_BIRTH = {"date": "1985-07-13", "time": "06:30", "place": {"query": "Sydney"}}


class Cards(Day):
    def card(self, kind, **query):
        return self.get("/api/me/sky/" + kind, **query)

    def check_shape(self, c):
        self.assertEqual(set(c), KEYS)
        self.assertIn(c["birth_version"], (None, 1))
        self.assertEqual(set(c["computed_for"]), {"name", "lat", "lon"})
        for s in c["sections"]:
            self.assertEqual(set(s), {"id", "title", "facts"})
            for f in s["facts"]:
                self.assertLessEqual({"label", "value"}, set(f))
                self.assertLessEqual(set(f), {"label", "value", "note"})
                self.assertTrue(all(isinstance(v, str) and v for v in f.values()), f)  # words, no raw numbers
        text = json.dumps(c)
        for word in ('"strength"', '"fidelity"', '"rank"', '"score"', "omen"):
            self.assertNotIn(word, text)

    def ids(self, c):
        return [s["id"] for s in c["sections"]]

    def test_babylonian_without_birth_data_is_read_at_babylon(self):
        c = self.card("babylonian", date="2026-12-10")
        self.check_shape(c)
        self.assertEqual(c["computed_for"], {"name": "Babylon", "lat": 32.5, "lon": 44.4})
        self.assertEqual(self.ids(c), ["calendar", "moon", "planets", "visibility", "eclipses", "seasons"])
        self.assertEqual(c["insights"], [])

    def test_both_cards_with_birth_data(self):
        self.birth()
        self.call("PUT", "/api/me/settings", {"tz": LA})
        b, j = self.card("babylonian"), self.card("jyotish")
        for c in (b, j):
            self.check_shape(c)
            self.assertEqual(c["local_date"], "2026-12-10")
        self.assertEqual(self.ids(b), ["calendar", "moon", "planets", "visibility", "eclipses", "seasons",
                                       "beside_your_birth"])
        self.assertEqual(self.ids(j), ["periods", "saturn", "grahas", "counted_from_birth"])
        self.assertEqual(j["computed_for"]["lat"], 47.6)
        self.assertTrue(j["insights"])
        self.assertEqual({(c["group"], "jyotish" in c["modules"]) for c in j["insights"]}, {("timing", True)})
        shown = self.get("/api/me/insights")["groups"]["timing"]
        self.assertEqual(set(j["insights"][0]), set(shown[0]))

    def test_a_card_asked_during_a_birth_change_is_made_from_the_new_chart(self):
        self.birth()
        self.call("PUT", "/api/me/settings", {"tz": LA, "home_place": SEATTLE})
        real, asked = self.app.pipeline.birth, []

        def birth(*args, **kw):  # the new row is written, its readings are not: a card is asked for now
            t = threading.Thread(target=self.card, args=("jyotish",))
            t.start()
            t.join(1)
            asked.append(t)
            return real(*args, **kw)

        with mock.patch.object(self.app.pipeline, "birth", birth):
            self.birth(SYDNEY_BIRTH)
        asked[0].join(30)
        stored = self.card("jyotish")
        self.app.db.x("DELETE FROM daily_card")
        self.assertEqual(stored, self.card("jyotish"))

    def test_a_date_no_period_covers_has_no_timing_cards(self):
        self.birth()
        self.call("PUT", "/api/me/settings", {"tz": LA})
        with mock.patch("examrunner.sky._periods", lambda values, day: None):
            c = self.card("jyotish")
        self.assertEqual((c["summary"], c["insights"]), ("No listed period covers this date.", []))

    def test_the_sunset_says_whose_and_on_which_clock(self):
        def note():
            days = self.card("babylonian")["sections"][0]["facts"]
            return next(f["note"] for f in days if f["label"] == "The day changes")
        self.call("PUT", "/api/me/settings", {"tz": LA})
        self.birth()
        self.assertEqual(note(), "sunset at " + self.get("/api/me/birth")["place_name"])  # the birth place's zone
        self.call("PUT", "/api/me/settings", {"home_place": SEATTLE})  # its zone is looked up: "UTC" here
        self.assertEqual(note(), "sunset at Seattle, on your clock (%s)" % LA)
        self.app.tz.zone = lambda place: LA
        self.app.db.x("DELETE FROM daily_card")
        self.assertEqual(note(), "sunset at Seattle")

    def test_errors(self):
        for path in ("babylonian", "jyotish"):
            st, out = self.call("GET", "/api/me/sky/" + path, date="10-12-2026")
            self.assertEqual(st, 400, out)
        st, out = self.call("GET", "/api/me/sky/jyotish")
        self.assertEqual((st, out["reason"]), (409, "birth_time_and_place_needed"))
        self.birth({"date": "1990-01-01", "time": None, "place": {"query": "Seattle"}})
        self.assertEqual(self.call("GET", "/api/me/sky/jyotish")[0], 409)

    def test_no_driver(self):
        self.app = App(H.config(H.tempdir(self), jyotish=False, babylonian=False))
        self.app.clock = lambda: self.now
        self.token = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "a"}', "application/json")[1]["token"]
        self.birth()
        for kind in ("babylonian", "jyotish"):
            st, out = self.call("GET", "/api/me/sky/" + kind)
            self.assertEqual((st, out["reason"]), (503, "engine_unavailable"), out)
        t = self.get("/api/me/today")
        self.assertEqual({k: v["reason"] for k, v in t["sky"].items()},
                         {"babylonian": "engine_unavailable", "jyotish": "engine_unavailable"})

    def test_stable_across_calls_until_the_birth_record_changes(self):
        self.birth()
        self.call("PUT", "/api/me/settings", {"tz": LA, "home_place": SEATTLE})
        first = self.card("jyotish")
        self.app.db.x("UPDATE daily_card SET payload = ?", (json.dumps(dict(first, title="as first shown")),))
        self.assertEqual(self.card("jyotish")["title"], "as first shown")
        self.assertEqual(len(self.app.db.q("SELECT * FROM activity WHERE kind = 'sky_jyotish'")), 1)
        self.birth(SYDNEY_BIRTH)
        second = self.card("jyotish")
        self.assertEqual(second["title"], first["title"])
        self.assertNotEqual(second["sections"], first["sections"])
        self.assertEqual((first["birth_version"], second["birth_version"]), (1, 2))
        self.assertEqual(len(self.app.db.q("SELECT * FROM daily_card")), 1)


if __name__ == "__main__":
    unittest.main()
