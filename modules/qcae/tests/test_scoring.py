import json
import os
import re
import subprocess
import sys
import unittest

from qcae import scoring
from qcae.scoring import ScoringError, score, score_qcae

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(MODULES)
FIXTURE = os.path.join(HERE, "fixtures", "responses_example.json")


def _json(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8") as f:
        return json.load(f)


def _uniform(answer, reversed_answer=None):
    """All 31 items answered `answer`; reversed items `reversed_answer` (default the same)."""
    ra = answer if reversed_answer is None else reversed_answer
    return {n: (ra if n in scoring.REVERSED else answer) for n in scoring.ITEMS}


class Key(unittest.TestCase):
    def test_reverse(self):
        self.assertEqual([scoring.reverse(x) for x in (1, 2, 3, 4)], [4, 3, 2, 1])

    def test_reversed_items_match_doc_asterisks(self):
        """Items marked * in docs/modules/qcae.md (EMERGE numbering)."""
        with open(os.path.join(REPO, "docs/modules/qcae.md"), encoding="utf-8") as f:
            text = f.read()
        items, cur = {}, None
        for line in text.splitlines():
            m = re.match(r"^(\d+)\. (.*)$", line)
            if m:
                cur = int(m.group(1))
                items[cur] = m.group(2)
            elif cur and line.startswith("    "):
                items[cur] += " " + line.strip()
            else:
                cur = None
        self.assertEqual(sorted(items), list(range(1, 32)))
        self.assertEqual({n for n, t in items.items() if t.rstrip().endswith("*")}, set(scoring.REVERSED))

    def test_key_matches_consistency_registry(self):
        reg = _json("modules/consistency/registry/items.json")
        reg = reg["items"] if isinstance(reg, dict) else reg
        q = {int(i["item"]): i for i in reg if i["exam"] == "qcae"}
        self.assertEqual(sorted(q), list(scoring.ITEMS))
        self.assertEqual({n for n, i in q.items() if i["reverse_keyed"]}, set(scoring.REVERSED))
        names = {"qcae.perspective_taking": "Perspective Taking", "qcae.online_simulation": "Online Simulation",
                 "qcae.emotion_contagion": "Emotion Contagion",
                 "qcae.peripheral_responsivity": "Peripheral Responsivity",
                 "qcae.proximal_responsivity": "Proximal Responsivity"}
        for key, items in scoring.SUBSCALES.items():
            for n in items:
                self.assertEqual(q[n]["scoring"]["subscale"], names[key], n)

    def test_subscales_partition_items(self):
        all_items = sorted(n for v in scoring.SUBSCALES.values() for n in v)
        self.assertEqual(all_items, list(scoring.ITEMS))

    def test_ranges_match_doc(self):
        expected = {"qcae.perspective_taking": (10, 40), "qcae.online_simulation": (9, 36),
                    "qcae.cognitive": (19, 76), "qcae.emotion_contagion": (4, 16),
                    "qcae.peripheral_responsivity": (4, 16), "qcae.proximal_responsivity": (4, 16),
                    "qcae.affective": (12, 48), "qcae.total": (31, 124)}
        for k, r in expected.items():
            self.assertEqual(scoring.RANGES[k], r, k)

    def test_ranges_and_counts_are_read_from_here(self):
        # docs/audit/data-chain/review.md 12: the insights engine and the resolver's clarity tables read
        # the QCAE ranges and item counts from this module, not from copies of their own
        from insights import engine
        from visualizer.resolver.resolve import load_maps
        self.assertEqual(scoring.ITEM_COUNT["qcae.cognitive"],
                         len(scoring.SUBSCALES["qcae.perspective_taking"]) + len(scoring.SUBSCALES["qcae.online_simulation"]))
        maps, _ = load_maps()
        for k, n in scoring.ITEM_COUNT.items():
            self.assertEqual(engine.RANGES[k], scoring.RANGES[k] + (n,), k)
            self.assertEqual(maps["clarity"]["tables"]["key_ranges"][k], list(scoring.RANGES[k]), k)
        clar = _json("modules/visualizer/maps/clarity.json")["tables"]["key_ranges"]
        self.assertFalse([k for k in clar if k.startswith("qcae.") or k.startswith("raadsr.")])

    def test_ptarousal_key_matches_instrument_file(self):
        d = _json("modules/instruments/borderline_pas.json")
        items = {int(i["id"].split(".")[1]): i for i in d["items"] if i["block"] == "ptarousal"}
        self.assertEqual({n: i["keyed"] for n, i in items.items()}, scoring.PTAROUSAL_KEYED)
        self.assertEqual({i["profile_key"] for i in items.values()}, {scoring.PTAROUSAL_KEY})
        self.assertEqual({i["response_scale"] for i in items.values()}, {"qcae4"})


class Scores(unittest.TestCase):
    def test_example_by_hand(self):
        e = score(_json("modules/qcae/tests/fixtures/responses_example.json"))
        self.assertEqual(e["values"], {
            "qcae.perspective_taking": 29, "qcae.online_simulation": 27, "qcae.cognitive": 56,
            "qcae.emotion_contagion": 14, "qcae.peripheral_responsivity": 14,
            "qcae.proximal_responsivity": 10, "qcae.affective": 38, "qcae.total": 94,
            "qcae.split": -0.0731, "qcae.perspective_taking_stability": 0.2778,
            # mean of contagion on its range (14 - 4) / 12 and 1 - stability (docs/VISION.md, sixteenth statement)
            "qcae.contagion_vs_perspective": 0.7778})
        pr = e["extra"]["proposed"]["ptarousal"]
        self.assertNotIn("instability", pr)  # 1 - stability, not stored (nineteenth statement)
        self.assertNotIn(scoring.PTAROUSAL_KEY, pr)  # the reading is a value now (fifteenth statement)
        self.assertEqual(e["observation"]["observed_at"], "2026-12-01T10:00:00Z")

    def test_minimum_and_maximum(self):
        lo, _ = score_qcae(_uniform(1, 4))
        hi, _ = score_qcae(_uniform(4, 1))
        for k in scoring.VALUE_KEYS[:-1]:
            self.assertEqual((lo[k], hi[k]), scoring.RANGES[k], k)
        self.assertEqual(lo["qcae.split"], 0.0)
        self.assertEqual(hi["qcae.split"], 0.0)

    def test_reversed_items_scored_reversed(self):
        v, _ = score_qcae(_uniform(4))  # agreeing with everything, reversed items included
        self.assertEqual(v["qcae.online_simulation"], 8 * 4 + 1)
        self.assertEqual(v["qcae.peripheral_responsivity"], 4 + 3 * 1)

    def test_split_sign_and_extremes(self):
        cog_high = {n: (4 if n <= 19 else 1) for n in scoring.ITEMS}
        for n in scoring.REVERSED:
            cog_high[n] = 5 - cog_high[n]
        v, _ = score_qcae(cog_high)
        self.assertEqual((v["qcae.cognitive"], v["qcae.affective"]), (76, 12))
        self.assertEqual(v["qcae.split"], 1.0)
        aff_high = {n: 5 - a for n, a in cog_high.items()}
        self.assertEqual(score_qcae(aff_high)[0]["qcae.split"], -1.0)

    def test_split_reproduces_visualizer_sample(self):
        s = _json("modules/visualizer/samples/sample_full.json")["modules"]["qcae"]
        for take in [s] + s.get("history", []):
            v = take["values"]
            self.assertAlmostEqual(scoring.split(v["qcae.cognitive"], v["qcae.affective"]), v["qcae.split"], places=4)

    def test_missing_items_leave_dependent_scores_out(self):
        a = _uniform(3)
        del a[25]
        v, missing = score_qcae(a)
        self.assertEqual(missing, [25])
        for k in ("qcae.peripheral_responsivity", "qcae.affective", "qcae.total", "qcae.split"):
            self.assertNotIn(k, v)
        self.assertIn("qcae.cognitive", v)
        self.assertIn("qcae.proximal_responsivity", v)

    def test_answer_forms(self):
        e = score({"qcae": {"1": {"answer": 4, "at": "x"}, "2": None, "3": 2}})
        self.assertEqual(e["extra"]["responses"], {"1": 4, "3": 2})
        self.assertEqual(e["observation"]["items_answered"], 2)

    def test_invalid_answers_rejected(self):
        for bad in (0, 5, 2.5, "3", True):
            with self.assertRaises(ScoringError):
                score({"qcae": {"1": bad}})
        with self.assertRaises(ScoringError):
            score({"qcae": {"32": 1}})
        with self.assertRaises(ScoringError):
            score({"ptarousal": {}})

    def test_ptarousal_partial_not_scored(self):
        e = score({"qcae": {"1": 3}, "ptarousal": {"1": 3, "2": 2}})
        self.assertNotIn("proposed", e["extra"])
        self.assertEqual(e["extra"]["ptarousal_responses"], {"1": 3, "2": 2})

    def test_ptarousal_extremes(self):
        stable = {str(n): (1 if k == "+" else 4) for n, k in scoring.PTAROUSAL_KEYED.items()}
        unstable = {str(n): (4 if k == "+" else 1) for n, k in scoring.PTAROUSAL_KEYED.items()}
        self.assertEqual(score({"qcae": {}, "ptarousal": stable})["values"][scoring.PTAROUSAL_KEY], 1.0)
        self.assertEqual(score({"qcae": {}, "ptarousal": unstable})["values"][scoring.PTAROUSAL_KEY], 0.0)


class Observation(unittest.TestCase):
    def test_metadata(self):
        e = score({"qcae": {str(n): 3 for n in scoring.ITEMS}}, observed_at="2026-01-01T00:00:00Z")
        o = e["observation"]
        self.assertEqual((o["instrument"], o["confidence"], o["retake_count"], o["rater"], o["source"]),
                         ("QCAE", 0.8, 0, "self", "in_app"))
        self.assertEqual((o["items_answered"], o["items_total"]), (31, 31))
        self.assertEqual(score({"qcae": {}}, source="transcribed")["observation"]["confidence"], 0.76)

    def test_retake_appends_history_and_spread(self):
        first = score({"qcae": {str(n): 3 for n in scoring.ITEMS}}, observed_at="2026-01-01T00:00:00Z")
        second = score({"qcae": {str(n): 2 for n in scoring.ITEMS}}, previous=first, observed_at="2026-06-01T00:00:00Z")
        third = score({"qcae": {str(n): 4 for n in scoring.ITEMS}}, previous=second, observed_at="2026-09-01T00:00:00Z")
        self.assertEqual(third["observation"]["retake_count"], 2)
        self.assertEqual([h["observation"]["observed_at"][:7] for h in third["history"]], ["2026-01", "2026-06"])
        self.assertNotIn("history", first)
        # the spread across takes is made from the module's own earlier values: not stored (nineteenth
        # statement); pt_spread still computes it for a reader
        self.assertNotIn(scoring.PT_SPREAD_KEY, third["values"])
        self.assertNotIn("proposed", third["extra"])
        self.assertEqual(scoring.pt_spread([30, 20, 40]), round(20 / 30, 4))


class Contract(unittest.TestCase):
    """Emit exactly the qcae.* value keys that the schema allows and the consumers read."""

    # qcae.* names in the consumer files that are not module values: a Borderline feed name
    # (docs/modules/borderline.md: computed there from emotion_contagion and perspective_taking),
    # clarity component arguments, and the module document's file name.
    NOT_VALUES = {"qcae.coverage", "qcae.retakes", "qcae.consistency", "qcae.confidence", "qcae.md"}
    # the summed scores, the PT-arousal reading and the 0-1 reading Borderline's coordinate reads
    EMITTED = set(scoring.VALUE_KEYS) | {scoring.PTAROUSAL_KEY, "qcae.contagion_vs_perspective"}

    def consumer_keys(self):
        keys = set()
        for d in ("modules/insights/rules", "modules/visualizer/maps"):
            for name in os.listdir(os.path.join(REPO, d)):
                if name.endswith(".json") and name != "groups.json":  # group readings are the course's, not the scorer's
                    with open(os.path.join(REPO, d, name), encoding="utf-8") as f:
                        keys |= set(re.findall(r"qcae\.[a-z_]+", f.read()))
        # the clarity tables' ranges, which the resolver reads from this scorer when the maps load
        from visualizer.resolver.resolve import load_maps
        keys |= {k for k in load_maps()[0]["clarity"]["tables"]["key_ranges"] if k.startswith("qcae.")}
        return keys

    def test_consumer_keys_are_emitted(self):
        read = self.consumer_keys() - self.NOT_VALUES
        self.assertEqual(read - self.EMITTED, set())
        self.assertEqual(self.EMITTED - read, set())

    def test_schema_keys_match(self):
        s = _json("modules/visualizer/schema/profile.schema.json")
        props = s["properties"]["modules"]["properties"]["qcae"]["properties"]["values"]["properties"]
        self.assertEqual(set(props), self.EMITTED)

    def test_output_validates_against_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        schema = _json("modules/visualizer/schema/profile.schema.json")
        first = score(_json("modules/qcae/tests/fixtures/responses_example.json"))
        second = score({"qcae": {str(n): 2 for n in scoring.ITEMS}}, previous=first,
                       observed_at="2026-12-09T10:00:00Z")
        for e in (first, second, score({"qcae": {"1": 2}}, observed_at="2026-12-09T10:00:00Z")):
            jsonschema.validate(scoring.snapshot(e), schema)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "qcae", *args], cwd=MODULES,
                              capture_output=True, text=True)

    def test_score(self):
        r = self.run_cli("score", FIXTURE)
        self.assertEqual(r.returncode, 0, r.stderr)
        e = json.loads(r.stdout)
        self.assertEqual(e["values"]["qcae.total"], 94)

    def test_snapshot_and_previous(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            prev = os.path.join(d, "prev.json")
            self.assertEqual(self.run_cli("score", FIXTURE, "--snapshot", "--out", prev).returncode, 0)
            r = self.run_cli("score", FIXTURE, "--previous", prev, "--at", "2026-12-10T09:00:00Z", "--snapshot")
            self.assertEqual(r.returncode, 0, r.stderr)
            snap = json.loads(r.stdout)
            self.assertEqual(snap["as_of"], "2026-12-10")
            self.assertEqual(snap["modules"]["qcae"]["observation"]["retake_count"], 1)

    def test_bad_input(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"qcae": {"1": 7}}, f)
        try:
            r = self.run_cli("score", f.name)
            self.assertEqual(r.returncode, 2)
            self.assertIn("qcae.1", r.stderr)
        finally:
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
