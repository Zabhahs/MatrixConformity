"""pasqbs / pasqc scoring (modules/pas/supplement.py). Run from modules/:
python3 -m unittest discover -s pas/tests -t ."""
import unittest

from pas import observe, supplement

AT = "2026-12-10T00:00:00Z"
WAIS = {"DS": 11, "A": 15, "I": 15, "BD": 11, "S": 16, "C": 17, "PA": 15, "PC": 12, "OA": 9, "DSy": 13}


def qc(vals):
    return {"pasqc.%d" % (i + 1): v for i, v in enumerate(vals)}


class Pasqc(unittest.TestCase):
    def test_bands_and_reverse_items(self):
        r = supplement.score_pasqc(qc([5, 5, 5, 1, 1, 1, 1, 5, 3, 3, 3, 3, 1, 1, 5]))
        self.assertEqual(r["modification"]["ei"]["symbol"], "c+")   # M = 1
        self.assertEqual(r["modification"]["rf"]["symbol"], "u+")   # M = 0
        self.assertEqual(r["modification"]["au"]["symbol"], "o")    # M = 0.5 exactly
        self.assertEqual(r["contact_stability"]["value"], 1.0)      # holds under stress

    def test_band_edges(self):
        # E-I items 1-3 then reverse 4: means 2 -> M .25 (u), 3.25 -> M .5625 (c)
        self.assertEqual(supplement.score_pasqc(qc([2, 2, 2, 4]))["modification"]["ei"]["symbol"], "u")
        self.assertEqual(supplement.score_pasqc(qc([4, 3, 3, 3]))["modification"]["ei"]["symbol"], "c")
        self.assertEqual(supplement.score_pasqc(qc([4, 4, 4, 2]))["modification"]["ei"]["symbol"], "c+")

    def test_missing_items(self):
        r = supplement.score_pasqc({"pasqc.1": 5, "pasqc.2": 5, "pasqc.13": 5})
        self.assertNotIn("ei", r["modification"])
        self.assertIn("ei", r["skipped"])
        self.assertIsNone(r["contact_stability"])
        r = supplement.score_pasqc({"1": 5, "2": 5, "3": "4"})
        self.assertEqual(r["modification"]["ei"]["answered"], 3)

    def test_bad_answers(self):
        with self.assertRaises(ValueError):
            supplement.score_pasqc({"pasqc.1": 6})
        with self.assertRaises(ValueError):
            supplement.score_pasqc({"pasqc.99": 3})


class Pasqbs(unittest.TestCase):
    ANS = {"pasqbs.%d" % i: v for i, v in zip(range(1, 13), [1, 2, 5, 4, 5, 5, 1, 1, 3, 3, 3, 3])}

    def test_states(self):
        r = supplement.score_pasqbs(self.ANS, {"ei": "E", "rf": "F+", "au": "U"}, {"ei": "c", "rf": "c+", "au": "o"})
        self.assertEqual(r["state"]["ei"]["state"], "repressed")
        self.assertEqual(r["state"]["rf"]["state"], "suppressed")
        self.assertEqual(r["state"]["au"]["state"], "suppressed")  # awareness 0.5 is not below 0.5

    def test_uncompensated_is_none_and_needs(self):
        r = supplement.score_pasqbs(self.ANS, {"ei": "E", "rf": "X"}, {"ei": "u+"})
        self.assertEqual(r["state"]["ei"]["state"], "none")
        self.assertIn("rf", r["skipped"])          # no pole
        self.assertIn("au", r["skipped"])          # no pole
        r = supplement.score_pasqbs(self.ANS, {"ei": "I"}, {})
        self.assertIn("ei", r["unplaced"])         # no compensation reading


class Apply(unittest.TestCase):
    def test_supplement_only_entry_and_key_observations(self):
        e = observe.score({"kind": "pasq", "observed_at": AT, "pasqc": {"answers": qc([5] * 3 + [1] + [3] * 11)}})
        self.assertEqual(e["values"]["pas.ei.modification"], "c+")
        self.assertEqual(e["values"]["pas.formula"], "(??c+??o??o)")
        km = e["key_meta"]["pas.ei.modification"]
        self.assertEqual((km["derived_from"], km["block"]), ("PASQ", "pasqc"))
        self.assertLess(km["confidence"], 0.8)
        keys = {k for k, _, _ in supplement.key_observations(e)}
        self.assertEqual(keys, set(e["values"]))

    def test_wechsler_take_keeps_modification(self):
        e = observe.score({"kind": "wechsler", "test_form": "WAIS", "scores": WAIS, "observed_at": AT,
                           "pasqc": {"answers": qc([1] * 15)}})
        self.assertEqual(e["values"]["pas.ei.modification"], "c")
        self.assertEqual(e["values"]["pas.formula"], "15.1(EccF+ucAcc+)")
        self.assertIn("ei", e["extra"]["supplement"]["pasqc"]["held_back"])
        self.assertIn("pas.contact_stability", e["values"])

    def test_prior_supplies_pole_compensation_and_formula(self):
        prior = {"observation": {"instrument": "PASQ"},
                 "values": {"pas.ei.primitive": "I", "pas.ei.compensation": "c", "pas.rf.primitive": "R",
                            "pas.formula": "(Ic?R??????)"}}
        e = observe.score({"kind": "pasq", "observed_at": AT, "prior": prior,
                           "pasqbs": {"answers": Pasqbs.ANS},
                           "pasqc": {"answers": qc([4, 4, 4, 2, 2, 2, 2, 4, 3, 3, 3, 3, 3, 3, 3])}})
        v = e["values"]
        self.assertEqual(v["pas.ei.compensation_state"], "repressed")
        self.assertNotIn("pas.rf.compensation_state", v)   # no R-F compensation reading
        self.assertEqual(v["pas.formula"], "(Icc+R?u??o)")
        self.assertNotIn("pas.ei.primitive", v)             # prior values are not re-emitted

    def test_later_pasq_take_carries_pasqc_modification_in_formula(self):
        prior = {"observation": {"instrument": "PASQ"},
                 "values": {"pas.ei.modification": "c", "pas.formula": "(??c??????)"},
                 "key_meta": {"pas.ei.modification": {"block": "pasqc"}}}
        e = observe.score({"kind": "pasq", "observed_at": AT, "prior": prior,
                           "primitive": {"answers": "A" * 70}})
        self.assertRegex(e["values"]["pas.formula"], r"^\([EIX]\+?\?c")


if __name__ == "__main__":
    unittest.main()
