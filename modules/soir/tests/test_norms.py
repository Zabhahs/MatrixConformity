"""The author's SOI-R norm tables as transcribed (modules/soir/norms.json; docs/research/soir-norms/
source.md): structural facts the source implies, and the reading of a score against them."""
import math
import unittest

from soir import norms
from soir.norms import NormError

N = norms.load()
SCALES = ("behavior", "attitude", "desire", "global")
SEXES = ("male", "female")
TOP = {"9-point": 9, "5-point": 5}
AGE_GROUPS = {"9-point": ["18-20", "21-25", "26-30", "31-35", "36-40", ">40"],
              "5-point": ["18-20", "21-25", "26-30", "31-35", "36-40", "41-45", ">45"]}


def section(form, heading):
    return next(s for s in N["forms"][form]["sections"] if s["heading"] == heading)


def row(group, scale, sex):
    return next(r for r in group["rows"] if r["scale"] == scale and r["sex"] == sex)


class Transcription(unittest.TestCase):
    def test_sources_recorded(self):
        for form, f in N["forms"].items():
            self.assertTrue(f["url"].startswith("https://www.larspenke.eu/pdfs/"), form)
            self.assertTrue(f["url"].endswith(f["file"]))
            self.assertEqual(len(f["sha256"]), 64)
            self.assertEqual(sum(f["sample_by_sex"].values()), f["sample_size"])
            self.assertIn("{:,}".format(f["sample_size"]), " ".join(f["header"]))
        self.assertIn("Please feel free to use them in your research!", N["terms_of_use"]["quote"])
        self.assertFalse(N["scoring_basis"]["stated_in_source"])
        self.assertEqual(N["scoring_basis"]["statistic"], "average")

    def test_every_group_has_every_scale_and_sex(self):
        for form, f in N["forms"].items():
            for s in f["sections"]:
                for g in s["groups"]:
                    self.assertEqual(len(g["rows"]), 8, (form, g["label"]))
                    for i, sc in enumerate(SCALES):
                        self.assertEqual([r["sex"] for r in g["rows"][2 * i:2 * i + 2]], list(SEXES))
                        self.assertEqual({r["scale"] for r in g["rows"][2 * i:2 * i + 2]}, {sc})
                        self.assertIn("cohens_d", g["rows"][2 * i])        # printed on the male row
                        self.assertNotIn("cohens_d", g["rows"][2 * i + 1])
                    self.assertTrue(1 <= g["page"] <= f["pages"])

    def test_values_in_range(self):
        for form, f in N["forms"].items():
            for s in f["sections"]:
                for g in s["groups"]:
                    for r in g["rows"]:
                        self.assertTrue(1 <= r["m"] <= TOP[form], (form, g["label"], r))
                        self.assertTrue(0 < r["sd"] < TOP[form] - 1, r)
                        self.assertTrue(0 < r["alpha"] < 1, r)
                        self.assertGreater(r["n"], 0)

    def test_cohens_d_agrees_with_the_means(self):
        # d has the sign of the men's mean minus the women's, and lies near the pooled-SD value
        # (largest published difference 0.06: 5-point, bisexual participants, Desire)
        for form, f in N["forms"].items():
            for s in f["sections"]:
                for g in s["groups"]:
                    for sc in SCALES:
                        m, w = row(g, sc, "male"), row(g, sc, "female")
                        sp = math.sqrt(((m["n"] - 1) * m["sd"] ** 2 + (w["n"] - 1) * w["sd"] ** 2) /
                                       (m["n"] + w["n"] - 2))
                        d = (m["m"] - w["m"]) / sp
                        self.assertLess(abs(d - m["cohens_d"]), 0.065, (form, g["label"], sc))
                        if m["cohens_d"] != 0 and m["m"] != w["m"]:
                            self.assertEqual(d > 0, m["cohens_d"] > 0, (form, g["label"], sc))

    def test_age_groups_present_and_add_up(self):
        parents = {"9-point": ("All subjects", "All subjects"),
                   "5-point": ("Separated by self-reported sexual orientation", "Only heterosexual participants")}
        for form, (ph, pl) in parents.items():
            age = section(form, N["use"]["table"][form])
            self.assertEqual([g["label"] for g in age["groups"]], AGE_GROUPS[form])
            parent = next(g for g in section(form, ph)["groups"] if g["label"] == pl)
            for sc in SCALES:
                for sex in SEXES:
                    self.assertEqual(sum(row(g, sc, sex)["n"] for g in age["groups"]), row(parent, sc, sex)["n"],
                                     (form, sc, sex))

    def test_all_subjects_equal_the_sample(self):
        for form, f in N["forms"].items():
            g = section(form, "All subjects")["groups"][0]
            for sex in SEXES:
                self.assertEqual(row(g, "behavior", sex)["n"], f["sample_by_sex"][sex])

    def test_nine_point_all_subjects_equal_the_paper(self):
        # Penke & Asendorpf (2008), Table 2, Study 1: alpha, M, SD (men; women) and d
        table2 = {"behavior": (.85, 2.76, 1.83, .84, 2.65, 1.73, .06), "attitude": (.87, 6.42, 2.33, .83, 5.41, 2.37, .43),
                  "desire": (.86, 5.62, 1.91, .85, 3.96, 1.94, .86), "global": (.83, 4.93, 1.50, .83, 4.01, 1.52, .61)}
        g = section("9-point", "All subjects")["groups"][0]
        for sc, (am, mm, sm, af, mf, sf, d) in table2.items():
            m, w = row(g, sc, "male"), row(g, sc, "female")
            self.assertEqual((m["alpha"], m["m"], m["sd"], m["cohens_d"]), (am, mm, sm, d), sc)
            self.assertEqual((w["alpha"], w["m"], w["sd"]), (af, mf, sf), sc)

    def test_age_bounds_cover_the_groups_in_order(self):
        for form, labels in AGE_GROUPS.items():
            bounds = N["use"]["age_bounds"][form]
            self.assertEqual(list(bounds), labels)
            prev = 17
            for lab in labels:
                lo, hi = bounds[lab]
                self.assertEqual(lo, prev + 1, (form, lab))
                prev = hi if hi is not None else math.inf
        self.assertEqual(N["use"]["age_bounds"]["9-point"][">40"], [41, 50])  # 'Age range 18-50'
        self.assertEqual(N["use"]["age_bounds"]["5-point"][">45"], [46, None])  # no upper end stated


class Reading(unittest.TestCase):
    def test_to_item_mean(self):
        self.assertEqual(norms.to_item_mean(5.5, "average", "soir.behavior"), 5.5)
        self.assertEqual(norms.to_item_mean(15, "sum", "soir.desire"), 5.0)
        self.assertEqual(norms.to_item_mean(45, "sum", "soir.global"), 5.0)
        with self.assertRaises(NormError):
            norms.to_item_mean(5, "median", "soir.desire")

    def test_age_group(self):
        self.assertEqual(norms.age_group("9-point", 18), "18-20")
        self.assertEqual(norms.age_group("9-point", 41), ">40")
        self.assertEqual(norms.age_group("9-point", 50), ">40")
        self.assertEqual(norms.age_group("5-point", 45), "41-45")
        self.assertEqual(norms.age_group("5-point", 80), ">45")
        for form, age in (("9-point", 17), ("9-point", 51), ("5-point", 17)):
            with self.assertRaises(NormError):
                norms.age_group(form, age)

    def test_cell_and_z(self):
        c = norms.cell("9-point", "female", 23, "soir.desire")
        self.assertEqual((c["group"], c["m"], c["sd"], c["n"], c["page"]), ("21-25", 3.92, 1.89, 512, 2))
        self.assertAlmostEqual(norms.z(3.92 + 1.89, "average", "9-point", "female", 23, "soir.desire"), 1.0)
        self.assertAlmostEqual(norms.z(3 * (3.92 + 1.89), "sum", "9-point", "female", 23, "soir.desire"), 1.0)
        c = norms.cell("5-point", "male", 60, "soir.global")
        self.assertEqual((c["group"], c["m"], c["sd"], c["page"]), (">45", 3.11, 0.79, 4))

    def test_outside_the_tables(self):
        for args in (("9-point", "intersex", 30, "soir.desire"), ("9-point", "male", 30, "soir.desire_behavior_gap"),
                     ("7-point", "male", 30, "soir.desire")):
            with self.assertRaises(NormError, msg=args):
                norms.cell(*args)

    def test_nearest_group_outside_the_ages(self):
        for form, age, label in (("9-point", 16, "18-20"), ("9-point", 51, ">40"), ("5-point", 17, "18-20")):
            c = norms.cell(form, "male", age, "soir.desire")
            self.assertEqual(c["group"], label, (form, age))
            self.assertTrue(c["age_outside_table"])
        self.assertFalse(norms.cell("9-point", "male", 30, "soir.desire")["age_outside_table"])
        with self.assertRaises(NormError):
            norms.nearest_group("9-point", -1)

    def test_pooled_row_is_exact(self):
        m = norms.cell("9-point", "male", 23, "soir.desire")
        f = norms.cell("9-point", "female", 23, "soir.desire")
        p = norms.cell("9-point", "pooled", 23, "soir.desire")
        N = m["n"] + f["n"]
        self.assertEqual(p["n"], N)
        self.assertAlmostEqual(p["m"], (m["n"] * m["m"] + f["n"] * f["m"]) / N)
        var = ((m["n"] - 1) * m["sd"] ** 2 + (f["n"] - 1) * f["sd"] ** 2
               + m["n"] * f["n"] / N * (m["m"] - f["m"]) ** 2) / (N - 1)
        self.assertAlmostEqual(p["sd"], math.sqrt(var))
        # wider than the plain mean of the two SDs when the means differ
        self.assertGreater(p["sd"], min(m["sd"], f["sd"]))

    def test_row_sex(self):
        self.assertEqual(norms.row_sex({"subject.gender_identity": "woman", "subject.sex_at_birth": "male"}),
                         ("female", "subject.gender_identity"))
        self.assertEqual(norms.row_sex({"subject.gender_identity": "non-binary", "subject.sex_at_birth": "male"}),
                         ("male", "subject.sex_at_birth"))
        self.assertEqual(norms.row_sex({"subject.gender_identity": "unknown", "subject.sex_at_birth": "intersex"}),
                         ("pooled", None))
        # subject.* is the one store: an Anima / Animus session answer is not read (review.md 7)
        self.assertEqual(norms.row_sex({"anima_animus.input.sex_now": "female",
                                        "anima_animus.input.gender_identity": "woman"}), ("pooled", None))
        self.assertFalse(hasattr(norms, "LEGACY_KEYS"))
        self.assertEqual(norms.row_sex({"subject.sex_at_birth": "unknown", "anima_animus.input.sex_now": "female"}),
                         ("pooled", None))
        self.assertEqual(norms.row_sex({}), ("pooled", None))

    def test_reading_block(self):
        r = norms.reading({"soir.behavior": 3.92, "soir.desire": 3.92 + 1.89}, "average", "9-point",
                          {"subject.birth.date": "2003-01-01", "subject.gender_identity": "woman"}, "2026-06-01")
        self.assertEqual((r["row"]["sex"], r["row"]["group"], r["row"]["age"]), ("female", "21-25", 23))
        self.assertAlmostEqual(r["z"]["soir.desire"], 1.0, places=3)
        self.assertIsNone(norms.reading({"soir.desire": 4}, "average", "9-point", {}, "2026-06-01"))

    def test_age_is_the_shared_helper(self):
        # docs/audit/data-chain/review.md 12: one whole-years helper (consistency.check.age_on), not a copy
        import datetime as dt
        from unittest import mock
        self.assertEqual(norms.age_at(dt.date(2000, 12, 1), dt.date(2026, 11, 30)), 25)
        self.assertEqual(norms.age_at(dt.date(2000, 12, 1), dt.date(2026, 12, 1)), 26)
        with mock.patch("consistency.check.age_on", return_value=99):
            self.assertEqual(norms.age_at(dt.date(2000, 1, 1), dt.date(2026, 1, 1)), 99)


if __name__ == "__main__":
    unittest.main()
