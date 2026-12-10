"""NL29 and the threshold charts against the PASF worked cases (docs/modules/pas.md)."""
import unittest

from pas import wechsler

KEYS = ["DS", "A", "I", "BD", "S", "C", "PA", "PC", "OA", "DSy"]
CASES = {
    # name: (form, scores, sum after step 4, rounded NL, published formula letters, chart reading)
    "case1": ("WAIS", [11, 15, 15, 11, 16, 17, 15, 12, 9, 13], 151, 15, "15(EccFucAcc)",
              "E c c F+ u c A c c+"),
    "case2": ("WAIS", [11, 3, 10, 7, 8, 9, 9, 9, 11, 9], 89, 9, "8.9(IucFccAuu)",
              "I+ u+ c F c c A u u+"),
    "case3": ("WAIS-R", [9, 9, 11, 14, 9, 12, 11, 12, 16, 9], 115, 12, "11.5(EucRucAuu)",
              "E u c R u c A u u+"),
}
DEVS = {
    "case1": [-4, 0, 0, -4, 1, 2, 0, -3, -6],
    "case2": [2, -6, 1, -2, -1, 0, 0, 0, 2],
    "case3": [-3, -3, -1, 2, -3, 0, -1, 0, 4],
}


def scores(vals):
    return dict(zip(KEYS, vals))


def reading(r):
    return " ".join(r["symbols"][d][l] for d in ("ei", "rf", "au")
                    for l in ("primitive", "compensation", "modification"))


class WorkedCases(unittest.TestCase):
    def test_nl29_sums_and_rounding(self):
        for name, (form, sc, total, nl, *_ ) in CASES.items():
            with self.subTest(name):
                n = wechsler.nl29(wechsler.normalise_scores(scores(sc)))
                self.assertEqual(n["sum"], total)
                self.assertEqual(n["rounded"], nl)

    def test_deviations(self):
        order = ["digit_span", "arithmetic", "information", "block_design", "similarities",
                 "comprehension", "picture_arrangement", "picture_completion", "object_assembly"]
        for name, (form, sc, *_ ) in CASES.items():
            with self.subTest(name):
                r = wechsler.read(scores(sc), form)
                self.assertEqual([r["deviations"][s] for s in order], DEVS[name])

    def test_chart_reading_and_published_letters(self):
        for name, (form, sc, _t, nl, published, chart_reading) in CASES.items():
            with self.subTest(name):
                r = wechsler.read(scores(sc), form)
                self.assertEqual(reading(r), chart_reading)
                letters = wechsler.formula(nl, r["symbols"], plus=False)
                self.assertEqual(letters.split("(")[1], published.split("(")[1])

    def test_chart_choice(self):
        self.assertEqual(wechsler.chart_for("WAIS"), wechsler.TABLE_2)
        self.assertEqual(wechsler.chart_for("Wechsler-Bellevue"), wechsler.TABLE_2)
        self.assertEqual(wechsler.chart_for("WB/G"), wechsler.TABLE_2)
        self.assertEqual(wechsler.chart_for("WAIS-R"), wechsler.TABLE_1)
        self.assertEqual(wechsler.chart_for("WAIS-R", norms="WAIS"), wechsler.TABLE_2)

    def test_case3_needs_half_up(self):
        # NL 11.5 rounded down would read Digit Span -2 as I; published E.
        r = wechsler.read(scores(CASES["case3"][1]), "WAIS-R")
        self.assertEqual(r["nl"]["unrounded"], 11.5)
        self.assertEqual(r["symbols"]["ei"]["primitive"], "E")


class Charts(unittest.TestCase):
    def test_table1_differs_only_in_s_i_c_oa(self):
        t1, t2 = wechsler.CHARTS[wechsler.TABLE_1], wechsler.CHARTS[wechsler.TABLE_2]
        diff = {k for k in t2 if t1[k] != t2[k]}
        self.assertEqual(diff, {"information", "similarities_R", "similarities_F",
                                "comprehension", "object_assembly"})
        for row in t2.values():
            self.assertEqual(len(row), 10)

    def test_open_ended_columns(self):
        t = wechsler.CHARTS[wechsler.TABLE_2]
        self.assertEqual(t["digit_span"][wechsler._col(-9)], "E+")
        self.assertEqual(t["digit_span"][wechsler._col(7)], "I+")

    def test_vocabulary_omitted(self):
        base = scores(CASES["case1"][1])
        a = wechsler.read(base, "WAIS")
        b = wechsler.read({**base, "V": 19}, "WAIS")
        self.assertEqual(a["nl"], b["nl"])
        self.assertTrue(b["vocabulary_omitted"])

    def test_note_c_and_d_row_choice(self):
        # Case 1: BD F+ -> Similarities F row (+1 reads u); case 3: BD R -> R row (-3 reads u).
        r = wechsler.read(scores(CASES["case1"][1]), "WAIS")
        self.assertEqual(r["symbols"]["rf"]["compensation"], "u")
        # Same S deviation with an R subject reads c on the R row.
        self.assertEqual(wechsler.CHARTS[wechsler.TABLE_2]["similarities_R"][wechsler._col(1)], "c")

    def test_note_a(self):
        # NL 10: DS 7 (-3, chart E), A 4 (3 below DS): read as I with u+ (A -6 is u+ on the chart).
        sc = {"DS": 7, "A": 4, "I": 10, "BD": 10, "S": 10, "C": 10, "PA": 10, "PC": 10, "OA": 10, "DSy": 10}
        n = wechsler.nl29(wechsler.normalise_scores(sc))["rounded"]
        self.assertEqual(n, 10)
        r = wechsler.read(sc, "WAIS")
        self.assertEqual((r["symbols"]["ei"]["primitive"], r["symbols"]["ei"]["compensation"]), ("I", "u+"))
        self.assertEqual(r["notes_applied"][0]["note"], "a")

    def test_note_b(self):
        # NL 16, A 12 (-4, chart u): WAIS never u at A >= 12.
        sc = {"DS": 16, "A": 12, "I": 16, "BD": 16, "S": 16, "C": 16, "PA": 16, "PC": 16, "OA": 16, "DSy": 16}
        r = wechsler.read(sc, "WAIS")
        self.assertEqual(r["nl"]["rounded"], 16)
        self.assertEqual(r["symbols"]["ei"]["compensation"], "c")
        self.assertEqual(r["notes_applied"][0]["note"], "b")
        # WAIS-R floor is 11.
        sc_r = dict(sc, A=11)
        r2 = wechsler.read(sc_r, "WAIS-R")
        self.assertEqual(r2["symbols"]["ei"]["compensation"], "c")
        r3 = wechsler.read(dict(sc, A=11), "WAIS")
        self.assertEqual(r3["symbols"]["ei"]["compensation"], "u")  # -5 on Table 2

    def test_missing_subtest(self):
        sc = scores(CASES["case1"][1]); sc.pop("OA")
        with self.assertRaises(wechsler.ScoreError):
            wechsler.read(sc, "WAIS")

    def test_confidence_default(self):
        self.assertEqual(wechsler.default_confidence("WAIS", "in_app"), 0.8)
        self.assertEqual(wechsler.default_confidence("WAIS-R", "transcribed"), 0.722)
        self.assertEqual(wechsler.default_confidence("later"), 0.0)


if __name__ == "__main__":
    unittest.main()
