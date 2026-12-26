"""Tests for the write-up engine. Run from modules/: python -m unittest discover -s writeup/tests -t . -v"""
import copy
import json
import os
import re
import unittest
from unittest import mock

from insights.keys import NAME_DIGITS

import writeup
from writeup import check, engine, render, source

MODULES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAMPLE = os.path.join(MODULES, "visualizer", "samples", "sample_full.json")

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(r"\b\d{1,2} (?:%s) \d{4}\b" % MONTHS)
SPAN = re.compile(r"\b\d+ (?:years?|months?|days?|minutes?)\b")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def digits_left(text):
    """Digits that are not an exact date, an exact span, or an instrument name."""
    t = NAME_DIGITS.sub("", SPAN.sub("", DATE.sub("", text)))
    return re.findall(r"\d", t)


class Templates(unittest.TestCase):
    def test_check_passes(self):
        self.assertEqual(check.validate(), [])

    def test_number_in_template_is_caught(self):
        sections, tables = engine.load_templates()
        sections = copy.deepcopy(sections)
        sections[0]["paragraphs"][0]["says"] = "Your total is 53."
        sections[0]["paragraphs"].append(dict(sections[0]["paragraphs"][0], id="X-SLOT", says="Total {raadsr.total}."))
        sections[0]["paragraphs"].append(dict(sections[0]["paragraphs"][0], id="X-EXPR", says="Total {=raadsr.total * 1}."))
        probs = check.validate((sections, tables))
        self.assertTrue(any("number in its text" in p for p in probs), probs)
        self.assertTrue(any("X-SLOT" in p and "shows a profile value" in p for p in probs), probs)
        self.assertTrue(any("X-EXPR" in p and "can show a score" in p for p in probs), probs)

    def test_digit_in_table_is_caught(self):
        sections, tables = engine.load_templates()
        tables = dict(tables, band5=dict(tables["band5"], **{"0": "below 20 points"}))
        self.assertTrue(any("table band5" in p for p in check.validate((sections, tables))))


class Sample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = writeup.build(load(SAMPLE))

    def test_sections(self):
        ids = [s["id"] for s in self.doc["sections"]]
        for want in ("whole", "timing", "pas", "qcae", "raadsr", "soir", "anima", "borderline", "consistency",
                     "insights", "changes"):
            self.assertIn(want, ids)
        self.assertEqual(ids[0], "whole")
        self.assertEqual(self.doc["as_of"], "2026-12-10")

    def test_words_not_numbers(self):
        # sample_full carries a Babylonian reading: its dates (day, month, Seleucid year) are exact dates
        for s in self.doc["sections"]:
            for b in s["blocks"]:
                if b["id"].startswith("insight:"):
                    continue  # the insights engine's own text, checked by `insights check`
                self.assertEqual(digits_left(bab_date().sub("", b["text"])), [], (b["id"], b["text"]))

    def test_exact_dates_kept(self):
        md = render.markdown(self.doc)
        self.assertIn("24 January 2020 to 23 February 2028", md)
        self.assertIn("# Write-up, 10 December 2026", md)

    def test_raadsr_reads_against_cut_points(self):
        sec = next(s for s in self.doc["sections"] if s["id"] == "raadsr")
        self.assertTrue(all("below its published cut point" in b["text"] for b in sec["blocks"]))

    def test_html(self):
        h = render.html_document(self.doc)
        self.assertTrue(h.startswith("<!DOCTYPE html>"))
        self.assertIn('<section id="wu-qcae"><h2>Empathy (QCAE)</h2>', h)
        self.assertIn("&#x27;", h)  # quotes in insight text are escaped
        self.assertNotIn("<script", h)


class SelfHarm(unittest.TestCase):
    """Owner decision 2026-12-10: a positive self-harm answer is raised in the analysis, plainly."""

    def flat(self, flag):
        return {"as_of": "2026-12-10", "values": {"borderline.coordinate": 0.4, "borderline.flags.self_harm_positive": flag}}

    def test_raised_when_true(self):
        # Borderline's coverage is its own answered items (docs/VISION.md, seventeenth statement): a take with no
        # item counted as answered has a closed gate, and the answer is raised all the same
        closed = {"as_of": "2026-12-10", "modules": {"borderline": {
            "observation": {"observed_at": "2026-12-01T00:00:00Z", "items_answered": 0, "items_total": 64},
            "values": self.flat(True)["values"]}}}
        self.assertIn("borderline", source.gather(closed).closed)
        ids = [b["id"] for s in writeup.build(closed)["sections"] for b in s["blocks"]]
        self.assertIn("BL-SELFHARM", ids)
        self.assertNotIn("borderline", source.gather(self.flat(True)).closed)  # values, no item counts: open
        doc = writeup.build(self.flat(True))
        ids = [b["id"] for s in doc["sections"] for b in s["blocks"]]
        self.assertIn("BL-SELFHARM", ids)
        self.assertIn("WHOLE-SELFHARM", ids)
        text = render.markdown(doc)
        self.assertIn("ending your life", text)
        for word in ("hotline", "helpline", "988", "Samaritans"):
            self.assertNotIn(word, text)

    def test_absent_when_false(self):
        ids = [b["id"] for s in writeup.build(self.flat(False))["sections"] for b in s["blocks"]]
        self.assertNotIn("BL-SELFHARM", ids)


class Gather(unittest.TestCase):
    def test_reads_only_through_the_gather(self):
        real = source.gather
        with mock.patch.object(source, "gather", side_effect=real) as spy:
            writeup.build(load(SAMPLE))
        spy.assert_called_once()

    def test_the_gather_carries_daat_and_the_letters_the_scene_gets(self):
        # docs/audit/data-chain/review.md 10: the write-up and the insights read the gather the scene reads
        from visualizer.resolver.resolve import resolve
        data = load(SAMPLE)
        g = source.gather(data)
        scene = resolve(data)
        self.assertAlmostEqual(g.get("clarity.qcae"), scene["clarity"]["qcae"], places=6)
        self.assertAlmostEqual(g.get("clarity.total"), scene["clarity"]["total"], places=6)
        self.assertEqual(sorted(s["id"] for s in g.get("symbol.active") or []),
                         sorted(s["id"] for s in scene["symbols"]))

    def test_cli(self):
        from writeup.cli import main
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(main(["run", "--profile", SAMPLE, "--format", "html"]), 0)
        self.assertIn("<h1>Write-up, 10 December 2026</h1>", buf.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["check"]), 0)


class Babylonian(unittest.TestCase):
    """The Babylonian sky section (templates/babylonian.json): its own section after Timing, rendered
    beside it when a Jyotish chart exists too (the two readings complement each other, D7)."""
    SAMPLE_BAB = os.path.join(MODULES, "visualizer", "samples", "sample_babylonian_only.json")
    FIX = os.path.join(MODULES, "insights", "tests", "fixtures")

    def section(self, doc):
        return next((s for s in doc["sections"] if s["id"] == "babylonian"), None)

    def test_section_renders_for_the_date_only_sample(self):
        doc = writeup.build(load(self.SAMPLE_BAB))
        sec = self.section(doc)
        self.assertIsNotNone(sec)
        self.assertEqual(sec["title"], "The Babylonian sky of your birth")
        self.assertNotIn("timing", [s["id"] for s in doc["sections"]])
        ids = [b["id"] for b in sec["blocks"]]
        for want in ("BAB-WU-INTRO", "BAB-WU-DATE", "BAB-WU-SKY", "BAB-WU-HIDDEN", "BAB-WU-ECLIPSE", "BAB-WU-NEXT"):
            self.assertIn(want, ids)
        self.assertIn("BAB-WU-OMENS", ids)  # the sample carries the MLC 2190 place-of ids
        self.assertIn("BAB-WU-OMEN-PLACE", ids)
        text = " ".join(b["text"] for b in sec["blocks"])
        self.assertIn("it needs your birth time and place", text)
        self.assertIn("you were born on 2, 3 or 4 Ṭebētu, year 2300 of the Seleucid Era", text)  # the window's days
        self.assertIn("or the Great One (GU.LA, Aquarius), passing from the one into the other", text)
        self.assertIn("In Enūma Anu Enlil an eclipse in Ṭebētu concerns Elam.", text)
        html = render.html_document(doc)
        self.assertIn('<section id="wu-babylonian">', html)

    def test_omen_lines_as_list_items(self):
        sec = self.section(writeup.build(load(os.path.join(self.FIX, "babylonian_place.json"))))
        li = {b["id"]: b["text"] for b in sec["blocks"] if b["kind"] == "li"}
        self.assertEqual(set(li), {"BAB-WU-OMEN-PLACE", "BAB-WU-OMEN-COME-FORTH", "BAB-WU-OMEN-SIGN-PLACE",
                                   "BAB-WU-OMEN-SIGN-REGION"})
        self.assertIn("“The place of Aquarius: at thirty he will have sons; death by water”", li["BAB-WU-OMEN-SIGN-PLACE"])

    def test_words_not_numbers(self):
        for path in (self.SAMPLE_BAB, os.path.join(self.FIX, "babylonian_place.json"),
                     os.path.join(self.FIX, "babylonian_eclipse.json")):
            for s in writeup.build(load(path))["sections"]:
                for b in s["blocks"]:
                    if b["id"].startswith("insight:"):
                        continue
                    self.assertEqual(digits_left(bab_date().sub("", b["text"])), [], (b["id"], b["text"]))

    def test_beside_timing_once_jyotish_exists(self):
        data = load(self.SAMPLE_BAB)
        data["modules"]["jyotish"] = load(os.path.join(MODULES, "visualizer", "samples",
                                                       "sample_jyotish_only.json"))["modules"]["jyotish"]
        doc = writeup.build(data)
        sec = self.section(doc)
        self.assertIsNotNone(sec)
        order = [s["id"] for s in doc["sections"]]
        self.assertIn("timing", order)
        self.assertEqual(order.index("babylonian"), order.index("timing") + 1)
        ids = [b["id"] for b in sec["blocks"]]
        for want in ("BAB-WU-DATE", "BAB-WU-SKY"):
            self.assertIn(want, ids)
        # Jyotish is there, so the section does not offer it
        self.assertNotIn("BAB-WU-INTRO", ids)
        self.assertNotIn("BAB-WU-NEXT", ids)

    def test_next_paragraph_says_complement(self):
        sec = self.section(writeup.build(load(self.SAMPLE_BAB)))
        text = {b["id"]: b["text"] for b in sec["blocks"]}["BAB-WU-NEXT"]
        self.assertIn("the Jyotish reading stands beside this one", text)
        self.assertNotIn("takes the place", text)

def ins_tables():
    from insights.engine import load_rules
    return load_rules()[1]


def bab_date():
    """A Babylonian date as the insights render it: '3 Ṭebētu, year 2300 of the Seleucid Era', or a window
    '2, 3 or 4 Ṭebētu, ...' on a date-only reading."""
    months = "|".join(ins_tables()["bab_month"].values())
    return re.compile(r"\b(?:\d{1,2}, )*(?:\d{1,2} or )?\d{1,2} (?:%s)(?: II)?(?:, year \d+ of the Seleucid Era)?" % months)


if __name__ == "__main__":
    unittest.main()
