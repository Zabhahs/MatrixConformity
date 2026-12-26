import copy
import unittest
from unittest import mock

from consistency import check, config
from consistency.tests.helpers import ITEMS, NOW, group, registry


def run(responses, decisions=None, overlaps=None, items=None):
    return check.run(registry(decisions, overlaps, items), responses, NOW)


def comp(res, gid):
    return next(c for c in res["values"]["consistency.comparisons"] if c["id"] == gid)


def plain(gid):
    """The group without its ask_once spec (plain derivation through the common footing)."""
    g = group(gid)
    g.pop("ask_once", None)
    return g


def asked(res):
    return {(a["exam"], a["item"]): a["answer"] for a in res["values"]["consistency.asked_once"]}


class Thresholds(unittest.TestCase):
    def test_near_identical_two_steps_flagged_one_step_not(self):
        g = [group("qcae14-18")]  # near-identical, both QCAE 4-point
        self.assertTrue(comp(run({"qcae": {"14": 4, "18": 2}}, overlaps=g), "qcae14-18")["flagged"])
        self.assertFalse(comp(run({"qcae": {"14": 4, "18": 3}}, overlaps=g), "qcae14-18")["flagged"])

    def test_same_construct_needs_more(self):
        g = [group("qcae30-31")]  # same construct, threshold 0.67
        self.assertFalse(comp(run({"qcae": {"30": 4, "31": 2}}, overlaps=g), "qcae30-31")["flagged"])
        self.assertTrue(comp(run({"qcae": {"30": 4, "31": 1}}, overlaps=g), "qcae30-31")["flagged"])

    def test_threshold_is_tunable(self):
        g = [group("qcae14-18")]
        with mock.patch.dict(config.THRESHOLDS, {"near-identical": 0.3}):
            self.assertTrue(comp(run({"qcae": {"14": 4, "18": 3}}, overlaps=g), "qcae14-18")["flagged"])

    def test_cross_scale_magnitude(self):
        res = run({"qcae": {"7": 3}, "raadsr": {"68": "never"}}, overlaps=[group("qcae7-raadsr68")])
        c = comp(res, "qcae7-raadsr68")
        self.assertAlmostEqual(c["magnitude"], 2 / 3, places=4)
        self.assertTrue(c["flagged"])
        res = run({"qcae": {"7": 2}, "raadsr": {"68": "never"}}, overlaps=[group("qcae7-raadsr68")])
        self.assertFalse(comp(res, "qcae7-raadsr68")["flagged"])

    def test_raadsr_time_frame_footing(self):
        # "only when younger than 16" is not true now: agrees with a present-tense "disagree"
        res = run({"qcae": {"19": 1}, "raadsr": {"6": "only_young"}}, overlaps=[group("qcae19-raadsr6")])
        self.assertEqual(comp(res, "qcae19-raadsr6")["magnitude"], 0.0)


class Prompts(unittest.TestCase):
    def test_prompt_shows_both_items_and_answers(self):
        res = run({"qcae": {"8": 4}, "raadsr": {"44": "only_now"}}, overlaps=[group("qcae8-raadsr44")])
        d = res["values"]["consistency.divergences"][0]
        t = d["prompt"]["text"]
        self.assertIn("I can easily tell if someone else is interested or bored with what I am saying.", t)
        self.assertIn("I cannot tell if someone is interested or bored with what I am saying.", t)
        self.assertIn("You answered: Strongly agree", t)
        self.assertIn("You answered: True only now", t)
        self.assertIn("worded in opposite directions", t)
        self.assertTrue(t.rstrip().endswith("fit together for you?"))
        self.assertTrue(d["prompt"]["ready"])
        self.assertEqual(d["prompt"]["input"], "short_text")

    def test_pasq_prompt_and_time_note(self):
        res = run({"pasq": {"13": "a"}, "raadsr": {"23": "only_young"}}, overlaps=[group("pasq13-raadsr23")])
        self.assertEqual(res["values"]["consistency.count"], 0)  # growing up vs before 16: consistent
        # nervous growing up, and "easy only now" (not before 16): consistent on the childhood footing
        res = run({"pasq": {"13": "b"}, "raadsr": {"23": "only_now"}}, overlaps=[group("pasq13-raadsr23")])
        self.assertEqual(res["values"]["consistency.count"], 0)
        self.assertEqual(comp(res, "pasq13-raadsr23")["items"][1]["footing"], "young")
        res = run({"pasq": {"13": "b"}, "raadsr": {"23": "now_and_young"}}, overlaps=[group("pasq13-raadsr23")])
        t = res["values"]["consistency.divergences"][0]["prompt"]["text"]
        self.assertIn("(b) felt nervous, when I was with people I didn't know very well.", t)
        self.assertIn("The first is about school years / growing up; the second is about now and before age 16.", t)

    def test_raadsr_pairs_compare_now_and_childhood(self):
        g = [group("raadsr30-63")]
        res = run({"raadsr": {"30": "only_young", "63": "only_young"}}, overlaps=g)
        self.assertEqual(comp(res, "raadsr30-63")["magnitude"], 0.0)
        res = run({"raadsr": {"30": "only_young", "63": "only_now"}}, overlaps=g)
        self.assertEqual(comp(res, "raadsr30-63")["magnitude"], 1.0)

    def test_prompt_not_ready_when_text_missing(self):
        items = copy.deepcopy(ITEMS)
        for it in items["items"]:
            if it["exam"] == "qcae" and it["item"] == "7":
                it["text"] = None
        res = run({"qcae": {"7": 4}, "raadsr": {"68": "never"}}, overlaps=[group("qcae7-raadsr68")], items=items)
        d = res["values"]["consistency.divergences"][0]
        self.assertEqual(d["level"], "construct")
        self.assertFalse(d["prompt"]["ready"])
        self.assertIn("wording not in the repository", d["prompt"]["text"])

    def test_scale_level_prompt(self):
        qcae = {str(i): 4 for i in range(1, 20)}
        qcae["17"] = 1
        sr = group("qcae_cognitive-raadsr_social_relatedness")
        raadsr = {}
        for i in sr["members"][1]["items"]:
            normative = int(i) in (1, 6, 11, 18, 23, 26, 33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77)
            raadsr[i] = "never" if normative else "now_and_young"  # maximum Social Relatedness
        res = run({"qcae": qcae, "raadsr": raadsr}, overlaps=[sr])
        d = res["values"]["consistency.divergences"][0]
        self.assertEqual(d["magnitude"], 1.0)
        self.assertEqual(d["level"], "scale")
        self.assertIn("100%", d["prompt"]["text"])

    def test_scale_side_needs_enough_items(self):
        res = run({"qcae": {"1": 4}, "raadsr": {"1": "never"}},
                  overlaps=[group("qcae_cognitive-raadsr_social_relatedness")])
        self.assertIn("items answered", res["extra"]["skipped"][0]["skipped"])


class FieldComparisons(unittest.TestCase):
    def test_gender_fields(self):
        g = [group("raadsr_cover_gender-anima_gender_identity")]
        r = run({"raadsr": {"cover.gender": "Female"}, "anima_animus": {"gender_identity": "woman"}}, overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 0)
        r = run({"raadsr": {"cover.gender": "male"}, "anima_animus": {"gender_identity": "woman"}}, overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 1)

    def test_age_vs_birth_date(self):
        g = [group("raadsr_cover_age-jyotish_birth_date")]
        base = {"jyotish": {"birth_date": "1990-06-15"}}
        r = run(dict(base, raadsr={"cover.age": 36, "cover.date": "2026-12-02"}), overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 0)
        r = run(dict(base, raadsr={"cover.age": 36, "cover.date": "2026-06-14"}), overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 1)

    def test_dropped_group_is_not_compared(self):
        g = [group("anima_orientation-soir_desire")]
        self.assertEqual(g[0]["status"], "dropped")
        r = run({"anima_animus": {"orientation": "asexual"}, "soir": {"7": 9, "8": 9, "9": 9}}, overlaps=g)
        self.assertEqual(r["values"]["consistency.compared"], 0)
        self.assertEqual(r["extra"]["skipped"], [])  # not counted against confidence either
        with self.assertRaises(ValueError):
            registry(decisions={"anima_orientation-soir_desire": "ask_once"})

    def test_orientation_only_compared_when_asexual(self):
        g = [dict(group("anima_orientation-soir_desire"), status="proposed")]  # comparator as built
        soir = {"7": 9, "8": 9, "9": 9}
        r = run({"anima_animus": {"orientation": "heterosexual"}, "soir": soir}, overlaps=g)
        self.assertEqual(r["values"]["consistency.compared"], 0)
        r = run({"anima_animus": {"orientation": "asexual"}, "soir": soir}, overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 1)
        r = run({"anima_animus": {"orientation": "asexual"}, "soir": {"7": 1, "8": 2, "9": 1}}, overlaps=g)
        self.assertEqual(r["values"]["consistency.count"], 0)


class AskOnce(unittest.TestCase):
    def test_derives_missing_answer(self):
        res = run({"qcae": {"19": 4}}, decisions={"qcae19-raadsr6": "ask_once"}, overlaps=[plain("qcae19-raadsr6")])
        a = res["values"]["consistency.asked_once"]
        self.assertEqual(len(a), 1)
        self.assertEqual((a[0]["exam"], a[0]["item"], a[0]["answer"]), ("raadsr", "6", "only_now"))
        self.assertEqual(res["extra"]["filled_responses"]["raadsr"]["6"]["derived"], True)
        res = run({"qcae": {"19": 2}}, decisions={"qcae19-raadsr6": "ask_once"}, overlaps=[plain("qcae19-raadsr6")])
        self.assertEqual(res["values"]["consistency.asked_once"][0]["answer"], "never")

    def test_flip_in_derivation(self):
        res = run({"qcae": {"8": 4}}, decisions={"qcae8-raadsr44": "ask_once"}, overlaps=[plain("qcae8-raadsr44")])
        self.assertEqual(res["values"]["consistency.asked_once"][0]["answer"], "never")

    def test_canonical_absent_uses_other_member(self):
        res = run({"raadsr": {"6": "never"}}, decisions={"qcae19-raadsr6": "ask_once"},
                  overlaps=[group("qcae19-raadsr6")])
        a = res["values"]["consistency.asked_once"][0]
        self.assertEqual((a["exam"], a["item"], a["answer"]), ("qcae", "19", 1))

    def test_derived_answers_are_not_compared(self):
        gs = [group("qcae19-raadsr6"), group("raadsr6-15")]
        res = run({"qcae": {"19": 4}, "raadsr": {"15": "only_now"}}, decisions={"qcae19-raadsr6": "ask_once"},
                  overlaps=gs)
        self.assertEqual(res["values"]["consistency.compared"], 0)
        self.assertEqual(res["values"]["consistency.count"], 0)

    def test_both_answered_still_compared(self):
        res = run({"qcae": {"19": 4}, "raadsr": {"6": "never"}}, decisions={"qcae19-raadsr6": "ask_once"},
                  overlaps=[group("qcae19-raadsr6")])
        self.assertEqual(res["values"]["consistency.asked_once"], [])
        self.assertEqual(res["values"]["consistency.count"], 1)

    def test_pasq_and_field_derivation(self):
        res = run({"raadsr": {"76": "only_now"}, "anima_animus": {"gender_identity": "woman"},
                   "jyotish": {"birth_date": {"answer": "1990-06-15", "at": "2026-12-01T00:00:00Z"}}},
                  decisions={"pasq34-raadsr76": "ask_once", "raadsr_cover_gender-anima_gender_identity": "ask_once",
                             "raadsr_cover_age-jyotish_birth_date": "ask_once"},
                  overlaps=[group("pasq34-raadsr76"), group("raadsr_cover_gender-anima_gender_identity"),
                            group("raadsr_cover_age-jyotish_birth_date")])
        got = {(a["exam"], a["item"]): a["answer"] for a in res["values"]["consistency.asked_once"]}
        self.assertEqual(got, {("pasq", "34"): "b", ("raadsr", "cover.gender"): "woman", ("raadsr", "cover.age"): 36})


class RaadsrFromRaadsr(unittest.TestCase):
    """ask_once between two RAADS-R items carries the four-option answer as given."""
    ALL = ("now_and_young", "only_now", "only_young", "never")

    def test_same_direction_copies_the_option(self):
        g = [group("raadsr33-62")]
        for opt in self.ALL:
            res = run({"raadsr": {"33": opt}}, decisions={"raadsr33-62": "ask_once"}, overlaps=g)
            self.assertEqual(asked(res), {("raadsr", "62"): opt}, opt)

    def test_reversed_item_flips_endorsement_and_keeps_period(self):
        g = [group("raadsr62-49")]  # 49 is flipped against 62
        want = {"now_and_young": "never", "never": "now_and_young", "only_now": "only_young",
                "only_young": "only_now"}
        for opt, exp in want.items():
            res = run({"raadsr": {"62": opt}}, decisions={"raadsr62-49": "ask_once"}, overlaps=g)
            self.assertEqual(asked(res), {("raadsr", "49"): exp}, opt)

    def test_rule_text(self):
        reg = registry()
        self.assertEqual(reg.ask_once_effects(reg.by_id["raadsr33-62"])[0]["rule"],
                         "copy the four-option answer as given")
        self.assertIn("only_now <-> only_young", reg.ask_once_effects(reg.by_id["raadsr62-49"])[0]["rule"])


class SplitResponse(unittest.TestCase):
    """Part A is the QCAE rating; Part B "before 16" Yes/No; the RAADS-R option is rebuilt from both."""

    def derive(self, gid, rating, b16):
        ans = {"answer": rating} if b16 is None else {"answer": rating, "before_16": b16}
        item = group(gid)["members"][0]["item"]
        return run({"qcae": {item: ans}}, decisions={gid: "ask_once"}, overlaps=[group(gid)])

    def test_normative_item(self):
        want = {(4, "Yes"): "now_and_young", (3, "No"): "only_now", (2, "Yes"): "only_young",
                (1, "No"): "never"}
        for (a, b), exp in want.items():
            res = self.derive("qcae7-raadsr68", a, b)
            self.assertEqual(asked(res), {("raadsr", "68"): exp}, (a, b))

    def test_reversed_item(self):
        # RAADS-R 44 "I cannot tell ..." against the positive stem: both parts are reversed
        want = {(1, "No"): "now_and_young", (2, "Yes"): "only_now", (4, "No"): "only_young",
                (3, "Yes"): "never"}
        for (a, b), exp in want.items():
            res = self.derive("qcae8-raadsr44", a, b)
            self.assertEqual(asked(res), {("raadsr", "44"): exp}, (a, b))

    def test_part_b_recorded_and_required(self):
        res = self.derive("qcae19-raadsr6", 3, True)
        a = res["values"]["consistency.asked_once"][0]
        self.assertEqual(a["derived_from"], {"exam": "qcae", "item": "19", "answer": 3, "before_16": True})
        self.assertEqual(res["extra"]["filled_responses"]["qcae"]["19"]["before_16"], True)
        self.assertEqual(self.derive("qcae19-raadsr6", 3, None)["values"]["consistency.asked_once"], [])
        with self.assertRaises(ValueError):
            self.derive("qcae19-raadsr6", 3, "maybe")

    def test_qcae_rating_is_part_a_unchanged(self):
        res = self.derive("qcae7-raadsr68", 2, "Yes")
        self.assertEqual(res["extra"]["filled_responses"]["qcae"]["7"]["answer"], 2)

    def test_rule_and_effect_text(self):
        reg = registry()
        e = reg.ask_once_effects(reg.by_id["qcae8-raadsr44"])[0]
        self.assertIn("now = (A <= 2), young = (B = No)", e["rule"])
        self.assertTrue(any("all four options" in f for f in e["scoring_effect"]))

    def test_split_needs_a_rated_canonical(self):
        g = group("qcae7-raadsr68")
        g["canonical"] = 1
        with self.assertRaises(ValueError):
            registry(overlaps=[g])


class Observation(unittest.TestCase):
    def test_scores_and_severity(self):
        gs = [group("qcae14-18"), group("qcae30-31")]
        res = run({"qcae": {"14": 4, "18": 1, "30": 4, "31": 4}}, overlaps=gs)
        v = res["values"]
        # weights 1.0 (near-identical, d = 1) and 0.5 (same construct, d = 0)
        self.assertEqual(v["consistency.score.total"], round(1 - 1.0 / 1.5, 4))
        self.assertEqual(v["consistency.score.qcae"], v["consistency.score.total"])
        self.assertEqual(v["consistency.severity"], round(1.0 / 1.5, 4))
        self.assertEqual(v["consistency.count"], 1)
        self.assertEqual(v["consistency.compared"], 2)
        self.assertEqual(res["observation"]["instrument"], "consistency")
        self.assertEqual(res["observation"]["observed_at"], NOW)

    def test_divergence_record(self):
        res = run({"qcae": {"_at": "2026-01-01T00:00:00Z", "7": 4},
                   "raadsr": {"_at": "2026-06-01T00:00:00Z", "68": "never"}}, overlaps=[group("qcae7-raadsr68")])
        d = res["values"]["consistency.divergences"][0]
        for k in ("items", "magnitude", "prompt", "explanation", "explained_at", "detected_at"):
            self.assertIn(k, d)
        self.assertEqual([i["normalised"] for i in d["items"]], [1.0, 0.0])
        self.assertEqual(d["interval_days"], 151.0)
        self.assertTrue(d["long_interval"])
        self.assertIsNone(d["explanation"])

    def test_explanation_capture(self):
        res = run({"qcae": {"7": 4}, "raadsr": {"68": "never"}}, overlaps=[group("qcae7-raadsr68")])
        out = check.explain(res, "qcae7-raadsr68", "I read people well at work, not elsewhere.", "2026-12-06T00:00:00Z")
        d = out["values"]["consistency.divergences"][0]
        self.assertEqual(d["explanation"], "I read people well at work, not elsewhere.")
        self.assertEqual(d["explained_at"], "2026-12-06T00:00:00Z")
        self.assertEqual(out["values"]["consistency.unexplained"], 0)
        self.assertIsNone(res["values"]["consistency.divergences"][0]["explanation"])  # input not mutated
        with self.assertRaises(KeyError):
            check.explain(res, "no-such-id", "x")

    def test_no_comparisons(self):
        res = run({"qcae": {"1": 4}})
        self.assertIsNone(res["values"]["consistency.score.total"])
        self.assertEqual(res["values"]["consistency.severity"], 0.0)


if __name__ == "__main__":
    unittest.main()


class ProfileAnswers(unittest.TestCase):
    """Answers given once in the profile (marked "profile") derive, but do not make their exam present."""

    def test_profile_answers_are_not_counted(self):
        base = {"qcae": {str(n): 3 for n in range(1, 32)}}
        plain_res = check.run(registry(), base, NOW)
        withp = copy.deepcopy(base)
        withp["anima_animus"] = {"gender_identity": {"answer": "woman", "profile": True}}
        withp["jyotish"] = {"birth_date": {"answer": "1995-03-01", "profile": True}}
        res = check.run(registry(), withp, NOW)
        for k in ("confidence", "items_answered", "items_total"):
            self.assertEqual(res["observation"][k], plain_res["observation"][k], k)
        self.assertEqual(len(res["extra"]["skipped"]), len(plain_res["extra"]["skipped"]))
        self.assertTrue(res["extra"]["filled_responses"]["jyotish"]["birth_date"]["profile"])

    def test_profile_answers_still_derive(self):
        res = check.run(registry(), {"raadsr": {"1": "never"},
                                     "anima_animus": {"gender_identity": {"answer": "woman", "profile": True}},
                                     "jyotish": {"birth_date": {"answer": "1995-03-01", "profile": True}}}, NOW)
        got = asked(res)
        self.assertIn(("raadsr", "cover.gender"), got)
        self.assertIn(("raadsr", "cover.age"), got)


class Combine(unittest.TestCase):
    """The subject's consistency from several sessions' checks (data-chain review 2): a later session
    supersedes only what it compared; an explanation stays with its session's divergence."""

    def test_a_later_session_supersedes_only_what_it_compared(self):
        g = [group("qcae14-18"), group("qcae30-31")]
        a = check.run(registry(overlaps=g), {"qcae": {"14": 4, "18": 1, "30": 3, "31": 3}}, NOW)
        b = check.run(registry(overlaps=g), {"qcae": {"30": 4, "31": 1}}, "2026-12-06T00:00:00+00:00")
        a = check.explain(a, "qcae14-18", "It depends on the day.")
        c = check.combine([a, b])
        self.assertEqual({x["id"] for x in c["values"]["consistency.comparisons"]}, {"qcae14-18", "qcae30-31"})
        self.assertNotIn("comparisons", c["extra"])
        divs = {d["id"]: d for d in c["values"]["consistency.divergences"]}
        self.assertEqual(set(divs), {"qcae14-18", "qcae30-31"})  # a's divergence is not hidden by b
        self.assertEqual(divs["qcae14-18"]["explanation"], "It depends on the day.")
        self.assertEqual(c["values"]["consistency.unexplained"], 1)
        self.assertEqual(c["observation"], b["observation"])
        self.assertEqual(c["values"]["consistency.compared"], 2)
        whole = check.scores([comp(a, "qcae14-18"), comp(b, "qcae30-31")], None)
        self.assertEqual(c["values"]["consistency.score.qcae"], whole["consistency.score.qcae"])
        # a later check that compares the same overlap again and agrees removes the divergence
        d = check.run(registry(overlaps=g), {"qcae": {"14": 3, "18": 3}}, "2026-12-07T00:00:00+00:00")
        e = check.combine([a, b, d])
        self.assertEqual({x["id"] for x in e["values"]["consistency.divergences"]}, {"qcae30-31"})

    def test_a_check_stored_before_comparisons_were_a_key_still_combines(self):
        """Read-forward: an older result holds its comparisons in extra (docs/VISION.md, fifteenth statement)."""
        g = [group("qcae14-18")]
        a = check.run(registry(overlaps=g), {"qcae": {"14": 4, "18": 1}}, NOW)
        old = dict(a, values={k: v for k, v in a["values"].items() if k != "consistency.comparisons"},
                   extra=dict(a["extra"], comparisons=a["values"]["consistency.comparisons"]))
        c = check.combine([old])
        self.assertEqual([x["id"] for x in c["values"]["consistency.comparisons"]], ["qcae14-18"])
        self.assertEqual(c["values"]["consistency.count"], a["values"]["consistency.count"])

    def test_one_session_combines_to_itself(self):
        a = run({"qcae": {"14": 4, "18": 1}}, overlaps=[group("qcae14-18")])
        c = check.combine([a])
        for k in ("consistency.score.qcae", "consistency.score.total", "consistency.severity", "consistency.count"):
            self.assertEqual(c["values"][k], a["values"][k], k)
