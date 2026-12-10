"""Tests for the visualizer resolver (docs/visualizer/resolver.md).

Run from modules/:  python3 -m unittest discover -s visualizer/resolver/tests -t .
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from visualizer.resolver import dumps, resolve, validate_scene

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
        self.assertAlmostEqual(c["total"], 0.089, places=3)
        self.assertAlmostEqual(c["jyotish"], 0.638, places=3)
        self.assertAlmostEqual(c["daat"], 0.070, places=3)
        self.assertEqual(c["emergence_name"], "membrane")
        doc = {"crown": 0.079, "head_right": 0.437, "head_left": 0.028, "face": 0.059, "throat": 0.073,
               "chest": 0.046, "back": 0.028, "right_arm": 0.028, "left_arm": 0.028, "belly": 0.028, "loins": 0.028,
               "right_leg": 0.079, "left_leg": 0.079, "tail": 0.048, "feet": 0.121, "envelope": 0.059}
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
        """docs/visualizer/clarity-and-scene.md 2.9 case 3, amended values (cross-checks counted once)."""
        c = self.full["clarity"]
        self.assertAlmostEqual(c["total"], 0.755, delta=0.0015)
        for m, v in (("jyotish", 0.847), ("pas", 0.761), ("qcae", 0.795), ("raadsr", 0.840), ("soir", 0.813),
                     ("anima_animus", 0.772), ("journal", 0.662), ("borderline", 0.553)):
            self.assertAlmostEqual(c[m], v, delta=0.0015, msg=m)
        self.assertEqual(c["emergence_name"], "figure")
        for z in ZONES:
            self.assertGreater(c["zone"][z], 0.6)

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
        f = self.full["familiar"]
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
        self.assertAlmostEqual(f["clarity"], 0.870, delta=0.001)
        self.assertAlmostEqual(f["visibility"], 0.909, delta=0.002)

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
            self.assertEqual(len(sky["band"]["sign_colour"]), 12)
            self.assertEqual(len(set(sky["band"]["sign_colour"])), 12)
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
        self.assertEqual(sky["below_horizon_dim"], 0.35)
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

    def test_no_figure_no_familiar(self):
        self.assertFalse(self.date["familiar"]["present"])
        self.assertEqual(self.date["familiar"]["tier"], "none")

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

    def test_complement_shares_the_chart_weight(self):
        """The two readings share the birth-chart weight in proportion to their fidelity (tables.shared_weight):
        the profile with both is not counted twice."""
        jo = resolve(sample("sample_full.json"))["clarity"]
        both = resolve(with_babylonian(sample("sample_full.json"), babylonian_full()))["clarity"]
        fj, fb = both["jyotish"], both["babylonian"]
        self.assertAlmostEqual(jo["jyotish"], fj, places=6)
        shared = (fj * fj + fb * fb) / (fj + fb)
        self.assertAlmostEqual(both["total"] - jo["total"], 0.14 * (shared - fj), places=5)
        self.assertLessEqual(both["total"], jo["total"] + 1e-9)
        self.assertGreaterEqual(both["total"], jo["total"] - 0.14 * (fj - fb) - 1e-9)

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
        """Date and place: the Moon's sign is certain and gives the creature (the Great One: Gula's dog)."""
        snap = with_babylonian(self.snapshot(["anima_animus"], jyotish=False), "sample_babylonian_place.json")
        f = resolve(snap, validate=True)["familiar"]
        self.assertEqual(f["tier"], "babylonian")
        self.assertEqual((f["unit"]["kind"], f["unit"]["sign"]), ("babylonian_moon", "GreatOne"))
        self.assertEqual(f["species"], "dog")
        self.assertIsNone(f["fantastic_form"])
        self.assertEqual(f["symbol"], "dog")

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

if __name__ == "__main__":
    unittest.main()
