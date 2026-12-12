"""The SOI-R norm position (docs/modules/insights.md 11.4; docs/audit/instrument-council/resolution.md A):
one rule, SOIR-NORM-POSITION, with no cut-off. It names, in words, the facet furthest from its group's
mean (modules/soir/norms.json) and on which side. Row: subject.gender_identity, else
subject.sex_at_birth, else both sexes pooled; the anima_animus inputs only when neither subject key is
recorded. Age: whole years at the take; outside a table, the nearest group."""
import re
import unittest

from insights import engine, profile
from soir import norms

from .helpers import rules

RID = "SOIR-NORM-POSITION"
# Men aged 26-30, 9-point (norms.json, page 2): Behavior M 3.27 SD 1.97, Attitude 6.48 SD 2.38,
# Desire 5.61 SD 1.91.
AT_MEAN = {"behavior": 3.27, "attitude": 6.48, "desire": 5.61, "global": 5.12}


def build(values, subject=None, legacy=None, birth="2000-06-01", observed="2026-11-22T19:00:00Z",
          form="9-point", aggregation="average"):
    obs = {"instrument": "SOI-R", "observed_at": observed, "confidence": 0.83, "retake_count": 0,
           "items_answered": 9, "items_total": 9, "aggregation": aggregation, "form": form}
    data = {"as_of": "2026-12-10", "modules": {
        "soir": {"observation": obs, "values": {"soir." + k: v for k, v in values.items()}}}}
    sv = dict(subject if subject is not None else {"subject.gender_identity": "man"})
    if birth is not None:
        sv["subject.birth.date"] = birth
    if sv:
        data["modules"]["subject"] = {"observation": {}, "values": sv}
    if legacy:
        data["modules"]["anima_animus"] = {"observation": {}, "values": {"anima_animus.input." + k: v
                                                                         for k, v in legacy.items()}}
    return data


def run(data):
    res = engine.run(profile.Snapshot(data), *rules())
    fired = {a["id"]: a for g in engine.GROUPS for a in res["groups"][g]}
    skipped = {s["id"]: s for s in res["skipped"]}
    blocked = {b["id"]: b for b in res["blocked"]}
    return fired, skipped, blocked


def ctx(data):
    rs, tables, thr = rules()
    return engine.Context(profile.Snapshot(data), tables, thr, [])


class OneRuleNoCut(unittest.TestCase):
    def test_threshold_and_cut_rules_are_gone(self):
        rs, _, thr = rules()
        self.assertNotIn("soir_norm", thr)
        ids = {r["id"] for r in rs}
        for old in ("SOIR-BEHAVIOR-NORM", "SOIR-ATTITUDE-NORM", "SOIR-DESIRE-NORM", "SOIR-GLOBAL-NORM"):
            self.assertNotIn(old, ids)
        rule = next(r for r in rs if r["id"] == RID)
        self.assertEqual(rule["when"], "true")
        self.assertNotIn("T.", rule["when"] + rule["strength"])

    def test_fires_at_the_mean_too(self):
        fired, _, _ = run(build(AT_MEAN))
        self.assertIn(RID, fired)

    def test_names_the_furthest_facet_and_side_in_words(self):
        fired, _, _ = run(build(dict(AT_MEAN, behavior=7.0)))
        t = fired[RID]["text"]
        self.assertIn("Behavior", t)
        self.assertIn("above its mean", t)
        self.assertIn("people of your sex and age group", t)
        self.assertIsNone(re.search(r"\d", t + fired[RID]["title"] + " ".join(fired[RID]["actions"])))
        fired, _, _ = run(build(dict(AT_MEAN, desire=2.0)))
        self.assertIn("Desire", fired[RID]["text"])
        self.assertIn("below its mean", fired[RID]["text"])

    def test_strength_follows_the_distance(self):
        near = run(build(dict(AT_MEAN, behavior=3.5)))[0][RID]["strength"]
        far = run(build(dict(AT_MEAN, behavior=8.0)))[0][RID]["strength"]
        self.assertLess(near, far)
        # Behavior 8.0 on 9 points: soir_frac 7/8; men 26-30 mean frac (3.27 - 1) / 8
        self.assertAlmostEqual(far, round(min(1, abs(7 / 8 - 2.27 / 8)) * 0.8 + 0.2, 3), places=3)

    def test_sum_is_divided_by_the_item_count(self):
        c = ctx(build({"behavior": 15, "attitude": 18, "desire": 15, "global": 48}, aggregation="sum"))
        self.assertAlmostEqual(c.f_soir_norm_z("soir.behavior"), (5.0 - 3.27) / 1.97)


class TheRow(unittest.TestCase):
    def z(self, data, key="soir.behavior"):
        return ctx(data).f_soir_norm_z(key)

    def test_identity_first(self):
        d = build(AT_MEAN, subject={"subject.gender_identity": "woman", "subject.sex_at_birth": "male"})
        self.assertAlmostEqual(self.z(d), norms.z(3.27, "average", "9-point", "female", 26, "soir.behavior"))

    def test_sex_at_birth_when_identity_is_not_man_or_woman(self):
        d = build(AT_MEAN, subject={"subject.gender_identity": "non-binary", "subject.sex_at_birth": "female"})
        self.assertAlmostEqual(self.z(d), norms.z(3.27, "average", "9-point", "female", 26, "soir.behavior"))

    def test_pooled_when_neither_says_male_or_female(self):
        for sub in ({"subject.gender_identity": "non-binary", "subject.sex_at_birth": "intersex"},
                    {"subject.gender_identity": "unknown", "subject.sex_at_birth": "unknown"}, {}):
            d = build(AT_MEAN, subject=sub)
            m = norms.cell("9-point", "male", 26, "soir.behavior")
            f = norms.cell("9-point", "female", 26, "soir.behavior")
            N = m["n"] + f["n"]
            M = (m["n"] * m["m"] + f["n"] * f["m"]) / N
            sd = (((m["n"] - 1) * m["sd"] ** 2 + (f["n"] - 1) * f["sd"] ** 2
                   + m["n"] * f["n"] / N * (m["m"] - f["m"]) ** 2) / (N - 1)) ** 0.5
            self.assertAlmostEqual(self.z(d), (3.27 - M) / sd, msg=sub)
            fired, _, _ = run(d)
            self.assertIn("men and women together", fired[RID]["text"])

    def test_anima_inputs_only_for_older_sessions(self):
        d = build(AT_MEAN, subject={}, legacy={"sex_now": "female"})
        self.assertAlmostEqual(self.z(d), norms.z(3.27, "average", "9-point", "female", 26, "soir.behavior"))
        # once a subject key is recorded, the in-session inputs are not read
        d = build(AT_MEAN, subject={"subject.sex_at_birth": "intersex"}, legacy={"sex_now": "female"})
        self.assertEqual(ctx(d)._soir_norm_sex(), "pooled")

    def test_age_is_taken_at_the_soir_take(self):
        # born 2000-12-01: 25 at the take (21-25), 26 on a later take (26-30)
        a = self.z(build(AT_MEAN, birth="2000-12-01"))
        b = self.z(build(AT_MEAN, birth="2000-12-01", observed="2026-12-05T10:00:00Z"))
        self.assertAlmostEqual(a, norms.z(3.27, "average", "9-point", "male", 25, "soir.behavior"))
        self.assertAlmostEqual(b, norms.z(3.27, "average", "9-point", "male", 26, "soir.behavior"))

    def test_age_outside_the_table_takes_the_nearest_group(self):
        for birth, form, label in (("2009-06-01", "9-point", "18-20"), ("1960-06-01", "9-point", ">40"),
                                   ("2009-06-01", "5-point", "18-20")):
            d = build(AT_MEAN, birth=birth, form=form)
            fired, _, blocked = run(d)
            self.assertIn(RID, fired, (birth, form))
            age = ctx(d)._soir_norm_age()
            self.assertEqual(norms.cell(form, "male", age, "soir.behavior")["group"], label)
            self.assertTrue(norms.cell(form, "male", age, "soir.behavior")["age_outside_table"])


class OutsideTheTables(unittest.TestCase):
    def test_the_group_read_is_named_in_words(self):
        fired, _, _ = run(build(AT_MEAN, birth="2009-06-01"))  # 17 at the take: the 18-20 group
        t = fired[RID]["text"]
        self.assertIn("people of your sex aged eighteen to twenty, the nearest age group in the tables", t)
        self.assertNotIn("your sex and age group", t)
        self.assertIsNone(re.search(r"\d", t))
        fired, _, _ = run(build(AT_MEAN, subject={}, birth="1960-06-01"))  # 66, 9-point: '>40', pooled
        self.assertIn("people aged over forty, men and women together, the nearest age group", fired[RID]["text"])

    def test_negative_age_is_refused(self):
        _, _, blocked = run(build(AT_MEAN, birth="2027-01-01"))
        self.assertEqual(blocked[RID]["kind"], "runtime")
        self.assertIn("negative", blocked[RID]["what"])


class CasesTheDataForces(unittest.TestCase):
    def test_no_birth_date_is_skipped(self):
        _, skipped, _ = run(build(AT_MEAN, birth=None))
        self.assertEqual(skipped[RID]["missing"], ["subject.birth.date"])

    def test_scoring_metadata_still_needed(self):
        data = build(AT_MEAN)
        del data["modules"]["soir"]["observation"]["form"]
        _, _, blocked = run(data)
        self.assertIn("aggregation", blocked[RID]["what"])


if __name__ == "__main__":
    unittest.main()
