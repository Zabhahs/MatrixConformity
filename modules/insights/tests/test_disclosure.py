"""Owner decision: the subject is not shown their scores. Dates, spans and dasha periods are shown
exactly; a threshold may be named with its number only where the rule declares a
threshold_disclosure (docs/modules/insights.md 10.1)."""
import copy
import re
import unittest
from datetime import date

from descent import DescentError
from insights import engine, keys, profile

from .helpers import (BAB_DATE as BAB_FIX_DATE, BAB_ECLIPSE, BAB_PLACE, CROSS, MANIFEST, SAMPLE_BAB, SAMPLE_BAB_PLACE,
                      SAMPLE_FULL, SAMPLE_JYOTISH, fired, load_json, rules, run)

DATE = re.compile(r"\b\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|"
                  r"December) \d{4}\b")
SPAN = re.compile(r"\b\d+[ -](day|days|month|months|year|years|minute|minutes)\b")
# A Babylonian date ("3 Ṭebētu, year 2300 of the Seleucid Era"; docs/modules/babylonian.md, Calendar).
BAB_DATE = re.compile(r"\b(?:\d{1,2}, )*(?:\d{1,2} or )?\d{1,2} (?:%s)(?: II)?(?:, year \d+ of the Seleucid Era)?" % "|".join(rules()[1]["bab_month"].values()))


def rendered(path, asof=None):
    for a in fired(run(path, asof, manifest=MANIFEST)).values():
        strings = [a["title"], a["text"]] + a["actions"]
        if a.get("timing") and a["timing"].get("text"):
            strings.append(a["timing"]["text"])
        yield a, strings


class TestNoScoresShown(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, cls.tables, cls.thresholds = rules()
        cls.by_id = {r["id"]: r for r in cls.rules}

    def check(self, rule):
        return keys.disclosure_problems([rule], self.tables, self.thresholds)

    def test_rule_files_pass(self):
        self.assertEqual(keys.disclosure_problems(self.rules, self.tables, self.thresholds), [])

    def test_score_slot_is_refused(self):
        r = copy.deepcopy(self.by_id["RAADSR-SR"])
        r["says"] = "Your score is {raadsr.social_relatedness}."
        self.assertTrue(any("shows a profile value" in p for p in self.check(r)))
        r["says"] = "Your score is {=round(raadsr.social_relatedness)}."
        self.assertTrue(any("can show a score" in p for p in self.check(r)))
        r["says"] = "About {=pct(frac(raadsr.social_relatedness))} of the range."
        self.assertTrue(any("can show a score" in p for p in self.check(r)))

    def test_literal_number_is_refused(self):
        r = copy.deepcopy(self.by_id["QCAE-PT-HIGH"])
        r["says"] = "Perspective Taking 30 of 40."
        self.assertTrue(any("number in its text" in p for p in self.check(r)))

    def test_threshold_needs_a_disclosure(self):
        r = copy.deepcopy(self.by_id["X-AUTISTIC-SIGNATURE-CONFIRMED"])
        self.assertEqual(self.check(r), [])
        r.pop("threshold_disclosure")
        self.assertTrue(any("can show a score" in p for p in self.check(r)))
        r = copy.deepcopy(self.by_id["X-AUTISTIC-SIGNATURE-CONFIRMED"])
        r["threshold_disclosure"][0]["threshold"] = "raadsr_ci_cut"
        self.assertTrue(self.check(r))

    def test_group_rules_show_a_band_and_no_score(self):
        r = copy.deepcopy(self.by_id["GR-SOIR-ATTITUDE-CASUAL"])
        self.assertEqual(self.check(r), [])
        r["says"] += " Your score is {soir.attitude}."
        self.assertTrue(any("shows a profile value" in p for p in self.check(r)))

    def test_timing_and_names_allowed(self):
        r = copy.deepcopy(self.by_id["JY-MD"])
        self.assertEqual(self.check(r), [])
        self.assertIn("{timing.start}", r["timing"]["says"])

    def test_rendered_text_has_no_score(self):
        """Digits the subject reads are dates, exact spans, instrument names or a declared threshold."""
        for path, asof in ((CROSS, None), (CROSS, "2027-04-10"), (CROSS, "2033-01-01"), (SAMPLE_FULL, None),
                           (SAMPLE_JYOTISH, None), (SAMPLE_BAB, None), (SAMPLE_BAB_PLACE, None), (BAB_FIX_DATE, None),
                           (BAB_PLACE, None), (BAB_ECLIPSE, None)):
            for a, strings in rendered(path, asof):
                rule = self.by_id[a["id"]]
                allowed = {str(engine.fmt(self.thresholds[d["threshold"]]["value"]))
                           for d in rule.get("threshold_disclosure", [])}
                for t in strings:
                    u = keys.NAME_DIGITS.sub("", SPAN.sub("", DATE.sub("", BAB_DATE.sub("", t))))
                    for n in re.findall(r"\d+(?:\.\d+)?", u):
                        self.assertIn(n, allowed, "%s: %r" % (a["id"], t))

    def test_machine_fields_keep_numbers(self):
        a = fired(run(CROSS))["X-AUTISTIC-SIGNATURE-CONFIRMED"]
        self.assertEqual(a["inputs"]["raadsr.social_relatedness"], 60)
        self.assertIsInstance(a["strength"], float)
        self.assertNotIn("60", a["text"])

    def test_disclosure_count(self):
        n = sum(1 for r in self.rules if r.get("threshold_disclosure"))
        self.assertGreater(n, 0)
        for r in self.rules:
            for d in r.get("threshold_disclosure", []):
                self.assertTrue(d["why"])


class TestTimingTitles(unittest.TestCase):
    def test_title_matches_remaining_time(self):
        a = fired(run(CROSS))["JY-MD-ENDS"]
        self.assertEqual(a["title"], "Your Saturn mahadasha ends in 2 months")
        self.assertIn("1 May 2027", a["text"])
        # an earlier date needs a snapshot exported at that date (the gather refuses a later one)
        with self.assertRaises(DescentError):
            run(CROSS, "2026-01-01")
        data = load_json(CROSS)
        data["as_of"] = "2026-01-01"
        data["modules"]["jyotish"]["observation"]["observed_at"] = "2026-01-01T00:00:00Z"
        a = fired(engine.run(profile.Snapshot(data), *rules()))["JY-MD-ENDS"]
        self.assertEqual(a["title"], "Your Saturn mahadasha ends in 1 year and 4 months")

    def test_exact_spans(self):
        self.assertEqual(engine.exact_span(date(2027, 3, 1), date(2027, 3, 20)), "19 days")
        self.assertEqual(engine.exact_span(date(2027, 3, 1), date(2027, 5, 1)), "2 months")
        self.assertEqual(engine.exact_span(date(2027, 3, 1), date(2027, 6, 3)), "3 months and 2 days")
        self.assertEqual(engine.exact_span(date(2025, 1, 31), date(2026, 3, 1)), "1 year, 1 month and 1 day")
        self.assertEqual(engine.date_words("2027-05-01"), "1 May 2027")


if __name__ == "__main__":
    unittest.main()
