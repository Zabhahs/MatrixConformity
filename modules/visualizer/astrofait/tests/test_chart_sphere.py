"""Tests for the per-subject chart sphere (chart_sphere.py, dw2json.py; docs/visualizer/astrofait-render.md).

Run from modules/:  python3 -m unittest discover -s visualizer/astrofait/tests -t .

The Astrolog runs need the headless build (modules/visualizer/astrofait/build.sh, or MC_ASTROLOG);
without it they are skipped and the rest (time conversion, arguments, cache, failure handling) runs.
"""
import json
import logging
import math
import os
import stat
import tempfile
import unittest

from visualizer.astrofait import chart_sphere, dw2json, glyphs

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(os.path.dirname(HERE), "sphere.sample.json")
ASTROLOG = os.environ.get("MC_ASTROLOG") or (chart_sphere.DEFAULT_BUILD if os.path.isfile(chart_sphere.DEFAULT_BUILD) else None)
NO_BUILD = ("headless Astrolog not built: run modules/visualizer/astrofait/build.sh (or set MC_ASTROLOG) "
            "to run the real chart-sphere checks")
EXAMPLE = dict(date="1990-01-01", time="12:00", tz="America/Los_Angeles", lat=47.6, lon=-122.3)
TEXT = """Astrolog 7.80: Mon Jan  1, 1990  8:00:00pm (ST Zone 0:00W) 122.30000W 47.60000N
Body  Location   Ret. Latitude Rul.      House  Rul. Velocity  Lat-Velocity

Sun : 257.4333590   +0.0000253 (-) [10th house] [-] +1.0194261 +0.0000376
Moon: 314.0480577   +1.8582086 (-) [12th house] [-] +13.536762 +1.1494672
Merc: 271.8428977 R +0.7353244 (-) [11th house] [-] -0.3607110 +0.3166101
Venu: 282.4554711 R +1.9833780 (-) [11th house] [-] -0.1443400 +0.2473356
Mars: 226.5139780   -0.0366015 (R) [ 9th house] [-] +0.7039114 -0.0110015
Jupi:  71.3832745 R -0.1161799 (d) [ 4th house] [X] -0.1343216 +0.0024328
Satu: 261.9762032   +0.2929029 (-) [10th house] [R] +0.1182716 -0.0012162
Nort: 294.6966062 R +0.0000000 (-) [11th house] [R] -0.0529920 +0.0000000
Sout: 114.6966062 R +0.0000000 (-) [ 5th house] [R] -0.0529920 +0.0000000
Asce: 354.4885126   +0.0000000     [ 1st house]     +715.99008 +0.0000000
Midh: 254.4624256   +0.0000000     [10th house]     +332.45176 +0.0000000
"""


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def script(d, body):
    """An executable stand-in for Astrolog."""
    p = os.path.join(d, "astrolog")
    with open(p, "w") as f:
        f.write("#!/bin/sh\n" + body + "\n")
    os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
    return p


class BirthTime(unittest.TestCase):
    def test_iana_zone_standard_and_daylight(self):
        self.assertEqual(chart_sphere.birth_utc("1990-01-01", "12:00", "America/Los_Angeles").isoformat(), "1990-01-01T20:00:00")
        self.assertEqual(chart_sphere.birth_utc("1990-07-01", "12:00", "America/Los_Angeles").isoformat(), "1990-07-01T19:00:00")
        self.assertEqual(chart_sphere.birth_utc("2000-01-01", "05:00", "Asia/Kolkata").isoformat(), "1999-12-31T23:30:00")

    def test_fixed_offsets(self):
        self.assertEqual(chart_sphere.birth_utc("1985-03-21", "06:00", "UTC+05:30").isoformat(), "1985-03-21T00:30:00")
        self.assertEqual(chart_sphere.birth_utc("1985-03-21", "06:00", "-08:00").isoformat(), "1985-03-21T14:00:00")

    def test_utc_given_wins(self):
        self.assertEqual(chart_sphere.birth_utc("1990-01-01", "12:00", "Asia/Tokyo", utc="1990-01-01T20:00Z").isoformat(),
                         "1990-01-01T20:00:00")

    def test_no_time(self):
        self.assertIsNone(chart_sphere.birth_utc("1990-01-01", None, "America/Los_Angeles"))

    def test_bad_input(self):
        with self.assertRaises(chart_sphere.SphereError):
            chart_sphere.birth_utc("1990-01-01", "12:00", "Nowhere/Atlantis")
        with self.assertRaises(chart_sphere.SphereError):
            chart_sphere.birth_utc("1990-13-01", "12:00", "UTC")
        with self.assertRaises(chart_sphere.SphereError):
            chart_sphere.birth_utc(utc="yesterday")


class Arguments(unittest.TestCase):
    def test_chart_args(self):
        utc = chart_sphere.birth_utc(**{k: EXAMPLE[k] for k in ("date", "time", "tz")})
        a = chart_sphere.chart_args(utc, 47.6, -122.3)
        self.assertEqual(a[:9], ["-qb", "1", "1", "1990", "20:00:00", "0", "0", "122.300000W", "47.600000N"])
        self.assertEqual(a[9:13], ["-s", "Lahiri", "-c", "14"])
        self.assertEqual(a[13:], ["-R0"] + chart_sphere.OBJECTS)
        self.assertEqual(chart_sphere.chart_args(utc, -33.87, 151.21)[7:9], ["151.210000E", "33.870000S"])
        with self.assertRaises(chart_sphere.SphereError):
            chart_sphere.chart_args(utc, 91, 0)

    def test_cache_key(self):
        utc = chart_sphere.birth_utc("1990-01-01", "12:00", "America/Los_Angeles")
        k = chart_sphere.cache_key(utc, 47.6, -122.3)
        self.assertEqual(k, chart_sphere.cache_key(utc, 47.6000000001, -122.3))
        self.assertNotEqual(k, chart_sphere.cache_key(utc, 47.6, -122.4))
        self.assertRegex(k, r"^[0-9a-f]{64}$")

    def test_longitudes_from_text(self):
        lons = chart_sphere.longitudes(TEXT)
        self.assertEqual(list(lons), chart_sphere.NAMES)
        self.assertAlmostEqual(lons["Moon"], 314.0480577)
        self.assertAlmostEqual(lons["Asc"], 354.4885126)
        with self.assertRaises(chart_sphere.SphereError):
            chart_sphere.longitudes("\n".join(TEXT.splitlines()[:6]))


class Failures(unittest.TestCase):
    """compute() returns None and logs; it never raises."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def compute(self, **kw):
        with self.assertLogs("mc.astrofait", level=logging.INFO) as cm:
            out = chart_sphere.compute(**dict(EXAMPLE, **kw))
        text = "\n".join(cm.output) + json.dumps([getattr(r, "mc", None) for r in cm.records])
        for secret in ("1990", "47.6", "122.3", "Los_Angeles"):
            self.assertNotIn(secret, text)  # no birth data in the log
        return out, cm.records

    def test_no_time(self):
        out, recs = self.compute(time=None, astrolog="/nonexistent")
        self.assertIsNone(out)
        self.assertEqual(recs[-1].mc["status"], "no birth time")

    def test_not_configured(self):
        env = os.environ.pop("MC_ASTROLOG", None)
        try:
            out, recs = self.compute(astrolog=None)
        finally:
            if env is not None:
                os.environ["MC_ASTROLOG"] = env
        self.assertIsNone(out)
        self.assertIn("not run", recs[-1].mc["status"])
        # "" means none, whatever MC_ASTROLOG says (the server's configuration decides)
        os.environ["MC_ASTROLOG"], env = "/nonexistent", os.environ.get("MC_ASTROLOG")
        try:
            out, recs = self.compute(astrolog="")
        finally:
            os.environ.pop("MC_ASTROLOG")
            if env is not None:
                os.environ["MC_ASTROLOG"] = env
        self.assertIsNone(out)
        self.assertIn("not run", recs[-1].mc["status"])

    def test_missing_binary(self):
        out, recs = self.compute(astrolog=os.path.join(self.tmp.name, "nope"))
        self.assertIsNone(out)
        self.assertEqual(recs[-1].levelno, logging.WARNING)
        self.assertEqual(recs[-1].mc["status"], "failed")

    def test_binary_fails(self):
        out, recs = self.compute(astrolog=script(self.tmp.name, "exit 3"))
        self.assertIsNone(out)
        self.assertIn("status 3", recs[-1].mc["error"])

    def test_no_wireframe(self):
        a = script(self.tmp.name, "cat <<'EOF'\n%sEOF" % TEXT)
        out, recs = self.compute(astrolog=a)
        self.assertIsNone(out)
        self.assertIn("no wireframe", recs[-1].mc["error"])

    def test_garbage_wireframe(self):
        a = script(self.tmp.name, 'for x in "$@"; do last="$prev"; prev="$x"; done\n'
                                  'case "$*" in *-X3*) printf "DW#\\n1\\n1 2 3 4 5 6\\n" > "$prev";; '
                                  "*) cat <<'EOF'\n%sEOF\n;; esac" % TEXT)
        out, recs = self.compute(astrolog=a)
        self.assertIsNone(out)
        self.assertIn("conversion failed", recs[-1].mc["error"])

    def test_cache_hit_needs_no_astrolog(self):
        cache = os.path.join(self.tmp.name, "spheres")
        utc = chart_sphere.birth_utc(EXAMPLE["date"], EXAMPLE["time"], EXAMPLE["tz"])
        os.makedirs(cache)
        with open(os.path.join(cache, chart_sphere.cache_key(utc, 47.6, -122.3) + ".json"), "w") as f:
            json.dump(load(SAMPLE), f)
        out, recs = self.compute(astrolog="/nonexistent", cache_dir=cache)
        self.assertEqual(out, load(SAMPLE))
        self.assertEqual(recs[-1].mc["status"], "cached")

    def test_cached_sphere_without_glyphs_is_not_answered(self):
        cache = os.path.join(self.tmp.name, "spheres")
        utc = chart_sphere.birth_utc(EXAMPLE["date"], EXAMPLE["time"], EXAMPLE["tz"])
        os.makedirs(cache)
        old = load(SAMPLE)
        del old["glyphs"]
        with open(os.path.join(cache, chart_sphere.cache_key(utc, 47.6, -122.3) + ".json"), "w") as f:
            json.dump(old, f)
        out, recs = self.compute(astrolog="", cache_dir=cache)
        self.assertIsNone(out)
        self.assertNotEqual(recs[-1].mc["status"], "cached")

    def test_converter_rejects_other_input(self):
        with self.assertRaises(ValueError):
            dw2json.parse_text("not a wireframe")
        with self.assertRaises(ValueError):
            dw2json.convert(dw2json.parse_text("DW#\n1\n1 2 3 4 5 6\n"), chart_sphere.NAMES)


@unittest.skipUnless(ASTROLOG, NO_BUILD)
class RealAstrolog(unittest.TestCase):
    """A real headless Astrolog run (the build CI makes with build.sh)."""

    def test_example_chart_is_the_sample(self):
        with tempfile.TemporaryDirectory() as d:
            out = chart_sphere.compute(astrolog=ASTROLOG, cache_dir=d, **EXAMPLE)
            self.assertEqual(out, load(SAMPLE))
            files = os.listdir(d)
            self.assertEqual(len(files), 1)
            self.assertEqual(load(os.path.join(d, files[0])), out)
            # the cached file answers the next call, with no Astrolog
            self.assertEqual(chart_sphere.compute(astrolog="/nonexistent", cache_dir=d, **EXAMPLE), out)

    def test_relative_binary_path(self):
        rel = os.path.relpath(ASTROLOG)
        self.assertIsNotNone(chart_sphere.compute(astrolog=rel, **EXAMPLE))

    def test_same_moment_same_sphere(self):
        a = chart_sphere.compute(astrolog=ASTROLOG, **EXAMPLE)
        b = chart_sphere.compute(astrolog=ASTROLOG, **dict(EXAMPLE, date=None, time=None, tz=None, utc="1990-01-01T20:00Z"))
        self.assertEqual(a, b)

    def test_contract_shape(self):
        for birth in (EXAMPLE, dict(date="2000-07-01", time="13:07", tz="Australia/Sydney", lat=-33.87, lon=151.21),
                      dict(date="1970-12-21", time="23:59", tz="America/Anchorage", lat=71.29, lon=-156.79)):
            out = chart_sphere.compute(astrolog=ASTROLOG, **birth)
            self.assertIsNotNone(out, birth)
            self.assertEqual([g["name"] for g in out["groups"]],
                             ["horizon", "prime_vertical", "meridian_houses", "zodiac", "spokes", "aspects"][:len(out["groups"])])
            self.assertEqual(out["notes"], [])
            for v in out["vertices"]:
                for c in v:
                    self.assertEqual(round(c, 4), c)
            # the horizon circle lies in y = 0; its degree ticks stand at most 0.03 off it
            ys = [out["vertices"][vi][1] for s in out["groups"][0]["segments"] for vi in s[:2]]
            self.assertLess(max(abs(y) for y in ys), 0.035)
            self.assertGreater(sum(1 for y in ys if abs(y) < 0.001) / len(ys), 0.6)
            asc = next(o for o in out["objects"] if o["name"] == "Asc")
            self.assertAlmostEqual(asc["pos"][0], 0.0, places=3)
            self.assertAlmostEqual(asc["pos"][2], -1.0, places=3)
            for o in out["objects"]:
                self.assertAlmostEqual(math.sqrt(sum(c * c for c in o["pos"])), 1.0, places=2)
            for k in ("pole", "lon0", "lon90"):
                self.assertEqual(len(out["ecliptic"][k]), 3)
            self.assertAlmostEqual(out["celestial_pole"][1], math.sin(math.radians(birth["lat"])), places=4)
            for c in out["longitude_check"]:
                self.assertLess(abs(c["error_deg"]), 0.05, c)
            # Astrolog's glyphs: a sign glyph for every sign label, an object glyph for every object
            self.assertEqual(out["glyphs"], glyphs.load())
            for lb in out["labels"]:
                if lb["kind"] == "sign":
                    self.assertIn(str(lb["index"] + 1), out["glyphs"]["signs"])
            for o in out["objects"]:
                self.assertIn(o["name"], out["glyphs"]["objects"])


if __name__ == "__main__":
    unittest.main()
