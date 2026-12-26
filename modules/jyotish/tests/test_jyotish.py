"""Tests for the Jyotish engine that run without a built driver: stub/drv_stub.py replays
driver output recorded from a real build (AstroFAIT b28a3ab). Reference values marked "Astrolog"
are Astrolog 7.80's own listings (-v, -Z) for the same charts.

Run from modules/:  python -m unittest discover -s jyotish/tests -t . -v
With a real build (./build.sh), the fixtures are also checked against it (ephemeris from modules/astrofait,
or ASTROFAIT=<dir>).
"""
import contextlib, io, json, os, subprocess, sys, tempfile, unittest
from math import acos, cos, degrees, radians, sin

from jyotish.jyotish import horizon, main

HERE = os.path.dirname(os.path.abspath(__file__))
JY = os.path.dirname(HERE)
STUB = os.path.join(JY, "stub", "drv_stub.py")
SCHEMA = os.path.join(JY, "..", "visualizer", "schema", "profile.schema.json")

CHARTS = {  # name: CLI arguments
    "seattle": ["--local", "1990-01-01 12:00", "--tz", "America/Los_Angeles", "--lat", "47.6", "--lon", "-122.3"],
    "sydney": ["--local", "1985-07-13 06:30", "--tz", "Australia/Sydney", "--lat", "-33.87", "--lon", "151.21"],
    "mumbai": ["--local", "2001-03-21 18:45", "--tz", "Asia/Kolkata", "--lat", "19.08", "--lon", "72.88"],
}
_cache = {}


def run(name):
    if name not in _cache:
        with contextlib.redirect_stdout(io.StringIO()):
            _cache[name] = main(["--ephe", "unused", "--drv", STUB, "--asof", "2026-12-10", *CHARTS[name]])
    return _cache[name]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dms(d, m):
    return d + m / 60 if d >= 0 else d - m / 60


class Frame(unittest.TestCase):
    def test_seattle_against_astrolog(self):
        fr = run("seattle")["frame"]
        self.assertAlmostEqual(fr["asc_azimuth_deg"], 90 - dms(10, 37), delta=0.02)  # Astrolog -Z: Asc 10:37 north of east
        self.assertAlmostEqual(fr["mc_altitude_deg"], dms(19, 12), delta=0.02)        # Astrolog -Z: Midh +19:12
        self.assertAlmostEqual(fr["mc_azimuth_deg"], 180, delta=0.01)                 # MC due south
        self.assertAlmostEqual(fr["mc_lon"], 240 + dms(14, 27), delta=1 / 60)         # Astrolog -v: Midh 14Sag27
        self.assertAlmostEqual(fr["ecliptic_tilt_deg"], 19.5, delta=0.05)             # sphere wireframe, astrofait-render.md 3.1
        self.assertAlmostEqual(fr["nonagesimal_lon"], (run("seattle")["positions"]["Asc"]["lon"] - 90) % 360, places=3)
        self.assertAlmostEqual(fr["obliquity_deg"], 23.44, delta=0.01)

    def test_sydney_against_astrolog(self):
        fr = run("sydney")["frame"]
        self.assertAlmostEqual(fr["asc_azimuth_deg"], 90 - dms(27, 57), delta=0.02)  # Astrolog -Z: Asc 27:57 north of east
        self.assertAlmostEqual(fr["mc_altitude_deg"], dms(44, 7), delta=0.02)         # Astrolog -Z: Midh +44:07
        self.assertAlmostEqual(fr["mc_azimuth_deg"] % 360, 0, delta=0.01)             # MC due north
        self.assertAlmostEqual(fr["mc_lon"], dms(7, 53), delta=1 / 60)                # Astrolog -v: Midh 7Ari53
        self.assertGreater(fr["ecliptic_tilt_deg"], 90)  # the ecliptic culminates north of the zenith

    def test_horizon_against_astrolog(self):
        r = run("seattle"); fr = r["frame"]
        # Astrolog -Z (altitude, azimuth converted to 0 = north, 90 = east)
        ref = {"Sun": (dms(19, 22), 450 - dms(273, 8)), "Moon": (dms(14, 18), 450 - dms(332, 20)),
               "Jupiter": (-dms(19, 6), 450 - dms(86, 44)), "Mars": (dms(15, 14), 450 - dms(241, 0))}
        for g, (alt, az) in ref.items():
            a, z = horizon(r["positions"][g]["lon"], r["ecliptic_lat"][g], r["ayanamsa_deg"],
                           fr["obliquity_deg"], fr["ramc_deg"], r["lat"])
            self.assertAlmostEqual(a, alt, delta=0.02, msg=g)
            self.assertAlmostEqual(z, az % 360, delta=0.02, msg=g)

    def test_skybox_frame_reproduces_the_sky(self):
        """skybox.md section 3 with the engine frame: C = (cos tilt, sin tilt, 0), N = C x E, the scene
        turned so the Asc azimuth lies at -z. Every point must land on its true horizon direction."""
        for name in CHARTS:
            r = run(name); fr = r["frame"]; asc = r["positions"]["Asc"]["lon"]
            i = radians(fr["ecliptic_tilt_deg"]); E = (0, 0, -1); C = (cos(i), sin(i), 0)
            N = (C[1] * E[2] - C[2] * E[1], C[2] * E[0] - C[0] * E[2], C[0] * E[1] - C[1] * E[0])
            for g, p in r["positions"].items():
                b = radians(r["ecliptic_lat"][g]); th = radians((asc - p["lon"]) % 360)
                v = [cos(b) * (cos(th) * E[k] + sin(th) * C[k]) + sin(b) * N[k] for k in range(3)]
                alt, az = horizon(p["lon"], r["ecliptic_lat"][g], r["ayanamsa_deg"], fr["obliquity_deg"],
                                  fr["ramc_deg"], r["lat"])
                al, a2 = radians(alt), radians(az - fr["asc_azimuth_deg"] + 90)
                t = (-cos(al) * cos(a2), sin(al), -cos(al) * sin(a2))  # east -z, south +x, up +y
                err = degrees(acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(v, t))))))
                self.assertLess(err, 0.01, msg=f"{name} {g}")


class Latitudes(unittest.TestCase):
    def test_against_astrolog(self):
        lat = run("seattle")["ecliptic_lat"]
        # Astrolog -v "Lati." column, to the arcminute
        for g, ref in {"Moon": dms(1, 51), "Mercury": dms(0, 44), "Venus": dms(1, 59), "Saturn": dms(0, 17),
                       "Mars": -dms(0, 2), "Jupiter": -dms(0, 6), "Sun": 0}.items():
            self.assertAlmostEqual(lat[g], ref, delta=1.1 / 60, msg=g)

    def test_every_point_has_a_latitude(self):
        r = run("seattle")
        self.assertEqual(set(r["ecliptic_lat"]), set(r["positions"]))
        self.assertEqual(r["ecliptic_lat"]["Asc"], 0)
        self.assertEqual(r["ecliptic_lat"]["KetuMean"], -r["ecliptic_lat"]["RahuMean"])


class Unchanged(unittest.TestCase):
    def test_documented_example(self):
        r = run("seattle")  # docs/index/jyotish-and-tools.md A2
        self.assertEqual((r["lagna"], r["moon_sign"], r["janma_nakshatra"]), ("Meena", "Kumbha", "Shatabhisha"))
        self.assertEqual(r["current"]["label"], "Saturn–Mars–Saturn")
        self.assertEqual(r["ayanamsa_deg"], 23.7174)
        self.assertEqual(r["saturn_status_now"], "setting (2nd)")
        self.assertEqual(len(r["sade_sati_cycles"]), 4)

    def test_profile_positions_match_the_profile_schema(self):
        position = load(SCHEMA)["$defs"]["position"]
        for name in CHARTS:
            for k, v in run(name)["profile"].items():
                if k.startswith("jyotish.positions."):
                    self.assertEqual(set(v), set(position["properties"]), msg=k)

    def test_every_reading_is_a_profile_key(self):
        """The frame, the ecliptic latitudes, the period lists and Saturn's transits are profile keys
        (docs/VISION.md, fifteenth statement: no tested value outside the registry)."""
        r = run("seattle"); p = r["profile"]
        self.assertEqual(p["jyotish.frame.mc"], r["frame"]["mc_lon"])
        self.assertEqual(p["jyotish.frame.ecliptic_tilt"], r["frame"]["ecliptic_tilt_deg"])
        self.assertEqual(p["jyotish.positions.Moon"]["lat"], r["ecliptic_lat"]["Moon"])
        self.assertEqual(p["jyotish.periods.mahadasha"], r["mahadashas"])
        self.assertEqual(p["jyotish.saturn.transits"], r["saturn_transits"])
        self.assertEqual(p["jyotish.ayanamsa_deg"], 23.7174)
        registered = {a["key"] for a in load(os.path.join(JY, "..", "profile", "uprofile", "registry", "axes.json"))["axes"]}
        self.assertEqual(sorted(k for k in p if k not in registered), [])

    def test_old_driver_format_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.path.join(d, "drv")
            with open(old, "w") as f:
                f.write("#!/bin/sh\nprintf 'Sun 257.4 1.0 65858\\n'\n")
            os.chmod(old, 0o755)
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
                main(["--ephe", "x", "--drv", old, *CHARTS["seattle"]])
            self.assertIn("rebuild", str(e.exception))


REAL_DRV = os.path.join(JY, "build", "drv")
EPHE = os.environ.get("ASTROFAIT") or os.path.join(os.path.dirname(JY), "astrofait")


@unittest.skipUnless(os.path.exists(REAL_DRV), "modules/jyotish/build/drv not built: run modules/jyotish/build.sh (uses modules/astrofait)")
class RealDriver(unittest.TestCase):
    """With a real build: the recorded fixtures still match what build/drv prints."""
    def test_fixtures_match_the_build(self):
        for c in load(os.path.join(JY, "stub", "fixtures.json"))["pos"]:
            out = subprocess.run([REAL_DRV, EPHE, "pos", c["jd"], str(c["lat"]), str(c["lon"])],
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual(out.splitlines(), c["lines"], msg=c["chart"])


class Stub(unittest.TestCase):
    def test_unrecorded_chart_fails(self):
        p = subprocess.run([sys.executable, STUB, "x", "pos", "2440000.5", "0", "0"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("no recorded chart", p.stderr)

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.json")
            p = subprocess.run([sys.executable, os.path.join(JY, "jyotish.py"), "--ephe", "x", "--drv", STUB,
                                "--asof", "2026-12-10", "--out", out, *CHARTS["seattle"]], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("frame: RAMC 278.91", p.stdout)
            r = load(out)
            self.assertIn("ramc_deg", r["frame"]); self.assertIn("Moon", r["ecliptic_lat"])


if __name__ == "__main__":
    unittest.main()


class RunningPeriodsOnTheEnginesOwnDate(unittest.TestCase):
    """The running periods worked out from the stored lists on the engine's own as-of date equal what the engine
    stored (docs/design/essence.md section 1.4, C22; jyotish/readings.py containing_engine): on the boundary days of
    the lists too, where the engine, comparing the as-of instant with unrounded bounds, keeps the period that ends
    that day."""

    def test_on_and_around_every_boundary(self):
        from datetime import date, timedelta
        from jyotish import readings
        base = run("seattle")["profile"]
        rows = base["jyotish.periods.pratyantardasha"] + base["jyotish.periods.antardasha"][:3]
        days = sorted({date.fromisoformat(r[f]) + timedelta(days=k) for r in rows for f in ("start", "end")
                       for k in (-1, 0, 1)
                       if date(2026, 1, 1) <= date.fromisoformat(r[f]) <= date(2028, 1, 1)})
        self.assertGreater(len(days), 6)
        dated = ("jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha",
                 "jyotish.pratyantardasha_window", "jyotish.sade_sati_phase", "jyotish.dhaiya")
        for d in days:
            with contextlib.redirect_stdout(io.StringIO()):
                out = main(["--ephe", "unused", "--drv", STUB, "--asof", d.isoformat(), *CHARTS["seattle"]])
            p = out["profile"]
            got = readings.running(p, d, engine_day=True)
            self.assertEqual({k: got.get(k) for k in dated}, {k: p.get(k) for k in dated}, d)

    def test_an_as_of_with_a_time_of_day(self):
        # the engine picks the running periods by the passage's rule (readings.containing_engine), so a take
        # whose as-of carries a time of day after a period's bound still reads the same from its stored lists
        from datetime import date
        from jyotish import readings
        dated = ("jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha",
                 "jyotish.pratyantardasha_window", "jyotish.sade_sati_phase", "jyotish.dhaiya")
        base = run("seattle")["profile"]
        bounds = sorted({r[f] for r in base["jyotish.periods.pratyantardasha"] for f in ("start", "end")
                         if "2026-01-01" <= r[f] <= "2027-12-31"})
        self.assertTrue(bounds)
        for b in bounds:
            with contextlib.redirect_stdout(io.StringIO()):
                out = main(["--ephe", "unused", "--drv", STUB, "--asof", b + "T23:59", *CHARTS["seattle"]])
            p = out["profile"]
            got = readings.running(p, date.fromisoformat(b), engine_day=True)
            self.assertEqual({k: got.get(k) for k in dated}, {k: p.get(k) for k in dated}, b)
