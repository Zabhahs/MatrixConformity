"""Verified birth time: POST /api/me/birth/time, GET /api/me/birth/history and the source and version on the birth
routes (docs/modules/server.md, Birth data). The stub drivers know one time for each recorded birth, so a route
test either gives that time again or starts from a record without a time; the list of changes between two times is
tested on two sets of chart values. Run from server/: python -m unittest tests.test_birth_time"""
import datetime as dt
import json
import os
import shutil
import unittest

from tests import helpers as H  # first: it puts the modules on sys.path
from tests.test_daily import LA, SEATTLE_BIRTH, Day

from uprofile import adapter

from examrunner import birthrecord
from examrunner import db as dbmod

ROUTE = "/api/me/birth/time"
CERTIFICATE = {"time": "12:00", "time_source": "birth_certificate"}


class BirthTime(Day):
    def post(self, body):
        st, out = self.call("POST", ROUTE, body)
        self.assertEqual(st, 200, out)
        return out

    def jyotish_take(self):
        uid = self.app.db.one("SELECT subject_uid FROM account")["subject_uid"]
        return self.app.store.snapshot(uid, None, strict=False)["modules"]["jyotish"]["observation"]

    def test_versions_sources_and_history(self):
        self.assertEqual(self.get("/api/me/birth/history"), {"versions": []})
        st, first = self.call("PUT", "/api/me/birth", dict(SEATTLE_BIRTH, time_source="memory", time_uncertainty_min=30))
        self.assertEqual((st, first["version"], first["time_source"], first["time_attested_at"]), (200, 1, "memory", None))
        self.assertNotIn("time_sources", first)
        out = self.post(dict(CERTIFICATE, note="Seattle registry"))
        self.assertEqual(set(out), {"birth", "version", "jyotish", "babylonian", "changes"})
        self.assertEqual((out["version"], out["jyotish"], out["babylonian"]), (2, "computed", "computed"))
        self.assertEqual(out["changes"], {"jyotish": [], "babylonian": []})  # the same time: nothing moved
        b = out["birth"]
        self.assertEqual(b, self.get("/api/me/birth"))
        self.assertEqual((b["time_source"], b["time_uncertainty_min"], b["version"]), ("birth_certificate", 5, 2))
        self.assertEqual((b["date"], b["lat"], b["place_name"][:7]), ("1990-01-01", 47.6, "Seattle"))
        self.assertTrue(b["time_attested_at"])
        self.assertEqual(self.jyotish_take()["birth_time_sources"], 2)  # memory and the certificate agree
        self.post(CERTIFICATE)
        self.assertEqual(self.jyotish_take()["birth_time_sources"], 1)  # the same source again
        v = self.get("/api/me/birth/history")["versions"]
        self.assertEqual([x["version"] for x in v], [3, 2, 1])
        self.assertEqual(set(v[0]), {"version", "time", "time_source", "time_uncertainty_min", "created_at",
                                     "superseded_at"})
        self.assertEqual((v[2]["time_source"], v[2]["time_uncertainty_min"]), ("memory", 30))
        self.assertEqual([v[0]["superseded_at"], v[1]["superseded_at"], v[2]["superseded_at"]],
                         [None, v[0]["created_at"], v[1]["created_at"]])
        self.birth()  # the source is left out: stored as null
        self.assertEqual((self.get("/api/me/birth")["time_source"], self.get("/api/me/birth")["version"]), (None, 4))

    def test_a_time_on_a_record_without_one_and_the_day_card(self):
        self.birth(dict(SEATTLE_BIRTH, time=None))
        self.call("PUT", "/api/me/settings", {"tz": LA})  # the recorded day's zone
        card = self.get("/api/me/sky/babylonian")
        self.assertEqual(card["birth_version"], 1)
        out = self.post(CERTIFICATE)
        self.assertEqual(out["changes"]["jyotish"], [])  # there was no Jyotish chart to compare with
        changed = {c["field"]: c for c in out["changes"]["babylonian"]}
        self.assertEqual((changed["input_level"]["before"], changed["input_level"]["after"]),
                         ("date and place", "date, time and place"))
        self.assertTrue({"watch", "moon_star"} <= set(changed), changed)
        for c in changed.values():
            self.assertEqual(set(c), {"field", "label", "before", "after"})
        self.assertEqual(self.get("/api/me/sky/babylonian")["birth_version"], 2)
        self.assertEqual(self.get("/api/me/sky/jyotish")["birth_version"], 2)

    def test_the_note_is_text_and_cut(self):
        self.birth()
        st, out = self.call("POST", ROUTE, dict(CERTIFICATE, note=["x"]))
        self.assertEqual(st, 400, out)
        self.post(dict(CERTIFICATE, note="x" * 5000))
        self.assertEqual(len(self.app.db.one("SELECT time_source_note FROM birth")["time_source_note"]), 2000)

    def test_errors(self):
        st, out = self.call("POST", ROUTE, CERTIFICATE)
        self.assertEqual(st, 404, out)
        self.birth({"date": "1990-10-28", "time": "12:00", "place": {"query": "Seattle"}})
        for bad in ({"time": "25:00", "time_source": "memory"}, {"time_source": "memory"}, {"time": "12:00"},
                    {"time": "12:00", "time_source": "diary"}, dict(CERTIFICATE, note=3), dict(CERTIFICATE, fold=2),
                    dict(CERTIFICATE, time_uncertainty_min=-1)):
            st, out = self.call("POST", ROUTE, bad)
            self.assertEqual(st, 400, (bad, out))
        self.assertEqual(self.call("PUT", "/api/me/birth", dict(SEATTLE_BIRTH, time_source="diary"))[0], 400)
        st, out = self.call("POST", ROUTE, dict(CERTIFICATE, time="01:30"))  # the hour the clocks showed twice
        self.assertEqual((st, out["reason"]), (409, "ambiguous_local_time"), out)
        self.assertEqual([c["fold"] for c in out["candidates"]], [0, 1])
        self.assertEqual(self.get("/api/me/birth")["version"], 1)  # nothing was written
        self.assertEqual(self.post(dict(CERTIFICATE, time="01:30", fold=1))["birth"]["utc"], "1990-10-28T09:30Z")

    def test_agreement_of_two_sources(self):
        old = {"time": "12:00", "utc": None, "time_source": "memory", "time_uncertainty_min": 30}
        for new, source, n in (("12:30", "birth_certificate", 2), ("12:31", "birth_certificate", 1),
                               ("12:00", "memory", 1), ("12:00", "unknown", 1)):
            self.assertEqual(birthrecord.time_sources(old, {"time": new, "time_uncertainty_min": 5}, source), n, new)
        self.assertEqual(birthrecord.time_sources(dict(old, time_source=None), old, "family"), 1)

    def test_the_list_of_changes(self):
        def values(lagna, end, pada, omens, day):
            return {"jyotish.lagna": lagna, "jyotish.moon_sign": "Kumbha",
                    "jyotish.positions.Moon": {"nakshatra": "Shatabhisha", "pada": pada},
                    "jyotish.periods.mahadasha": [{"lord": "Rahu", "start": "1990-01-01", "end": end},
                                                  {"lord": "Jupiter", "start": end, "end": "2040-01-01"}],
                    "jyotish.saturn.sade_sati_cycles": [{"start": "2020-01-24", "end": "2028-02-23"}],
                    "babylonian.input_level": "full", "babylonian.day": day, "babylonian.month": "Tebetu",
                    "babylonian.calendar.se_year": 2300, "babylonian.omens": omens}

        day = {"part": "day", "watch": "middle"}
        out = birthrecord.changes(values("Kumbha", "2031-05-02", 3, ["TCL6-14-OBV27-MOON"], 3),
                                  values("Meena", "2031-04-11", 3, ["TCL6-14-OBV28-SUN"], 4),
                                  dt.date(2026, 12, 10), day, {"part": "night", "watch": "first"})
        j = {c["field"]: c for c in out["jyotish"]}
        self.assertEqual(j["lagna"], {"field": "lagna", "label": "Rising sign", "before": "Aquarius (Kumbha)",
                                      "after": "Pisces (Meena)"})
        self.assertEqual(j["mahadasha_2"], {"field": "mahadasha_2", "label": "Start of the Jupiter period",
                                            "before": "2031-05-02", "after": "2031-04-11", "shift_days": -21})
        self.assertEqual(set(j), {"lagna", "mahadasha_2", "dasha_balance", "running_mahadasha", "running_antardasha",
                                  "running_pratyantardasha"})  # unchanged facts are left out
        b = {c["field"]: (c["before"], c["after"]) for c in out["babylonian"]}
        self.assertEqual(b["watch"], ("the middle watch of the day", "the first watch of the night"))
        self.assertEqual(b["omen_TCL6-14-OBV27-MOON"], ("selected", "not selected"))
        self.assertEqual(b["omen_TCL6-14-OBV28-SUN"], ("not selected", "selected"))
        self.assertIn("4 ", b["babylonian_day"][1])
        for word in ("confidence", "score", "strength"):
            self.assertNotIn(word, json.dumps(out))


class Migration(unittest.TestCase):
    def test_a_birth_row_from_before_is_version_1(self):
        d = H.tempdir(self)
        older = os.path.join(d, "older")
        os.makedirs(older)
        for name in sorted(os.listdir(dbmod.MIGRATIONS)):
            if name < "0007":
                shutil.copy(os.path.join(dbmod.MIGRATIONS, name), older)
        path = H.pg_database() if H.PG_ALL else os.path.join(d, "old.sqlite")
        conn = adapter.connect(path)
        adapter.migrate(conn, older, dbmod.VERSION_TABLE)
        conn.execute("INSERT INTO account(subject_uid, created_at) VALUES ('u-old', '2026-01-01T00:00:00Z')")
        conn.execute("INSERT INTO birth(account_id, date, time, updated_at) "
                     "SELECT id, '1990-01-01', '12:00', '2026-01-01T00:00:00Z' FROM account")
        conn.commit()
        conn.close()
        db = dbmod.DB(path)
        self.addCleanup(db.close)
        row = db.one("SELECT * FROM birth")
        self.assertEqual((row["version"], row["time"], row["time_source"]), (1, "12:00", None))
        self.assertEqual(db.q("SELECT * FROM birth_history"), [])


if __name__ == "__main__":
    unittest.main()
