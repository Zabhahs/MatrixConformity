import contextlib
import io
import json
import os
import tempfile
import unittest

from consistency import cli
from consistency.plan import plan
from consistency.tests.helpers import registry


class Planner(unittest.TestCase):
    def test_nothing_removed_while_undecided(self):
        r = plan(registry(), ["qcae", "raadsr"])
        self.assertEqual(r["count_total"], 31 + 92)
        self.assertEqual(r["count_saved"], 0)
        self.assertEqual(r["order"][0], {"exam": "qcae", "item": "1", "text": r["order"][0]["text"],
                                         "text_kind": "item wording"})
        self.assertIn("qcae7-raadsr68", r["comparisons"])

    def test_ask_once_removes_derived_item(self):
        reg = registry({"qcae7-raadsr68": "ask_once", "qcae19-raadsr6": "ask_once"})
        r = plan(reg, ["qcae", "raadsr"])
        self.assertEqual(r["count_saved"], 2)
        asked = {(q["exam"], q["item"]) for q in r["order"]}
        self.assertNotIn(("raadsr", "68"), asked)
        self.assertNotIn(("raadsr", "6"), asked)
        self.assertIn(("qcae", "7"), asked)
        self.assertNotIn("qcae7-raadsr68", r["comparisons"])

    def test_source_falls_back_when_canonical_exam_absent(self):
        reg = registry({"qcae7-raadsr68": "ask_once"})
        r = plan(reg, ["raadsr"])
        self.assertEqual(r["count_saved"], 0)  # only one member's exam is in the plan

    def test_order_follows_exam_order(self):
        r = plan(registry(), ["soir", "qcae"])
        self.assertEqual(r["order"][0]["exam"], "soir")
        self.assertEqual(r["order"][9]["exam"], "qcae")

    def test_preview(self):
        reg = registry({o["id"]: "undecided" for o in registry().overlaps})
        all_rel = plan(reg, ["qcae", "raadsr"], ("near-identical",))
        cross = plan(reg, ["qcae", "raadsr"], ("near-identical",), preview_cross_exam_only=True)
        self.assertEqual(cross["count_saved"], 2)  # qcae7-raadsr68, qcae19-raadsr6
        self.assertGreater(all_rel["count_saved"], cross["count_saved"])

    def test_birth_date_is_never_suppressed_for_age(self):
        reg = registry({"raadsr_cover_age-jyotish_birth_date": "ask_once"})
        r = plan(reg, ["raadsr", "jyotish"])
        s = {(x["exam"], x["item"]) for x in r["suppressed"]}
        self.assertEqual(s, {("raadsr", "cover.age")})

    def test_rulings_on_full_exam_list(self):
        reg = registry()
        exams = list(reg.exams)
        r = plan(reg, exams)
        self.assertEqual(r["ask_once_groups_applied"],
                         ["raadsr_cover_age-jyotish_birth_date", "raadsr_cover_gender-anima_gender_identity"])
        self.assertEqual({(x["exam"], x["item"]) for x in r["suppressed"]},
                         {("raadsr", "cover.gender"), ("raadsr", "cover.age")})
        q = next(x for x in r["order"] if (x["exam"], x["item"]) == ("anima_animus", "gender_identity"))
        self.assertEqual(q["text"], "What gender do you identify with?")
        self.assertEqual(q["text_kind"], "merged wording")
        self.assertEqual(q["answers_for"], ["raadsr.cover.gender"])
        dropped = {o["id"] for o in reg.overlaps if o["status"] == "dropped"}
        self.assertFalse(dropped & set(r["comparisons"]))

    def test_split_question_in_plan(self):
        reg = registry({"qcae7-raadsr68": "ask_once"})
        r = plan(reg, ["qcae", "raadsr"])
        q = next(x for x in r["order"] if (x["exam"], x["item"]) == ("qcae", "7"))
        self.assertEqual(q["text"], "I can tell when someone says one thing but means something else.")
        self.assertEqual(q["part_b"]["text"], "Was this true of you before you were 16?")
        self.assertEqual(q["part_b"]["options"], ["Yes", "No"])
        self.assertEqual(q["source_text"], "I can pick up quickly if someone says one thing but means another.")

    def test_replacement_options_in_plan(self):
        r = plan(registry({"pasq30-52": "ask_once"}), ["pasq"])
        q = next(x for x in r["order"] if (x["exam"], x["item"]) == ("pasq", "30"))
        self.assertEqual(q["options"]["b"], "withdraw and want to be left alone.")
        self.assertIn("enjoy reading", q["source_options"]["b"])

    def test_unknown_exam(self):
        with self.assertRaises(ValueError):
            plan(registry(), ["mbti"])


class CommandLine(unittest.TestCase):
    def call(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = cli.main([str(a) for a in args])
        self.assertEqual(rc, 0)
        return buf.getvalue()

    def test_plan_check_explain(self):
        with tempfile.TemporaryDirectory() as d:
            p = json.loads(self.call("plan", "qcae", "raadsr", "--counts-only"))
            self.assertEqual(p["count_saved"], 0)
            dec = os.path.join(d, "dec.json")
            with open(dec, "w") as f:
                json.dump({"qcae7-raadsr68": "ask_once"}, f)
            p = json.loads(self.call("plan", "qcae", "raadsr", "--decisions", dec, "--counts-only"))
            self.assertEqual(p["count_saved"], 1)
            resp = os.path.join(d, "r.json")
            with open(resp, "w") as f:
                json.dump({"qcae": {"8": 4}, "raadsr": {"44": "now_and_young"}}, f)
            out = os.path.join(d, "res.json")
            filled = os.path.join(d, "filled.json")
            self.call("check", resp, "--now", "2026-12-05T00:00:00Z", "-o", out, "--filled", filled)
            with open(out) as f:
                res = json.load(f)
            self.assertEqual(res["values"]["consistency.count"], 1)
            self.call("explain", out, "--id", "qcae8-raadsr44", "--text", "Only with people I know.")
            with open(out) as f:
                res = json.load(f)
            self.assertEqual(res["values"]["consistency.divergences"][0]["explanation"], "Only with people I know.")
            s = json.loads(self.call("summary"))
            self.assertEqual(s["overlaps_total"], len(registry().overlaps))


if __name__ == "__main__":
    unittest.main()
