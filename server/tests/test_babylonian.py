"""Birth data without a time or a place (implementation_plan.md D6): the Babylonian reading is
computed from what is given and ingested as kind "babylonian"; a later full submission computes
Jyotish, and the Babylonian reading drops out of the gather the outputs read (it stays stored).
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
        self.assertIn("babylonian.sun_sign", bab["values"])
        self.assertIn("babylonian.positions.Moon", bab["values"])
        self.assertEqual(bab["observation"]["confidence"], 0.35)
        self.assertEqual(bab["observation"]["instrument"], "babylonian")
        self.assertNotIn("jyotish", ex["profile"]["modules"])
        subj = ex["profile"]["modules"]["subject"]["values"]
        self.assertEqual(subj["subject.birth.date"], "1990-01-01")
        for k in ("place", "lat", "lon", "tz"):
            self.assertNotIn("subject.birth." + k, subj)
        keys = self.gathered_keys(ex)
        self.assertIn("babylonian.input_level", keys)
        self.assertIn("babylonian.extra.calendar.month", keys)  # the relay forwards the engine JSON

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

    def test_full_birth_supersedes(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "place": None})
        self.assertEqual(b["chart"], "babylonian", b)
        before = self.export()
        self.assertTrue(any(k.startswith("babylonian.") for k in self.gathered_keys(before)))
        st, b = self.call("PUT", "/api/me/birth", SEATTLE_FULL)
        self.assertEqual(st, 200, b)
        self.assertEqual((b["chart"], b["chart_level"], b["jyotish"]), ("jyotish", "full", "computed"))
        ex = self.export()
        # the Babylonian take stays stored (history) ...
        self.assertIn("babylonian", ex["profile"]["modules"])
        self.assertIn("jyotish.lagna", ex["profile"]["modules"]["jyotish"]["values"])
        # ... and the gather the insights and write-up read has Jyotish and no babylonian.* key
        g = outputs.gathered(ex["profile_loose"])
        self.assertIn("jyotish.lagna", g.keys)
        self.assertEqual([k for k in g.keys if k.startswith("babylonian.")], [])
        self.assertEqual(g.superseded["babylonian"]["by"], "jyotish.lagna")
        for grp in ex["insights"]["groups"].values():
            for a in grp:
                self.assertNotIn("babylonian", a.get("modules") or [], a["id"])
        subj = ex["profile"]["modules"]["subject"]["values"]
        self.assertEqual((subj["subject.birth.place"], subj["subject.birth.tz"]),
                         ("Seattle, King County, Washington, United States", "America/Los_Angeles"))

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
                  ["--tz", "Australia/Sydney", "--lat", "-33.87", "--lon", "151.21"])]
        with mock.patch("babylonian.cli.main", fake):
            for body, tail in cases:
                st, b = self.call("PUT", "/api/me/birth", body)
                self.assertEqual(st, 200, b)
                self.assertTrue(b["chart"].startswith("failed: "), b)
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
