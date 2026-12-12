import unittest

from consistency import scales
from consistency.check import Checker, load_responses
from consistency.tests.helpers import NOW, registry

S = scales.SCALES


class Normalisation(unittest.TestCase):
    def test_qcae(self):
        self.assertEqual([S["qcae4"].norm(x) for x in (1, 2, 3, 4)], [0.0, 1 / 3, 2 / 3, 1.0])
        self.assertEqual(S["qcae4"].norm("Slightly agree"), 2 / 3)
        with self.assertRaises(ValueError):
            S["qcae4"].norm(5)

    def test_raadsr_footings(self):
        r = S["raadsr4"]
        self.assertEqual([r.norm(o) for o in r.options], [1.0, 1.0, 0.0, 0.0])
        self.assertEqual([r.norm(o, "lifetime") for o in r.options], [1.0, 1.0, 1.0, 0.0])
        self.assertEqual([r.norm(o, "young") for o in r.options], [1.0, 0.0, 1.0, 0.0])
        self.assertEqual([r.norm(o, "scored") for o in r.options], [1.0, 2 / 3, 1 / 3, 0.0])
        self.assertEqual(r.norm("True only now"), 1.0)
        self.assertEqual(r.norm(3), 0.0)  # option index 3 = never

    def test_soir(self):
        c = S["soir_count9"]
        self.assertEqual(c.norm("0"), 0.0)
        self.assertEqual(c.norm("20 or more"), 1.0)
        self.assertEqual(c.norm({"count": 6}), 5 / 8)
        self.assertEqual(c.norm(6), 5 / 8)  # a code 1-9
        self.assertEqual(S["agree9"].norm(5), 0.5)
        self.assertEqual(S["freq9"].norm(9), 1.0)
        self.assertEqual(S["soir_count5"].norm({"count": 3}), 0.5)

    def test_soir_5_point_form(self):
        reg = registry()
        ans, meta = load_responses({"soir": {"_meta": {"form": "5-point"}, "4": 5}})
        ck = Checker(reg, ans, meta, NOW)
        self.assertEqual(ck.scale("soir", "4").id, "agree5")
        self.assertEqual(ck.item_norm({"exam": "soir"}, "4"), 1.0)

    def test_forced_choice_and_pole(self):
        reg = registry()
        ans, meta = load_responses({"pasq": {"34": "b"}})
        ck = Checker(reg, ans, meta, NOW)
        self.assertEqual(ck.item_norm({"exam": "pasq", "pole": "b"}, "34"), 1.0)
        self.assertEqual(ck.item_norm({"exam": "pasq", "pole": "a"}, "34"), 0.0)
        with self.assertRaises(ValueError):
            S["pasq_ab"].norm("c")

    def test_presentation_and_unknown(self):
        self.assertEqual(S["presentation7"].norm(4), 0.5)
        self.assertIsNone(S["presentation7"].norm("unknown"))

    def test_unanchored_scales_refuse(self):
        from consistency.scales import Unanchored
        with self.assertRaises(ValueError):
            Unanchored("x11", 11, "not given").norm(3)

    def test_aacs_scale(self):
        self.assertEqual(S["aacs11"].norm(0), 0.0)
        self.assertEqual(S["aacs11"].norm(5), 0.5)
        self.assertEqual(S["aacs11"].norm("extremely feminine"), 1.0)
        with self.assertRaises(ValueError):
            S["aacs11"].norm(11)


class Inverse(unittest.TestCase):
    def test_likert_round_trip(self):
        for x in (1, 2, 3, 4):
            self.assertEqual(S["qcae4"].from_norm(S["qcae4"].norm(x)), x)
        for x in range(1, 10):
            self.assertEqual(S["agree9"].from_norm(S["agree9"].norm(x)), x)

    def test_raadsr_inverse(self):
        r = S["raadsr4"]
        self.assertEqual(r.from_norm(1.0), "only_now")
        self.assertEqual(r.from_norm(0.5), "only_now")
        self.assertEqual(r.from_norm(0.49), "never")
        self.assertEqual(r.from_norm(2 / 3, "scored"), "only_now")


class DirectionFlips(unittest.TestCase):
    def test_flip_applied_to_member(self):
        reg = registry()
        ans, meta = load_responses({"qcae": {"8": 4}, "raadsr": {"44": "never"}})
        ck = Checker(reg, ans, meta, NOW)
        o = reg.by_id["qcae8-raadsr44"]
        v1, _, _ = ck.member_value(o["members"][0])
        v2, _, _ = ck.member_value(o["members"][1])
        self.assertEqual((v1, v2), (1.0, 1.0))  # "can tell" + "cannot tell: never true" agree
        self.assertEqual(ck.compare(o)["magnitude"], 0.0)

    def test_keyed_scale_side_reverses_items(self):
        reg = registry()
        qcae = {str(i): 4 for i in range(1, 20)}
        qcae["17"] = 1  # reverse-keyed: 1 scores as 4
        ans, meta = load_responses({"qcae": qcae})
        ck = Checker(reg, ans, meta, NOW)
        side = reg.by_id["qcae_cognitive-raadsr_social_relatedness"]["members"][0]
        self.assertEqual(ck.member_value(side)[0], 1.0)


if __name__ == "__main__":
    unittest.main()
