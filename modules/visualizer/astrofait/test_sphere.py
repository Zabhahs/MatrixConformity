"""Tests for sphere.py (route (c) armillary generator) and the dw2json.py changes. Standard library only.

  cd modules/visualizer/astrofait && python3 -m unittest test_sphere -v

Optional: DW2JSON_SPHERE_ASC_DW=<work>/out/sphere_asc.dw (from render.sh) also checks that dw2json.py still
reproduces sphere.sample.json from the existing pipeline.
"""
import json, math, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import sphere  # noqa: E402

INPUT = os.path.join(HERE, "samples_input")
dot = lambda u, v: sum(a * b for a, b in zip(u, v))


def angle(u, v):
    c = dot(u, v) / math.sqrt(dot(u, u) * dot(v, v))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def bab(frame):
    return sphere.build(load(os.path.join(INPUT, f"bab_{frame}.engine.json")))


def lon_from_pos(out, p):
    e = out["ecliptic"]
    return math.degrees(math.atan2(dot(p, e["lon90"]), dot(p, e["lon0"]))) % 360


_JY = {}


def jyotish_1990():
    """The Jyotish engine JSON of the 1990 Seattle chart, from the recorded driver output (jyotish/stub)."""
    if "out" not in _JY:
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "jy.json")
            subprocess.run([sys.executable, os.path.join("jyotish", "jyotish.py"), "--drv", os.path.join("jyotish", "stub", "drv_stub.py"),
                            "--ephe", "unused", "--name", "A", "--local", "1990-01-01 12:00", "--tz", "America/Los_Angeles",
                            "--lat", "47.6", "--lon", "-122.3", "--asof", "2026-12-10", "--out", out],
                           cwd=MODULES, check=True, capture_output=True, text=True)
            _JY["out"] = sphere.build(load(out))
    return _JY["out"]


class JyotishRegression(unittest.TestCase):
    def test_objects_match_sphere_sample(self):
        """sphere.py from the engine JSON puts every object where Astrolog's wireframe (sphere.sample.json) has it."""
        ref = load(os.path.join(HERE, "sphere.sample.json"))
        out = jyotish_1990()
        got = {o["name"]: o for o in out["objects"]}
        self.assertEqual([o["name"] for o in ref["objects"]], [o["name"] for o in out["objects"]])
        for o in ref["objects"]:
            self.assertLessEqual(angle(o["pos"], got[o["name"]]["pos"]), 0.05, o["name"])
        self.assertAlmostEqual(out["align_yaw_deg"], ref["align_yaw_deg"], delta=0.01)
        self.assertLessEqual(angle(out["celestial_pole"], ref["celestial_pole"]), 0.05)
        self.assertLessEqual(angle(out["ecliptic"]["pole"], ref["ecliptic"]["pole"]), 0.05)

    def test_jyotish_fields(self):
        out = jyotish_1990()
        self.assertEqual(out["tradition"], "jyotish")
        self.assertEqual(out["frame_known"], "full")
        self.assertEqual(out["lagna"]["name"], "Meena")
        self.assertAlmostEqual(out["lagna"]["lon"], 354.4883, places=3)
        asc = next(o for o in out["objects"] if o["name"] == "Asc")
        self.assertLess(angle(asc["pos"], (0, 0, -1)), 1e-3)  # the lagna due east
        moon = next(o for o in out["objects"] if o["name"] == "Moon")
        self.assertEqual((moon["nakshatra"], moon["pada"]), ("Shatabhisha", 3))
        self.assertEqual({g["name"] for g in out["groups"]}, {"horizon", "prime_vertical", "meridian_houses", "zodiac", "spokes"})


class BabylonianFull(unittest.TestCase):
    def test_against_astrolog_wireframe(self):
        """Babylonian full frame against Astrolog's -XX -X3 wireframe (render.sh --babylonian, dw2json.py): bodies <= 0.03 deg."""
        ref = load(os.path.join(INPUT, "bab_full.astrolog_ref.json"))
        out = bab("full")
        got = {o["name"]: o for o in out["objects"]}
        self.assertEqual(sorted(got), sorted(o["name"] for o in ref["objects"]))
        for o in ref["objects"]:
            self.assertLessEqual(angle(o["pos"], got[o["name"]]["pos"]), 0.03, o["name"])
        stars = {s["id"]: s for s in out["normal_stars"]}
        self.assertEqual(len(ref["stars"]), 31)
        for s in ref["stars"]:  # star dots are single grid points of the wireframe
            self.assertLessEqual(angle(s["pos"], stars[s["id"]]["pos"]), 0.05, s["id"])
        self.assertLessEqual(angle(ref["ecliptic"]["pole"], out["ecliptic"]["pole"]), 0.03)

    def test_full_frame(self):
        out = bab("full")
        self.assertEqual((out["tradition"], out["frame_known"], out["conventional"], out["sid_mode"]), ("babylonian", "full", False, 38))
        self.assertEqual(out["align_yaw_deg"], 0.0)  # no lagna: compass directions stay true
        self.assertIsNone(out["moon_range"])
        self.assertTrue({"horizon", "spokes", "equator", "path_anu_enlil", "path_anu_ea", "zodiac"} <= {g["name"] for g in out["groups"]})
        self.assertFalse({"prime_vertical", "meridian_houses"} & {g["name"] for g in out["groups"]})
        self.assertAlmostEqual(out["sun_altitude_deg"], 19.37, delta=0.05)  # study 4.3: 19.41 with refraction
        self.assertEqual([o["name"] for o in out["objects"]], sphere.BAB_ORDER)
        self.assertEqual([o["god"] for o in out["objects"]], ["Sîn", "Šamaš", "Marduk", "Ištar", "Nabû", "Ninurta", "Nergal"])


class BabylonianDate(unittest.TestCase):
    def test_ecliptic_up_sun_east(self):
        out = bab("date")
        self.assertEqual(out["frame_known"], "date")
        self.assertLess(angle(out["ecliptic"]["pole"], (0, 1, 0)), 1e-4)
        sun = next(o for o in out["objects"] if o["name"] == "Sun")
        self.assertLess(angle(sun["pos"], (0, 0, -1)), 0.01)
        self.assertNotIn("horizon", {g["name"] for g in out["groups"]})
        self.assertFalse([l for l in out["labels"] if l["kind"] == "direction"])
        # the celestial pole is there for the equator and the Paths: the obliquity away from the ecliptic pole
        self.assertAlmostEqual(angle(out["celestial_pole"], (0, 1, 0)), out["obliquity_deg"], places=3)

    def test_moon_range(self):
        out = bab("date")
        mr = out["moon_range"]
        self.assertIsNotNone(mr)
        self.assertEqual(mr["signs"], [9, 10])  # Goat-fish or Great One (study 4.2)
        self.assertTrue(mr["sign_uncertain"])
        self.assertGreater(mr["span_deg"], 25)
        self.assertLess(angle(mr["arc"][0], next(o for o in out["objects"] if o["name"] == "Moon")["pos"]), 40)
        moon = next(o for o in out["objects"] if o["name"] == "Moon")
        self.assertTrue(moon["sign_uncertain"])
        self.assertEqual([o["name"] for o in out["objects"] if o["sign_uncertain"]], ["Moon"])


class BabylonianPlace(unittest.TestCase):
    def test_conventional_noon(self):
        E = load(os.path.join(INPUT, "bab_place.engine.json"))
        out = sphere.build(E)
        self.assertEqual((out["frame_known"], out["conventional"]), ("place", True))
        self.assertTrue(E["frame"]["conventional"])
        self.assertEqual(out["ramc_deg"], E["frame"]["ramc_deg"])
        self.assertIn("horizon", {g["name"] for g in out["groups"]})
        # the horizon frame of the engine's RAMC: the Sun stands where the horizon formula puts it
        s = E["positions"]["Sun"]
        v = sphere.horizon_vec(s["lon"], s["lat"], E["zodiac"]["ayanamsa_deg"], E["frame"]["obliquity_deg"],
                               E["frame"]["ramc_deg"], E["frame"]["lat"])
        sun = next(o for o in out["objects"] if o["name"] == "Sun")
        self.assertLess(angle(v, sun["pos"]), 0.01)
        mr = out["moon_range"]  # one sign over the local day, but the position is still a range
        self.assertEqual(mr["signs"], [10])
        self.assertFalse(mr["sign_uncertain"])


class Consistency(unittest.TestCase):
    def test_longitudes_read_back(self):
        for out in (bab("full"), bab("place"), bab("date"), jyotish_1990()):
            for o in out["objects"]:
                self.assertLess(abs((lon_from_pos(out, o["pos"]) - o["lon"] + 180) % 360 - 180), 0.01, o["name"])
            for s in out.get("normal_stars", []):
                if not s.get("missing"):
                    self.assertLess(abs((lon_from_pos(out, s["pos"]) - s["lon"] + 180) % 360 - 180), 0.01, s["id"])

    def test_samples_current(self):
        """The committed armillary.babylonian.*.json are sphere.py's output for samples_input/."""
        for frame in ("full", "place", "date"):
            committed = load(os.path.join(HERE, f"armillary.babylonian.{frame}.json"))
            self.assertEqual(json.loads(json.dumps(bab(frame), ensure_ascii=False)), committed, frame)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "o.json")
            r = subprocess.run([sys.executable, os.path.join(HERE, "sphere.py"), os.path.join(INPUT, "bab_date.engine.json"), out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(load(out)["frame_known"], "date")

    def test_sign_colours_by_land(self):
        """One table for the skybox and the armillary: sign_names carry each sign's land colour and label tint from
        maps/skybox.json, as the Babylonian council ruled them (docs/audit/babylonian-council/rulings.json)."""
        rulings = load(os.path.join(MODULES, "..", "docs", "audit", "babylonian-council", "rulings.json"))["sign_colours"]["lands"]
        rows = load(os.path.join(HERE, "..", "maps", "skybox.json"))["tables"]["babylonian_signs"]["rows"]
        for frame in ("full", "place", "date"):
            names = bab(frame)["sign_names"]
            self.assertEqual([n["key"] for n in names], [r["key"] for r in rows])
            for n, r in zip(names, rows):
                land = rulings[n["land"]]
                self.assertIn(n["key"], land["signs"])
                self.assertEqual((n["colour"], n["label_colour"]), (land["skybox"], land["armillary_label"]))
                self.assertEqual((n["land"], n["colour"], n["label_colour"]), (r["land"], r["colour"], r["label_colour"]))
        self.assertEqual(sphere.colour_table(), {k: (land, c, lc) for land, (ks, c, lc) in sphere.BAB_LANDS.items() for k in ks})

    def test_jyotish_has_no_babylonian_fields(self):
        out = jyotish_1990()
        for k in ("moon_range", "normal_stars", "paths"):
            self.assertNotIn(k, out)


def write_dw(path, segs):
    """Daedalus wireframe as Astrolog writes it: DW#, count, colour lines and x1 y1 z1 x2 y2 z2 lines."""
    lines, colour = ["DW#", str(len(segs))], None
    for c, a, b in segs:
        if c != colour:
            lines.append(c); colour = c
        lines.append(" ".join(str(v) for v in (*a, *b)))
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


class Dw2jsonNoHorizon(unittest.TestCase):
    """A synthetic wireframe with no horizon (as -YRZ 1 1 1 1 -XC draws it): ecliptic, two Normal Star dots,
    two object octahedra. dw2json.py used to raise IndexError on it."""

    def test_no_horizon_stars_and_fit(self):
        out0 = bab("date")
        zr = 2860
        to_ast = lambda p: (int(round(p[0] * zr)), int(round(p[2] * zr)), int(round(p[1] * zr)))  # visualizer -> Astrolog
        ecl = lambda lon, b: to_ast(sphere.Sphere(out0["ecliptic"]["lon0"], out0["ecliptic"]["lon90"], out0["ecliptic"]["pole"], 0, 23.44).ecl(lon, b))
        segs = []
        for i in range(1, 361):
            segs.append(("DkBlue", ecl(i - 1, 0), ecl(i, 0)))
            if i % 30:
                segs.append(("DkBlue", ecl(i, -0.5), ecl(i, 0)))
        stars = {"alTau": (45.1782, -5.4683), "alLeo": (125.2, 0.46)}
        for sid in sorted(stars):  # Astrolog draws them in byte order of the Bayer id
            x, y, z = ecl(*stars[sid])
            segs += [("GrayN 200", (x - 1, y, z), (x + 1, y, z)), ("GrayN 200", (x, y - 1, z), (x, y + 1, z)),
                     ("GrayN 200", (x, y, z - 1), (x, y, z + 1))]
        bodies = {"Sun": (256.6747, 0.0), "Mars": (225.7553, -0.0366)}
        for n, (lo, be) in bodies.items():
            x, y, z = ecl(lo, be); r = 20
            cx, cy = [x - r, x + r, x + r, x - r], [y - r, y - r, y + r, y + r]
            for k in range(4):
                segs += [("Red", (cx[k], cy[k], z), (x, y, z - r)), ("Red", (cx[k], cy[k], z), (x, y, z + r)),
                         ("Red", (cx[k], cy[k], z), (cx[(k + 1) & 3], cy[(k + 1) & 3], z))]
        with tempfile.TemporaryDirectory() as tmp:
            dw, js = os.path.join(tmp, "s.dw"), os.path.join(tmp, "s.json")
            write_dw(dw, segs)
            r = subprocess.run([sys.executable, os.path.join(HERE, "dw2json.py"), dw, js, "--tradition", "babylonian",
                                "--objects", "Sun", "Mars", "--stars", "alTau", "alLeo", "--lon", "Sun=256.6747"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            d = load(js)
        self.assertAlmostEqual(d["astrolog_radius"], zr, delta=1.0)
        self.assertEqual(d["ecliptic"]["fitted_from"], "zodiac circle")
        self.assertLess(angle(d["ecliptic"]["pole"], out0["ecliptic"]["pole"]), 0.02)
        self.assertEqual((d["tradition"], d["frame_known"]), ("babylonian", "date"))
        self.assertEqual(sorted(s["id"] for s in d["stars"]), ["alLeo", "alTau"])
        for s in d["stars"]:
            self.assertAlmostEqual(s["lon"], stars[s["id"]][0], delta=0.03)
            self.assertAlmostEqual(s["lat"], stars[s["id"]][1], delta=0.03)
        for o in d["objects"]:
            self.assertAlmostEqual(o["lon"], bodies[o["name"]][0], delta=0.03)
        self.assertEqual(d["align_yaw_deg"], 0.0)
        self.assertEqual(abs(d["longitude_check"][0]["error_deg"]) <= 0.03, True)


@unittest.skipUnless(os.environ.get("DW2JSON_SPHERE_ASC_DW"), "set DW2JSON_SPHERE_ASC_DW to render.sh's out/sphere_asc.dw")
class Dw2jsonRegression(unittest.TestCase):
    def test_reproduces_sphere_sample(self):
        """The existing pipeline (render.sh's dw2json call) still gives sphere.sample.json. The ecliptic is now fitted
        from the zodiac circle instead of the Sun and Asc markers: it moves by under 0.01 deg, and a few sign-boundary
        segments may change their sign tag; everything else is identical."""
        ref = load(os.path.join(HERE, "sphere.sample.json"))
        ref.pop("glyphs", None)  # Astrolog's glyphs (glyphs.json), which chart_sphere.py attaches and dw2json.py does not
        with tempfile.TemporaryDirectory() as tmp:
            js = os.path.join(tmp, "s.json")
            subprocess.run([sys.executable, os.path.join(HERE, "dw2json.py"), os.environ["DW2JSON_SPHERE_ASC_DW"], js, "--lat", "47.6",
                            "--objects", "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu", "Asc", "MC",
                            "--lon", "Sun=257.4334", "Moon=314.0481", "Mercury=271.8333", "Venus=282.45", "Mars=226.5",
                            "Jupiter=71.3667", "Saturn=261.9667", "Rahu=294.6833", "Ketu=114.6966", "Asc=354.4883"],
                           check=True, capture_output=True, text=True)
            d = load(js)
        self.assertEqual(set(d), set(ref))
        for k in ref:
            if k not in ("groups", "ecliptic", "longitude_check"):
                self.assertEqual(d[k], ref[k], k)
        for e in ("pole", "lon0", "lon90"):
            self.assertLess(angle(d["ecliptic"][e], ref["ecliptic"][e]), 0.01, e)
        for g, h in zip(d["groups"], ref["groups"]):
            self.assertEqual((g["name"], g["segments"]), (h["name"], h["segments"]))
            if "sign" in h:
                self.assertLessEqual(sum(1 for a, b in zip(g["sign"], h["sign"]) if a != b), 6)
        for a, b in zip(d["longitude_check"], ref["longitude_check"]):
            self.assertEqual(a["name"], b["name"])
            self.assertLess(abs(a["error_deg"]), 0.04)


if __name__ == "__main__":
    unittest.main()
