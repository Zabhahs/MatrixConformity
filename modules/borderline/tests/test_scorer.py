import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

import jsonschema

from borderline import cli, feeds, formula, rulings, scorer

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
MODULES = os.path.abspath(os.path.join(HERE, "..", ".."))
SAMPLE_FULL = os.path.join(MODULES, "visualizer", "samples", "sample_full.json")
ANSWERS = os.path.join(FIX, "answers_full.json")
COUNCIL = os.path.join(FIX, "rulings_council.json")
NONE = os.path.join(FIX, "no-such-rulings.json")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def run(answers=None, snapshot=None, overrides=None, rulings_path=NONE, **kw):
    return scorer.score(answers if answers is not None else load(ANSWERS),
                        snapshot if snapshot is not None else load(SAMPLE_FULL),
                        overrides, rulings_path=rulings_path, **kw)


def allkeys(mod):
    return dict(mod["values"], **mod["extra"]["keys_outside_schema"])


def tmpjson(obj):
    fd, p = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f)
    return p


class TestBlocks(unittest.TestCase):
    def test_dsm_severity_and_count(self):
        v = run(snapshot={})["values"]
        self.assertAlmostEqual(v["borderline.dsm.1"], (3 + 4) / 8)
        self.assertAlmostEqual(v["borderline.dsm.7"], (4 + 3) / 8)
        self.assertEqual(v["borderline.dsm.5"], 0.0)
        # >= 0.5: criteria 1, 2, 6, 7 (dsm.4 = 0.5 is also counted without the SOI-R feed)
        self.assertEqual(v["borderline.dsm.count"], 5)

    def test_one_item_answered(self):
        v = run({"items": {"dcs.3a": 2}}, {})["values"]
        self.assertAlmostEqual(v["borderline.dsm.3"], 0.5)
        self.assertNotIn("borderline.dsm.2", v)

    def test_soir_feed_blends_into_criterion_4(self):
        on = run()["values"]["borderline.dsm.4"]
        off = run(overrides={"soir.behavior": "off", "soir.desire_behavior_gap": "off"})["values"]["borderline.dsm.4"]
        self.assertAlmostEqual(off, 0.5)
        # sample: behaviour 3.33 below desire 4.33, so the sex area is 0 and pulls dsm.4 down
        self.assertAlmostEqual(on, 0.8 * 0.5)
        fixed = run(overrides={"soir.desire_behavior_gap": {"state": "fixed", "value": 4.0}})["values"]
        self.assertAlmostEqual(fixed["borderline.dsm.4"], 0.8 * 0.5 + 0.2 * 0.5)

    def test_bollas_reversed_items(self):
        mod = run({"items": {"bollas.1": 5, "bollas.2": 1}}, {}, rulings_path=COUNCIL)
        self.assertEqual(mod["values"]["borderline.bollas.turbulence_as_primary_object"], 1.0)
        mod = run({"items": {"bollas.13": 1, "bollas.14": 5}}, {})
        self.assertEqual(mod["values"]["borderline.bollas.vertiginous_self"], 0.0)

    def test_icd11_pattern(self):
        k = allkeys(run(rulings_path=COUNCIL))
        self.assertAlmostEqual(k["borderline.icd11.pattern.4"], (3 + 2) / 8)
        self.assertAlmostEqual(k["borderline.icd11.pattern.9"], (2 + 1 + 0 + 1) / 16)
        self.assertEqual(k["borderline.icd11.pattern.1"], k["borderline.dsm.1"])
        self.assertIsInstance(k["borderline.icd11.pattern.count"], int)
        self.assertAlmostEqual(k["borderline.icd11.severity"], 10 / 28, places=4)

    def test_itq(self):
        itq = scorer.score_itq(load(ANSWERS)["itq"], scorer.load_params())
        self.assertTrue(itq["cptsd_met"])
        self.assertFalse(itq["ptsd_met"])
        self.assertAlmostEqual(itq["dso"]["affect_regulation"], 5 / 8)
        low = {("P%d" % i): 0 for i in range(1, 10)}
        low.update({("C%d" % i): 0 for i in range(1, 10)})
        r = scorer.score_itq(low, scorer.load_params())
        self.assertFalse(r["cptsd_met"])
        self.assertEqual(r["ptsd"], 0.0)

    def test_lpfs_pid(self):
        v = run(snapshot={})["values"]
        self.assertAlmostEqual(v["borderline.ampd.identity"], ((3 + 2 + 3) / 3 - 1) / 3, places=4)
        self.assertAlmostEqual(v["borderline.ampd.negative_affectivity"], (2 + 3 + 2 + 2 + 2) / 5 / 3, places=4)

    def test_qcae_feed_informs_empathy_and_intimacy(self):
        with_feed = run()["values"]["borderline.ampd.empathy"]
        without = run(overrides={"qcae.contagion_vs_perspective": "off"})["values"]["borderline.ampd.empathy"]
        self.assertNotEqual(with_feed, without)
        self.assertAlmostEqual(without, ((2 + 2 + 1) / 3 - 1) / 3, places=4)

    def test_bad_input_rejected(self):
        for bad in ({"items": {"dcs.1a": 7}}, {"items": {"nope.1": 1}}, {"lpfs_bf": [1, 2]},
                    {"itq": {"Z1": 1}}, {"gad7": [9] * 7}):
            with self.assertRaises(scorer.InputError):
                run(bad, {})


class TestFeatures(unittest.TestCase):
    def test_mapped_from_free_items_only_where_documented(self):
        mod = run(snapshot={})
        feats = {k for k in mod["values"] if k.startswith("borderline.features.")}
        self.assertEqual(feats, {"borderline.features.1", "borderline.features.4",
                                 "borderline.features.5", "borderline.features.10"})
        self.assertEqual(set(mod["extra"]["features"]["source"].values()), {"mapped"})
        # feature 5 = mean(dcs.7a, dcs.7b, bollas.9)
        self.assertAlmostEqual(mod["values"]["borderline.features.5"], (1.0 + 0.75 + 0.75) / 3, places=4)

    def test_paibor_external_scores(self):
        a = load(ANSWERS)
        a["paibor"] = {"items": [3] * 24, "reverse_applied": True}
        mod = run(a, {})
        self.assertEqual(mod["values"]["borderline.features.12"], 1.0)
        self.assertEqual(mod["extra"]["features"]["centrality_group"], "high")
        self.assertEqual(mod["extra"]["features"]["source"]["5"], "paibor")
        a["paibor"] = {"items": [3] * 24, "reverse_applied": False}
        mod = run(a, {})
        self.assertEqual(mod["values"]["borderline.features.12"], 0.0)
        self.assertEqual(mod["values"]["borderline.features.13"], 1.0)

    def test_paibor_exam_answers_give_all_24_features(self):
        """A full synthetic take of the paibor exam (raw 0-3, RS items as answered): every feature, reversal
        of the RS items, the total, the subscales and the centrality-weighted features term."""
        exam = load(os.path.join(MODULES, "exams", "defs", "paibor.json"))
        rs = {int(it["id"]) for it in exam["items"] if it["reverse_keyed"]}
        self.assertEqual(rs, {7, 12, 14, 19, 20, 24})
        raw = {it["id"]: (int(it["id"]) % 4) for it in exam["items"]}  # 1, 2, 3, 0, 1, ...
        a = load(ANSWERS)
        a["paibor"] = {"items": raw, "reverse_applied": False}
        mod = run(a, {}, rulings_path=COUNCIL)
        k = allkeys(mod)
        scored = {n: (3 - raw[str(n)] if n in rs else raw[str(n)]) for n in range(1, 25)}
        for n in range(1, 25):
            self.assertAlmostEqual(k["borderline.features.%d" % n], scored[n] / 3, places=4, msg=n)
            self.assertEqual(mod["extra"]["features"]["source"][str(n)], "paibor")
        total = sum(scored.values())
        self.assertEqual(k["borderline.paibor.total"], total)
        self.assertEqual(mod["extra"]["features"]["paibor_total"], total)
        subs = {"affective_instability": [1, 4, 7, 10, 14, 18], "identity_problems": [2, 5, 8, 11, 15, 19],
                "negative_relationships": [3, 6, 9, 12, 16, 20], "self_harm": [13, 17, 21, 22, 23, 24]}
        for name, idx in subs.items():
            self.assertEqual(k["borderline.paibor.%s" % name], sum(scored[i] for i in idx), name)
        self.assertEqual(sum(k["borderline.paibor.%s" % s] for s in subs), total)
        self.assertEqual(mod["extra"]["features"]["centrality_group"], "high" if total >= 38 else "low")
        central = {1, 4, 5, 12, 14, 21, 23}
        want = sum((2.0 if n in central else 1.0) * scored[n] / 3 for n in scored) / (24 + len(central))
        self.assertAlmostEqual(mod["extra"]["components"]["features_weighted_paibor"], want, places=4)
        self.assertIn("features_weighted_paibor", mod["extra"]["formula"]["used"])
        self.assertIn("borderline.paibor.total", mod["values"])  # the profile schema admits it

    def test_paibor_partial_take(self):
        a = load(ANSWERS)
        a["paibor"] = {"items": {"1": 3, "4": 2, "7": 0, "10": 1, "14": 0, "18": 2}, "reverse_applied": False}
        k = allkeys(run(a, {}))
        self.assertEqual(k["borderline.paibor.affective_instability"], 3 + 2 + 3 + 1 + 3 + 2)
        self.assertNotIn("borderline.paibor.total", k)
        self.assertNotIn("borderline.paibor.self_harm", k)

    def test_council_features_component_needs_paibor(self):
        mod = run(rulings_path=COUNCIL)
        self.assertIsNone(mod["extra"]["components"]["features_weighted_paibor"])
        self.assertIn("features_weighted_paibor", mod["extra"]["formula"]["absent"])
        a = load(ANSWERS)
        a["paibor"] = {"items": [1] * 24}
        mod = run(a, rulings_path=COUNCIL)
        self.assertAlmostEqual(mod["extra"]["components"]["features_weighted_paibor"], 1 / 3, places=4)
        self.assertEqual(mod["observation"]["confidence"], 1.0)


class TestFeeds(unittest.TestCase):
    def test_every_feed_recorded(self):
        v = run()["values"]
        for fid in feeds.FEED_IDS:
            self.assertEqual(v["borderline.feeds.%s.state" % fid], "on")
            self.assertIn("borderline.feeds.%s.value" % fid, v)
        self.assertEqual(v["borderline.feeds.soir.desire_behavior_gap.value"], -1.0)
        self.assertEqual(v["borderline.feeds.raadsr.social_relatedness.value"], 24)

    def test_off_and_fixed(self):
        mod = run(overrides={"pas.digit_symbol": {"state": "fixed", "value": "h+"}, "raadsr.sensory_motor": "off"})
        v = mod["values"]
        self.assertEqual(v["borderline.feeds.pas.digit_symbol.state"], "fixed")
        self.assertEqual(v["borderline.feeds.pas.digit_symbol.value"], "h+")
        self.assertEqual(mod["extra"]["feed_signals"]["pas_episodic"], 1.0)
        self.assertEqual(v["borderline.feeds.raadsr.sensory_motor.state"], "off")
        self.assertIsNone(v["borderline.feeds.raadsr.sensory_motor.value"])

    def test_switching_a_feed_changes_the_coordinate(self):
        base = run()["values"]["borderline.coordinate"]
        all_off = {fid: "off" for fid in feeds.FEED_IDS}
        self.assertNotEqual(base, run(overrides=all_off)["values"]["borderline.coordinate"])

    def test_bad_feed(self):
        with self.assertRaises(feeds.FeedError):
            run(overrides={"pas.nothing": "off"})
        with self.assertRaises(feeds.FeedError):
            run(overrides={"pas.contact": {"state": "fixed"}})

    def test_sexual_avoidance(self):
        k = allkeys(run())
        self.assertAlmostEqual(k["borderline.sexual_avoidance"], 1.0 / 8)
        self.assertNotIn("borderline.sexual_avoidance", run(overrides={"soir.desire_behavior_gap": "off"})["extra"]
                         ["keys_outside_schema"])

    def test_soir_sum_scale_from_observation(self):
        snap = load(SAMPLE_FULL)
        snap["modules"]["soir"]["observation"]["aggregation"] = "sum"
        sig = run(snapshot=snap)["extra"]["feed_signals"]
        self.assertEqual(sig["soir_scale"]["aggregation"], "sum")
        self.assertAlmostEqual(sig["soir_gap"], -1.0 / 24, places=4)


class TestFormula(unittest.TestCase):
    def test_default_when_no_ruling(self):
        mod = run()
        self.assertEqual(mod["extra"]["formula"]["source"], "default")
        self.assertEqual(mod["extra"]["formula"]["status"], "proposed")
        self.assertTrue(0 <= mod["values"]["borderline.coordinate"] <= 1)

    def test_council_ruling_used(self):
        mod = run(rulings_path=COUNCIL)
        f = mod["extra"]["formula"]
        self.assertEqual(f["source"], "ruling")
        self.assertEqual(f["used"], ["dsm_mean", "ampd_mean", "icd11_severity", "bollas_mean", "feeds_mean"])
        self.assertAlmostEqual(mod["observation"]["confidence"], 0.8)
        c = mod["extra"]["components"]
        exp = (0.3 * c["dsm_mean"] + 0.2 * c["ampd_mean"] + 0.1 * c["icd11_severity"] + 0.1 * c["bollas_mean"]
               + 0.1 * c["feeds_mean"]) / 0.8
        self.assertAlmostEqual(mod["values"]["borderline.coordinate"], exp, places=3)
        spec = rulings.read(COUNCIL)["coordinate"]["formula"]
        self.assertEqual(spec["central_features"], [1, 4, 5, 12, 14, 21, 23])

    def test_explicit_formula_file_and_expression(self):
        p = tmpjson({"id": "t", "kind": "expression", "expression": "clamp(dsm_mean * 2)", "range": [0, 100]})
        mod = run(formula_path=p)
        self.assertEqual(mod["observation"]["value_range"], [0, 100])
        self.assertAlmostEqual(mod["values"]["borderline.coordinate"],
                               100 * min(1, 2 * mod["extra"]["components"]["dsm_mean"]), places=2)
        # every 0-1 value is mapped onto the declared range
        self.assertAlmostEqual(mod["values"]["borderline.dsm.1"], 87.5)
        self.assertEqual(mod["values"]["borderline.dsm.count"], 4)  # counts stay counts

    def test_expression_missing_component(self):
        spec = formula.validate({"kind": "expression", "expression": "dsm_mean + get('nothing', 0)"})
        self.assertEqual(formula.evaluate(spec, {"dsm_mean": 0.4})[0], 0.4)
        self.assertIsNone(formula.evaluate(spec, {})[0])

    def test_unsafe_or_bad_formula_rejected(self):
        for bad in ({"kind": "expression", "expression": "__import__('os')"},
                    {"kind": "expression", "expression": "dsm_mean.real"},
                    {"kind": "weighted_mean", "terms": []},
                    {"kind": "weighted_mean", "terms": [{"component": "x", "weight": 1}], "range": [1, 0]},
                    {"kind": "other"}):
            with self.assertRaises(formula.FormulaError):
                formula.validate(bad)

    def test_ruling_with_formula_object_and_renames(self):
        p = tmpjson({"rulings": [
            {"id": "borderline.coordinate", "formula": {"kind": "weighted_mean",
                                                        "terms": [{"component": "bollas_mean", "weight": 1}]}},
            {"id": "key renames", "borderline.states.anxiety": "borderline.states.anxious"}]})
        mod = run(rulings_path=p)
        self.assertEqual(mod["values"]["borderline.coordinate"], mod["extra"]["components"]["bollas_mean"])
        self.assertIn("borderline.states.anxious", mod["values"])
        self.assertNotIn("borderline.states.anxiety", mod["values"])

    def test_unreadable_ruling_falls_back(self):
        p = tmpjson({"borderline_coordinate": {"ruling": "to be decided"}})
        f = run(rulings_path=p)["extra"]["formula"]
        self.assertEqual(f["source"], "default")
        self.assertIn("ruling_unreadable", f)


class TestKeys(unittest.TestCase):
    def test_default_names_from_clarity_43(self):
        v = run()["values"]
        for k in ("borderline.icd11.borderline_pattern", "borderline.cptsd.affect_regulation",
                  "borderline.cptsd.relationship_difficulty", "borderline.bollas.fullness_and_emptiness",
                  "borderline.states.autistic_overlap"):
            self.assertIn(k, v)

    def test_council_members(self):
        mod = run(rulings_path=COUNCIL)
        k = allkeys(mod)
        for key in ("borderline.icd11.pattern.score", "borderline.cptsd.affect_dysregulation",
                    "borderline.cptsd.disturbed_relationships", "borderline.cptsd.ptsd",
                    "borderline.bollas.total"):
            self.assertIn(key, k)
        self.assertNotIn("borderline.icd11.borderline_pattern", k)
        self.assertNotIn("borderline.cptsd.affect_regulation", k)
        self.assertIsNone(mod["extra"]["key_members"]["unknown"])


class TestFlag(unittest.TestCase):
    KEY = "borderline.flags.self_harm_positive"

    def test_flag(self):
        self.assertFalse(run()["extra"]["flags"][self.KEY])
        a = load(ANSWERS)
        a["items"]["dcs.5b"] = 1
        mod = run(a)
        self.assertTrue(mod["extra"]["flags"][self.KEY])
        self.assertTrue(allkeys(mod)[self.KEY])
        self.assertIsNone(run({"items": {"dcs.1a": 1}}, {})["extra"]["flags"][self.KEY])

    def test_threshold_from_ruling(self):
        p = tmpjson({"safety": {"items": ["dcs.5a", "dcs.5b"], "parameters": {"safety.self_harm.threshold": 3}}})
        a = load(ANSWERS)
        a["items"]["dcs.5a"] = 2
        self.assertFalse(run(a, rulings_path=p)["extra"]["flags"][self.KEY])
        self.assertTrue(run(a)["extra"]["flags"][self.KEY])
        self.assertEqual(run(a, rulings_path=COUNCIL)["extra"]["flag_rules"]["self_harm_positive"]["basis"], "ruling")


class TestSchemaAndCli(unittest.TestCase):
    def setUp(self):
        self.schema = load(os.path.join(MODULES, "visualizer", "schema", "profile.schema.json"))

    def test_merged_snapshot_validates(self):
        for rp in (NONE, COUNCIL, rulings.RULINGS_PATH):
            snap = load(SAMPLE_FULL)
            merged = scorer.merge_into_snapshot(snap, run(snapshot=snap, rulings_path=rp))
            jsonschema.validate(merged, self.schema)
            self.assertEqual(len(merged["modules"]["borderline"]["history"]), 1)
            self.assertEqual(merged["modules"]["borderline"]["observation"]["retake_count"], 1)

    def test_empty_input_validates(self):
        mod = scorer.score({}, None, rulings_path=NONE, observed_at="2026-12-01T00:00:00Z")
        self.assertNotIn("borderline.coordinate", mod["values"])
        snap = scorer.merge_into_snapshot({"schema_version": "1", "snapshot_id": "x", "as_of": "2026-12-01",
                                           "modules": {}}, mod)
        jsonschema.validate(snap, self.schema)

    def test_cli(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = cli.main(["score", "--answers", ANSWERS, "--profile", SAMPLE_FULL, "--rulings", NONE,
                           "--feed", "pas.contact=off", "--feed", "soir.behavior=fixed:5", "--validate"])
        self.assertEqual(rc, 0)
        mod = json.loads(out.getvalue())
        self.assertEqual(mod["values"]["borderline.feeds.pas.contact.state"], "off")
        self.assertEqual(mod["values"]["borderline.feeds.soir.behavior.value"], 5)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            bad = tmpjson({"items": {"dcs.1a": 9}})
            self.assertEqual(cli.main(["score", "--answers", bad, "--rulings", NONE]), 2)
            self.assertEqual(cli.main(["formula", "--rulings", COUNCIL]), 0)
            self.assertEqual(cli.main(["feeds", "--profile", SAMPLE_FULL]), 0)

    def test_cli_flag_reported(self):
        a = load(ANSWERS)
        a["items"]["dcs.5a"] = 2
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            cli.main(["score", "--answers", tmpjson(a), "--rulings", NONE])
        self.assertIn("borderline.flags.self_harm_positive", err.getvalue())


if __name__ == "__main__":
    unittest.main()
