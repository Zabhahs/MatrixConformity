"""PAS readings that are keys of the take (docs/VISION.md, fifteenth and sixteenth statements): the direct
readings that were in extra, and the 0-1 readings Borderline's coordinate reads, computed here at Binah."""
import unittest

from pas import observe, signals, supplement


class Signals(unittest.TestCase):
    def test_readings_from_pas_values(self):
        v = {"pas.ei.primitive": "E+", "pas.rf.primitive": "R", "pas.au.primitive": "A",
             "pas.ei.modification": "u", "pas.rf.modification": "c", "pas.au.modification": "c+",
             "pas.ei.compensation": "c", "pas.rf.compensation": "u", "pas.au.compensation": "o",
             "pas.digit_symbol": "l+"}
        r = signals.readings(v)
        self.assertEqual(r["pas.episodic"], 1.0)
        # regression = mean(primitive strength x (1 - modification level)): (1 x 0.6667 + 0.5 x 0.3333 + 0.5 x 0) / 3
        self.assertAlmostEqual(r["pas.regression"], round((1.0 * (1 - 0.3333) + 0.5 * (1 - 0.6667) + 0) / 3, 4), places=4)
        self.assertAlmostEqual(r["pas.contact_instability"], round((0.3333 + 0.6667 + 1.0) / 3, 4), places=4)
        parts = [r["pas.contact_instability"], r["pas.repression"], r["pas.episodic"], r["pas.regression"]]
        self.assertAlmostEqual(r["pas.stress"], sum(parts) / 4, places=3)

    def test_contact_stability_wins_over_the_modification_levels(self):
        r = signals.readings({"pas.ei.modification": "u+", "pas.contact_stability": 0.75})
        self.assertEqual(r["pas.contact_instability"], 0.25)

    def test_no_input_no_reading(self):
        self.assertEqual(signals.readings({}), {})


class TakeKeys(unittest.TestCase):
    def test_pasq_shares_are_keys_with_their_part_observation(self):
        e = observe.score({"kind": "pasq", "observed_at": "2026-12-10T00:00:00Z",
                           "primitive": {"answers": "A,A,A,B,B,A,A,B,A,A,A,A,B,A,A,A,A,A,A,A"}}, None)
        shares = {k: v for k, v in e["values"].items() if k.endswith(".first_pole_share")}
        self.assertTrue(shares)
        for k in shares:
            self.assertEqual(e["key_meta"][k]["derived_from"], "PASQ")
        for c in e["extra"]["primitive"]["counts"].values():
            self.assertNotIn("share_first_pole", c)  # held once, as the key
            self.assertNotIn("pasf_strength", c)

    def test_supplement_scores_are_keys(self):
        ans = {"pasqc.%d" % i: 3 for i in range(1, 16)}
        e = supplement.apply(None, {"observed_at": "2026-12-10T00:00:00Z", "pasqc": {"answers": ans}})
        scores = {k for k in e["values"] if k.endswith(".modification_score")}
        self.assertTrue(scores)
        for m in e["extra"]["supplement"]["pasqc"]["modification"].values():
            self.assertNotIn("m", m)


if __name__ == "__main__":
    unittest.main()
