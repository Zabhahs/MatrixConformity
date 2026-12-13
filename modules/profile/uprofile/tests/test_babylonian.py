"""The Babylonian engine's output (implementation_plan.md 4.2-4.3): detection, ingest, export, the
confidence by input level, and the gather of both readings once a Jyotish reading exists too (they
complement each other, implementation_plan.md D7)."""
import copy
import os
import sys

from uprofile import export, registry
from uprofile.ingest import detect

from .helpers import FIX, MODULES, StoreCase, fixture, opened, sample

BODIES = ("Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars")


def date_only(doc):
    """The fixture as a date-only run whose engine gave no observation object."""
    d = copy.deepcopy(doc)
    d["input_level"] = "date"
    d["profile"]["babylonian.input_level"] = "date"
    del d["observation"]
    return d


class Babylonian(StoreCase):
    def test_detected_before_jyotish(self):
        doc = fixture("babylonian_engine_synthetic.json")
        self.assertEqual(detect(doc), "babylonian")
        # shaped like the Jyotish output (profile and positions) and still filed as Babylonian
        self.assertIn("profile", doc)
        self.assertIn("positions", doc)
        self.assertEqual(detect(dict(doc, mahadashas=[])), "babylonian")
        self.assertEqual(detect(fixture("jyotish_engine_synthetic.json")), "jyotish")

    def test_engine_output(self):
        doc = fixture("babylonian_engine_synthetic.json")
        self.ingest(doc, observed_at="2026-12-10T00:00:00Z")
        snap, report = export.export(self.conn, "B", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        b = snap["modules"]["babylonian"]
        o = b["observation"]
        self.assertEqual((o["instrument"], o["rater"], o["source"]), ("babylonian", "computed", "engine"))
        self.assertEqual((o["confidence"], o["items_answered"], o["items_total"]), (0.45, 2, 3))
        self.assertEqual(o["input_level"], "date_place")
        self.assertEqual(o["readings_version"], "1")
        # Build plan group 2: the take stores the sky's first readings; a reading its function works out equal from
        # them (registry held "passage") is not stored and comes back when the vessel is opened
        values = opened(snap, "babylonian", "2026-12-10")
        held = registry.held()
        for k, v in doc["profile"].items():
            if k.startswith("babylonian.positions."):  # the stored position holds the profile's fields and more
                self.assertEqual({f: b["values"][k][f] for f in v}, v, k)
            else:
                self.assertEqual(values[k], v, k)
                if held[k] == "passage":
                    self.assertNotIn(k, b["values"], k)
                else:
                    self.assertEqual(b["values"][k], v, k)
        for body in BODIES:  # every position is a value, with its whole detail (docs/VISION.md, fifteenth statement)
            p = b["values"]["babylonian.positions." + body]
            self.assertEqual(p, {f: doc["positions"][body][f] for f in p}, body)
            self.assertLessEqual({"lon", "sign", "akkadian", "deg", "retro", "sign_uncertain", "lat", "speed", "signs",
                                  "lon_range"}, set(p) | {"akkadian"}, body)
        self.assertEqual(b["values"]["babylonian.positions.Moon"]["lon_range"], doc["positions"]["Moon"]["lon_range"])
        # every reading of the sky is a key; extra keeps provenance only
        self.assertEqual(b["values"]["babylonian.eclipses"], doc["eclipses"])
        self.assertEqual(b["values"]["babylonian.window"], doc["window"])
        self.assertEqual(values["babylonian.frame.known"], doc["frame"]["frame_known"])
        self.assertNotIn("babylonian.frame.known", b["values"])
        self.assertEqual(b["values"]["babylonian.omens"], doc["profile"]["babylonian.omens"])  # held stored (X13)
        self.assertEqual(b["values"]["babylonian.ayanamsa_deg"], doc["zodiac"]["ayanamsa_deg"])
        for k in ("profile", "observation", "name", "positions", "eclipses", "frame", "omens", "window"):
            self.assertNotIn(k, b["extra"], k)
        self.assertEqual(b["extra"]["tradition"], "babylonian")
        self.assertEqual(b["extra"]["zodiac"], {k: v for k, v in doc["zodiac"].items() if k != "ayanamsa_deg"})

    def test_confidence_by_input_level_without_an_observation(self):
        self.ingest(date_only(fixture("babylonian_engine_synthetic.json")), subject="D",
                    observed_at="2026-12-10T00:00:00Z")
        snap, report = export.export(self.conn, "D", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        o = snap["modules"]["babylonian"]["observation"]
        self.assertEqual((o["confidence"], o["items_answered"], o["items_total"], o["input_level"]),
                         (0.4, 1, 3, "date"))

    def test_export_default_confidence(self):
        """A stored take without confidence gets it from its input level, else the module default."""
        vals = {"babylonian.sun_sign": "Pabilsag"}
        self.ingest({"observation": {"instrument": "babylonian", "observed_at": "2026-12-01", "input_level": "full"},
                     "values": vals}, subject="F")
        self.ingest({"observation": {"instrument": "babylonian", "observed_at": "2026-12-01"}, "values": vals},
                    subject="G")
        f, _ = export.export(self.conn, "F", "2026-12-10")
        g, _ = export.export(self.conn, "G", "2026-12-10")
        self.assertEqual(f["modules"]["babylonian"]["observation"]["confidence"], 0.55)
        self.assertEqual(g["modules"]["babylonian"]["observation"]["confidence"], 0.4)
        self.assertEqual(f["modules"]["babylonian"]["observation"]["confidence_basis"], export.CONFIDENCE_BASIS)

    def test_samples_round_trip(self):
        for name in ("sample_babylonian_only.json", "sample_babylonian_place.json"):
            with self.subTest(name):
                s = sample(name)
                self.ingest(s, subject=s["subject_id"] + "-" + name)
                snap, report = export.export(self.conn, snapshot=s["snapshot_id"])
                self.assertEqual(report["schema_errors"], [])
                self.assertEqual(snap["modules"]["babylonian"], s["modules"]["babylonian"])

    def test_beside_a_jyotish_reading(self):
        """The Babylonian take and a later Jyotish reading are both stored, exported and gathered."""
        self.ingest(date_only(fixture("babylonian_engine_synthetic.json")), subject="A",
                    observed_at="2026-01-01T00:00:00Z")
        self.ingest(fixture("jyotish_engine_synthetic.json"), subject="A", observed_at="2026-12-10T00:00:00Z",
                    uncertainty_min=15)
        snap, report = export.export(self.conn, "A", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        # worked out when the vessels are opened (Build plan group 2): the takes do not store them
        self.assertNotIn("babylonian.sun_sign", snap["modules"]["babylonian"]["values"])
        self.assertEqual(opened(snap, "babylonian", "2026-12-10")["babylonian.sun_sign"], "Pabilsag")
        self.assertEqual(opened(snap, "jyotish", "2026-12-10")["jyotish.lagna"], "Meena")
        sys.path.insert(0, MODULES)
        try:
            from descent import descend
        finally:
            sys.path.remove(MODULES)
        g = descend(snap)
        self.assertEqual(g.get("babylonian.sun_sign"), "Pabilsag")
        self.assertTrue(g.has("jyotish.lagna"))
        self.assertIn("babylonian", g.measure)
        before, _ = export.export(self.conn, "A", "2026-06-01")  # before the Jyotish reading
        self.assertTrue(descend(before).has("babylonian.sun_sign"))
        self.assertFalse(descend(before).has("jyotish.lagna"))

    def test_cli_kind(self):
        self.conn.close()
        self.cli("ingest", "--kind", "babylonian", "--subject", "C", "--observed-at", "2026-12-10",
                 os.path.join(FIX, "babylonian_engine_synthetic.json"))
        self.assertIn("babylonian.moon_sign", self.cli("axes", "--module", "babylonian").stdout)
        self.assertIn("GreatOne", self.cli("series", "--subject", "C", "babylonian.moon_sign").stdout)
