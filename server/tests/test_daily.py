"""GET /api/me/today, PUT /api/me/settings, the account's local date and the sliding sign-in (docs/modules/server.md,
The day). "Now" is pinned through app.clock to 2026-12-10, the day the stub drivers have recorded.
Run from server/: python -m unittest tests.test_daily"""
import datetime as dt
import json
import sys
import types
import unittest
from unittest import mock

from examrunner.app import App, _hash
from tests import helpers as H

NOW = dt.datetime(2026, 12, 10, 20, tzinfo=dt.timezone.utc)
SEATTLE_BIRTH = {"date": "1990-01-01", "time": "12:00", "place": {"query": "Seattle"}}
LA = "America/Los_Angeles"


class Day(unittest.TestCase):
    """An app, a signed-in person and a pinned clock (test_sky uses it too)."""

    def setUp(self):
        self.app = App(H.config(H.tempdir(self)))
        self.now = NOW
        self.app.clock = lambda: self.now
        self.app.tz.zone = lambda place: "UTC"  # the static lookup names no zone for bare coordinates
        self.token = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "a"}', "application/json")[1]["token"]

    def call(self, method, path, body=None, **query):
        return self.app.dispatch(method, path, query, {"Authorization": "Bearer " + self.token},
                                 json.dumps(body).encode() if body is not None else b"", "application/json")

    def get(self, path, **query):
        st, out = self.call("GET", path, **query)
        self.assertEqual(st, 200, out)
        return out

    def birth(self, body=SEATTLE_BIRTH):
        st, out = self.call("PUT", "/api/me/birth", body)
        self.assertEqual(st, 200, out)


class Today(Day):
    def test_keys_with_an_empty_profile(self):
        t = self.get("/api/me/today")
        # other tracks add keys of their own (the garden's is the first)
        self.assertEqual(set(t) - {"garden"}, {"local_date", "tz", "soul", "sky", "nudge", "settings", "course", "hands"})
        self.assertEqual((t["local_date"], t["tz"]), ("2026-12-10", "UTC"))
        self.assertEqual(t["nudge"], {"id": "BIRTH-DATA", "text": "Add your birth date", "href": "#/birth"})
        self.assertEqual(t["soul"], {"stage": None, "moved_since_yesterday": False})
        self.assertEqual(t["settings"], {"tz": None, "home_place": None, "presentation": None})
        self.assertEqual(set(t["sky"]), {"babylonian", "jyotish"})
        self.assertTrue(t["sky"]["babylonian"]["ready"])
        self.assertEqual(t["sky"]["jyotish"], {"ready": False, "summary": None, "reason": "birth_time_and_place_needed"})

    def test_with_a_birth_record(self):
        self.birth()
        t = self.get("/api/me/today", tz=LA)
        self.assertIsInstance(t["soul"]["stage"], str)
        self.assertTrue(t["soul"]["moved_since_yesterday"])  # nothing was in the profile a day earlier
        self.assertEqual(set(t["nudge"]), {"id", "text", "href"})
        self.assertTrue(t["sky"]["jyotish"]["ready"], t["sky"])
        for kind in ("babylonian", "jyotish"):
            self.assertEqual(t["sky"][kind]["summary"], self.get("/api/me/sky/" + kind)["summary"])

    def test_the_two_about_you_answers_come_before_the_insight_nudge(self):
        self.birth()
        self.assertEqual(self.get("/api/me/today")["nudge"],
                         {"id": "ABOUT-YOU", "text": "Tell us two things about you", "href": "#/birth"})
        st, out = self.call("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
        self.assertEqual(st, 200, out)
        self.assertNotIn(self.get("/api/me/today")["nudge"]["id"], ("ABOUT-YOU", "BIRTH-DATA"))

    def moved(self, tz, asked, *entered):
        """Birth data entered at each time of `entered`, then Today in `tz` at `asked` (all UTC, December 2026)."""
        def utc(day, hour, minute=0):
            return dt.datetime(2026, 12, day, hour, minute, tzinfo=dt.timezone.utc)
        for when in entered:
            with mock.patch("examrunner.app.now_iso", lambda w=utc(*when): w.strftime("%Y-%m-%dT%H:%M:%SZ")):
                self.birth()
        self.now = utc(*asked)
        return self.get("/api/me/today", tz=tz)["soul"]["moved_since_yesterday"]

    def test_moved_when_first_made_on_the_9th_and_changed_that_day(self):
        self.assertTrue(self.moved("UTC", (10, 12), (9, 8), (9, 20)))

    def test_moved_when_entered_yesterday_evening_in_los_angeles(self):
        self.assertTrue(self.moved(LA, (10, 20), (10, 2)))  # 9 Dec 18:00 there

    def test_moved_when_entered_this_morning_in_tokyo(self):
        self.assertTrue(self.moved("Asia/Tokyo", (10, 22), (10, 21)))  # 11 Dec 06:00 there, asked 07:00

    def test_not_moved_for_an_older_profile(self):
        self.assertFalse(self.moved("UTC", (10, 12), (1, 12)))

    def test_yesterday_is_cut_at_the_instant_not_the_utc_date(self):
        self.assertFalse(self.moved(LA, (10, 20), (9, 5)))  # 8 Dec 21:00 there, the same UTC date as its midnight

    def test_without_the_garden_there_is_no_key(self):
        with mock.patch.dict(sys.modules, {"examrunner.garden": None}):
            self.assertNotIn("garden", self.get("/api/me/today", tz=LA))

    def test_the_garden_is_told_the_first_zone_and_adds_its_key(self):
        told, shown = [], {"meters": [], "level": 1, "maxim": "m"}
        fake = types.SimpleNamespace(zone_set=lambda db, aid, tz: told.append((aid, tz)),
                                     meters_and_maxim=lambda db, account, now=None: dict(shown, tz=account["tz"]))
        with mock.patch.dict(sys.modules, {"examrunner.garden": fake}):
            self.assertEqual(self.get("/api/me/today", tz=LA)["garden"], dict(shown, tz=LA))
            self.get("/api/me/today", tz="Europe/Vienna")
            self.call("PUT", "/api/me/settings", {"tz": "UTC"})
            self.assertEqual(told, [(1, LA)])
            self.app.db.x("UPDATE account SET tz = NULL")
            self.call("PUT", "/api/me/settings", {"tz": "UTC"})
            self.assertEqual(told, [(1, LA), (1, "UTC")])

    def test_the_export_carries_settings_history_and_activity(self):
        self.birth()
        self.call("PUT", "/api/me/settings", {"tz": LA})
        self.get("/api/me/sky/babylonian")
        out = self.get("/api/me/export")
        self.assertEqual(out["settings"], {"tz": LA, "home_place": None, "presentation": None})
        self.assertEqual(out["birth_history"], self.get("/api/me/birth/history")["versions"])
        self.assertEqual([(a["local_date"], a["kind"], a["ref"], bool(a["at"])) for a in out["activity"]],
                         [("2026-12-10", "sky_babylonian", "2026-12-10", True)])

    def test_zone_stored_refused_and_the_local_date(self):
        self.now = dt.datetime(2026, 12, 10, 3, tzinfo=dt.timezone.utc)  # still the 9th in Los Angeles
        self.assertEqual(self.get("/api/me/today")["local_date"], "2026-12-10")
        t = self.get("/api/me/today", tz=LA)
        self.assertEqual((t["local_date"], t["tz"], t["settings"]["tz"]), ("2026-12-09", LA, LA))
        for bad in ("Mars/Olympus", "Europe", "+02:00"):
            st, out = self.call("GET", "/api/me/today", tz=bad)
            self.assertEqual(st, 400, bad)
        self.assertEqual(self.get("/api/me/today")["tz"], LA)

    def test_outputs_read_the_local_date_and_keep_this_evenings_entries(self):
        self.birth()  # observed now, by the real clock: after the pinned local date
        self.call("PUT", "/api/me/settings", {"tz": LA})
        out = self.get("/api/me/insights")
        self.assertEqual(out["as_of"], "2026-12-10")
        self.assertTrue(out["groups"]["timing"])
        self.assertEqual(self.get("/api/me/writeup")["as_of"], "2026-12-10")
        self.get("/api/me/scene")
        self.assertEqual(self.get("/api/me/export")["birth"]["date"], "1990-01-01")


class Settings(Day):
    def test_round_trip_and_errors(self):
        home = {"name": "Seattle", "lat": 47.6, "lon": -122.3}
        st, s = self.call("PUT", "/api/me/settings", {"tz": LA, "home_place": home, "presentation": "list"})
        self.assertEqual(st, 200, s)
        self.assertEqual(s, {"tz": LA, "home_place": dict(home, geonameid=None), "presentation": "list"})
        self.assertEqual(self.get("/api/me/today")["settings"], s)
        for bad in ({"tz": "Nowhere/Here"}, {"tz": None}, {"presentation": "grid"}, {"home_place": "Vienna"},
                    {"home_place": {}}, {"home_place": {"lat": 91, "lon": 0}}, {"tz": "UTC", "presentation": 1}):
            st, out = self.call("PUT", "/api/me/settings", bad)
            self.assertEqual(st, 400, (bad, out))
        self.app.geo.get = lambda gid: None  # a geocoder with ids, and none of this one
        st, out = self.call("PUT", "/api/me/settings", {"home_place": {"geonameid": 5}})
        self.assertEqual(st, 422, out)
        self.assertEqual(self.call("PUT", "/api/me/settings", {})[1], s)  # nothing was changed by the refusals
        st, s = self.call("PUT", "/api/me/settings", {"home_place": None, "presentation": None})
        self.assertEqual(s, {"tz": LA, "home_place": None, "presentation": None})


    def test_the_home_place_name_is_text_and_cut(self):
        place = {"lat": 47.6, "lon": -122.3}
        for bad in (5, ["x"], {"a": 1}, False):
            st, out = self.call("PUT", "/api/me/settings", {"home_place": dict(place, name=bad)})
            self.assertEqual(st, 400, (bad, out))
        st, s = self.call("PUT", "/api/me/settings", {"home_place": dict(place, name="x" * 500)})
        self.assertEqual((st, len(s["home_place"]["name"])), (200, 200))


class Renewal(Day):
    def expires(self):
        row = self.app.db.one("SELECT expires_at FROM auth_session WHERE token_hash = ?", (_hash(self.token),))
        return dt.datetime.fromisoformat(row["expires_at"])

    def test_under_half_its_life_left_the_session_is_extended_once(self):
        first = self.expires()
        self.get("/api/me")
        self.assertEqual(self.expires(), first)
        near = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=14)
        self.app.db.x("UPDATE auth_session SET expires_at = ?", (near.isoformat(),))
        self.get("/api/me")
        self.assertEqual(self.expires(), near + dt.timedelta(days=30))
        self.get("/api/me")
        self.assertEqual(self.expires(), near + dt.timedelta(days=30))

    def test_an_expired_session_is_not_renewed(self):
        self.app.db.x("UPDATE auth_session SET expires_at = ?",
                      ((dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=1)).isoformat(),))
        self.assertEqual(self.call("GET", "/api/me")[0], 401)


class Migration(Day):
    def test_a_fresh_store_has_the_daily_tables(self):
        for table in ("activity", "sky_cache", "daily_card"):
            self.assertEqual(self.app.db.q("SELECT * FROM %s" % table), [])
        self.app.db.q("SELECT tz, home_place_name, home_lat, home_lon, home_geonameid, presentation FROM account")
        self.assertIn(6, [r[0] for r in self.app.db.q("SELECT version FROM runner_schema_migration")])


if __name__ == "__main__":
    unittest.main()
