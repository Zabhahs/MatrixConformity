"""Birth data (implementation_plan.md D6, D7): the Babylonian reading is computed on every submission
from what is given and ingested as kind "babylonian"; with time and place Jyotish is computed as well,
and the two readings complement each other: both are gathered for the outputs.
Charts: the ones the Babylonian stub driver has recorded (Seattle 1990-01-01, Sydney 1985-07-13,
Mumbai 2001-03-21). Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import outputs
from examrunner.app import App

SEATTLE_FULL = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}


class BabylonianBirth(unittest.TestCase):
    def setUp(self, **cfg):
        self.app = App(H.config(H.tempdir(self), **cfg), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        st, out = self.call("POST", "/api/auth/dev", {"subject": "bab"})
        self.token = out["token"]

    def call(self, method, path, body=None, query=None):
        headers = {"Authorization": "Bearer " + self.token} if getattr(self, "token", None) else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    def export(self):
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        return ex

    def gathered_keys(self, ex):
        return set(outputs.gathered(ex["profile_loose"]).keys)

    def test_date_only(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": None, "place": None})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"]), ("babylonian", "date"))
        self.assertEqual(b["jyotish"], "not run: birth time and place unknown; Babylonian reading computed")
        self.assertEqual((b["place_name"], b["lat"], b["lon"], b["tz"], b["utc"]), (None, None, None, None, None))
        st, g = self.call("GET", "/api/me/birth")
        self.assertEqual((g["date"], g["place_name"], g["lat"], g["tz"]), ("1990-01-01", None, None, None))
        ex = self.export()
        bab = ex["profile"]["modules"]["babylonian"]
        self.assertEqual(bab["values"]["babylonian.input_level"], "date")
        # worked out from the Sun's position when the vessel is opened (Build plan group 2): not stored, in the export's
        # readings block and the gather
        self.assertNotIn("babylonian.sun_sign", bab["values"])
        self.assertEqual(ex["readings"]["babylonian.sun_sign"]["value"], bab["values"]["babylonian.positions.Sun"]["sign"])
        self.assertIn("babylonian.sun_sign", self.gathered_keys(ex))
        self.assertIn("babylonian.positions.Moon", bab["values"])
        self.assertEqual(bab["observation"]["confidence"], 0.4)
        self.assertEqual(bab["observation"]["instrument"], "babylonian")
        self.assertNotIn("jyotish", ex["profile"]["modules"])
        subj = ex["profile"]["modules"]["subject"]["values"]
        self.assertEqual(subj["subject.birth.date"], "1990-01-01")
        for k in ("place", "lat", "lon", "tz"):
            self.assertNotIn("subject.birth." + k, subj)
        keys = self.gathered_keys(ex)
        self.assertIn("babylonian.input_level", keys)
        # every reading of the sky is a key (docs/VISION.md, fifteenth statement); nothing is named extra
        self.assertIn("babylonian.calendar.dates", keys)
        self.assertFalse([k for k in keys if ".extra" in k])

    def test_date_and_place_without_time(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1985-07-13", "time": None, "place": {"query": "Sydney"}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"], b["tz"]), ("babylonian", "date_place", "Australia/Sydney"))
        self.assertEqual(b["jyotish"], "not run: birth time unknown; Babylonian reading computed")
        bab = self.export()["profile"]["modules"]["babylonian"]
        self.assertEqual(bab["values"]["babylonian.input_level"], "date_place")
        self.assertEqual(bab["observation"]["confidence"], 0.45)

    def test_place_omitted_is_date_only(self):  # no place key at all; {} the same
        st, b = self.call("PUT", "/api/me/birth", {"date": "2001-03-21"})
        self.assertEqual((st, b["chart"], b["chart_level"]), (200, "babylonian", "date"), b)
        st, b = self.call("PUT", "/api/me/birth", {"date": "2001-03-21", "place": {}})
        self.assertEqual((st, b["chart"], b["chart_level"]), (200, "babylonian", "date"), b)

    def test_full_birth_runs_both(self):
        """Full birth data: Jyotish and the Babylonian reading at the full level (the stub has the full
        Seattle chart recorded: --date 1990-01-01 --time 12:00 --tz America/Los_Angeles --lat 47.6 --lon -122.3)."""
        st, b = self.call("PUT", "/api/me/birth", SEATTLE_FULL)
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"], b["jyotish"], b["babylonian"]),
                         ("jyotish", "full", "computed", "computed"))
        self.assertEqual(b["charts"], ["jyotish", "babylonian"])
        ex = self.export()
        bab = ex["profile"]["modules"]["babylonian"]
        self.assertEqual(bab["values"]["babylonian.input_level"], "full")
        self.assertEqual(bab["observation"]["confidence"], 0.55)
        g = outputs.gathered(ex["profile_loose"])
        self.assertEqual(g.get("babylonian.frame.known"), "full")
        self.assertIsNotNone(g.get("jyotish.frame.ecliptic_tilt"))
        self.assertIn("jyotish.lagna", g.keys)
        self.assertIn("babylonian.input_level", g.keys)
        self.assertEqual(g.get("babylonian.input_level"), "full")
        fired = {a["id"] for grp in ex["insights"]["groups"].values() for a in grp}
        self.assertIn("BAB-SKY", fired)
        self.assertTrue(any(i.startswith("JY-") for i in fired), fired)
        self.assertNotIn("NEXT-BABYLONIAN-TO-JYOTISH", fired)

    def test_full_birth_after_date_only_complements(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "place": None})
        self.assertEqual((b["chart"], b["charts"]), ("babylonian", ["babylonian"]), b)
        st, b = self.call("PUT", "/api/me/birth", SEATTLE_FULL)
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"], b["jyotish"]), ("jyotish", "full", "computed"))
        ex = self.export()
        # worked out from the ascendant when the vessel is opened (Build plan group 2): in the readings block, not stored
        self.assertNotIn("jyotish.lagna", ex["profile"]["modules"]["jyotish"]["values"])
        self.assertIn("jyotish.lagna", ex["readings"])
        # the gather the insights and write-up read has both readings; the latest Babylonian take is the full one
        g = outputs.gathered(ex["profile_loose"])
        self.assertIn("jyotish.lagna", g.keys)
        self.assertEqual(g.get("babylonian.input_level"), "full")
        self.assertEqual(len(g.history.get("babylonian") or []), 1)  # the date-only take, as history
        mods = {m for grp in ex["insights"]["groups"].values() for a in grp for m in a.get("modules") or []}
        self.assertIn("babylonian", mods)
        self.assertIn("jyotish", mods)
        ids = [s["id"] for s in ex["writeup"]["sections"]]
        self.assertEqual(ids.index("babylonian"), ids.index("timing") + 1)
        subj = ex["profile"]["modules"]["subject"]["values"]
        self.assertEqual((subj["subject.birth.place"], subj["subject.birth.tz"]),
                         ("Seattle, King County, Washington, United States", "America/Los_Angeles"))

    def test_date_only_after_full_adds_a_babylonian_take(self):
        """A date-only birth after a full one: the Babylonian take at the date level is the latest (the
        main observation); the Jyotish chart of the earlier birth data no longer holds and is cleared
        (as test_review_fixes)."""
        st, b = self.call("PUT", "/api/me/birth", SEATTLE_FULL)
        self.assertEqual(b["charts"], ["jyotish", "babylonian"], b)
        jy_before = self.export()["profile"]["modules"]["jyotish"]
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "place": None})
        self.assertEqual((st, b["chart"], b["chart_level"], b["charts"]), (200, "babylonian", "date", ["babylonian"]), b)
        ex = self.export()
        self.assertNotEqual(ex["profile"]["modules"]["jyotish"], jy_before)
        self.assertFalse(ex["profile"]["modules"]["jyotish"].get("values"))
        bab = ex["profile"]["modules"]["babylonian"]
        self.assertEqual(bab["values"]["babylonian.input_level"], "date")
        g = outputs.gathered(ex["profile_loose"])
        self.assertEqual(g.get("babylonian.input_level"), "date")
        self.assertNotIn("jyotish.lagna", g.keys)
        fired = {a["id"] for grp in ex["insights"]["groups"].values() for a in grp}
        self.assertIn("BAB-SKY", fired)
        self.assertIn("NEXT-BABYLONIAN-TO-JYOTISH", fired)  # no Jyotish reading for this birth data

    def test_time_without_place(self):
        """A time with no place and no zone is stored; the reading is the date level."""
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "place": None})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["time"], b["utc"], b["chart"], b["chart_level"]), ("12:00", None, "babylonian", "date"))
        self.assertEqual(b["jyotish"], "not run: birth place unknown; Babylonian reading computed")

    def test_engine_arguments(self):
        """What reaches the engine for each combination (the zone-only charts are not recorded, so the
        engine is replaced here)."""
        seen = []

        def fake(args):
            seen.append(args)
            raise SystemExit(2)
        cases = [({"date": "1990-01-01", "tz": "America/Los_Angeles"}, ["--tz", "America/Los_Angeles"]),
                 ({"date": "1990-01-01", "time": "12:00", "tz": "America/Los_Angeles"},
                  ["--tz", "America/Los_Angeles", "--time", "12:00"]),
                 ({"date": "1990-01-01", "time": "12:00", "utc_offset": "-08:00"}, ["--tz", "UTC-08:00", "--time", "12:00"]),
                 ({"date": "1985-07-13", "place": {"query": "Sydney"}},
                  ["--tz", "Australia/Sydney", "--lat", "-33.87", "--lon", "151.21"]),
                 ({"date": "1985-07-13", "time": "06:30", "place": {"query": "Sydney"}},
                  ["--tz", "Australia/Sydney", "--lat", "-33.87", "--lon", "151.21", "--time", "06:30"])]
        with mock.patch("babylonian.cli.main", fake):
            for body, tail in cases:
                st, b = self.call("PUT", "/api/me/birth", body)
                self.assertEqual(st, 200, b)
                self.assertTrue(b["babylonian"].startswith("failed: "), b)
                a = seen[-1]
                self.assertEqual(a[a.index("--date") + 1], body["date"])
                rest = a[a.index("--out") + 2:]
                if "--ephe" in rest:
                    rest = rest[2:]
                self.assertEqual(rest, tail, body)
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "tz": "America/Los_Angeles"})
        self.assertEqual(b["utc"], "1990-01-01T20:00Z")

    def test_validation(self):
        for body in ({"date": "1990-13-01"}, {"place": None}, {"date": "1990-01-01", "time": "noon"},
                     {"date": "1990-01-01", "place": "Seattle"}, {"date": "1990-01-01", "place": {"query": ""}},
                     {"date": "1990-01-01", "tz": "Nowhere/Else"}, {"date": "1990-01-01", "fold": 3}):
            st, out = self.call("PUT", "/api/me/birth", body)
            self.assertEqual(st, 400, (body, out))
        st, out = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "place": {"query": "Atlantis"}})
        self.assertEqual(st, 422, out)

    def test_babylonian_not_configured(self):
        self.setUp(babylonian=False)
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "place": {"query": "Seattle"}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"], b["jyotish"]),
                         ("not run: MC_BABYLONIAN_DRV is not set", None, "not run: birth time unknown"))

    def test_unrecorded_chart_fails_softly(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-05-01", "place": None})
        self.assertEqual(st, 200, b)
        self.assertTrue(b["chart"].startswith("failed: "), b)
        self.assertEqual(b["jyotish"], "not run: birth time and place unknown")
        st, g = self.call("GET", "/api/me/birth")
        self.assertEqual(g["date"], "1990-05-01")


class Config(unittest.TestCase):
    def test_env(self):
        import os
        from examrunner.config import BABYLONIAN_DRV, Config as C
        keys = ("MC_BABYLONIAN_DRV", "MC_BABYLONIAN_EPHE", "MC_JYOTISH_EPHE")
        old = {k: os.environ.pop(k, None) for k in keys}
        try:
            c = C.from_env()
            self.assertEqual(c.babylonian_drv, BABYLONIAN_DRV if os.path.isfile(BABYLONIAN_DRV) else None)
            self.assertIsNone(c.babylonian_ephe)
            os.environ.update(MC_BABYLONIAN_DRV="/x/drv_bab", MC_JYOTISH_EPHE="/eph")
            c = C.from_env()
            self.assertEqual((c.babylonian_drv, c.babylonian_ephe), ("/x/drv_bab", "/eph"))
            os.environ["MC_BABYLONIAN_EPHE"] = "/eph2"
            self.assertEqual(C.from_env().babylonian_ephe, "/eph2")
        finally:
            for k in keys:
                os.environ.pop(k, None)
                if old[k] is not None:
                    os.environ[k] = old[k]


if __name__ == "__main__":
    unittest.main()
