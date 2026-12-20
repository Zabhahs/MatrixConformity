"""Scoring, cover fields, consistency-derived answers, output format and the command line."""
import copy
import json
import os
import tempfile
import unittest

import jsonschema

from consistency import check as ccheck
from consistency.registry import Registry
from insights import engine, profile
from raadsr import cli, key, scorer

MODULES = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCHEMA = os.path.join(MODULES, "visualizer", "schema", "profile.schema.json")
AT = "2026-11-02T10:00:00Z"


def responses(fill="never", **items):
    """All 80 items answered with `fill` (None leaves them out), then `items` (item number -> option)."""
    block = {"_at": AT}
    if fill is not None:
        block.update({str(i): fill for i in range(1, 81)})
    for k, v in items.items():
        k = k.lstrip("i")
        if v is None:
            block.pop(k, None)
        else:
            block[k] = v
    return {"raadsr": block}


def registry(decisions=None):
    r = Registry()
    r.apply_decisions(decisions or {})
    return r


class TestScores(unittest.TestCase):
    def test_all_never(self):
        v = scorer.score(responses("never"))["values"]
        v.pop("raadsr.autistic_overlap")
        # never scores 3 on each normative item: 14 in Social Relatedness, 1 in Language, 2 in Sensory Motor
        self.assertEqual(v, {"raadsr.social_relatedness": 42, "raadsr.circumscribed_interests": 0,
                             "raadsr.language": 3, "raadsr.sensory_motor": 6, "raadsr.total": 51})

    def test_all_now_and_young(self):
        v = scorer.score(responses("now_and_young"))["values"]
        v.pop("raadsr.autistic_overlap")
        self.assertEqual(v, {"raadsr.social_relatedness": 75, "raadsr.circumscribed_interests": 42,
                             "raadsr.language": 18, "raadsr.sensory_motor": 54, "raadsr.total": 189})

    def test_period_options(self):
        # item 2 (symptom, Language) and item 58 (normative, Language); the rest of Language never
        for opt, sym, norm in (("now_and_young", 3, 0), ("only_now", 2, 1), ("only_young", 1, 2), ("never", 0, 3)):
            r = scorer.score(responses("never", i2=opt, i58=opt))
            self.assertEqual(r["extra"]["items"]["2"]["score"], sym)
            self.assertEqual(r["extra"]["items"]["58"]["score"], norm)
            self.assertEqual(r["values"]["raadsr.language"], sym + norm)

    def test_answer_forms(self):
        # option key, anchor text and option index (consistency's raadsr4 scale) read the same
        for a in ("only_now", "True only now", "true only now", 1):
            self.assertEqual(scorer.score(responses("never", i2=a))["extra"]["items"]["2"]["answer"], "only_now")
        with self.assertRaises(ValueError):
            scorer.score(responses("never", i2="sometimes"))

    def test_total_is_sum_of_subscales(self):
        r = scorer.score(responses("only_young", i5="now_and_young", i9="only_now", i33="never"))
        v = r["values"]
        self.assertEqual(v["raadsr.total"], sum(v[k] for k in key.KEYS[:4]))

    def test_incomplete_subscale_left_out(self):
        r = scorer.score(responses("never", i9=None, i13=None))
        self.assertNotIn("raadsr.circumscribed_interests", r["values"])
        self.assertNotIn("raadsr.total", r["values"])
        self.assertIn("raadsr.language", r["values"])
        self.assertEqual(r["extra"]["missing"], {"circumscribed_interests": ["9", "13"]})
        self.assertEqual(r["observation"]["items_answered"], 78)


class TestThresholdFlags(unittest.TestCase):
    def test_at_cut_is_crossed(self):
        # Language: item 58 now_and_young (0), item 2 now_and_young (3), item 7 only_young (1) = 4 = cut
        r = scorer.score(responses("never", i58="now_and_young", i2="now_and_young", i7="only_young"))
        self.assertGreaterEqual(r["values"]["raadsr.language"], key.CUT["raadsr.language"])
        r = scorer.score(responses("never", i58="now_and_young", i2="now_and_young"))
        self.assertLess(r["values"]["raadsr.language"], key.CUT["raadsr.language"])

    def test_cut_flags_are_not_stored(self):
        """The cut flags were a banding of each scale's own value kept in extra.thresholds; they are not
        stored anywhere now (docs/VISION.md, fifteenth and nineteenth statements)."""
        r = scorer.score(responses("never"))
        self.assertNotIn("thresholds", r["extra"])
        self.assertFalse([k for k in r["values"] if k.startswith("raadsr.cut.")])

    def test_autistic_overlap_is_a_raadsr_key(self):
        """The overlap Borderline read is computed at Gevurah (docs/VISION.md, sixteenth statement):
        0.5 at the cut, linear to the maximum, mean of social relatedness and sensory-motor."""
        r = scorer.score(responses("never"))
        sr, sm = r["values"]["raadsr.social_relatedness"], r["values"]["raadsr.sensory_motor"]
        f = lambda x, c, m: 0.5 * x / c if x < c else 0.5 + 0.5 * (x - c) / (m - c)
        self.assertAlmostEqual(r["values"]["raadsr.autistic_overlap"], (f(sr, 31, 117) + f(sm, 16, 60)) / 2, places=4)


class TestCover(unittest.TestCase):
    def test_gender_from_anima_field(self):
        d = responses("never")
        d["anima_animus"] = {"gender_identity": "non-binary"}
        d["raadsr"]["cover.gender"] = "male"
        c = scorer.score(d)["extra"]["cover"]
        self.assertEqual((c["gender"], c["gender_from"]), ("non-binary", "anima_animus.gender_identity"))

    def test_gender_unknown_leaves_blank(self):
        d = responses("never")
        d["anima_animus"] = {"gender_identity": "unknown"}
        self.assertIsNone(scorer.score(d)["extra"]["cover"]["gender"])

    def test_gender_cover_only(self):
        d = responses("never")
        d["raadsr"]["cover.gender"] = "Female"
        c = scorer.score(d)["extra"]["cover"]
        self.assertEqual((c["gender"], c["gender_from"]), ("woman", "raadsr.cover.gender"))

    def test_age_from_birth_date_and_cover_date(self):
        d = responses("never")
        d["raadsr"]["cover.date"] = "2026-11-02"
        d["jyotish"] = {"birth_date": "1990-11-03"}
        c = scorer.score(d)["extra"]["cover"]
        self.assertEqual((c["age"], c["age_from"]), (35, "jyotish.birth_date"))
        self.assertEqual(c["date"], "2026-11-02")

    def test_age_from_birth_date_answer_time(self):
        d = responses("never")
        d["jyotish"] = {"birth_date": {"answer": "1990-11-01", "at": "2026-11-02T09:00:00Z"}}
        self.assertEqual(scorer.score(d)["extra"]["cover"]["age"], 36)

    def test_birth_date_wins_over_stated_age(self):
        d = responses("never")
        d["raadsr"]["cover.age"] = 50
        d["raadsr"]["cover.date"] = "2026-11-02"
        d["jyotish"] = {"birth_date": "1990-11-03"}
        self.assertEqual(scorer.score(d)["extra"]["cover"]["age"], 35)

    def test_stated_age_without_birth_date(self):
        d = responses("never")
        d["raadsr"]["cover.age"] = 41
        c = scorer.score(d)["extra"]["cover"]
        self.assertEqual((c["age"], c["age_from"]), (41, "raadsr.cover.age"))


class TestDerived(unittest.TestCase):
    def split(self, a, b16, overlap="qcae7-raadsr68", qitem="7", ritem="68"):
        d = responses("never", **{"i" + ritem: None})
        ans = {"answer": a, "at": AT}
        if b16 is not None:
            ans["before_16"] = b16
        d["qcae"] = {qitem: ans}
        return scorer.score(d, registry({overlap: "ask_once"}))

    def test_split_response_part_b(self):
        # raadsr 68 is normative: now_and_young 0, only_now 1, only_young 2, never 3
        for a, b16, opt, pts in ((4, "Yes", "now_and_young", 0), (3, "No", "only_now", 1),
                                 (2, "Yes", "only_young", 2), (1, "No", "never", 3)):
            r = self.split(a, b16)
            it = r["extra"]["items"]["68"]
            self.assertEqual((it["answer"], it["score"], it["derived"]), (opt, pts, True), (a, b16))
            self.assertEqual(it["overlap"], "qcae7-raadsr68")
            self.assertEqual(r["extra"]["derived"][0]["derived_from"]["before_16"], b16 == "Yes")
            self.assertEqual(r["observation"]["items_derived"], 1)
            self.assertIn("raadsr.total", r["values"])

    def test_split_response_flipped_member(self):
        # raadsr 44 is flipped against qcae 8: both parts reversed; 44 is a symptom item
        r = self.split(4, "Yes", "qcae8-raadsr44", "8", "44")
        self.assertEqual((r["extra"]["items"]["44"]["answer"], r["extra"]["items"]["44"]["score"]), ("never", 0))
        r = self.split(1, "No", "qcae8-raadsr44", "8", "44")
        self.assertEqual(r["extra"]["items"]["44"]["score"], 3)

    def test_split_response_without_part_b(self):
        r = self.split(4, None)
        self.assertNotIn("68", r["extra"]["items"])
        self.assertNotIn("raadsr.social_relatedness", r["values"])
        self.assertEqual(r["extra"]["pending_part_b"],
                         [{"item": "68", "overlap": "qcae7-raadsr68", "source": "qcae.7"}])

    def test_raadsr_from_raadsr_keeps_period(self):
        d = responses("never", i15=None, i6="only_now")
        r = scorer.score(d, registry({"raadsr6-15": {"decision": "ask_once", "canonical": 0}}))
        it = r["extra"]["items"]["15"]
        self.assertEqual((it["answer"], it["score"], it["derived"]), ("only_young", 1, True))

    def test_consistency_result_as_input(self):
        d = responses("now_and_young", i68=None)
        d["qcae"] = {"7": {"answer": 3, "before_16": "No"}}
        reg = registry({"qcae7-raadsr68": "ask_once"})
        res = ccheck.run(reg, copy.deepcopy(d))
        self.assertEqual(scorer.score(res, reg)["values"], scorer.score(d, reg)["values"])

    def test_no_derive(self):
        d = responses("never", i68=None)
        d["qcae"] = {"7": {"answer": 3, "before_16": "No"}}
        r = scorer.score(d, registry({"qcae7-raadsr68": "ask_once"}), derive=False)
        self.assertNotIn("68", r["extra"]["items"])

    def test_ask_both_derives_nothing(self):
        d = responses("never", i68=None)
        d["qcae"] = {"7": {"answer": 3, "before_16": "No"}}
        r = scorer.score(d)
        self.assertNotIn("68", r["extra"]["items"])
        self.assertEqual(r["extra"]["pending_part_b"], [])


class TestOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SCHEMA, encoding="utf-8") as f:
            cls.schema = json.load(f)

    def test_snapshot_validates(self):
        for d in (responses("never"), responses("now_and_young"), responses("never", i9=None)):
            jsonschema.validate(scorer.snapshot(scorer.score(d)), self.schema)

    def test_values_are_exactly_the_profile_keys(self):
        # the five scales, then the one 0-1 reading Borderline's coordinate reads (raadsr.signals)
        self.assertEqual(tuple(scorer.score(responses("never"))["values"]), key.KEYS + ("raadsr.autistic_overlap",))

    def test_observation(self):
        o = scorer.score(responses("never"))["observation"]
        self.assertEqual(o["instrument"], "RAADS-R")
        self.assertEqual(o["observed_at"], "2026-11-02T10:00:00+00:00")
        self.assertEqual((o["confidence"], o["retake_count"], o["rater"], o["source"]), (0.88, 0, "self", "in_app"))
        self.assertEqual((o["items_answered"], o["items_total"], o["items_derived"]), (80, 80, 0))
        o = scorer.score(responses("never"), source="transcribed", retake_count=2)["observation"]
        self.assertEqual((o["confidence"], o["retake_count"]), (0.836, 2))

    def test_insights_read_the_values(self):
        snap = profile.Snapshot(scorer.snapshot(scorer.score(responses("now_and_young"))), "2026-12-10")
        rules, tables, thresholds = engine.load_rules()
        res = engine.run(snap, rules, tables, thresholds)
        fired = {i["id"] for g in res["groups"].values() for i in g}
        for rid in ("RAADSR-TOTAL", "RAADSR-SR", "RAADSR-CI"):
            self.assertIn(rid, fired)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            inp, out = os.path.join(td, "r.json"), os.path.join(td, "o.json")
            dec = os.path.join(td, "d.json")
            d = responses("never", i68=None)
            d["qcae"] = {"7": {"answer": 4, "before_16": "Yes"}}
            for p, v in ((inp, d), (dec, {"qcae7-raadsr68": "ask_once"})):
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(v, f)
            self.assertEqual(cli.main(["score", inp, "--decisions", dec, "--snapshot", "-o", out]), 0)
            with open(out, encoding="utf-8") as f:
                snap = json.load(f)
            jsonschema.validate(snap, self.schema)
            self.assertEqual(snap["modules"]["raadsr"]["extra"]["items"]["68"]["answer"], "now_and_young")
            with open(inp, "w", encoding="utf-8") as f:
                json.dump(responses("never", i2="sometimes"), f)
            self.assertEqual(cli.main(["score", inp, "-o", out]), 2)


if __name__ == "__main__":
    unittest.main()

