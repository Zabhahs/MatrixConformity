"""Tests for the visualizer resolver (docs/visualizer/resolver.md).

Run from modules/:  python3 -m unittest discover -s visualizer/resolver/tests -t .
"""
import copy
import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from visualizer.resolver import dumps, garden, resolve, validate_scene

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SAMPLES = os.path.join(MODULES, "visualizer", "samples")
FIX = os.path.join(HERE, "fixtures")
STAGES = ["membrane", "struggle", "melt", "shake_off", "figure", "manifest"]
ZONES = ["crown", "head_right", "head_left", "face", "throat", "chest", "back", "right_arm", "left_arm", "belly",
         "loins", "right_leg", "left_leg", "tail", "feet", "envelope"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sample(name):
    return load(os.path.join(SAMPLES, name))


def chart_a(snapshot):
    """The sample's Jyotish block with the engine's full positions (chart A of docs/index/jyotish-and-tools.md),
    as profile values (jyotish.positions.<point>), the form the profile store writes."""
    s = copy.deepcopy(snapshot)
    vals = s["modules"]["jyotish"]["values"]
    for point, p in load(os.path.join(FIX, "chart_a_positions.json"))["positions"].items():
        vals["jyotish.positions." + point] = p
    return s


def without_babylonian(snapshot):
    """snapshot with its Babylonian reading taken out (sample_full as the worked examples of
    docs/visualizer/clarity-and-scene.md 2.9 case 3 and docs/visualizer/familiar.md compute it)."""
    s = copy.deepcopy(snapshot)
    s["modules"].pop("babylonian", None)
    return s


class Samples(unittest.TestCase):
    _full = None

    @classmethod
    def full_scene(cls):
        if Samples._full is None:
            Samples._full = resolve(sample("sample_full.json"))
        return Samples._full

    @classmethod
    def setUpClass(cls):
        cls.full = cls.full_scene()
        cls.jy = resolve(sample("sample_jyotish_only.json"))
        cls.case3 = resolve(without_babylonian(sample("sample_full.json")))

    def test_validate(self):
        validate_scene(self.full)
        validate_scene(self.jy)

    def test_order_and_namespaces(self):
        for sc in (self.full, self.jy):
            for ns in ("sky", "metal", "form", "motion", "familiar", "style", "clarity"):
                self.assertIn(ns, sc)
            self.assertEqual(sc["schema_version"], "1")
            self.assertNotIn("resolved_at", sc)

    def test_clarity_case_1(self):
        c = self.jy["clarity"]
        self.assertAlmostEqual(c["total"], 0.085, places=3)
        self.assertAlmostEqual(c["jyotish"], 0.638, places=3)
        self.assertAlmostEqual(c["daat"], 0.067, places=3)
        self.assertEqual(c["emergence_name"], "membrane")
        doc = {"crown": 0.078, "head_right": 0.437, "head_left": 0.028, "face": 0.058, "throat": 0.071,
               "chest": 0.046, "back": 0.028, "right_arm": 0.028, "left_arm": 0.028, "belly": 0.028, "loins": 0.028,
               "right_leg": 0.079, "left_leg": 0.079, "tail": 0.048, "feet": 0.120, "envelope": 0.058}
        for z, v in doc.items():
            self.assertAlmostEqual(c["zone"][z], v, delta=0.0015, msg=z)

    def test_zone_matrix(self):
        m = self.jy["clarity"]["zone_matrix"]
        self.assertEqual(set(m["jyotish"]), set(ZONES))
        for z in ZONES:  # each zone's column is renormalised over the rows
            self.assertAlmostEqual(sum(row[z] for row in m.values()), 1.0, places=3, msg=z)
        # kalapurusha boost: the chart's occupied zones (feet, legs) lead the unoccupied ones
        jy = m["jyotish"]
        self.assertGreater(jy["feet"], jy["belly"])
        self.assertGreater(jy["right_leg"], jy["belly"])

    def test_clarity_case_3(self):
        """docs/visualizer/clarity-and-scene.md 2.9 case 3, amended values (cross-checks counted once): the
        full sample without its Babylonian reading."""
        c = self.case3["clarity"]
        self.assertAlmostEqual(c["total"], 0.725, delta=0.0015)
        for m, v in (("jyotish", 0.847), ("pas", 0.761), ("qcae", 0.795), ("raadsr", 0.840), ("soir", 0.813),
                     # Borderline: the formula every instrument uses since docs/VISION.md, seventeenth statement
                     # (was C x mean source fidelity x Q = 0.553)
                     ("anima_animus", 0.772), ("journal", 0.662), ("borderline", 0.545)):
            self.assertAlmostEqual(c[m], v, delta=0.0015, msg=m)
        self.assertEqual(c["emergence_name"], "figure")
        for z in ZONES:
            self.assertGreater(c["zone"][z], 0.6)

    def test_full_sample_with_its_babylonian_reading(self):
        """sample_full carries a full Babylonian reading beside Jyotish (the real engine run, confidence
        0.55): the two complement each other (tables.shared_weight), Jyotish keeps the higher fidelity and
        draws the sky, and the total rises from case 3's 0.725 to 0.735."""
        c, c3 = self.full["clarity"], self.case3["clarity"]
        self.assertAlmostEqual(c["babylonian"], 0.488, delta=0.0015)
        self.assertAlmostEqual(c["jyotish"], c3["jyotish"], places=6)
        chart = 1 - (1 - c["jyotish"]) * (1 - c["babylonian"])
        self.assertAlmostEqual(c["total"] - c3["total"], 0.134 * (chart - c["jyotish"]), places=5)
        self.assertAlmostEqual(c["total"], 0.735, delta=0.0015)
        self.assertEqual(c["emergence_name"], "figure")
        self.assertEqual(self.full["sky"]["tradition"], "jyotish")
        self.assertEqual(self.full["sky"]["mode"], "chart")
        f = self.full["familiar"]
        self.assertEqual((f["tier"], f["species"], f["tradition"]), ("yoni", "tiger", "jyotish"))
        self.assertAlmostEqual(f["clarity"], 0.863, delta=0.001)
        self.assertAlmostEqual(f["visibility"], 0.904, delta=0.002)

    def test_six_stages(self):
        rows = load(os.path.join(MODULES, "visualizer", "maps", "clarity.json"))["tables"]["emergence_stages"]
        self.assertEqual([r["name"] for r in sorted(rows, key=lambda r: r["stage"])], STAGES)
        self.assertEqual(self.jy["clarity"]["emergence_stage"], 0)
        self.assertEqual(self.full["clarity"]["emergence_stage"], 4)

    def test_zone_floor(self):
        body = load(os.path.join(MODULES, "visualizer", "maps", "clarity.json"))["tables"]["body"]
        self.assertEqual(body["matrix_floor"], 0.04)
        m = self.jy["clarity"]["zone_matrix"]
        self.assertTrue(all(v > 0 for row in m.values() for v in row.values()))

    def test_body_plan_and_push_targets(self):
        for sc in (self.full, self.jy):
            plan = sc["clarity"]["body_plan"]
            parts = {p["part"] for p in plan}
            for core in ("head", "face", "neck", "torso", "right_arm", "left_arm", "belly", "loins", "right_leg",
                         "left_leg", "feet"):
                self.assertIn(core, parts)
            pt = sc["clarity"]["struggle"]["push_targets"]
            self.assertAlmostEqual(sum(pt.values()), 1.0, places=2)
        self.assertGreater(len(self.full["clarity"]["body_plan"]), len(self.jy["clarity"]["body_plan"]))

    def test_familiar_worked_example(self):
        f = self.case3["familiar"]
        want = {"tier": "yoni", "mode": "single", "figure": "anima", "route": "compensatory", "species": "tiger",
                "sex": "female", "yoni_sex": "female", "concord": 1, "fantastic_form": "shardula", "stage_mean": 0.45,
                "fantastic": 0.1, "habitat": "upright", "coat": "albedo", "menace": 0, "dimorphism": 0.56,
                "carrier": "IF", "element": "water", "sureness": 0.587, "response": "compensate",
                "operation": "distillatio", "scale": 0.788, "distance": 1.5, "home_theta": 180.0,
                "behaviour": "facing", "attention": 0.725, "gaze": "soul", "triangle_budget": 352, "colour": "#f4f4f0"}
        for k, v in want.items():
            if isinstance(v, float):
                self.assertAlmostEqual(f[k], v, places=3, msg=k)
            else:
                self.assertEqual(f[k], v, msg=k)
        self.assertEqual({k: f["unit"][k] for k in ("kind", "nakshatra", "pada", "sign")},
                         {"kind": "seventh", "nakshatra": "Chitra", "pada": 1, "sign": "Kanya"})
        self.assertAlmostEqual(f["unit"]["lon"], 174.4883, places=3)
        # clarity, resolution, visibility as in docs/visualizer/familiar.md (amended values, cross-checks counted once)
        self.assertAlmostEqual(f["clarity"], 0.859, delta=0.001)
        self.assertAlmostEqual(f["visibility"], 0.901, delta=0.002)

    def test_familiar_jyotish_only(self):
        f = self.jy["familiar"]
        self.assertTrue(f["present"])
        self.assertEqual(f["tier"], "vahana")
        self.assertEqual(f["species"], "lion")  # Shatabhisha -> lord Rahu -> vahana lion

    def test_motion_open_emotion(self):
        m = self.full["motion"]
        self.assertGreater(len(m["emotion"]["space"]), 90)
        for k in ("valence", "arousal", "dominance"):
            self.assertIn(k, m["emotion"])
        for k in ("force", "urgency", "regularity", "recovery"):
            self.assertGreaterEqual(m["demeanour"][k], 0)
            self.assertLessEqual(m["demeanour"][k], 1)
        self.assertGreaterEqual(m["pulse_bpm"], 36)
        self.assertLessEqual(m["pulse_bpm"], 140)
        self.assertEqual(m["era_gait"]["lord"], "Saturn")

    def test_emotion_input(self):
        s = sample("sample_full.json")
        mixed = resolve(s, emotion=[{"name": "bittersweet", "weight": 0.6}, {"name": "rage", "weight": 0.4}])
        raw = resolve(s, emotion={"v": 0.9, "a": 0.9, "d": 0.9})
        validate_scene(mixed)
        validate_scene(raw)
        self.assertEqual([b["name"] for b in mixed["motion"]["emotion"]["blend"]], ["bittersweet", "rage"])
        self.assertGreater(raw["motion"]["emotion"]["valence"], self.full["motion"]["emotion"]["valence"])
        self.assertNotEqual(dumps(mixed["style"]), dumps(raw["style"]))

    def test_explain_routes(self):
        e = self.full["explain"]
        self.assertTrue(all("map" in v and "rule" in v for v in e.values()))
        inp = e["sky.light.rim.colour"]["inputs"][0]
        self.assertEqual(inp["key"], "jyotish.lagna")
        self.assertTrue(inp["route"])
        self.assertTrue(inp["letters"])


class MergeEquivalents(unittest.TestCase):
    """A symbol that loses a merge to one equivalent must not be read again for its next equivalent.
    Before the fix this raised KeyError, so the scene of every full-battery profile answered 500."""

    def test_symbol_merged_away_is_not_read_again(self):
        from visualizer.resolver.form import Forms
        f = Forms.__new__(Forms)
        f.lex = {"a": {"relations": [{"type": "equivalent_to", "target": "b"},
                                     {"type": "equivalent_to", "target": "c"}]}}
        c = {k: {"id": k, "kind": "figure", "score": s, "base_score": s, "keys": {key}}
             for k, s, key in (("a", 1.0, "k.a"), ("b", 2.0, "k.b"), ("c", 3.0, "k.c"))}
        out = f.merge_and_converge(c)
        self.assertEqual(sorted(out), ["b", "c"])
        self.assertEqual(out["b"]["merged"], ["a"])
        self.assertEqual(out["b"]["keys"], {"k.a", "k.b"})
        self.assertAlmostEqual(out["b"]["score"], 2.25)


class Determinism(unittest.TestCase):
    def test_same_input_same_scene(self):
        for name in ("sample_full.json", "sample_jyotish_only.json"):
            a = dumps(resolve(sample(name)))
            b = dumps(resolve(copy.deepcopy(sample(name))))
            self.assertEqual(a, b, name)

    def test_cli_matches_api(self):
        out = subprocess.run([sys.executable, "-m", "visualizer.resolver", "resolve", "--profile",
                              os.path.join(SAMPLES, "sample_full.json"), "--validate"], cwd=MODULES,
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), json.loads(dumps(resolve(sample("sample_full.json")))))


class SelfHarmFlag(unittest.TestCase):
    """Owner's ruling: borderline.flags.self_harm_positive is raised in analysis only; the scene does not react."""

    def test_flag_does_not_change_the_scene(self):
        base = sample("sample_full.json")
        flagged = copy.deepcopy(base)
        flagged["modules"]["borderline"]["values"]["borderline.flags.self_harm_positive"] = True
        a, b = resolve(base), resolve(flagged)
        for ns in ("sky", "metal", "form", "motion", "familiar", "style", "clarity", "symbols"):
            self.assertEqual(dumps(a[ns]), dumps(b[ns]), ns)
        self.assertNotIn("self_harm", json.dumps(b["explain"]))


class Metals(unittest.TestCase):
    def test_worked_example_a(self):
        sc = resolve(chart_a(sample("sample_jyotish_only.json")), validate=True)
        m = sc["metal"]
        want_s = {"Saturn": 5.25, "Jupiter": 2.875, "Mars": 3.125, "Sun": 0.5, "Venus": 0.575, "Mercury": 0.575,
                  "Moon": 0.5}
        for p, v in want_s.items():
            self.assertAlmostEqual(m["strength"][p], v, places=4, msg=p)
        want_w = {"lead": 0.3918, "tin": 0.2146, "iron": 0.2332, "gold": 0.0373, "copper": 0.0429,
                  "quicksilver": 0.0429, "silver": 0.0373}
        for k, v in want_w.items():
            self.assertAlmostEqual(m["weight"][k], v, places=3, msg=k)
        want_t = {"lead": 0.43, "tin": 0.264, "iron": 0.065, "gold": 0.0, "copper": 0.38, "quicksilver": 0.072,
                  "silver": 0.38}
        for k, v in want_t.items():
            self.assertAlmostEqual(m["tarnish"][k], v, places=3, msg=k)
        for k in ("tin", "copper", "quicksilver"):
            self.assertAlmostEqual(m["aniso_angle"][k], 1.5708, places=4)
        self.assertEqual(m["smoke"], 0.0)
        g = sc["sky"]["graha"]
        self.assertTrue(g["Saturn"]["combust"])
        self.assertEqual(g["Venus"]["retro_trail_deg"], 6)


# The approved contract (implementation_plan.md): style.time_of_day (phase 2 amendment) and style.armillary.
TIME_OF_DAY = {  # phase 2 amendment: cobalt day, red-sun amber golden hour, slate-teal night
    "day": {"sky_zenith": "#1d4fb4", "sky_horizon": "#a8c8e4", "fog_near": "#6d8fb0", "fog_mid": "#8fb0d0",
            "fog_far": "#c4d8ea", "ambient_sky": "#7fa6d6", "ambient_ground": "#2a2c26", "key_colour": "#fff4e6",
            "key_intensity": 2.2, "bloom_strength": 0.35, "rays_strength": 0.4, "exposure": -0.3,
            "figure_exposure": 0.6, "star_visibility": 0, "sun_disc_colour": "#fff8e8", "sun_diameter_deg": 1.5},
    "golden": {"sky_zenith": "#6a2a1e", "sky_horizon": "#f0a040", "fog_near": "#5a3a2a", "fog_mid": "#a8603a",
               "fog_far": "#f2b060", "ambient_sky": "#c87848", "ambient_ground": "#2a1610", "key_colour": "#ff6a2a",
               "key_intensity": 2.0, "bloom_strength": 0.55, "rays_strength": 1.0, "exposure": -0.2,
               "figure_exposure": 0.75, "star_visibility": 0.15, "sun_disc_colour": "#d8301e", "sun_diameter_deg": 8},
    "night": {"sky_zenith": "#050a14", "sky_horizon": "#2a4452", "fog_near": "#1a2c34", "fog_mid": "#2e4a56",
              "fog_far": "#3d5b6e", "ambient_sky": "#2a4250", "ambient_ground": "#0c1012", "key_colour": "#a8c0d8",
              "key_intensity": 0.35, "bloom_strength": 0.65, "rays_strength": 0.8, "exposure": 0.0,
              "figure_exposure": 1.0, "star_visibility": 1},
}
# Phase 2 (implementation_plan.md, "Contract, phase 2"): the dome of the firmament and the sky bodies.
ARMILLARY_STYLE = {"view": "dome", "dome_radius": 3000, "colour_day": "#b3261e", "colour_night": "#e8b44a",
                   "emissive_day": 1.0, "emissive_night": 3.0, "opacity_day": 0.32, "opacity_night": 0.4,
                   "sky_scatter_day": 0.65, "horizon_fade_deg": 25, "glyph_size_deg": 4, "graha_glyph_size_deg": 2.5,
                   "spin": "sidereal", "breath_hz": 0.08, "breath_depth": 0.12, "tube_sides": 4, "line_width_deg": 0.12,
                   "minor_width_deg": 0.05, "halo_day": 0.04, "halo_night": 0.25, "full_view_distance": 2.6,
                   "full_view_seconds": 2.5}
SKY_BODIES = {"moon_diameter_deg": 3.0, "eye_moon_diameter_deg": 40, "eye_moon_offset_deg": [-14, 6],
              "eye_moon_colour": "#a8c4e6", "eye_moon_engraving": 0.1, "day_fade": 0.6,
              "moon_surface": "moon", "eye_moon_surface": "eye", "eye_moon_anchor": "fixed",
              "eye_moon_fixed_az_offset_deg": -26, "eye_moon_fixed_alt_deg": -4}
SPHERE = os.path.join(MODULES, "visualizer", "astrofait", "sphere.sample.json")
SEATTLE = {"lat": 47.6, "lon": -122.3, "tz": "America/Los_Angeles"}


def with_birth(snapshot, lat, lon, tz):
    s = copy.deepcopy(snapshot)
    s["modules"]["subject"] = {"observation": {"observed_at": "2026-01-01T00:00:00Z", "confidence": 1.0,
                                               "retake_count": 0, "rater": "self", "source": "in_app"},
                               "values": {"subject.birth.date": "1990-01-01", "subject.birth.time": "12:00",
                                          "subject.birth.lat": lat, "subject.birth.lon": lon, "subject.birth.tz": tz}}
    return s


class RealSkyAndArmillary(unittest.TestCase):
    """The hour comes from the real Sun in the renderer; the resolver gives the palettes, the dome's
    look, the viewer's place and the subject's chart sphere."""

    @classmethod
    def setUpClass(cls):
        cls.full = resolve(sample("sample_full.json"))
        cls.sphere = load(SPHERE)

    def test_time_of_day_and_armillary_style_are_the_contract(self):
        for sc in (self.full, resolve(sample("sample_jyotish_only.json"))):
            self.assertEqual(sc["style"]["time_of_day"], TIME_OF_DAY)
            self.assertEqual(sc["style"]["armillary"], ARMILLARY_STYLE)
            self.assertEqual(sc["style"]["sky_bodies"], SKY_BODIES)
            for k in ("style.time_of_day", "style.armillary", "style.sky_bodies"):
                self.assertEqual(sc["explain"][k]["rule"], 32)

    def test_armillary_style_is_checked(self):
        import jsonschema
        for bad in (dict(ARMILLARY_STYLE, view="orbit"), dict(ARMILLARY_STYLE, distance=320),
                    {k: v for k, v in ARMILLARY_STYLE.items() if k != "dome_radius"}):
            sc = copy.deepcopy(self.full)
            sc["style"]["armillary"] = bad
            with self.assertRaises(jsonschema.ValidationError):
                validate_scene(sc)
        for bad in (dict(SKY_BODIES, eye_moon_offset_deg=[-14]), dict(SKY_BODIES, earth_offset_deg=[-9, 4]),
                    dict(SKY_BODIES, eye_moon_colour="pale")):
            sc = copy.deepcopy(self.full)
            sc["style"]["sky_bodies"] = bad
            with self.assertRaises(jsonschema.ValidationError):
                validate_scene(sc)
        # the Sun's disc: day and golden carry it, night has none
        for t, change in (("day", lambda p: p.pop("sun_disc_colour")), ("golden", lambda p: p.pop("sun_diameter_deg")),
                          ("night", lambda p: p.update(sun_diameter_deg=1.5))):
            sc = copy.deepcopy(self.full)
            change(sc["style"]["time_of_day"][t])
            with self.assertRaises(jsonschema.ValidationError, msg=t):
                validate_scene(sc)

    def test_sphere_glyphs_are_checked(self):
        import jsonschema
        for change in (lambda g: g.pop("signs"), lambda g: g["signs"].pop("12"),
                       lambda g: g["objects"]["Sun"].append([[0.0, 0.0]])):
            bad = copy.deepcopy(self.sphere)
            change(bad["glyphs"])
            with self.assertRaises(jsonschema.ValidationError):
                resolve(sample("sample_full.json"), armillary=bad, validate=True)

    def test_no_chosen_hour(self):
        st = self.full["style"]
        for k in ("atmo_time", "atmo_key_elevation_deg"):
            self.assertNotIn(k, st)
            self.assertNotIn("style." + k, self.full["explain"])
        # the colours of an hour are not chosen either: the golden defaults stay as the map gives them
        self.assertEqual(st["atmo_fog_far_colour"], "#f2b060")
        # the flat atmo defaults are the golden-hour palette (phase 2 amendment)
        gold = TIME_OF_DAY["golden"]
        self.assertEqual({k: st["atmo_" + k] for k in ("fog_near_colour", "ambient_sky", "ambient_ground", "sun_colour")},
                         {"fog_near_colour": gold["fog_near"], "ambient_sky": gold["ambient_sky"],
                          "ambient_ground": gold["ambient_ground"], "sun_colour": gold["key_colour"]})
        # and the flat post and sun-intensity bases are the golden values, under the dasha factors
        maps = {p["name"]: p["default"] for p in load(os.path.join(MODULES, "visualizer", "maps", "style.json"))["parameters"]}
        self.assertEqual([maps["style." + k] for k in ("post_exposure", "post_bloom_strength", "post_rays_strength",
                                                      "atmo_sun_intensity")],
                         [gold["exposure"], gold["bloom_strength"], gold["rays_strength"], gold["key_intensity"]])
        self.assertEqual(st["post_exposure"], gold["exposure"])
        self.assertAlmostEqual(st["atmo_sun_intensity"], round(2.0 * (1 - 0.7 * st["weather_overcast"]), 4))
        self.assertTrue(1.0 <= st["post_rays_strength"] <= 1.5)  # x (1 + 0.5 clear)
        self.assertNotIn("style.atmo_fog_far_colour", self.full["explain"])

    def test_dasha_layers_still_apply(self):
        st, sky = self.full["style"], self.full["sky"]
        veil = sky["saturn"]["veil"]
        self.assertAlmostEqual(st["weather_mist"], round(0.15 + 0.8 * veil, 4))
        self.assertIn("style.weather_overcast", self.full["explain"])
        self.assertIn("style.flicker", self.full["explain"])
        md = sky["dasha"]["md_halo"]["colour"]
        self.assertEqual(self.full["explain"]["style.atmo_fog_mid_colour"]["rule"], 36)
        self.assertNotEqual(st["atmo_fog_mid_colour"], "#a8603a", md)
        from visualizer.resolver.style import _mix
        self.assertEqual(st["atmo_fog_mid_colour"], _mix("#a8603a", md, 0.15))  # the new golden fog_mid, 15% to the lord
        self.assertEqual(st["fog_glow"]["colour"], sky["horizon_glow"]["colour"])

    def test_figure_exposure_is_the_stage_value(self):
        sc = self.full
        rows = load(os.path.join(MODULES, "visualizer", "maps", "style.json"))["tables"]["stages"]
        k = sc["clarity"]["emergence_stage"]
        want = next(r["figure_exposure_day"] for r in rows.values() if r["index"] == k)
        self.assertAlmostEqual(sc["style"]["figure_exposure"], want)

    def test_observer_from_the_birth_record(self):
        """subject.birth.* is the one store of the birth place; the engine's copy of its input is provenance
        and does not pass the gather (docs/VISION.md, fifteenth statement)."""
        self.assertEqual(self.full["sky"]["observer"], SEATTLE)
        keys = [i["key"] for i in self.full["explain"]["sky.observer"]["inputs"]]
        self.assertEqual(keys, ["subject.birth.lat", "subject.birth.lon", "subject.birth.tz"])

    def test_observer_from_subject_birth(self):
        sc = resolve(with_birth(sample("sample_full.json"), -33.87, 151.21, "Australia/Sydney"), validate=True)
        self.assertEqual(sc["sky"]["observer"], {"lat": -33.87, "lon": 151.21, "tz": "Australia/Sydney"})
        self.assertEqual(sc["explain"]["sky.observer"]["inputs"][0]["key"], "subject.birth.lat")

    def test_observer_given(self):
        sc = resolve(sample("sample_full.json"), observer={"lat": 51.5, "lon": -0.12, "tz": "Europe/London"},
                     validate=True)
        self.assertEqual(sc["sky"]["observer"], {"lat": 51.5, "lon": -0.12, "tz": "Europe/London"})
        with self.assertRaises(ValueError):
            resolve(sample("sample_full.json"), observer={"lat": 95, "lon": 0})

    def test_observer_unknown(self):
        snap = copy.deepcopy(sample("sample_full.json"))
        for k in ("lat", "lon", "tz"):
            snap["modules"]["subject"]["values"].pop("subject.birth." + k)
        sc = resolve(snap, validate=True)  # the Jyotish engine's own place (its extra) is not read
        self.assertIsNone(sc["sky"]["observer"])

    def test_armillary_null_unless_given(self):
        self.assertIn("armillary", self.full)
        self.assertIsNone(self.full["armillary"])
        sc = resolve(sample("sample_full.json"), armillary=self.sphere, validate=True)
        self.assertEqual(sc["armillary"], self.sphere)
        bad = copy.deepcopy(self.sphere)
        del bad["groups"]
        import jsonschema
        with self.assertRaises(jsonschema.ValidationError):
            resolve(sample("sample_full.json"), armillary=bad, validate=True)

    def test_cli_armillary_and_observer(self):
        out = subprocess.run([sys.executable, "-m", "visualizer.resolver", "resolve", "--profile",
                              os.path.join(SAMPLES, "sample_full.json"), "--armillary", SPHERE,
                              "--observer", "40.71,-74.01,America/New_York", "--validate"], cwd=MODULES,
                             capture_output=True, text=True, check=True).stdout
        sc = json.loads(out)
        self.assertEqual(sc["armillary"], self.sphere)
        self.assertEqual(sc["sky"]["observer"], {"lat": 40.71, "lon": -74.01, "tz": "America/New_York"})
        self.assertLess(len(out.splitlines()), 30000)  # the line set stays on one line

    def test_sample_scenes_carry_the_contract(self):
        full = load(os.path.join(MODULES, "visualizer", "renderer", "scenes", "sample_full.scene.json"))
        jy = load(os.path.join(MODULES, "visualizer", "renderer", "scenes", "sample_jyotish_only.scene.json"))
        validate_scene(full)
        validate_scene(jy)
        self.assertEqual(full["armillary"], self.sphere)
        self.assertEqual(full["sky"]["observer"], SEATTLE)
        self.assertIsNone(jy["armillary"])  # the renderer's fallback rings
        for sc in (full, jy):
            self.assertEqual(sc["style"]["time_of_day"], TIME_OF_DAY)
            self.assertEqual(sc["style"]["armillary"], ARMILLARY_STYLE)
            self.assertEqual(sc["style"]["sky_bodies"], SKY_BODIES)
            self.assertNotIn("atmo_time", sc["style"])
        # the sphere carries Astrolog's glyphs: a sign glyph for every sign label, a glyph for every object
        g = full["armillary"]["glyphs"]
        for lb in full["armillary"]["labels"]:
            if lb["kind"] == "sign":
                self.assertIn(str(lb["index"] + 1), g["signs"])
        self.assertEqual(sorted(o["name"] for o in full["armillary"]["objects"]), sorted(g["objects"]))
        self.assertEqual(len(g["sign_colours"]), 12)


BAB_BODIES = {"Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars"}


def with_babylonian(snapshot, name="sample_babylonian_only.json"):
    """snapshot with the Babylonian sample's babylonian and subject blocks added (name: a sample file
    or a snapshot)."""
    s = copy.deepcopy(snapshot)
    b = (sample(name) if isinstance(name, str) else name)["modules"]
    s["modules"]["babylonian"] = copy.deepcopy(b["babylonian"])
    s["modules"].setdefault("subject", copy.deepcopy(b["subject"]))
    return s


def babylonian_full():
    """The date + place sample turned into a full-input reading (time known: the true frame)."""
    s = sample("sample_babylonian_place.json")
    b = s["modules"]["babylonian"]
    b["observation"]["items_answered"] = 3
    b["observation"]["input_level"] = "full"
    b["observation"]["confidence"] = 0.55
    b["values"]["babylonian.input_level"] = "full"
    b["extra"]["input_level"] = "full"
    b["extra"]["frame"] = {"frame_known": "full", "ramc_deg": 341.5, "obliquity_deg": 23.4408, "lat": 47.6,
                           "conventional": False}
    return s


class Babylonian(unittest.TestCase):
    """No Jyotish chart, a Babylonian reading: sky.mode babylonian, the frame per input level."""

    @classmethod
    def setUpClass(cls):
        cls.date = resolve(sample("sample_babylonian_only.json"), validate=True)
        cls.place = resolve(sample("sample_babylonian_place.json"), validate=True)
        cls.full = resolve(babylonian_full(), validate=True)

    def test_mode_and_bodies(self):
        for sc in (self.date, self.place, self.full):
            sky = sc["sky"]
            self.assertEqual(sky["mode"], "babylonian")
            self.assertEqual(set(sky["graha"]), BAB_BODIES)  # 7 bodies, no nodes, no Asc
            self.assertIsNone(sky["band"]["nakshatra_colour"])
            cols = sky["band"]["sign_colour"]
            self.assertEqual(len(cols), 12)
            # coloured by land (Babylonian council, resolution.md 2.1): four colours, neighbours always differ
            self.assertEqual(len(set(cols)), 4)
            self.assertTrue(all(cols[i] != cols[(i + 1) % 12] for i in range(12)))
            self.assertEqual(cols[0], "#d9a441")  # HiredMan: Akkad
            for h in ("md_halo", "ad_halo", "pd_halo"):
                self.assertFalse(sky["dasha"][h].get("visible"))
            self.assertEqual(sky["saturn"]["veil"], 0.0)
            self.assertFalse(sky["saturn"]["ghost"]["visible"])
            self.assertEqual(sky["graha"]["Mars"]["disc_colour"], "#c2261c")  # the red star
            self.assertEqual(sky["graha"]["Jupiter"]["name"], "MUL.BABBAR")  # the White Star
            self.assertEqual(sky["graha"]["Moon"]["god"], "Sîn")
            self.assertTrue(sc["clarity"]["gate"]["babylonian"])
            self.assertFalse(sc["clarity"]["gate"]["jyotish"])
            self.assertEqual(sc["explain"]["sky.mode"]["rule"], 43)
        g = self.date["sky"]["graha"]
        self.assertFalse(g["Mercury"]["visible"])  # babylonian.visibility.Mercury: invisible
        self.assertLess(g["Mercury"]["brightness"], g["Venus"]["brightness"])

    def test_frame_date(self):
        sky = self.date["sky"]
        fr = sky["frame"]
        self.assertEqual(fr["frame_known"], "date")
        self.assertTrue(fr["conventional"])
        self.assertEqual(fr["asc_lon"], sky["graha"]["Sun"]["lon"])  # the Sun at the east point
        self.assertEqual(sky["graha"]["Sun"]["theta"], 0.0)
        self.assertAlmostEqual(fr["culmination_alt"], 57.46, places=2)  # mean frame at Babylon
        self.assertEqual(sky["below_horizon_dim"], 1.0)  # no horizon
        m = sky["graha"]["Moon"]
        self.assertTrue(m["uncertain"])
        self.assertEqual(m["uncertain_arc"]["signs"], ["GoatFish", "GreatOne"])
        self.assertAlmostEqual(m["uncertain_arc_deg"], 322.36 - 294.31, places=2)

    def test_frame_place(self):
        sky = self.place["sky"]
        fr = sky["frame"]
        self.assertEqual(fr["frame_known"], "place")
        self.assertTrue(fr["conventional"])
        self.assertEqual(sky["below_horizon_dim"], 1.0)  # the noon sky does not turn (Babylonian council)
        self.assertTrue(60 < fr["asc_azimuth"] < 120)
        self.assertTrue(60 < sky["graha"]["Sun"]["theta"] < 120)  # conventional local noon: the Sun high
        self.assertFalse(sky["graha"]["Moon"]["uncertain"])
        self.assertNotIn("uncertain_arc", sky["graha"]["Moon"])

    def test_frame_full(self):
        from visualizer.resolver import jy
        sky = self.full["sky"]
        fr = sky["frame"]
        self.assertEqual(fr["frame_known"], "full")
        self.assertFalse(fr["conventional"])
        want = jy.horizon_frame(341.5, 23.4408, 47.6, 24.4727)
        self.assertAlmostEqual(fr["asc_lon"], want["asc_lon"], places=3)
        self.assertAlmostEqual(fr["culmination_alt"], want["culmination_alt"], places=3)
        self.assertIn("day_birth", sky)
        self.assertEqual(sky["below_horizon_dim"], 0.35)
        self.assertEqual(self.full["explain"]["sky.frame.asc_lon"]["rule"], 44)

    def test_horizon_frame_matches_jyotish_engine(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("jyotish_engine", os.path.join(MODULES, "jyotish", "jyotish.py"))
        J = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(J)
        from visualizer.resolver import jy
        for ramc, lat in ((281.2, 47.6), (10.0, -33.9), (150.0, 32.54)):
            f = jy.horizon_frame(ramc, 23.44, lat, 24.47)
            alt, az = J.horizon(f["asc_lon"], 0.0, 24.47, 23.44, ramc, lat)
            ref = J.frame(f["asc_lon"], 0.0, ramc, 23.44, 24.47, lat)
            self.assertAlmostEqual(alt, 0.0, places=3)
            self.assertAlmostEqual(f["asc_azimuth"], ref["asc_azimuth_deg"], places=2)
            self.assertAlmostEqual(f["culmination_alt"], ref["ecliptic_tilt_deg"], places=2)

    def test_no_figure_unrouted_familiar(self):
        """No Anima/Animus data and the Babylonian reading leading: the creature of the Moon's sign, else the
        Sun's, unsexed, stage 1, visibility 0.25 x local('babylonian'), no lord (rule 9; Babylonian council,
        docs/audit/babylonian-council/resolution.md 2.2, item 2d), as rule 8 does for Jyotish."""
        from visualizer.resolver import clarity as C
        want = {"date": ("babylonian_sun", "Pabilsag", "horse"), "place": ("babylonian_moon", "GreatOne", "fish")}
        for name, sc in (("date", self.date), ("place", self.place)):
            f = sc["familiar"]
            self.assertTrue(f["present"], name)
            self.assertEqual((f["tier"], f["figure"], f["sex"], f["mode"]), ("babylonian", "none", "none", "single"), name)
            self.assertEqual((f["unit"]["kind"], f["unit"]["sign"], f["species"]), want[name])
            self.assertEqual(f["stage_spread"], [1, 0, 0, 0])
            self.assertIsNone(f["lord"])
            self.assertEqual(f["lord_bond"], 0)
            self.assertEqual(f["tradition"], "babylonian")
            self.assertEqual(sc["explain"]["familiar.tier"]["rule"], 9)
            self.assertEqual(sc["explain"]["familiar.tier"]["status"], "ruled")
            local = 0.6 * sc["clarity"]["babylonian"] + 0.4 * sc["clarity"]["curve"]  # clarity-and-scene.md 3.1
            self.assertAlmostEqual(f["visibility"], 0.25 * local, places=4)
            self.assertLess(f["visibility"], 0.06)  # faint: the creature waiting to be claimed

    def test_unrouted_familiar_first_sign_when_uncertain(self):
        """The Sun's sign uncertain too (an ingress inside the window): the first sign of its range."""
        s = sample("sample_babylonian_only.json")
        ex = s["modules"]["babylonian"]["extra"]["positions"]["Sun"]
        ex.update(sign_uncertain=True, signs=["Scorpion", "Pabilsag"], lon_range=[239.0, 241.0])
        s["modules"]["babylonian"]["values"]["babylonian.positions.Sun"]["sign_uncertain"] = True
        f = resolve(s, validate=True)["familiar"]
        self.assertEqual((f["unit"]["kind"], f["unit"]["sign"], f["species"]), ("babylonian_sun", "Scorpion", "scorpion"))
        self.assertEqual([c["name"] for c in f["candidates"]], ["Scorpion", "Pabilsag"])

    def test_sky_tradition_without_jyotish(self):
        for sc in (self.date, self.place, self.full):
            self.assertEqual(sc["sky"]["tradition"], "babylonian")

    def test_complement_jyotish_leads(self):
        """A full Jyotish reading and a full Babylonian one: both are gathered and both count; Jyotish has
        the higher fidelity, so it draws the sky (implementation_plan.md D7)."""
        sc = resolve(with_babylonian(sample("sample_full.json"), babylonian_full()), validate=True)
        c = sc["clarity"]
        self.assertTrue(c["gate"]["babylonian"])
        self.assertTrue(c["gate"]["jyotish"])
        self.assertGreater(c["babylonian"], 0)
        self.assertGreater(c["jyotish"], c["babylonian"])
        self.assertEqual(sc["sky"]["mode"], "chart")
        self.assertEqual(sc["sky"]["tradition"], "jyotish")
        self.assertEqual(sc["explain"]["sky.tradition"]["rule"], 54)
        self.assertIn("Ketu", sc["sky"]["graha"])
        self.assertEqual(sc["familiar"]["tier"], "yoni")
        self.assertEqual(sc["familiar"]["tradition"], "jyotish")

    def test_complement_raises_the_chart_fidelity(self):
        """The two readings complement each other (tables.shared_weight): the birth chart's fidelity is
        1 - (1 - f_j)(1 - f_b), so adding the Babylonian reading raises the total."""
        jo = resolve(without_babylonian(sample("sample_full.json")))["clarity"]
        both = resolve(with_babylonian(sample("sample_full.json"), babylonian_full()))["clarity"]
        fj, fb = both["jyotish"], both["babylonian"]
        self.assertAlmostEqual(jo["jyotish"], fj, places=6)
        chart = 1 - (1 - fj) * (1 - fb)
        self.assertAlmostEqual(both["total"] - jo["total"], 0.134 * (chart - fj), places=5)
        self.assertGreater(both["total"], jo["total"])

    def test_higher_fidelity_leads(self):
        """A Jyotish reading of lower fidelity than the Babylonian one: the Babylonian reading draws the sky."""
        snap = with_babylonian(sample("sample_full.json"), babylonian_full())
        snap["modules"]["jyotish"]["observation"]["items_answered"] = 2  # coverage 0.4
        sc = resolve(snap, validate=True)
        self.assertGreater(sc["clarity"]["babylonian"], sc["clarity"]["jyotish"])
        self.assertTrue(sc["clarity"]["gate"]["jyotish"])
        self.assertEqual(sc["sky"]["tradition"], "babylonian")
        self.assertEqual(sc["sky"]["mode"], "babylonian")
        self.assertEqual(set(sc["sky"]["graha"]), BAB_BODIES)

    def test_determinism(self):
        for name in ("sample_babylonian_only.json", "sample_babylonian_place.json"):
            self.assertEqual(dumps(resolve(sample(name))), dumps(resolve(copy.deepcopy(sample(name)))), name)


def _store():
    sys.path.insert(0, os.path.join(MODULES, "profile"))
    from uprofile.store import Store
    return Store


class FromScorerFixtures(unittest.TestCase):
    """Profiles built from the scorers' own fixtures through the uprofile store."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.docs = {}

        def run(name, *args):
            r = subprocess.run([sys.executable, "-m"] + list(args), cwd=MODULES, capture_output=True, text=True)
            if r.returncode != 0:
                raise AssertionError("%s failed: %s" % (name, r.stderr[-800:]))
            cls.docs[name] = json.loads(r.stdout)

        rr = os.path.join(cls.tmp, "raadsr.json")
        with open(rr, "w", encoding="utf-8") as f:
            items = {str(i): ("only_now" if i % 3 == 0 else "never") for i in range(1, 81)}
            items["_at"] = "2026-11-21T19:00:00Z"
            json.dump({"raadsr": items}, f)
        run("qcae", "qcae", "score", "qcae/tests/fixtures/responses_example.json")
        run("soir", "soir", "score", "soir/tests/fixtures/sample_9point.json")
        run("raadsr", "raadsr", "score", rr)
        run("anima_animus", "anima_animus", "score", "anima_animus/tests/fixtures/straight_man.json")
        run("pas", "pas", "score", "pas/examples/pasq_synthetic.json")
        run("borderline", "borderline", "score", "--answers", "borderline/tests/fixtures/answers_full.json")
        cls.engine = load(os.path.join(MODULES, "profile", "uprofile", "tests", "fixtures", "jyotish_engine_synthetic.json"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def snapshot(self, names, jyotish=True):
        Store = _store()
        st = Store(os.path.join(self.tmp, "p-%s-%s.sqlite" % ("-".join(names), jyotish)))
        try:
            for n in names:
                st.ingest(self.docs[n], kind="auto", subject_id="T")
            if jyotish:
                st.ingest(self.engine, kind="auto", subject_id="T", observed_at="1990-01-01T20:00:00Z")
            return st.snapshot("T", "2026-12-10")
        finally:
            st.close()

    def test_all_scorers(self):
        sc = resolve(self.snapshot(["qcae", "soir", "raadsr", "anima_animus", "pas", "borderline"]), validate=True)
        g = sc["clarity"]["gate"]
        for m in ("jyotish", "pas", "qcae", "raadsr", "soir", "anima_animus", "borderline"):
            self.assertTrue(g[m], m)
        self.assertEqual(sc["familiar"]["tier"], "yoni")
        self.assertIn(sc["clarity"]["emergence_name"], STAGES)

    def test_each_scorer_alone(self):
        for n in ("qcae", "soir", "raadsr", "anima_animus", "pas", "borderline"):
            sc = resolve(self.snapshot([n], jyotish=False), validate=True)
            self.assertEqual(sc["sky"]["mode"], "neutral", n)

    def test_jyotish_only_profile(self):
        snap = self.snapshot([], jyotish=True)
        sc = resolve(snap, validate=True)
        self.assertEqual(sc["sky"]["mode"], "chart")
        self.assertEqual(sc["familiar"]["tier"], "vahana")
        self.assertEqual(sc["clarity"]["emergence_name"], "membrane")
        self.assertEqual(dumps(sc), dumps(resolve(snap)))

    def test_western_fallback(self):
        """No Jyotish, a figure and a birth date: the western zodiac gives the familiar."""
        snap = self.snapshot(["anima_animus"], jyotish=False)
        snap["modules"]["subject"] = {"observation": {"observed_at": "2026-01-01T00:00:00Z", "confidence": 1.0,
                                                      "retake_count": 0, "rater": "self", "source": "in_app"},
                                      "values": {"subject.birth.date": "1990-01-01", "subject.birth.lon": -122.3}}
        sc = resolve(snap)
        f = sc["familiar"]
        self.assertEqual(f["tier"], "western")
        self.assertEqual(f["species"], "goat")  # tropical Sun 281 deg, Capricorn
        self.assertAlmostEqual(f["unit"]["lon"], 281.15, delta=0.1)

    def test_babylonian_tier(self):
        """No Jyotish, a figure and a Babylonian reading: the Babylonian sign figure replaces the western tier (D4).
        Date only: the Moon's sign is uncertain, so the Sun's sign gives the creature."""
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=False))
        sc = resolve(snap, validate=True)
        f = sc["familiar"]
        self.assertEqual(f["tier"], "babylonian")
        self.assertEqual(f["unit"]["kind"], "babylonian_sun")
        self.assertEqual(f["unit"]["sign"], "Pabilsag")
        self.assertEqual(f["species"], "horse")
        self.assertEqual(f["fantastic_form"], "centaur")
        self.assertEqual(f["candidates"], [{"name": "Pabilsag", "weight": 1.0}])
        self.assertIsNotNone(f["home_theta"])  # the Babylonian frame places it on the dome
        self.assertEqual(f["lord_bond"], 0)  # no dasha lords
        self.assertEqual(sc["explain"]["familiar.tier"]["rule"], 6)

    def test_babylonian_tier_moon(self):
        """Date and place: the Moon's sign is certain and gives the creature (the Great One: Ea's fish, as the
        Babylonian council ruled, docs/audit/babylonian-council/resolution.md 2.2)."""
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=False), "sample_babylonian_place.json")
        f = resolve(snap, validate=True)["familiar"]
        self.assertEqual(f["tier"], "babylonian")
        self.assertEqual((f["unit"]["kind"], f["unit"]["sign"]), ("babylonian_moon", "GreatOne"))
        self.assertEqual(f["species"], "fish")
        self.assertIsNone(f["fantastic_form"])
        self.assertEqual(f["symbol"], "fish")

    def test_babylonian_unit_reads_the_gathered_sign(self):
        """The familiar takes the unit's sign from the gathered reading (babylonian.moon_sign, worked out at Hod;
        essence.md Build plan group 2: readers that computed a reading read the gathered value), not from the
        longitude again. An old take that stored a sign the longitude does not give shows which one is read."""
        bab = sample("sample_babylonian_place.json")
        self.assertEqual(bab["modules"]["babylonian"]["values"]["babylonian.positions.Moon"]["sign"], "GreatOne")
        bab["modules"]["babylonian"]["values"]["babylonian.moon_sign"] = "Stars"  # stored: the gather keeps it
        f = resolve(with_babylonian(self.snapshot(["anima_animus"], jyotish=False), bab))["familiar"]
        creatures = load(os.path.join(MODULES, "visualizer", "maps", "familiar.json"))["tables"]["babylonian"]
        self.assertEqual((f["unit"]["kind"], f["unit"]["sign"]), ("babylonian_moon", "Stars"))
        self.assertEqual(f["species"], creatures["Stars"]["creature"])

    def test_babylonian_tier_tradition(self):
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=False))
        self.assertEqual(resolve(snap)["familiar"]["tradition"], "babylonian")

    def test_complement_jyotish_familiar(self):
        """A full Jyotish reading as well: both readings are gathered; Jyotish has the higher fidelity, so
        the familiar is the Jyotish one."""
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=True), babylonian_full())
        sc = resolve(snap, validate=True)
        self.assertEqual(sc["sky"]["mode"], "chart")
        self.assertTrue(sc["clarity"]["gate"]["babylonian"])
        self.assertIn(sc["familiar"]["tier"], ("yoni", "rashi"))
        self.assertEqual(sc["familiar"]["tradition"], "jyotish")

    def test_babylonian_familiar_when_it_leads(self):
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=True), babylonian_full())
        snap["modules"]["jyotish"]["observation"]["items_answered"] = 1
        sc = resolve(snap, validate=True)
        self.assertGreater(sc["clarity"]["babylonian"], sc["clarity"]["jyotish"])
        self.assertEqual(sc["familiar"]["tradition"], "babylonian")
        self.assertEqual(sc["familiar"]["tier"], "babylonian")


class DataChain(unittest.TestCase):
    """docs/audit/data-chain/review.md 10, 12 and 13."""

    def aacs_snapshot(self):
        from aacs import scoring as aacs_scoring
        s = sample("sample_full.json")
        ans = load(os.path.join(MODULES, "aacs", "tests", "fixtures", "responses_example.json"))
        s["modules"]["aacs"] = aacs_scoring.score(ans, observed_at="2026-12-01T10:00:00Z")
        return s

    def test_aacs_has_a_vessel_in_daat(self):
        from visualizer.resolver import fidelity
        self.assertIn("aacs", fidelity.MODULES)
        sc = resolve(self.aacs_snapshot(), validate=True)
        self.assertTrue(sc["clarity"]["gate"]["aacs"])
        self.assertGreater(sc["clarity"]["aacs"], 0)
        self.assertEqual(set(sc["clarity"]["components"]["aacs"]), {"coverage", "retakes", "consistency", "confidence"})
        # weight 0.04: the vessel counts in the total
        base = resolve(sample("sample_full.json"))["clarity"]["total"]
        self.assertAlmostEqual(sc["clarity"]["total"], base + 0.04 * sc["clarity"]["aacs"], places=5)

    def test_importance_weights_sum_to_one_and_aacs_counts(self):
        from visualizer.resolver import fidelity
        from visualizer.resolver.resolve import load_maps
        w = load_maps()[0]["clarity"]["tables"]["importance_weights"]
        self.assertEqual(set(w), set(fidelity.MODULES) - {"babylonian"})
        self.assertAlmostEqual(sum(w.values()), 1.0, places=9)
        self.assertEqual(w["aacs"], 0.04)

    def test_module_lists_agree(self):
        from visualizer.resolver import fidelity
        from visualizer.resolver.resolve import load_maps
        t = load_maps()[0]["clarity"]["tables"]
        self.assertEqual(list(fidelity.MODULES), t["module_order"])
        tree = load(os.path.join(MODULES, "structure", "tree.json"))
        self.assertLessEqual(set(fidelity.MODULES), set(tree["ruling"]["namespace_stations"]))

    def test_grain_and_depth_read_the_raadsr_key(self):
        from raadsr import key
        s = sample("sample_full.json")
        cut = key.CUT["raadsr.sensory_motor"]
        s["modules"]["raadsr"]["values"]["raadsr.sensory_motor"] = cut
        s["modules"]["raadsr"]["values"]["raadsr.circumscribed_interests"] = key.MAX["raadsr.circumscribed_interests"]
        sc = resolve(s)
        self.assertEqual(sc["form"]["grain_frequency"], 2)  # at the cut has crossed it (key.CUT)
        self.assertAlmostEqual(sc["form"]["grain"], round(cut / float(key.MAX["raadsr.sensory_motor"]), 4))
        s["modules"]["raadsr"]["values"]["raadsr.sensory_motor"] = cut - 1
        self.assertEqual(resolve(s)["form"]["grain_frequency"], 1)

    def test_soir_range_from_the_scorer(self):
        from soir.scoring import facet_range
        from visualizer.resolver.norm import key_range
        for agg in ("sum", "average"):
            for form in ("9-point", "5-point"):
                for k in ("soir.behavior", "soir.global"):
                    self.assertEqual(list(key_range(k, {"aggregation": agg, "form": form}, {})),
                                     facet_range(k, agg, form))

    def test_anima_coverage_reads_subject_keys(self):
        # sex at birth and gender identity count from subject.*, their one store (review.md 7)
        from descent.gather import as_of_view
        from visualizer.resolver.fidelity import Daat
        from visualizer.resolver.resolve import load_maps
        t = load_maps()[0]["clarity"]
        base = {"as_of": "2026-12-10", "modules": {"anima_animus": {"observation": {}, "values": {
            "anima_animus.polarity.self": 4.0}}}}
        with_subject = copy.deepcopy(base)
        with_subject["modules"]["subject"] = {"observation": {}, "values": {
            "subject.sex_at_birth": "male", "subject.gender_identity": "man"}}
        a = Daat(as_of_view(base), t).coverage("anima_animus")
        b = Daat(as_of_view(with_subject), t).coverage("anima_animus")
        self.assertAlmostEqual(b - a, 0.2 * 2 / 6, places=6)

    def test_self_observer_agreement_reads_the_gathered_gap(self):
        # the gap is made once, by the module; fidelity reads it and does not take self - observer again
        from descent.gather import as_of_view
        from visualizer.resolver.fidelity import Daat
        from visualizer.resolver.resolve import load_maps
        t = load_maps()[0]["clarity"]

        def agreement(values):
            view = as_of_view({"as_of": "2026-12-10", "modules": {"anima_animus": {
                "observation": {"polarity_range": [1, 7]}, "values": values}}})
            return Daat(view, t).a_self_observer("anima_animus")
        k = "anima_animus.polarity."
        # self and observer far apart, but the gathered gap says no gap: the gap is what is read
        self.assertEqual(agreement({k + "self": 6.0, k + "observer": 2.0, k + "gap": 0.0}), 1.0)
        # a gap with no self or observer is still read
        far = agreement({k + "gap": 6.0})
        self.assertEqual(far, 0.0)
        # no gap: nothing is worked out from self and observer
        self.assertIsNone(agreement({k + "self": 6.0, k + "observer": 2.0}))

    def test_motion_reads_pas_regression_from_the_gathered_reading_first(self):
        """The regression the motion map uses is PAS's own reading, made once by the module and gathered. Where it is
        missing (a profile with no Contact reading, so no regression is made) the map still builds one from the gathered
        primitive, compensation and modification, as before group 5; nothing is read from a stored value."""
        from visualizer.resolver.motion import Inputs
        from visualizer.resolver.resolve import load_maps
        maps = load_maps()[0]

        class Ctx:
            def __init__(self, values):
                self.values, self.maps = values, maps

            def gv(self, key):
                return self.values.get(key)

            def measure(self, name):
                return {}
        base = {"pas.ei.primitive": "E", "pas.rf.primitive": "R+", "pas.au.primitive": "A",
                "pas.ei.compensation": "c", "pas.rf.compensation": "u", "pas.au.compensation": "u+"}
        # the gathered reading, when there is one, is what the map uses (and the only input it lists)
        got = Inputs(Ctx(dict(base, **{"pas.regression": 0.4})))
        self.assertEqual((got.v["reg"], got.used["reg"]), (0.4, ["pas.regression"]))
        # a gathered reading that is zero is still the reading
        self.assertEqual(Inputs(Ctx(dict(base, **{"pas.regression": 0.0}))).v["reg"], 0.0)
        # without it: the fallback from the gathered levels, named by its inputs
        fall = Inputs(Ctx(base))
        self.assertIsNotNone(fall.v["reg"])
        self.assertEqual(fall.used["reg"], ["pas.ei.primitive", "pas.ei.compensation", "pas.ei.modification"])
        # and nothing at all without a primitive reading
        self.assertIsNone(Inputs(Ctx({})).v["reg"])

    def test_one_daat_step_for_every_output(self):
        from visualizer.resolver.resolve import gather
        s = sample("sample_full.json")
        g = gather(s)
        sc = resolve(s)
        for m in ("pas", "qcae", "raadsr", "soir", "borderline"):
            self.assertAlmostEqual(g.get("clarity." + m), sc["clarity"][m], places=6, msg=m)
        self.assertEqual(sorted(a["id"] for a in g.get("symbol.active")), sorted(a["id"] for a in sc["symbols"]))


class Garden(unittest.TestCase):
    """scene.garden: the login days and nothing else (maps/garden.json)."""

    @staticmethod
    def given(n, seed="u-a"):
        days = [(dt.date(2026, 1, 1) + dt.timedelta(days=i)).isoformat() for i in range(n)]
        return {"seed": seed, "days": days, "streak": n}

    def test_only_when_given(self):
        s = sample("sample_full.json")
        plain = resolve(s)
        self.assertNotIn("garden", plain)
        sc = resolve(s, garden=self.given(8), validate=True)
        self.assertEqual(sc.pop("garden")["days"], 8)
        self.assertEqual(sc, plain)

    def test_a_plant_stays_and_each_day_adds_one(self):
        for n in (1, 2, 14, 15, 34, 35):  # below every cap (the 12th rosebush is day 36)
            a, b = garden.build(self.given(n)), garden.build(self.given(n + 1))
            later = {p["id"]: p for p in b["plants"]}
            for p in a["plants"]:
                self.assertEqual(later[p["id"]], p, n)
            daily = [p for p in b["plants"] if p["id"].startswith("daily-")]
            self.assertEqual(len(daily), n + 1)
            self.assertEqual((b["newest"]["day"], b["newest"]["grew"]), (n + 1, False))
        g = garden.build(self.given(105))  # a multiple of 3, 5 and 7
        self.assertEqual({p["kind"] for p in g["plants"] if p["last_day"] == 105 and not p["id"].startswith("daily")},
                         {"emberrose", "lanternreed", "tidecup"})

    def test_the_cap_holds(self):
        data = garden.load()
        cap = data["density"]["daily"] + len(data["specialties"]) * data["density"]["each_specialty"]
        self.assertGreaterEqual(sum(r["spots"] for r in data["rings"]["daily"]), data["density"]["daily"])
        self.assertGreaterEqual(sum(r["spots"] for r in data["rings"]["specialty"]),
                                len(data["specialties"]) * data["density"]["each_specialty"])
        before = {}
        for n, creatures in ((1, 0), (30, 3), (365, 6), (1000, 6)):
            g = garden.build(self.given(n))
            self.assertLessEqual(len(g["plants"]), cap, n)
            self.assertEqual(len(g["creatures"]), creatures, n)
            spots = [tuple(p["position"]) for p in g["plants"]]
            self.assertEqual(len(set(spots)), len(spots), n)
            now = {p["id"]: p for p in g["plants"]}
            for pid, p in before.items():  # nothing moves, changes kind or shrinks
                self.assertEqual([now[pid][k] for k in ("kind", "position", "day")], [p[k] for k in ("kind", "position", "day")])
                self.assertGreaterEqual(now[pid]["size"], p["size"])
            before = now
        self.assertEqual(len(before), cap)
        self.assertTrue(garden.build(self.given(365))["newest"]["grew"])
        self.assertEqual(max(p["size"] for p in before.values()), data["density"]["size_max"])

    def test_no_creature_stands_in_a_plant(self):
        for n in range(300):
            g = garden.build(self.given(365, "u-%d" % n))
            nearest = min(math.dist(c["position"], p["position"]) for c in g["creatures"] for p in g["plants"])
            self.assertGreater(nearest, 0.299, n)  # 0.3, less the rounding of positions

    def test_the_same_days_give_the_same_garden(self):
        self.assertEqual(garden.build(self.given(40)), garden.build(self.given(40)))
        self.assertNotEqual(garden.build(self.given(40))["plants"], garden.build(self.given(40, "u-b"))["plants"])
        validate_scene(resolve(sample("sample_full.json"), garden=self.given(365)))


class Tree(unittest.TestCase):
    """scene.tree and style.circle (implementation_plan.md phase 11a)."""

    def test_states_positions_and_paths(self):
        sc = resolve(sample("sample_full.json"), validate=True)
        t = sc["tree"]
        states = {s["id"]: s["state"] for s in t["spheres"]}
        self.assertEqual(len(states), 11)  # QCAE compared with RAADS-R: Da'at is shown
        self.assertEqual((states["chesed"], states["hod"]), ("deepened", "revealed"))
        self.assertEqual(len(t["paths"]), 22)
        self.assertTrue(all(len(s["position"]) == 3 for s in t["spheres"]))
        self.assertEqual(t["figure"], {"name": "anima", "familiar": True, "form": True, "opens": "yesod"})

    def test_daat_hidden_and_stations_dark(self):
        t = resolve(sample("sample_jyotish_only.json"), validate=True)["tree"]
        states = {s["id"]: s["state"] for s in t["spheres"]}
        self.assertNotIn("daat", states)
        self.assertEqual((states["chokhmah"], states["chesed"]), ("whole", "dark"))
        self.assertIsNone(t["figure"])

    def test_a_comparison_written_as_names_counts(self):
        from structure.spheres import cross_compared
        def blocks(items):
            return {"consistency": {"values": {"consistency.divergences": [{"items": items}]}}}
        self.assertTrue(cross_compared(blocks(["qcae.item.4", "raadsr.item.20"])))
        self.assertFalse(cross_compared(blocks(["soir.item.4", "soir.item.5"])))

    def test_circle(self):
        c = resolve(sample("sample_jyotish_only.json"))["style"]["circle"]
        self.assertEqual(c["palette"], ["#0b0b0b", "#f4f4f0", "#e4b92b", "#9b111e"])
        self.assertEqual([g["glyph"] for g in c["glyphs"]],
                         ["saturn", "jupiter", "mars", "sol", "venus", "mercury", "luna"])


if __name__ == "__main__":
    unittest.main()
