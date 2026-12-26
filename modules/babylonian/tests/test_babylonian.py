"""Tests for the Babylonian engine. They run without a built driver: stub/drv_stub.py replays driver output
recorded from a real build (AstroFAIT Swiss Ephemeris sources, the .se1 files in modules/astrofait).
Reference values marked "Astrolog" are Astrolog 7.80's own listing (-v) run with -s 0.124546, the
offset of Britton's zodiac from Astrolog's default sidereal zodiac.

Run from modules/:  python -m unittest discover -s babylonian/tests -t . -v
With a real build (babylonian/build.sh), every recorded call is also checked against the build, and the
charts are run through it.
Re-recording the fixtures (after changing drv_bab.cpp): build, delete stub/fixtures.json, and run the tests
with BAB_RECORD_DRV=babylonian/build/drv_bab (the stub then passes each call to the build and stores it).
"""
import contextlib, io, json, os, subprocess, sys, tempfile, unittest

from babylonian import babcal
from babylonian.cli import main

HERE = os.path.dirname(os.path.abspath(__file__))
BAB = os.path.dirname(HERE)
STUB = os.path.join(BAB, "stub", "drv_stub.py")
REAL_DRV = os.path.join(BAB, "build", "drv_bab")
EPHE = os.environ.get("ASTROFAIT") or os.path.join(os.path.dirname(BAB), "astrofait")
SCHEMA = os.path.join(BAB, "..", "visualizer", "schema", "profile.schema.json")

BIRTHS = {  # name: (date, time, zone, lat, lon); the same charts as the Jyotish tests
    "seattle": ("1990-01-01", "12:00", "America/Los_Angeles", "47.6", "-122.3"),
    "sydney": ("1985-07-13", "06:30", "Australia/Sydney", "-33.87", "151.21"),
    "mumbai": ("2001-03-21", "18:45", "Asia/Kolkata", "19.08", "72.88"),
}
LEVELS = ("full", "date_place", "date")


def args(name, level):
    d, t, z, la, lo = BIRTHS[name]
    a = ["chart", "--name", name, "--date", d]
    if level == "full":
        a += ["--time", t]
    if level != "date":
        a += ["--tz", z, "--lat", la, "--lon", lo]
    return a


_cache = {}


def run(name, level, drv=STUB):
    k = (name, level, drv)
    if k not in _cache:
        with contextlib.redirect_stdout(io.StringIO()):
            _cache[k] = main([*args(name, level), "--drv", drv, "--ephe", EPHE if drv != STUB else "unused"])
    return _cache[k]


def driver(*a, drv=STUB):
    cmd = ([sys.executable] if drv.endswith(".py") else []) + [drv, EPHE, *a]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dm(d, m):
    return d + m / 60


class Positions(unittest.TestCase):
    def test_seattle_against_astrolog(self):
        p = run("seattle", "full")["positions"]
        # Astrolog -v -s 0.124546 (degrees and minutes truncated): sign index 0 = HiredMan (Aries)
        ref = {"Sun": (8, 16, 40), "Moon": (10, 13, 17), "Mercury": (9, 1, 5), "Venus": (9, 11, 41),
               "Mars": (7, 15, 45), "Jupiter": (2, 10, 37), "Saturn": (8, 21, 13)}
        for b, (s, d, m) in ref.items():
            self.assertAlmostEqual(p[b]["lon"], 30 * s + dm(d, m), delta=1.01 / 60, msg=b)
            self.assertEqual(p[b]["sign"], babcal_sign(s), msg=b)
        self.assertEqual([b for b in p if p[b]["retro"]], ["Jupiter", "Venus", "Mercury"])  # Astrolog: R

    def test_zodiac(self):
        z = run("seattle", "full")["zodiac"]
        self.assertEqual((z["sid_mode"], z["name"]), (38, "Babylonian sidereal (Britton 2010)"))
        self.assertAlmostEqual(z["ayanamsa_deg"], 24.48, delta=0.01)

    def test_seattle_moon_range(self):
        r = run("seattle", "date")["positions"]["Moon"]
        self.assertTrue(r["sign_uncertain"])
        self.assertEqual(r["signs"], ["GoatFish", "GreatOne"])
        p = run("seattle", "date_place")["positions"]["Moon"]
        self.assertFalse(p["sign_uncertain"])
        self.assertEqual((p["sign"], p["signs"]), ("GreatOne", ["GreatOne"]))
        self.assertTrue(run("seattle", "date")["profile"]["babylonian.moon_sign_uncertain"])

    def test_windows(self):
        w = run("seattle", "date")["window"]  # the civil date anywhere on Earth
        self.assertEqual((w["start_utc"], w["end_utc"]), ("1989-12-31T10:00Z", "1990-01-02T12:00Z"))
        w = run("seattle", "date_place")["window"]  # the civil day at the place
        self.assertEqual((w["start_utc"], w["end_utc"]), ("1990-01-01T08:00Z", "1990-01-02T08:00Z"))
        self.assertEqual(run("seattle", "date_place")["reading_utc"], "1990-01-01T20:00Z")  # local noon
        r = run("seattle", "full")
        self.assertEqual(r["window"]["start_utc"], r["window"]["end_utc"])
        for n in BIRTHS:
            for lvl in LEVELS:
                for b, p in run(n, lvl)["positions"].items():
                    self.assertIn(p["sign"], p["signs"], msg=(n, lvl, b))


def babcal_sign(i):
    return "HiredMan Stars Twins Crab Lion Furrow Scales Scorpion Pabilsag GoatFish GreatOne Tails".split()[i]


class Calendar(unittest.TestCase):
    def test_seattle_month(self):
        c = run("seattle", "date")["calendar"]
        self.assertIn(c["month"], ("Kislimu", "Tebetu"))
        self.assertEqual((c["month"], c["day"], c["se_year"], c["intercalary"]), ("Tebetu", 3, 2300, False))
        self.assertEqual(c["computed_at"], "Babylon")
        self.assertEqual(run("seattle", "date_place")["calendar"]["computed_at"], "birthplace")

    def test_internal_consistency(self):
        for n in BIRTHS:
            for lvl in LEVELS:
                r = run(n, lvl); c, l3 = r["calendar"], r["lunar_three"]
                self.assertTrue(1 <= c["day"] <= 30, (n, lvl))
                self.assertIn(l3["prev_month_days"], (29, 30))
                self.assertTrue(12 <= l3["na_day"] <= 16, (n, lvl, l3))
                self.assertTrue(25 <= l3["kur_day"] <= 30, (n, lvl, l3))
                self.assertEqual(c["se_year"], int(r["birth"]["date"][:4]) + 311 - (c["month_index"] >= 10))
                self.assertLess(abs(r["moon"]["age_days"] - (c["day"] - 1)), 3.5, (n, lvl))

    def test_day_range_over_the_window(self):
        """The Babylonian day is shown as the window's range, as the signs are (Babylonian council,
        docs/audit/babylonian-council/resolution.md 2.3): three days over the 50-hour date-only window
        (at Babylon), two over the civil day at a place (a sunset falls in it), one with the time."""
        want = {"date": [("Tebetu", 2), ("Tebetu", 3), ("Tebetu", 4)], "date_place": [("Tebetu", 3), ("Tebetu", 4)],
                "full": [("Tebetu", 3)]}
        for lvl, days in want.items():
            c = run("seattle", lvl)["calendar"]
            self.assertEqual([(d["month"], d["day"]) for d in c["dates"]], days, lvl)
            self.assertEqual(c["day_range"], [days[0][1], days[-1][1]], lvl)
            self.assertEqual(c["day_uncertain"], len(days) > 1, lvl)
            self.assertFalse(c["month_uncertain"], lvl)
        for n in BIRTHS:
            for lvl in LEVELS:
                c = run(n, lvl)["calendar"]
                self.assertIn({k: c[k] for k in ("month", "month_index", "intercalary", "day", "se_year")}, c["dates"])

    def test_label_of(self):
        """A Babylonian day is labelled by the civil date of the sunset that ends it."""
        sunsets = [2447892.6, 2447893.6]
        self.assertEqual(babcal.label_of(2447892.4, sunsets, 44.42), babcal.dayno(2447892.6, 44.42))
        self.assertEqual(babcal.label_of(2447892.7, sunsets, 44.42), babcal.dayno(2447893.6, 44.42))
        self.assertIsNone(babcal.label_of(2447893.7, sunsets, 44.42))

    def test_nisannu_near_the_vernal_equinox(self):
        se = run("mumbai", "date")["solstice_equinox"]  # 2001-03-20
        self.assertEqual(se["kind"], "vernal_equinox")
        self.assertIn(se["month"], ("Addaru", "Nisannu"))
        self.assertEqual(run("sydney", "date")["solstice_equinox"]["kind"], "summer_solstice")

    def test_cycle_against_parker_dubberstein(self):
        # first days (chronological JDN) of months in Parker & Dubberstein 1971 (van Gent's tables)
        for cjdn, se, month, ic in [(1607923, 1, "Nisannu", False), (1635740, 77, "Simanu", False),
                                    (1721143, 311, "Nisannu", False), (1748547, 386, "Nisannu", False),
                                    (1571777, -98, "Nisannu", False)]:
            got = babcal.month_of_lunation(babcal.lunation(cjdn - 2.5))
            self.assertEqual((got[0], got[1], got[3]), (se, month, ic), msg=cjdn)
        self.assertEqual(sum(len(babcal.year_months(y)) for y in range(1, 20)), 235)
        self.assertEqual([y % 19 for y in range(1, 20) if len(babcal.year_months(y)) == 13], [1, 4, 7, 9, 12, 15, 18])


class Eclipses(unittest.TestCase):
    def test_known_eclipses(self):
        e = {x["utc"][:10]: x for x in run("seattle", "date")["eclipses"]}
        a, b = e["1989-08-17"], e["1990-02-09"]
        self.assertEqual((a["kind"], a["type"], a["month"], a["land"]), ("lunar", "total", "Abu", "Akkad"))
        self.assertEqual((b["kind"], b["type"], b["month"], b["land"]), ("lunar", "total", "Shabatu", "Amurru"))
        self.assertTrue(13 <= a["day"] <= 15 and 13 <= b["day"] <= 15)
        self.assertGreater(b["magnitude"], 1)
        self.assertIsNone(b["visible_at_place"])
        p = {x["utc"][:10]: x for x in run("seattle", "date_place")["eclipses"]}
        self.assertFalse(p["1990-02-09"]["visible_at_place"])  # daytime in Seattle
        self.assertTrue(p["1989-08-17"]["visible_at_place"])

    def test_birth_month_eclipse(self):
        pr = run("seattle", "date")["profile"]  # Tebetu: the annular solar eclipse of 1990-01-26
        self.assertEqual((pr["babylonian.eclipse.kind"], pr["babylonian.eclipse.land"]), ("solar", "Elam"))
        self.assertFalse(pr["babylonian.eclipse.jupiter_present"])
        for n in BIRTHS:
            for lvl in LEVELS:
                for x in run(n, lvl)["eclipses"]:
                    self.assertEqual(x["land"], babcal.land(MONTHS.index(x["month"]) + 1))
                    if x["jupiter_present"]:
                        self.assertTrue(x["visible_babylon"])


MONTHS = babcal.MONTHS


class Historical(unittest.TestCase):
    """Text 2 = AB 251 (-409 Apr 29) and Text 10 = MLC 2190 (-234 Jun 3), recomputed with the Moshier
    ephemeris (Rochberg 1998, pp. 56-57 and 83-84)."""
    def signs(self, j):
        b = driver("pos", j, "38", "moshier")["bodies"]
        return {n: babcal_sign(int(v["lon"] // 30)) for n, v in b.items()}

    def test_ab251_positions(self):
        s = self.signs("1571788.500000")
        want = {"Moon": "Scales", "Jupiter": "Tails", "Venus": "Stars", "Saturn": "Crab", "Mars": "Twins"}
        self.assertEqual({k: s[k] for k in want}, want)

    def test_mlc2190_positions(self):
        s = self.signs("1635743.541667")
        want = {"Moon": "Lion", "Sun": "Twins", "Jupiter": "Pabilsag", "Saturn": "Crab", "Mars": "Crab"}
        self.assertEqual({k: s[k] for k in want}, want)

    def test_mlc2190_date(self):
        # S.E. 77 Simanu 4, "in the morning(?) of the 5th(?)": the morning of -234 Jun 3 (JDN 1635744)
        lun = driver("months", "1635600.000000", "1635900.000000", "32.54", "44.42", "moshier")["lunations"]
        t = babcal.months_table(lun)
        m, day = babcal.date_of_label(1635744, t)
        self.assertEqual((m["se"], m["month"], day), (77, "Simanu", 5))
        self.assertEqual(m["eve"] + 1, 1635740)  # Parker & Dubberstein: Simanu 1 = JDN 1635740


class Profile(unittest.TestCase):
    def test_keys_match_the_schema(self):
        s = load(SCHEMA); bab = s["properties"]["modules"]["properties"]["babylonian"]["properties"]["values"]
        for n in BIRTHS:
            for lvl in LEVELS:
                r = run(n, lvl); pr = r["profile"]
                # every reading of the sky is a key (docs/VISION.md, fifteenth statement); a reading the input level
                # cannot give (no place: no RAMC, no rise and set) is left out
                self.assertLessEqual(set(pr), set(bab["properties"]), (n, lvl))
                self.assertLessEqual({k for k in bab["properties"] if not k.startswith(("babylonian.frame.ramc", "babylonian.frame.lat",
                                                                                         "babylonian.rise_set"))},
                                     set(pr), (n, lvl))
                for k, v in pr.items():
                    check(self, s, bab["properties"][k], v, f"{n} {lvl} {k}")
                ob = r["observation"]
                self.assertEqual(ob["confidence"], {"date": 0.4, "date_place": 0.45, "full": 0.55}[lvl])
                self.assertEqual((ob["items_answered"], ob["items_total"]), ({"date": 1, "date_place": 2, "full": 3}[lvl], 3))
                self.assertEqual((r["tradition"], ob["input_level"], pr["babylonian.input_level"]), ("babylonian", lvl, lvl))

    def test_frame(self):
        f = run("seattle", "full")["frame"]
        self.assertEqual((f["frame_known"], f["conventional"], f["lat"]), ("full", False, 47.6))
        self.assertAlmostEqual(f["ramc_deg"], 278.91, delta=0.01)  # the Jyotish engine's RAMC for this chart
        f = run("seattle", "date_place")["frame"]
        self.assertEqual((f["frame_known"], f["conventional"]), ("place", True))
        f = run("seattle", "date")["frame"]
        self.assertEqual((f["frame_known"], f["ramc_deg"], f["lat"], f["conventional"]), ("date", None, None, True))

    def test_full_only_fields(self):
        r = run("seattle", "full")
        self.assertEqual(r["watch"], {"part": "day", "watch": "middle"})
        ms = r["moon_star"]
        self.assertEqual((ms["star"], ms["direction"]), ("deCap", "behind"))
        self.assertAlmostEqual(ms["cubits"], (r["positions"]["Moon"]["lon"] - 298.7) / 2, delta=0.2)
        for lvl in ("date", "date_place"):
            self.assertIsNone(run("seattle", lvl)["watch"]); self.assertIsNone(run("seattle", lvl)["moon_star"])
        self.assertEqual(run("sydney", "full")["watch"]["part"], "night")

    def test_normal_stars(self):
        st = run("seattle", "date")["normal_stars"]
        self.assertEqual(len(st), 32)
        th = next(s for s in st if s["id"] == "thCnc")  # from data/stars_bab.txt
        self.assertEqual(th["gloss"], "Crab's front star to the south")
        self.assertAlmostEqual(th["lon"], 101.1, delta=0.1)


class Visibility(unittest.TestCase):
    """First and last visibility from swe_heliacal_ut (swehel, plan D2)."""
    def test_place(self):
        self.assertEqual(run("seattle", "date_place")["visibility_computed_at"], "birthplace")
        self.assertEqual(run("seattle", "date")["visibility_computed_at"], "Babylon")

    def test_seattle(self):
        v = run("seattle", "date_place")["visibility"]
        self.assertEqual({n: x["status"] for n, x in v.items()},
                         {"Jupiter": "visible", "Venus": "visible", "Mercury": "invisible", "Saturn": "invisible", "Mars": "visible"})
        self.assertEqual((v["Venus"]["event"], v["Venus"]["event_utc"][:10]), ("evening_last", "1990-01-14"))
        self.assertIsNone(v["Mercury"]["event"])  # no Mercury apparition at 47.6 N from late November to February

    def test_babylon(self):
        v = run("mumbai", "date")["visibility"]  # 2001-03-21 at Babylon: Mercury's morning apparition is over
        self.assertEqual((v["Mercury"]["status"], v["Mercury"]["event"], v["Mercury"]["event_utc"][:10]),
                         ("invisible", "morning_last", "2001-03-14"))

    def test_events(self):
        for name, lat, lon in (("seattle", "47.6", "-122.3"), ("sydney", "-33.87", "151.21"), ("mumbai", "19.08", "72.88"),
                               ("babylon", "32.54", "44.42")):
            j = {c["args"][1] for c in load(os.path.join(BAB, "stub", "fixtures.json"))["calls"] if c["args"][0] == "hel" and c["args"][2] == lat}
            for jd in j:
                h = driver("hel", jd, lat, lon)["planets"]
                for p, x in h.items():
                    kinds = {e["event"] for e in x["events"]}
                    allowed = {"morning_first", "evening_last"} | ({"morning_last", "evening_first"} if p in ("Venus", "Mercury") else set())
                    self.assertLessEqual(kinds, allowed, (name, p))
                    self.assertEqual([e["jd"] for e in x["events"]], sorted(e["jd"] for e in x["events"]))
                    self.assertTrue(all(abs(e["jd"] - float(jd)) <= 41.5 for e in x["events"]))


class Omens(unittest.TestCase):
    def test_verbatim_records(self):
        om = load(os.path.join(BAB, "data", "omens.json"))["omens"]
        self.assertEqual(len({o["id"] for o in om}), len(om))
        for o in om:
            self.assertIn(o["status"], ("sourced", "proposed"))
            self.assertTrue(o["source"]["text"] and o["source"]["line"] and o["source"]["translator"])
            if o["id"].startswith(("LBAT1593", "TCL6-14-PLACE")):
                self.assertEqual(o["status"], "proposed")
        self.assertIn("<……> [broken]", next(o for o in om if o["id"] == "TCL6-14-OBV28-SUN")["apodosis"])

    def test_selection(self):
        ids = lambda n, l: run(n, l)["profile"]["babylonian.omens"]
        for n in BIRTHS:
            for l in LEVELS:
                self.assertTrue({"MLC2190-PLACE-JUPITER", "MLC2190-PLACE-VENUS", "MLC2190-PLACE-MERCURY"} <= set(ids(n, l)))
                self.assertEqual(ids(n, l), [o["id"] for o in run(n, l)["omens"]])
        # the Moon's sign is uncertain on a date only: no sign omen; certain with the place
        self.assertFalse([i for i in ids("seattle", "date") if "PLACE-GREATONE" in i or "REGION" in i])
        self.assertIn("LBAT1593-REGION-GREATONE", ids("seattle", "date_place"))
        self.assertIn("TCL6-14-OBV28-SUN", ids("seattle", "full"))       # born in daylight
        self.assertNotIn("TCL6-14-OBV28-SUN", ids("sydney", "full"))     # born before sunrise
        # the Moon-latitude line holds at the reading of every Sydney chart and over the civil day at the
        # place, but not over the whole 50-hour date-only window (Babylonian council, resolution.md 2.3)
        self.assertIn("MLC2190-MOON-LATITUDE", ids("sydney", "full"))
        self.assertIn("MLC2190-MOON-LATITUDE", ids("sydney", "date_place"))
        self.assertNotIn("MLC2190-MOON-LATITUDE", ids("sydney", "date"))

    def test_conditions_over_the_window(self):
        """Day 1 and the Moon's rising positive latitude are read over the whole window, as the sign lines are."""
        from babylonian import reading
        day1 = {"type": "moon_come_forth"}
        one = {"day": 1, "month": "Tebetu"}
        self.assertTrue(reading.applies(day1, {"calendar": {**one, "dates": [one]}}))
        self.assertFalse(reading.applies(day1, {"calendar": {**one, "dates": [{"day": 30}, one]}}))
        self.assertTrue(reading.applies(day1, {"calendar": one}))  # an engine block without the range
        lat = {"type": "moon_latitude_rising"}
        self.assertTrue(reading.applies(lat, {"moon_lat": [(1.0, 0.5), (0.5, 0.6), (1.5, 0.4)]}))
        self.assertFalse(reading.applies(lat, {"moon_lat": [(1.0, 0.5), (-0.2, 0.6), (1.5, 0.4)]}))
        self.assertFalse(reading.applies(lat, {"moon_lat": [(4.9, 0.1), (4.8, 0.2), (4.9, -0.1)]}))


def check(t, s, sch, v, msg):
    """Enough JSON Schema for the profile values: $ref, enum, type, bounds, required, additionalProperties."""
    if "$ref" in sch:
        sch = s["$defs"][sch["$ref"].split("/")[-1]]
    if "enum" in sch:
        t.assertIn(v, sch["enum"], msg)
    ty = sch.get("type")
    if isinstance(ty, list):  # a union, e.g. ["integer", "null"]
        if v is None and "null" in ty:
            return
        ty = next(x for x in ty if x != "null")
    if ty:
        py = {"boolean": bool, "integer": int, "number": (int, float), "string": str, "array": list, "object": dict}[ty]
        t.assertIsInstance(v, py, msg)
        if ty in ("integer", "number"):
            t.assertNotIsInstance(v, bool, msg)
            if "minimum" in sch: t.assertGreaterEqual(v, sch["minimum"], msg)
            if "maximum" in sch: t.assertLessEqual(v, sch["maximum"], msg)
            if "exclusiveMaximum" in sch: t.assertLess(v, sch["exclusiveMaximum"], msg)
    if isinstance(v, dict):
        for k in sch.get("required", []):
            t.assertIn(k, v, msg)
        if sch.get("additionalProperties") is False:
            t.assertLessEqual(set(v), set(sch["properties"]), msg)
        for k, x in v.items():
            if k in sch.get("properties", {}):
                check(t, s, sch["properties"][k], x, f"{msg}.{k}")
    if isinstance(v, list) and "items" in sch:
        for x in v:
            check(t, s, sch["items"], x, msg)


class Stub(unittest.TestCase):
    @unittest.skipIf(os.environ.get("BAB_RECORD_DRV"), "recording: the stub passes every call to the build")
    def test_unrecorded_call_fails(self):
        p = subprocess.run([sys.executable, STUB, "x", "pos", "2440000.500000", "38"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("ERR the stub has no recorded call", p.stderr)

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.json")
            p = subprocess.run([sys.executable, "-m", "babylonian", *args("seattle", "date"), "--drv", STUB,
                                "--ephe", "unused", "--out", out], capture_output=True, text=True,
                               cwd=os.path.dirname(BAB))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("S.E. 2300 Tebetu 3", p.stdout)
            r = load(out)
            self.assertEqual((r["tradition"], r["input_level"]), ("babylonian", "date"))
            self.assertIn("babylonian.positions.Moon", r["profile"])

    def test_arguments(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["chart", "--date", "1990-01-01", "--lat", "47.6"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["chart", "--date", "1990-01-01", "--time", "12:00"])


def same(a, b, tol=2e-6):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= tol * max(1, abs(a))
    return a == b


@unittest.skipUnless(os.path.exists(REAL_DRV), "modules/babylonian/build/drv_bab not built: run modules/babylonian/build.sh")
class RealDriver(unittest.TestCase):
    """With a real build: the recorded fixtures match what build/drv_bab prints, and the charts agree."""
    def test_fixtures_match_the_build(self):
        for c in load(os.path.join(BAB, "stub", "fixtures.json"))["calls"]:
            self.assertTrue(same(driver(*c["args"], drv=REAL_DRV), c["out"]), msg=" ".join(c["args"]))

    def test_charts_match_the_stub(self):
        for n in BIRTHS:
            for lvl in LEVELS:
                self.assertTrue(same(run(n, lvl, REAL_DRV), run(n, lvl)), msg=(n, lvl))

    def test_visibility_beyond_60_degrees(self):
        # swe_heliacal_ut works between 60 S and 60 N: a birthplace beyond is read at Babylon
        calls = []
        def drv(*a):
            calls.append(a)
            return subprocess.run([REAL_DRV, EPHE, *a], capture_output=True, text=True, check=True).stdout
        from argparse import ArgumentParser, Namespace
        from babylonian import cli, engine
        b = cli.prepare(Namespace(name="x", date="1990-01-01", time=None, tz="Europe/Oslo", lat=69.65, lon=18.96), ArgumentParser())
        with contextlib.redirect_stdout(io.StringIO()):
            r = engine.chart(b, drv)
        self.assertEqual(r["visibility_computed_at"], "Babylon")
        self.assertEqual([c[2:] for c in calls if c[0] == "hel"], [("32.54", "44.42")])
        self.assertEqual(r["calendar"]["computed_at"], "birthplace")


if __name__ == "__main__":
    unittest.main()
