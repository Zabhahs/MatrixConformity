"""The four SOI-R norm rules (docs/modules/insights.md 11.4): each facet and the global score read
against the author's norm table for the subject's sex and age group (modules/soir/norms.json),
firing at T.soir_norm SDs above the group mean and not below it."""
import unittest

from insights import engine, profile

from .helpers import rules

NORM = {"behavior": "SOIR-BEHAVIOR-NORM", "attitude": "SOIR-ATTITUDE-NORM", "desire": "SOIR-DESIRE-NORM",
        "global": "SOIR-GLOBAL-NORM"}
# Men aged 26-30, 9-point (norms.json, page 2): M + 1 SD is Behavior 3.27 + 1.97 = 5.24,
# Attitude 6.48 + 2.38 = 8.86, Desire 5.61 + 1.91 = 7.52, global 5.12 + 1.59 = 6.71.
ABOVE = {"behavior": 5.3333, "attitude": 9.0, "desire": 7.6667, "global": 7.0}
BELOW = {"behavior": 5.0, "attitude": 8.6667, "desire": 7.3333, "global": 6.5556}


def build(values, sex_now="male", sex_at_birth=None, birth="2000-06-01", observed="2026-11-22T19:00:00Z",
          form="9-point", aggregation="average"):
    obs = {"instrument": "SOI-R", "observed_at": observed, "confidence": 0.83, "retake_count": 0,
           "items_answered": 9, "items_total": 9, "aggregation": aggregation, "form": form}
    data = {"as_of": "2026-12-10", "modules": {
        "soir": {"observation": obs, "values": {"soir." + k: v for k, v in values.items()}}}}
    aa = {}
    if sex_now is not None:
        aa["anima_animus.input.sex_now"] = sex_now
    if sex_at_birth is not None:
        aa["anima_animus.input.sex_at_birth"] = sex_at_birth
    if aa:
        data["modules"]["anima_animus"] = {"observation": {}, "values": aa}
    if birth is not None:
        data["modules"]["subject"] = {"observation": {}, "values": {"subject.birth.date": birth}}
    return data


def outcome(data):
    res = engine.run(profile.Snapshot(data), *rules())
    fired = {a["id"]: a for g in engine.GROUPS for a in res["groups"][g]}
    skipped = {s["id"]: s for s in res["skipped"]}
    blocked = {b["id"]: b for b in res["blocked"]}
    out = {}
    for scale, rid in NORM.items():
        out[scale] = ("fired" if rid in fired else "skipped" if rid in skipped else
                      "blocked" if rid in blocked else "false")
    return out, fired, skipped, blocked


class EitherSideOfTheNorm(unittest.TestCase):
    def test_threshold_is_defined_and_proposed(self):
        thr = rules()[2]["soir_norm"]
        self.assertEqual(thr["value"], 1.0)
        self.assertEqual(thr["status"], "proposed")
        for r in rules()[0]:
            if r["id"] in NORM.values():
                self.assertIsNone(engine.static_block(r, rules()[2]), r["id"])

    def test_above_fires_all_four(self):
        out, fired, _, _ = outcome(build(ABOVE))
        self.assertEqual(set(out.values()), {"fired"})
        for rid in NORM.values():
            rule = next(r for r in rules()[0] if r["id"] == rid)
            self.assertEqual(fired[rid]["text"], rule["says"])  # no wording added
            self.assertEqual(fired[rid]["actions"], rule["do"])

    def test_below_fires_none(self):
        out, _, _, _ = outcome(build(BELOW))
        self.assertEqual(set(out.values()), {"false"})

    def test_sex_changes_the_norm(self):
        # women aged 26-30: Behavior M + 1 SD = 3.05 + 1.76 = 4.81, so 5.0 is above for her, not for him
        self.assertEqual(outcome(build({"behavior": 5.0}, sex_now="female"))[0]["behavior"], "fired")
        self.assertEqual(outcome(build({"behavior": 5.0}, sex_now="male"))[0]["behavior"], "false")

    def test_age_group_changes_the_norm(self):
        # men 18-20: 2.24 + 1.59 = 3.83; men 36-40: 3.52 + 2.09 = 5.61
        self.assertEqual(outcome(build({"behavior": 4.0}, birth="2007-01-01"))[0]["behavior"], "fired")
        self.assertEqual(outcome(build({"behavior": 4.0}, birth="1990-01-01"))[0]["behavior"], "false")

    def test_age_is_taken_at_the_soir_take(self):
        # born 2000-12-01: 25 at the take (2026-11-22), 26 on the as-of date (2026-12-10).
        # men 21-25: 2.60 + 1.69 = 4.29; men 26-30: 5.24. 4.5 is above at 25.
        self.assertEqual(outcome(build({"behavior": 4.5}, birth="2000-12-01"))[0]["behavior"], "fired")
        self.assertEqual(outcome(build({"behavior": 4.5}, birth="2000-12-01",
                                       observed="2026-12-05T10:00:00Z"))[0]["behavior"], "false")

    def test_five_point_form_uses_its_own_table(self):
        # 5-point, men 21-25 (heterosexual participants, page 3): 2.05 + 1.00 = 3.05
        kw = dict(form="5-point", birth="2003-01-01")
        self.assertEqual(outcome(build({"behavior": 3.3333}, **kw))[0]["behavior"], "fired")
        self.assertEqual(outcome(build({"behavior": 3.0}, **kw))[0]["behavior"], "false")

    def test_sum_is_divided_by_the_item_count(self):
        self.assertEqual(outcome(build({"behavior": 16}, aggregation="sum"))[0]["behavior"], "fired")  # 5.33
        self.assertEqual(outcome(build({"behavior": 15}, aggregation="sum"))[0]["behavior"], "false")  # 5.0
        self.assertEqual(outcome(build({"global": 63}, aggregation="sum"))[0]["global"], "fired")      # 7.0
        self.assertEqual(outcome(build({"global": 59}, aggregation="sum"))[0]["global"], "false")      # 6.56


class CasesTheDataForces(unittest.TestCase):
    def test_no_birth_date_is_skipped(self):
        out, _, skipped, _ = outcome(build(ABOVE, birth=None))
        self.assertEqual(set(out.values()), {"skipped"})
        self.assertEqual(skipped["SOIR-GLOBAL-NORM"]["missing"], ["subject.birth.date"])

    def test_no_sex_is_skipped(self):
        out, _, skipped, _ = outcome(build(ABOVE, sex_now=None))
        self.assertEqual(set(out.values()), {"skipped"})
        self.assertEqual(skipped["SOIR-GLOBAL-NORM"]["missing"], ["anima_animus.input.sex_now"])

    def test_sex_at_birth_when_sex_now_is_not_male_or_female(self):
        out, _, _, _ = outcome(build({"behavior": 5.0}, sex_now="unknown", sex_at_birth="female"))
        self.assertEqual(out["behavior"], "fired")
        out, _, _, _ = outcome(build({"behavior": 5.0}, sex_now=None, sex_at_birth="female"))
        self.assertEqual(out["behavior"], "fired")

    def test_sex_the_tables_do_not_cover_blocks_at_run_time(self):
        for now, birth in (("intersex", None), ("unknown", "unknown"), ("intersex", "intersex")):
            out, _, _, blocked = outcome(build(ABOVE, sex_now=now, sex_at_birth=birth))
            self.assertEqual(set(out.values()), {"blocked"}, (now, birth))
            self.assertEqual(blocked["SOIR-BEHAVIOR-NORM"]["kind"], "runtime")
            self.assertIn("male and female only", blocked["SOIR-BEHAVIOR-NORM"]["what"])

    def test_age_outside_the_tables_blocks_at_run_time(self):
        for birth, form in (("2009-06-01", "9-point"), ("1975-06-01", "9-point"), ("2009-06-01", "5-point")):
            out, _, _, blocked = outcome(build(ABOVE, birth=birth, form=form))
            self.assertEqual(set(out.values()), {"blocked"}, (birth, form))
            self.assertIn("outside the age groups", blocked["SOIR-DESIRE-NORM"]["what"])

    def test_open_top_group_of_the_five_point_table(self):
        # '>45' has no upper end in the 5-point file: a 66-year-old is read against it
        # (men >45: Behavior 2.70 + 1.01 = 3.71)
        out, _, _, _ = outcome(build({"behavior": 4.0}, birth="1960-01-01", form="5-point"))
        self.assertEqual(out["behavior"], "fired")

    def test_scoring_metadata_still_needed(self):
        data = build(ABOVE)
        del data["modules"]["soir"]["observation"]["form"]
        out, _, _, blocked = outcome(data)
        self.assertEqual(set(out.values()), {"blocked"})
        self.assertIn("aggregation", blocked["SOIR-GLOBAL-NORM"]["what"])


if __name__ == "__main__":
    unittest.main()
