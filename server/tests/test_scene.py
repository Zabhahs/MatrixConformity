"""GET /api/me/scene: the resolver's scene with the subject's own chart sphere (scene.armillary) and
the viewer's place (scene.sky.observer). Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import os
import stat
import threading
import unittest
from unittest import mock

from tests import helpers as H
from tests.test_e2e import Client
from examrunner.app import App, serve

SEATTLE = {"lat": 47.6, "lon": -122.3, "tz": "America/Los_Angeles"}
BIRTH = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class SceneServer(unittest.TestCase):
    astrolog = None  # the configured binary; None: none
    jyotish = True   # the Jyotish stub driver (it knows only the example chart)

    def setUp(self):
        self.tmp = H.tempdir(self)
        cfg = H.config(self.tmp, jyotish=self.jyotish)
        cfg.astrolog = self.astrolog
        self.cfg = cfg
        self.app = App(cfg, http=H.FakeHTTP())
        self.app.quiet = True
        self.srv = serve(self.app, "127.0.0.1", 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self._stop)
        self.c = Client("http://127.0.0.1:%d" % self.srv.server_address[1])
        st, out = self.c("POST", "/api/auth/dev", {"subject": "scene-%s" % id(self)})
        self.assertEqual(st, 200, out)
        self.c.token = out["token"]

    def _stop(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.app.db.close()

    def birth(self, **kw):
        st, b = self.c("PUT", "/api/me/birth", dict(BIRTH, **kw))
        self.assertEqual(st, 200, b)
        return b

    def scene(self):
        st, sc = self.c("GET", "/api/me/scene")
        self.assertEqual(st, 200, sc)
        return sc


class Attached(SceneServer):
    def test_sphere_and_observer_in_the_scene(self):
        self.birth()
        sample = load(H.SPHERE_SAMPLE)
        with mock.patch("visualizer.astrofait.chart_sphere.for_birth", return_value=sample) as fb:
            sc = self.scene()
        self.assertEqual(sc["armillary"], sample)
        self.assertEqual(sc["sky"]["observer"], SEATTLE)
        (rec,), kw = fb.call_args
        self.assertEqual({k: rec[k] for k in ("date", "time", "tz", "lat", "lon", "utc")},
                         {"date": "1990-01-01", "time": "12:00", "tz": "America/Los_Angeles", "lat": 47.6,
                          "lon": -122.3, "utc": "1990-01-01T20:00Z"})
        self.assertEqual(kw["cache_dir"], self.cfg.sphere_cache)
        self.assertEqual(sc["style"]["armillary"]["colour_day"], "#b3261e")
        self.assertEqual(sc["style"]["armillary"]["colour_night"], "#e8b44a")
        self.assertEqual(sc["style"]["armillary"]["view"], "dome")
        self.assertEqual(sc["style"]["armillary"]["dome_radius"], 3000)
        self.assertEqual(sc["style"]["sky_bodies"]["eye_moon_offset_deg"], [-14, 6])
        self.assertNotIn("earth_offset_deg", sc["style"]["sky_bodies"])
        self.assertEqual(sc["style"]["time_of_day"]["golden"]["sun_disc_colour"], "#d8301e")
        self.assertNotIn("sun_disc_colour", sc["style"]["time_of_day"]["night"])
        self.assertEqual(set(sc["style"]["time_of_day"]), {"day", "golden", "night"})
        self.assertNotIn("atmo_time", sc["style"])
        from visualizer.resolver import validate_scene
        validate_scene(dict(sc, explain={}, unresolved=[]))

    def test_no_astrolog_configured(self):
        self.birth()
        sc = self.scene()
        self.assertIsNone(sc["armillary"])
        self.assertEqual(sc["sky"]["observer"], SEATTLE)

    def test_birth_time_unknown(self):
        self.birth(time=None)
        sc = self.scene()
        self.assertIsNone(sc["armillary"])
        self.assertEqual(sc["sky"]["observer"], SEATTLE)


class Failing(SceneServer):
    """Astrolog failing gives a null sphere (logged), never a 500."""

    def setUp(self):
        d = H.tempdir(self)
        p = os.path.join(d, "astrolog")
        with open(p, "w") as f:
            f.write("#!/bin/sh\necho broken >&2\nexit 1\n")
        os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
        self.astrolog = p
        super().setUp()

    def test_failure_is_null(self):
        self.birth()
        with self.assertLogs("mc.astrofait", level="WARNING") as cm:
            sc = self.scene()
        self.assertIsNone(sc["armillary"])
        self.assertIn("status 1", cm.records[-1].mc["error"])
        self.assertEqual(os.listdir(self.cfg.sphere_cache) if os.path.isdir(self.cfg.sphere_cache) else [], [])

    def test_missing_binary_is_null(self):
        self.cfg.astrolog = os.path.join(self.tmp, "no-such-astrolog")
        self.birth()
        with self.assertLogs("mc.astrofait", level="WARNING"):
            self.assertIsNone(self.scene()["armillary"])


@unittest.skipUnless(H.ASTROLOG, H.NO_ASTROLOG)
class RealAstrolog(SceneServer):
    astrolog = H.ASTROLOG
    jyotish = False  # the sphere needs only the birth data

    def test_subject_sphere_computed_and_cached(self):
        self.birth()
        sc = self.scene()
        self.assertEqual(sc["armillary"], load(H.SPHERE_SAMPLE))  # the example chart is this birth
        g = sc["armillary"]["glyphs"]  # Astrolog's own glyphs ride with the sphere
        self.assertEqual(sorted(g["signs"], key=int), [str(k) for k in range(1, 13)])
        self.assertEqual(sorted(g["objects"]), sorted(o["name"] for o in sc["armillary"]["objects"]))
        files = os.listdir(self.cfg.sphere_cache)
        self.assertEqual(len(files), 1)
        self.assertRegex(files[0], r"^[0-9a-f]{64}\.json$")  # the birth data hash, no birth data in the name
        self.cfg.astrolog = None  # the cached file answers
        self.assertEqual(self.scene()["armillary"], sc["armillary"])

    def test_another_birth_another_sphere(self):
        self.birth(time="06:30")
        a = self.scene()["armillary"]
        self.assertIsNotNone(a)
        self.assertNotEqual(a, load(H.SPHERE_SAMPLE))
        asc = next(o for o in a["objects"] if o["name"] == "Asc")
        self.assertAlmostEqual(asc["pos"][2], -1.0, places=3)


if __name__ == "__main__":
    unittest.main()
