"""The AACS questions are not redundant with the extant BPD questions (docs/VISION.md, twelfth
statement) and stay a separate reading from the TMF (thirteenth statement): no ask-once or merge
overlap joins them, no AACS wording repeats a BPD item, and the AACS feeds no Borderline input."""
import glob
import json
import os
import re
import unittest

from consistency.registry import Registry

MODULES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BPD_EXAMS = {"paibor", "borderline_pas"}
JOINING = {"ask_once", "merge"}
STOP = {"do", "you", "your", "i", "my", "me", "the", "a", "an", "of", "to", "in", "on", "and", "or", "is", "are",
        "what", "where", "how", "be", "think", "would", "should", "feel", "am", "have", "with", "about", "it"}


def words(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP}


class NotRedundant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = Registry()
        cls.aacs = [it for (e, i), it in cls.reg.items.items() if e == "aacs"]
        with open(os.path.join(MODULES, "instruments", "borderline_pas.json"), encoding="utf-8") as f:
            bp = json.load(f)["items"]
        cls.bpd = [("borderline_pas." + it["id"], it["text"]) for it in bp] + \
                  [("paibor." + i, it["text"]) for (e, i), it in cls.reg.items.items() if e == "paibor"]

    def test_six_items(self):
        self.assertEqual(len(self.aacs), 6)

    def test_no_overlap_joins_aacs_to_the_bpd_exams(self):
        for o in self.reg.overlaps:
            exams = {m["exam"] for m in o["members"]}
            if "aacs" in exams:
                self.assertFalse(exams & BPD_EXAMS, o["id"])

    def test_no_aacs_answer_stands_in_for_another(self):
        for o in self.reg.overlaps:
            if "aacs" in {m["exam"] for m in o["members"]}:
                self.assertNotIn(o.get("decision"), JOINING, o["id"])
        # planned with the TMF and the BPD exams, every AACS item is still asked
        from consistency.plan import plan
        p = plan(self.reg, ["anima_animus", "paibor", "aacs"])
        self.assertFalse([s for s in p["suppressed"] if s["exam"] == "aacs"])

    def test_no_wording_repeats_a_bpd_item(self):
        for it in self.aacs:
            a = words(it["text"])
            for ref, text in self.bpd:
                b = words(text)
                if not a or not b:
                    continue
                self.assertLess(len(a & b) / float(len(a | b)), 0.5, (it["item"], it["text"], ref, text))
                self.assertNotEqual(it["text"].strip().lower(), text.strip().lower())

    def test_feeling_item_names_the_line(self):
        four = next(it for it in self.aacs if it["item"] == "4")
        self.assertIn("masculine or feminine", four["text"])

    def test_aacs_does_not_feed_the_borderline_composite(self):
        for path in glob.glob(os.path.join(MODULES, "borderline", "**", "*.*"), recursive=True):
            if "__pycache__" in path or "/tests/" in path:
                continue
            with open(path, encoding="utf-8", errors="ignore") as f:
                self.assertNotIn("aacs", f.read().lower(), path)


if __name__ == "__main__":
    unittest.main()
