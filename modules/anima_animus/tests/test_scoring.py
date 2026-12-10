import unittest

from anima_animus import scoring
from anima_animus.scoring import OBS, TMF
from anima_animus.tests.helpers import cfg

BANK = scoring.ItemBank()


def obs(*answers):
    return [{"answers": dict(zip(OBS, a))} for a in answers]


class ItemBankShape(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(BANK.items), 68)
        for f in ("anima", "animus"):
            self.assertEqual([len(BANK.stage[f][k]) for k in range(1, 5)], [3, 3, 3, 3])
            self.assertEqual(len(BANK.face[f]["positive"]), 2)
            self.assertEqual(len(BANK.face[f]["negative"]), 2)
        self.assertEqual(sorted(len(v) for v in BANK.mode.values()), [3] * 8)
        self.assertEqual(len(BANK.self_items()), 62)


class Polarity(unittest.TestCase):
    def test_self_observer_gap(self):
        p = scoring.polarity(dict(zip(TMF, [4] * 6)), obs([1] * 6, [7] * 6, [4] * 6), cfg())
        self.assertAlmostEqual(p["self"], 0.5)
        self.assertAlmostEqual(p["observer"], 0.5)
        self.assertAlmostEqual(p["gap"], 0.0)
        p = scoring.polarity(dict(zip(TMF, [7] * 6)), obs([1] * 6), cfg())
        self.assertAlmostEqual(p["gap"], 1.0)

    def test_five_of_six(self):
        five = dict(zip(TMF[:5], [7] * 5))
        self.assertAlmostEqual(scoring.polarity(five, [], cfg())["self"], 1.0)
        four = dict(zip(TMF[:4], [7] * 4))
        p = scoring.polarity(four, obs([1] * 6), cfg())
        self.assertIsNone(p["self"])
        self.assertIsNone(p["gap"])
        self.assertAlmostEqual(p["observer"], 0.0)

    def test_observer_below_minimum_is_dropped(self):
        p = scoring.polarity({}, [{"answers": dict(zip(OBS[:4], [7] * 4))}] + obs([1] * 6), cfg())
        self.assertAlmostEqual(p["observer"], 0.0)
        self.assertEqual(len(p["observer_scores"]), 1)

    def test_masculine_high_sign(self):
        p = scoring.polarity(dict(zip(TMF, [7] * 6)), obs([5] * 6), cfg(polarity_feminine_high=False))
        self.assertAlmostEqual(p["self"], 0.0)
        self.assertAlmostEqual(p["observer"], 1 - 4 / 6.0)
        self.assertAlmostEqual(p["gap"], -(1 - 4 / 6.0))

    def test_eleven_point_scale(self):
        c = cfg(tmf_scale=11)
        p = scoring.polarity(dict(zip(TMF, [11] * 6)), [], c)
        self.assertAlmostEqual(p["self"], 1.0)
        self.assertEqual(scoring.clean_answers({"tmf_1": 11}, BANK, set(TMF), 11), {"tmf_1": 11})
        with self.assertRaises(scoring.ResponseError):
            scoring.clean_answers({"tmf_1": 8}, BANK, set(TMF), 7)


class Stages(unittest.TestCase):
    def answers(self, fig, per_stage, pos=4, neg=2):
        a = {}
        for k in range(1, 5):
            for iid in BANK.stage[fig][k]:
                a[iid] = per_stage[k - 1]
        for iid in BANK.face[fig]["positive"]:
            a[iid] = pos
        for iid in BANK.face[fig]["negative"]:
            a[iid] = neg
        return a

    def test_spread_sums_to_one(self):
        r = scoring.stage_spread(self.answers("anima", [2, 4, 3, 2]), BANK, "anima")
        self.assertAlmostEqual(sum(r["spread"].values()), 1.0)
        self.assertAlmostEqual(r["spread"][2], 0.75 / 1.75)
        self.assertEqual(r["raw_means"][2], 4)
        self.assertEqual(r["face"], "positive")
        self.assertAlmostEqual(r["face_score"], 2)

    def test_null_cases(self):
        r = scoring.stage_spread(self.answers("animus", [1, 1, 1, 1], pos=3, neg=3), BANK, "animus")
        self.assertIsNone(r["spread"])
        self.assertIsNone(r["face"])
        self.assertEqual(r["face_score"], 0)
        a = self.answers("anima", [3, 3, 3, 3], pos=1, neg=5)
        del a[BANK.stage["anima"][4][0]], a[BANK.stage["anima"][4][1]]
        r = scoring.stage_spread(a, BANK, "anima")
        self.assertIsNone(r["spread"])
        self.assertEqual(r["face"], "negative")

    def test_face_unanswered(self):
        r = scoring.stage_spread({}, BANK, "anima")
        self.assertIsNone(r["face"])
        self.assertIsNone(r["face_score"])


class TypeModes(unittest.TestCase):
    def answers(self, per_mode):
        return {iid: per_mode[m] for m in BANK.mode for iid in BANK.mode[m]}

    def test_ranking(self):
        t = scoring.type_modes(self.answers(dict(IS=3, ES=3, IN=4, EN=2, IT=5, ET=3, IF=1, EF=2)), BANK)
        self.assertEqual(t["scores"]["IT"], 1.0)
        self.assertEqual(t["ranks"], {"dominant": ["IT"], "auxiliary": ["IN"], "inferior": ["IF"]})

    def test_ties(self):
        t = scoring.type_modes(self.answers(dict(IS=3, ES=3, IN=5, EN=5, IT=4, ET=3, IF=1, EF=1)), BANK)
        self.assertEqual(t["ranks"]["dominant"], ["IN", "EN"])
        self.assertEqual(t["ranks"]["auxiliary"], ["IT"])
        self.assertEqual(t["ranks"]["inferior"], ["IF", "EF"])

    def test_two_of_three_and_incomplete_ranking(self):
        a = self.answers(dict(IS=3, ES=3, IN=4, EN=2, IT=5, ET=3, IF=1, EF=2))
        del a[BANK.mode["IF"][0]]
        self.assertIn("IF", scoring.type_modes(a, BANK)["scores"])
        del a[BANK.mode["IF"][1]]
        t = scoring.type_modes(a, BANK)
        self.assertNotIn("IF", t["scores"])
        self.assertIsNone(t["ranks"])


class Integration(unittest.TestCase):
    ROUTE = {"operative": "anima"}

    def stages(self, spread, F):
        return {"anima": {"spread": spread, "face_score": F}, "animus": {"spread": None, "face_score": None}}

    def test_components(self):
        st = self.stages({1: 0, 2: 0, 3: 0, 4: 1}, 4)
        r = scoring.integration(self.ROUTE, st, {"gap": 0.0}, {"attachment": 0.4}, cfg())
        self.assertEqual(r["components"], {"projection": 1.0, "stage": 1.0, "face": 1.0, "attachment": 0.4})
        self.assertAlmostEqual(r["value"], 3.4 / 4)
        self.assertEqual(r["status"], "proposed")

    def test_projection_saturates(self):
        r = scoring.integration(self.ROUTE, self.stages(None, None), {"gap": -0.8}, None, cfg())
        self.assertEqual(r["components"], {"projection": 0.0})
        self.assertEqual(r["value"], 0.0)

    def test_nothing_present(self):
        r = scoring.integration({"operative": "both"}, self.stages(None, None), {"gap": None}, {}, cfg())
        self.assertIsNone(r["value"])
        self.assertEqual(r["figures"], ["anima", "animus"])

    def test_anchor_range(self):
        with self.assertRaises(scoring.ResponseError):
            scoring.integration(self.ROUTE, self.stages(None, None), {}, {"ego_development": 2}, cfg())


if __name__ == "__main__":
    unittest.main()
