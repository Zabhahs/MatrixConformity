"""AACS self form scorer (docs/modules/aacs.md). Run from modules/:
python3 -m unittest discover -s aacs/tests -t . -v"""
import contextlib
import io
import json
import os
import unittest

from aacs import cli, scoring

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "responses_example.json")
SCHEMA = os.path.join(HERE, "..", "..", "visualizer", "schema", "profile.schema.json")


class Scoring(unittest.TestCase):
    def test_mean_over_ten(self):
        e = scoring.score({"aacs": {"1": 3, "2": 4, "3": 2, "4": 3, "5": 4, "6": 6}}, observed_at="2026-12-12T10:00:00Z")
        self.assertAlmostEqual(e["values"]["aacs.continuum"], round(22 / 6 / 10, 4))
        o = e["observation"]
        self.assertEqual((o["items_answered"], o["items_total"], o["rater"]), (6, 6, "self"))
        self.assertTrue(o["feminine_high"])

    def test_five_of_six_needed(self):
        five = scoring.score({"aacs": {"1": 10, "2": 10, "3": 10, "4": 10, "5": 10}})
        self.assertEqual(five["values"]["aacs.continuum"], 1.0)
        four = scoring.score({"aacs": {"1": 0, "2": 0, "3": 0, "4": 0}})
        self.assertEqual(four["values"], {})
        self.assertEqual(four["extra"]["missing_items"], ["5", "6"])

    def test_ends_and_centre(self):
        self.assertEqual(scoring.continuum({k: 0 for k in scoring.ITEMS}), 0.0)
        self.assertEqual(scoring.continuum({k: 5 for k in scoring.ITEMS}), 0.5)
        self.assertEqual(scoring.continuum({k: 10 for k in scoring.ITEMS}), 1.0)

    def test_bad_answers(self):
        for block in ({"1": 11}, {"1": -1}, {"1": 2.5}, {"1": True}, {"7": 3}):
            with self.assertRaises(scoring.ScoringError, msg=block):
                scoring.score({"aacs": block})
        with self.assertRaises(scoring.ScoringError):
            scoring.score({"tmf": {}})

    def test_the_form_matches_the_scorer(self):
        f = scoring.load_form()
        self.assertEqual(tuple(it["item"] for it in f["items"]), scoring.ITEMS)
        self.assertEqual((f["response_scale"]["min"], f["response_scale"]["max"]), (scoring.LO, scoring.HI))
        self.assertEqual(f["scoring"]["min_items"], scoring.MIN_ITEMS)

    def test_cli_and_schema(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["score", FIXTURE, "--snapshot"]), 0)
        snap = json.loads(out.getvalue())
        self.assertEqual(snap["modules"]["aacs"]["observation"]["observed_at"], "2026-12-12T10:00:00Z")
        try:
            import jsonschema
        except ImportError:
            return
        with open(SCHEMA, encoding="utf-8") as f:
            jsonschema.validate(snap, json.load(f))


if __name__ == "__main__":
    unittest.main()
