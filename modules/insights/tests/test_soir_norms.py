"""The SOI-R norm position (docs/modules/insights.md 11.4; docs/audit/instrument-council/resolution.md A):
one rule, SOIR-NORM-POSITION, with no cut-off. It names, in words, the facet furthest from its group's
mean (modules/soir/norms.json) and on which side. Row: subject.gender_identity, else
subject.sex_at_birth, else both sexes pooled; the anima_animus inputs are never read. Age: whole years at
the take; outside a table, the nearest group. The take computes it once (extra.norm); the insight reads it."""
import re
import unittest

from insights import engine, profile
from soir import norms, observe

from .helpers import rules

RID = "SOIR-NORM-POSITION"
# Men aged 26-30, 9-point (norms.json, page 2): Behavior M 3.27 SD 1.97, Attitude 6.48 SD 2.38,
# Desire 5.61 SD 1.91.
AT_MEAN = {"behavior": 3.27, "attitude": 6.48, "desire": 5.61, "global": 5.12}


def build(values, subject=None, legacy=None, birth="2000-06-01", observed="2026-11-22T19:00:00Z",
          form="9-point", aggregation="average", at_take=None, legacy_extra=False):
    """A snapshot whose SOI-R take carries the soir.norm.* keys as soir.observe stores them: computed once,
    at the take, from the profile values the take saw (at_take; by default the snapshot's own subject.* and
    anima_animus inputs). legacy_extra: store it as a take written before the norm was a key (extra.norm)."""
    obs = {"instrument": "SOI-R", "observed_at": observed, "confidence": 0.83, "retake_count": 0,
           "items_answered": 9, "items_total": 9, "aggregation": aggregation, "form": form}
    scores = {"soir." + k: v for k, v in values.items()}
    data = {"as_of": "2026-12-10", "modules": {"soir": {"observation": obs, "values": scores}}}
    sv = dict(subject if subject is not None else {"subject.gender_identity": "man"})
    if birth is not None:
        sv["subject.birth.date"] = birth
    if sv:
        data["modules"]["subject"] = {"observation": {}, "values": sv}
    lv = {"anima_animus.input." + k: v for k, v in (legacy or {}).items()}
    if lv:
        data["modules"]["anima_animus"] = {"observation": {}, "values": lv}
    seen = dict(sv, **lv) if at_take is None else at_take
    try:
        nr = norms.reading(scores, aggregation, form, seen, observed)
    except (norms.NormError, ValueError) as e:
        if legacy_extra:
            data["modules"]["soir"]["extra"] = {"norm_refused": str(e)}
        else:
            scores["soir.norm.refused"] = str(e)
    else:
        if nr and legacy_extra:
            data["modules"]["soir"]["extra"] = {"norm": nr}
        elif nr:
            scores.update(observe.norm_keys(nr))
            data["modules"]["soir"]["extra"] = {"norm_source": observe.norm_provenance(nr)}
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
        self.assertAlmostEqual(c.f_soir_norm_z("soir.behavior"), (5.0 - 3.27) / 1.97, places=4)


class TheRow(unittest.TestCase):
    def z(self, data, key="soir.behavior"):
        return ctx(data).f_soir_norm_z(key)

    def test_identity_first(self):
        d = build(AT_MEAN, subject={"subject.gender_identity": "woman", "subject.sex_at_birth": "male"})
        self.assertAlmostEqual(self.z(d), norms.z(3.27, "average", "9-point", "female", 26, "soir.behavior"), places=4)

    def test_sex_at_birth_when_identity_is_not_man_or_woman(self):
        d = build(AT_MEAN, subject={"subject.gender_identity": "non-binary", "subject.sex_at_birth": "female"})
        self.assertAlmostEqual(self.z(d), norms.z(3.27, "average", "9-point", "female", 26, "soir.behavior"), places=4)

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
            self.assertAlmostEqual(self.z(d), (3.27 - M) / sd, places=4, msg=sub)
            fired, _, _ = run(d)
            self.assertIn("men and women together", fired[RID]["text"])

    def test_anima_inputs_are_not_read(self):
        # subject.* is the one store of sex at birth and gender identity (docs/audit/data-chain/review.md 7)
        d = build(AT_MEAN, subject={}, legacy={"sex_now": "female", "gender_identity": "woman"})
        self.assertEqual(ctx(d)._soir_norm_sex(), "pooled")
        d = build(AT_MEAN, subject={"subject.sex_at_birth": "intersex"}, legacy={"sex_now": "female"})
        self.assertEqual(ctx(d)._soir_norm_sex(), "pooled")

    def test_age_is_taken_at_the_soir_take(self):
        # born 2000-12-01: 25 at the take (21-25), 26 on a later take (26-30)
        a = self.z(build(AT_MEAN, birth="2000-12-01"))
        b = self.z(build(AT_MEAN, birth="2000-12-01", observed="2026-12-05T10:00:00Z"))
        self.assertAlmostEqual(a, norms.z(3.27, "average", "9-point", "male", 25, "soir.behavior"), places=4)
        self.assertAlmostEqual(b, norms.z(3.27, "average", "9-point", "male", 26, "soir.behavior"), places=4)

    def test_age_outside_the_table_takes_the_nearest_group(self):
        for birth, form, label in (("2009-06-01", "9-point", "18-20"), ("1960-06-01", "9-point", ">40"),
                                   ("2009-06-01", "5-point", "18-20")):
            d = build(AT_MEAN, birth=birth, form=form)
            fired, _, blocked = run(d)
            self.assertIn(RID, fired, (birth, form))
            age = d["modules"]["soir"]["extra"]["norm_source"]["age"]  # provenance of the take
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


class TheTakeIsTheSource(unittest.TestCase):
    """docs/audit/data-chain/review.md 6: the norm position is computed once, at the SOI-R take, stored as the
    take's soir.norm.* keys (docs/VISION.md, fifteenth statement), and the insight reads those keys through
    the gather; it never recomputes the row, the age or z from the profile as it stands at read time."""

    def test_the_gather_carries_the_norm_as_keys(self):
        d = build(AT_MEAN)
        snap = profile.Snapshot(d)
        stored = {k: v for k, v in d["modules"]["soir"]["values"].items() if k.startswith("soir.norm.")}
        self.assertTrue(stored)
        removed = {"soir.norm.z.global", "soir.norm.mean.global"}  # nothing reads them: dropped on opening (group 3)
        self.assertTrue(removed <= set(stored))
        self.assertFalse(removed & set(snap.values))
        stored = {k: v for k, v in stored.items() if k not in removed}
        self.assertEqual({k: snap.values[k] for k in stored}, stored)
        self.assertNotIn("norm", snap.measure["soir"])  # nothing of extra passes the gather

    def test_a_take_that_stores_pointers_and_no_norm_gives_the_same_insight(self):
        """T8 of docs/OPEN-ITEMS.md: a new take keeps the observation each About you answer was given in
        (about_you_from) and none of the norm keys; the gather works the position out on opening and the insight
        reads it as before."""
        old = build(AT_MEAN)
        new = build(AT_MEAN)
        take = new["modules"]["soir"]
        take["values"] = {k: v for k, v in take["values"].items() if not k.startswith("soir.norm.")}
        new["modules"]["subject"]["observation"] = {"observation_id": "subject-1"}
        take["observation"].update(readings_version="1", observation_id="soir-1",
                                   about_you_from={k: "subject-1" for k in new["modules"]["subject"]["values"]})
        snap = profile.Snapshot(new)
        stored = {k: v for k, v in old["modules"]["soir"]["values"].items() if k.startswith("soir.norm.")
                  and k not in ("soir.norm.z.global", "soir.norm.mean.global")}
        self.assertEqual({k: snap.values[k] for k in stored}, stored)
        a, b = run(old)[0][RID], run(new)[0][RID]
        self.assertEqual((a["text"], a["strength"]), (b["text"], b["strength"]))

    def test_a_take_stored_with_extra_norm_is_read_forward(self):
        """A take written before the norm was a key holds it in extra.norm; it still gathers and fires."""
        new, old = run(build(AT_MEAN))[0], run(build(AT_MEAN, legacy_extra=True))[0]
        self.assertIn(RID, old)
        self.assertEqual(old[RID]["text"], new[RID]["text"])

    def test_identity_saved_after_the_take_does_not_change_the_insight(self):
        # SOI-R taken before "About you": the take read the pooled row. Gender identity saved later.
        d = build(AT_MEAN, subject={"subject.gender_identity": "man"},
                  at_take={"subject.birth.date": "2000-06-01"})
        self.assertEqual(d["modules"]["soir"]["values"]["soir.norm.sex"], "pooled")
        fired, _, _ = run(d)
        self.assertIn("men and women together", fired[RID]["text"])
        self.assertNotIn("people of your sex", fired[RID]["text"])
        stored = d["modules"]["soir"]["values"]["soir.norm.z.behavior"]
        self.assertEqual(ctx(d).f_soir_norm_z("soir.behavior"), stored)

    def test_birth_date_edited_after_the_take_does_not_change_the_group(self):
        # The take read 2000-12-01 (25 at the take: 21-25); the profile now says 1990 (36).
        d = build(AT_MEAN, birth="1990-06-01",
                  at_take={"subject.gender_identity": "man", "subject.birth.date": "2000-12-01"})
        self.assertEqual(ctx(d)._soir_norm()["row"]["group"], "21-25")
        self.assertAlmostEqual(ctx(d).f_soir_norm_z("soir.behavior"),
                               norms.z(3.27, "average", "9-point", "male", 25, "soir.behavior"), places=4)

    def test_birth_date_given_after_the_take_waits_for_the_next_take(self):
        d = build(AT_MEAN, at_take={"subject.gender_identity": "man"})
        self.assertNotIn("extra", d["modules"]["soir"])
        _, skipped, _ = run(d)
        self.assertEqual(skipped[RID]["missing"], ["soir.norm.z.*"])
        self.assertEqual(skipped[RID]["unlocked_by"], [engine.exam_for("soir.")])

    def test_engine_does_not_import_the_norm_tables(self):
        import inspect
        src = inspect.getsource(engine.Context)
        self.assertNotIn("norms.z(", src)
        self.assertNotIn("norms.row_sex(", src)
        self.assertNotIn(".year - ", src)


if __name__ == "__main__":
    unittest.main()
