import contextlib
import glob
import io
import json
import os
import re
import tempfile
import unittest

from anima_animus import cli, scorer
from anima_animus.config import REPO, Config
from anima_animus.tests.helpers import FIXTURES, cfg, straight_man

try:
    import jsonschema
except ImportError:  # CI installs it; locally the schema test is skipped without it
    jsonschema = None

KEY = re.compile(r"anima_animus\.[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*")
# Tokens under anima_animus.* in the consumer files that are not module output:
# prefixes, Borderline feeds (anima_animus.projection / .stage) and clarity components.
NOT_OUTPUT = {"anima_animus.anima.stage", "anima_animus.animus.stage", "anima_animus.polarity",
              "anima_animus.type", "anima_animus.projection", "anima_animus.projection.value",
              "anima_animus.stage", "anima_animus.confidence", "anima_animus.consistency",
              "anima_animus.coverage", "anima_animus.retakes",
              "anima_animus.K", "anima_animus.Q"}  # app.js: fidelity parts FID.anima_animus.K / .Q
# Emitted as the record of what this take was scored with; downstream reads subject.* instead.
RECORD_OF_INPUT = {"anima_animus.input.sex_at_birth", "anima_animus.input.gender_identity"}
# Direct readings of the answers that were kept in extra and are keys since the owner's fifteenth statement
# (no tested value outside the registry), whether or not a consumer reads them yet.
REGISTERED_READINGS = set(scorer.RANGES) | {"anima_animus.polarity.observer_scores"}
# rules/groups.json reads the group readings, which the course writes, not this scorer
CONSUMERS = ([p for p in glob.glob(os.path.join(REPO, "modules", "insights", "rules", "*.json"))
              if os.path.basename(p) != "groups.json"]
             + glob.glob(os.path.join(REPO, "modules", "visualizer", "maps", "*.json"))
             + [os.path.join(REPO, "ui", "prototype", "js", "app.js")])


def consumer_keys():
    keys = set()
    for p in CONSUMERS:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                keys |= set(KEY.findall(f.read()))
    return keys - NOT_OUTPUT


def full_input():
    d = straight_man()
    # Give the animus a non-zero face score so every key is present.
    for k in ("aa_animus_face_neg_1", "aa_animus_face_neg_2"):
        d["responses"][k] = 2
    return d


class Output(unittest.TestCase):
    def setUp(self):
        self.block = scorer.score(full_input(), cfg())

    def test_emits_exactly_the_consumed_keys(self):
        self.assertEqual(set(self.block["values"]) - RECORD_OF_INPUT - REGISTERED_READINGS, consumer_keys())
        self.assertLessEqual(RECORD_OF_INPUT, set(self.block["values"]))
        self.assertLessEqual(REGISTERED_READINGS, set(self.block["values"]))

    def test_familiar_keys_present(self):
        with open(os.path.join(REPO, "modules", "visualizer", "maps", "familiar.json"), encoding="utf-8") as f:
            fam = json.load(f)
        reads = [k for k in json.dumps(fam["inputs"] if "inputs" in fam else fam).split('"')
                 if k.startswith("anima_animus.") and KEY.fullmatch(k)]
        for k in reads:
            if k not in NOT_OUTPUT:
                self.assertIn(k, self.block["values"], k)

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema(self):
        cli.validate(scorer.snapshot(self.block, full_input()))

    def test_observation_metadata(self):
        o = self.block["observation"]
        self.assertEqual(o["polarity_range"], [0, 1])
        self.assertTrue(o["polarity_feminine_high"])
        self.assertEqual(o["type_range"], [0, 1])
        self.assertEqual((o["items_answered"], o["items_total"]), (62, 62))
        self.assertEqual(self.block["key_meta"]["anima_animus.polarity.observer"]["rater"], "observer")

    def test_values(self):
        v = self.block["values"]
        self.assertEqual(v["anima_animus.figure.operative"], "anima")
        self.assertEqual(v["anima_animus.type.inferior"], "IF")
        self.assertAlmostEqual(v["anima_animus.polarity.gap"], 1 / 6.0, places=5)
        self.assertEqual(v["anima_animus.animus.face"], "positive")
        # the readings that were in extra are keys (fifteenth statement); the integration value, the routing
        # summaries and the type ties are made from other values of the module and are not stored (nineteenth)
        self.assertEqual(v["anima_animus.anima.stage_mean.2"], 4.0)
        self.assertGreater(v["anima_animus.animus.face_score"], 0)
        self.assertNotIn("integration", self.block["extra"])
        self.assertNotIn("stage", self.block["extra"])
        self.assertFalse([k for k in v if k.startswith("anima_animus.integration.")])
        self.assertEqual(set(self.block["extra"]), {"item_status", "routing", "polarity", "config"})

    def test_missing_reads_leave_keys_out(self):
        d = straight_man()
        d["responses"] = {}
        d["observers"] = []
        b = scorer.score(d, cfg())
        self.assertEqual({k for k in b["values"] if not k.startswith(("anima_animus.input.",
                                                                       "anima_animus.figure."))}, set())
        self.assertNotIn("key_meta", b)
        self.assertEqual(b["observation"]["confidence"], 0)
        if jsonschema is not None:
            cli.validate(scorer.snapshot(b, d))

    def test_history(self):
        second = scorer.score(full_input(), cfg(), previous=scorer.snapshot(self.block, full_input()))
        self.assertEqual(len(second["history"]), 1)
        self.assertEqual(second["observation"]["retake_count"], 1)
        third = scorer.score(full_input(), cfg(), previous=second)
        self.assertEqual(third["observation"]["retake_count"], 2)


class ExamForm(unittest.TestCase):
    def test_consistency_responses_format(self):
        from anima_animus.tests.helpers import fixture
        raw = fixture("exam_form.json")
        doc = scorer.as_document(raw)
        self.assertEqual(doc["responses"]["tmf_1"], 3)
        self.assertEqual(doc["observers"][0]["observer_id"], "sister")
        self.assertEqual(doc["inputs"]["partner_presentation"], 2)
        b = scorer.score(raw, cfg())
        v = b["values"]
        self.assertEqual((v["anima_animus.figure.operative"], v["anima_animus.figure.basis"]), ("animus", 1))
        self.assertNotIn("same_sex_figure", b["extra"]["routing"])  # derived from the steps; not stored
        self.assertAlmostEqual(v["anima_animus.polarity.self"], 0.25)
        self.assertNotIn("anima_animus.type.inferior", v)  # ranking needs all eight modes
        # an aacs exam in the same document belongs to modules/aacs and is not read here
        with_aacs = dict(raw, aacs={"1": 3, "2": 4, "3": 5, "4": 6, "5": 7, "6": 8})
        self.assertEqual(scorer.as_document(with_aacs)["responses"], doc["responses"])
        self.assertEqual(scorer.score(with_aacs, cfg())["values"], v)
        snap = scorer.snapshot(b, doc)
        self.assertEqual((snap["as_of"], snap["subject_id"]), ("2026-12-04", "synthetic-gay-man"))
        if jsonschema is not None:
            cli.validate(snap)


class Rulings(unittest.TestCase):
    def write(self, obj):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            json.dump(obj, f)
        self.addCleanup(os.remove, path)
        return path

    def test_list_form(self):
        p = self.write({"rulings": [
            {"id": "c1", "ruling": "identity-anchored"},
            {"id": "c2", "ruling": "compensation-first"},
            {"id": "tmf_scale", "ruling": "7-point"},
            {"id": "neutral_band", "ruling": {"low": 3, "high": 5, "scale": "raw"}},
            {"id": "aacs_sign", "ruling": "masculine high"},
            {"id": "polarity_rater", "ruling": "observer-rated"},
            {"id": "conscious_position", "ruling": "polarity_observer"},
            {"id": "something_else", "ruling": "x"},
        ]})
        c = Config(rulings_path=p)
        self.assertEqual(c["c1"], "identity")
        self.assertEqual(c["c2"], "compensation_first")
        self.assertEqual(c["polarity_points"], 7)
        self.assertEqual(c["neutral_band"], [2 / 6.0, 4 / 6.0])
        self.assertFalse(c["polarity_feminine_high"])
        self.assertEqual(c["conscious_position"], "polarity_observer")
        self.assertEqual(c["polarity_conscious_read"], "observer")
        self.assertEqual(c.status["c1"]["status"], "ruled")
        self.assertEqual(c.report()["step_order"]["status"], "ruled")
        self.assertEqual(c.report()["unrecognized_rulings"], ["something_else"])

    COUNCIL = {"status": "proposed", "formulas": {
        "polarity": {
            "ruling": "TMF 7-point replaces the AACS 11-point; sign 1 = very masculine, 7 = very feminine",
            "neutral_band": {"raw": [3.5, 4.5], "normalised": [0.4167, 0.5833]},
            "conscious_position": "self-rated (observer kept; the gap is the projection signal)",
            "routing": "polarity does not route; routing uses the presentation input",
            "parameters": {"anima_animus.polarity.neutral_band_raw": [3.5, 4.5],
                           "anima_animus.polarity.min_items": 4},
            "status": "proposed"},
        "anima_routing": {"ruling": "C1 = attitude-anchored (step 2 before step 4). C2 = eros-first when ...",
                          "status": "ratify"}}}

    def test_council_format(self):
        c = Config(rulings_path=self.write(self.COUNCIL))
        self.assertEqual((c["c1"], c["c2"]), ("attitude", "eros_first"))
        self.assertEqual(c["polarity_points"], 7)
        self.assertTrue(c["polarity_feminine_high"])
        self.assertEqual(c["neutral_band"], [2.5 / 6, 3.5 / 6])
        self.assertEqual(c["polarity_min_items"], 4)
        self.assertEqual(c["polarity_conscious_read"], "self")
        self.assertEqual(c["conscious_position"], "presentation")
        self.assertEqual(c.status["c1"]["status"], "ruled")
        self.assertEqual(c.status["c1"]["council_status"], "ratify")
        self.assertEqual(c.status["neutral_band"]["council_status"], "proposed")
        self.assertEqual(c.status["integration_weights"]["status"], "proposed")

    def test_repository_rulings_file_loads(self):
        c = Config()  # reads docs/audit/decisions-council/rulings.json when it exists
        c.report()

    def test_flat_form_partial(self):
        c = Config(rulings_path=self.write({"c2": {"value": "plural"}}))
        self.assertEqual(c["c2"], "plural")
        self.assertEqual(c.status["c2"]["status"], "ruled")
        self.assertEqual(c.status["c1"]["status"], "proposed")
        self.assertEqual(c.report()["step_order"]["status"], "proposed")

    def test_absent_file(self):
        c = Config(rulings_path=os.path.join(tempfile.gettempdir(), "no-such-rulings.json"))
        self.assertTrue(all(s["status"] == "proposed" for s in c.status.values()))


class CommandLine(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_score(self):
        f = os.path.join(FIXTURES, "straight_man.json")
        args = ["score", f, "--profile"] + (["--validate"] if jsonschema else [])
        code, out, _ = self.run_cli(*args)
        self.assertEqual(code, 0)
        snap = json.loads(out)
        self.assertEqual(snap["modules"]["anima_animus"]["values"]["anima_animus.figure.basis"], 2)

    def test_route_and_config(self):
        code, out, _ = self.run_cli("route", os.path.join(FIXTURES, "straight_man.json"))
        self.assertEqual((code, json.loads(out)["operative"]), (0, "anima"))
        code, out, _ = self.run_cli("config")
        self.assertEqual(code, 0)
        self.assertIn("c1", json.loads(out))

    def test_bad_input(self):
        d = straight_man()
        d["responses"]["tmf_1"] = 9
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            json.dump(d, f)
        self.addCleanup(os.remove, path)
        code, _, err = self.run_cli("score", path)
        self.assertEqual(code, 2)
        self.assertIn("tmf_1", err)


if __name__ == "__main__":
    unittest.main()
