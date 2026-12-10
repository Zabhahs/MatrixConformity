import unittest

from soir import scoring
from soir.scoring import ScoringError, score

ALL5 = {str(i): 5 for i in range(1, 10)}


class ItemCoding(unittest.TestCase):
    def test_behavior_labels_9point(self):
        labels = ["0", "1", "2", "3", "4", "5-6", "7-9", "10-19", "20 or more"]
        for code, lab in enumerate(labels, 1):
            self.assertEqual(scoring.label_to_code(lab, "9-point"), code)
        self.assertEqual(scoring.label_to_code("5–6", "9-point"), 6)
        self.assertEqual(scoring.label_to_code("20+", "9-point"), 9)

    def test_behavior_labels_5point(self):
        for code, lab in enumerate(["0", "1", "2-3", "4-7", "8 or more"], 1):
            self.assertEqual(scoring.label_to_code(lab, "5-point"), code)
        with self.assertRaises(ScoringError):
            scoring.label_to_code("5-6", "5-point")

    def test_open_counts(self):
        nine = {0: 1, 1: 2, 4: 5, 5: 6, 6: 6, 7: 7, 9: 7, 10: 8, 19: 8, 20: 9, 300: 9}
        for n, c in nine.items():
            self.assertEqual(scoring.count_to_code(n, "9-point"), c, n)
        five = {0: 1, 1: 2, 2: 3, 3: 3, 4: 4, 7: 4, 8: 5, 50: 5}
        for n, c in five.items():
            self.assertEqual(scoring.count_to_code(n, "5-point"), c, n)
        with self.assertRaises(ScoringError):
            scoring.count_to_code(-1, "9-point")

    def test_item6_reversed(self):
        codes = scoring.code_responses({"6": 2}, "9-point")
        self.assertEqual(codes[6], 8)
        codes = scoring.code_responses({"soir.6": 2}, "5-point")
        self.assertEqual(codes[6], 4)

    def test_out_of_range(self):
        with self.assertRaises(ScoringError):
            score({"4": 6}, "average", "5-point")
        with self.assertRaises(ScoringError):
            score({"4": 0}, "average", "9-point")
        with self.assertRaises(ScoringError):
            score({"10": 1}, "average", "9-point")
        with self.assertRaises(ScoringError):
            score({"4": 2.5}, "average", "9-point")


class Aggregation(unittest.TestCase):
    R = {"1": 3, "2": 2, "3": 4, "4": 6, "5": 5, "6": 4, "7": 6, "8": 4, "9": 5}

    def test_average(self):
        v = score(self.R, "average", "9-point")["values"]
        self.assertEqual(v["soir.behavior"], 3.0)
        self.assertAlmostEqual(v["soir.attitude"], 17 / 3.0, places=4)  # 6 + 5 + (10 - 4)
        self.assertEqual(v["soir.desire"], 5.0)
        self.assertAlmostEqual(v["soir.global"], 41 / 9.0, places=4)
        self.assertEqual(v["soir.desire_behavior_gap"], -2.0)

    def test_sum(self):
        v = score(self.R, "sum", "9-point")["values"]
        self.assertEqual(v["soir.behavior"], 9.0)
        self.assertEqual(v["soir.attitude"], 17.0)
        self.assertEqual(v["soir.desire"], 15.0)
        self.assertEqual(v["soir.global"], 41.0)
        self.assertEqual(v["soir.desire_behavior_gap"], -6.0)

    def test_ranges(self):
        self.assertEqual(scoring.facet_range("soir.global", "sum", "9-point"), [9, 81])
        self.assertEqual(scoring.facet_range("soir.desire", "sum", "5-point"), [3, 15])
        self.assertEqual(scoring.facet_range("soir.desire", "average", "5-point"), [1, 5])
        self.assertEqual(scoring.gap_range("sum", "9-point"), [-24, 24])
        self.assertEqual(scoring.gap_range("average", "5-point"), [-4, 4])

    def test_extremes_hit_range_ends(self):
        for agg in scoring.AGGREGATIONS:
            for form in scoring.FORMS:
                top = scoring.TOP[form]
                low = dict({str(i): 1 for i in range(1, 10)}, **{"6": top})
                high = dict({str(i): top for i in range(1, 10)}, **{"6": 1})
                for key in scoring.FACETS:
                    lo, hi = scoring.facet_range(key, agg, form)
                    self.assertEqual(score(low, agg, form)["values"][key], lo)
                    self.assertEqual(score(high, agg, form)["values"][key], hi)

    def test_bad_config(self):
        with self.assertRaises(ScoringError):
            score(ALL5, "median", "9-point")
        with self.assertRaises(ScoringError):
            score(ALL5, "sum", "7-point")


class Missing(unittest.TestCase):
    def test_incomplete_facet_not_scored(self):
        r = dict(ALL5)
        r["8"] = None
        res = score(r, "average", "9-point")
        self.assertNotIn("soir.desire", res["values"])
        self.assertNotIn("soir.global", res["values"])
        self.assertNotIn("soir.desire_behavior_gap", res["values"])
        self.assertIn("soir.behavior", res["values"])
        self.assertEqual(res["missing"], [8])
        self.assertEqual(res["readings"], {})


class GapReadings(unittest.TestCase):
    def test_desire_above_behavior_is_sexual_avoidance(self):
        r = {"1": 1, "2": 1, "3": 1, "4": 5, "5": 5, "6": 5, "7": 9, "8": 9, "9": 9}
        res = score(r, "average", "9-point")
        self.assertEqual(res["values"]["soir.desire_behavior_gap"], -8.0)
        rd = res["readings"]
        self.assertEqual(rd["direction"], "desire_above_behavior")
        self.assertEqual(rd["sexual_avoidance"], 1.0)
        self.assertEqual(rd["behavior_above_desire"], 0.0)

    def test_behavior_above_desire(self):
        r = {"1": 5, "2": 5, "3": 5, "4": 3, "5": 3, "6": 3, "7": 1, "8": 1, "9": 1}
        rd = score(r, "sum", "5-point")["readings"]
        self.assertEqual(rd["direction"], "behavior_above_desire")
        self.assertEqual(rd["behavior_above_desire"], 1.0)
        self.assertEqual(rd["sexual_avoidance"], 0.0)

    def test_same_fraction_under_either_aggregation(self):
        r = {"1": 2, "2": 2, "3": 2, "4": 3, "5": 3, "6": 3, "7": 4, "8": 5, "9": 6}
        a = score(r, "average", "9-point")["readings"]["sexual_avoidance"]
        s = score(r, "sum", "9-point")["readings"]["sexual_avoidance"]
        self.assertAlmostEqual(a, s, places=3)

    def test_equal(self):
        self.assertEqual(score(ALL5, "average", "9-point")["readings"]["direction"], "equal")


if __name__ == "__main__":
    unittest.main()
