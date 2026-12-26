"""The weekly star-map print from the command line (modules/polar/starmap.py): the print moment, the turn,
one file per week kept in a directory with last week's print read from it, near-centre stars held, the CLI.
The page's own print is checked against this one in tools/explorer/tests (print_matches_cli).

Run from modules/:  python3 -m unittest discover -s polar/tests -t .
"""
import contextlib
import io
import json
import os
import tempfile
import unittest

from polar import cli, score as S, starmap, synth, table

D = S.load()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class Moment(unittest.TestCase):
    def test_last_monday_1213_on_or_before(self):
        self.assertEqual(starmap.print_moment("2026-12-12T23:59:59Z"), "2026-12-07T12:13:00Z")
        self.assertEqual(starmap.print_moment("2026-12-14T12:13:00Z"), "2026-12-14T12:13:00Z")  # the moment itself
        self.assertEqual(starmap.print_moment("2026-12-14T12:12:59Z"), "2026-12-07T12:13:00Z")
        self.assertEqual(starmap.print_moment("2026-12-14T12:13:00+02:00"), "2026-12-07T12:13:00Z")
        self.assertEqual(starmap.iso_week("2026-12-07T12:13:00Z"), "2026-W50")
        self.assertEqual(starmap.iso_week("2027-01-04T12:13:00Z"), "2027-W01")

    def test_turn(self):
        R, check, det = starmap.rotation(D)
        self.assertEqual(det, 1.0)
        self.assertTrue(all(c["ok"] for c in check), check)
        self.assertEqual([c["to"] for c in check], ["south", "up", "west"])


class Weekly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = starmap.people_from_records(synth.population(40, 7), "2026-12-12T23:59:59Z")

    def test_build(self):
        doc = starmap.build(self.people, "2026-12-12T23:59:59Z", made_at="2026-12-13T00:00:00Z")
        self.assertEqual((doc["print_id"], doc["as_of"], doc["previous_print"]), ("2026-W50", "2026-12-07T12:13:00Z", None))
        self.assertTrue(doc["stars"])
        for s in doc["stars"]:
            self.assertGreaterEqual(s["lines_placed"], 3)
            self.assertAlmostEqual(sum(v * v for v in s["dir"]) ** 0.5, 1.0, places=3)
            self.assertTrue(0 <= s["lean"] <= 1)
            self.assertEqual(s["magnitude"], s["lean"])
            self.assertFalse(s["held"])
            self.assertEqual(s["first_print"], "2026-W50")
            self.assertRegex(s["colour"], r"^#[0-9a-f]{6}$")
        # every version the export records (key, frame, rule, lines, views)
        self.assertEqual([doc[k] for k in ("key_version", "frame_version", "rule_version", "lines_version", "views_version")],
                         [D.versions[k] for k in ("key", "frame", "rule", "lines", "views")])
        # the ecliptic, brightness, radius and moment decided; the turn put to the owner (P-18t), as drafted meanwhile
        self.assertIn("confirmed under P-18", doc["orientation_decided"])
        self.assertIn("P-18t", doc["orientation_decided"])
        # every key of the spec's shape is there
        with open(os.path.join(ROOT, "docs", "design", "polar-spec.json"), encoding="utf-8") as f:
            spec = json.load(f)["starmap"]["shape"]
        for k in spec:
            self.assertIn(k, doc)
        for k in spec["stars"][0]:
            self.assertIn(k, doc["stars"][0])

    def test_a_star_names_the_spheres_its_gathered_lines_were_built_without(self):
        """Resolution T5: the print carries the missing-sphere mark of the person's placed gathered lines."""
        gathered = {"READ": {"placed": True, "missing_sphere": ["pas", "raadsr"]}, "FEEL": {"placed": False, "missing_sphere": ["qcae"]},
                    "MF": {"placed": True}}
        people = [dict(self.people[0], gathered=gathered)] + self.people[1:]
        stars = {s["star_id"]: s for s in starmap.build(people, "2026-12-12T23:59:59Z")["stars"]}
        self.assertEqual(stars[people[0]["star_id"]]["built_without"], ["pas", "raadsr"])
        self.assertTrue(all(s["built_without"] == [] for k, s in stars.items() if k != people[0]["star_id"]))

    def test_week_files_hold_and_never_rewrite(self):
        with tempfile.TemporaryDirectory() as d:
            p1, w1 = starmap.write_week(d, self.people, "2026-12-01T09:00:00Z", made_at="x")
            self.assertTrue(p1.endswith("starmap-2026-W49.json"))
            self.assertIsNone(w1["previous_print"])
            with self.assertRaises(FileExistsError):
                starmap.write_week(d, self.people, "2026-12-03T09:00:00Z")
            p2, w2 = starmap.write_week(d, self.people, "2026-12-12T23:59:59Z", made_at="y")
            self.assertTrue(p2.endswith("starmap-2026-W50.json"))
            self.assertEqual(w2["previous_print"], "2026-W49")
            last = {s["star_id"]: s for s in w1["stars"]}
            for s in w2["stars"]:
                ps = last.get(s["star_id"])
                self.assertEqual(s["held"], bool(ps and s["lean"] < starmap.HOLD))
                if s["held"]:
                    self.assertEqual(s["dir"], ps["dir"])
                self.assertEqual(s["first_print"], "2026-W49" if ps else "2026-W50")
            with open(p1, encoding="utf-8") as f:
                self.assertEqual(json.load(f)["made_at"], "x")  # the first week's file is untouched

    def test_previous_must_be_an_earlier_week(self):
        doc = starmap.build(self.people, "2026-12-12T23:59:59Z", made_at="z")  # 2026-W50
        for prev in (doc, dict(doc, print_id="2026-W51")):
            with self.assertRaises(ValueError) as e:
                starmap.build(self.people, "2026-12-12T23:59:59Z", prev, made_at="z")
            self.assertIn("earlier week", str(e.exception))
        ok = starmap.build(self.people, "2026-12-12T23:59:59Z", dict(doc, print_id="2026-W49"), made_at="z")
        self.assertEqual(ok["previous_print"], "2026-W49")

    def test_a_held_star(self):
        # a star under the hold radius keeps last print's direction
        doc = starmap.build(self.people, "2026-12-12T23:59:59Z", made_at="z")
        s = min(doc["stars"], key=lambda x: x["lean"])
        prev = {"print_id": "2026-W49", "stars": [dict(s, dir=[0.0, 1.0, 0.0], first_print="2026-W40")]}
        hold_was = starmap.HOLD
        try:
            starmap.HOLD = s["lean"] + 0.01
            doc2 = starmap.build(self.people, "2026-12-12T23:59:59Z", prev, made_at="z")
        finally:
            starmap.HOLD = hold_was
        s2 = next(x for x in doc2["stars"] if x["star_id"] == s["star_id"])
        self.assertTrue(s2["held"])
        self.assertEqual(s2["dir"], [0.0, 1.0, 0.0])
        self.assertEqual(s2["first_print"], "2026-W40")


class Cli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # the full generated population (313 people, seed 786), written here: the repository keeps only the compact
        # sample of the explorer (tools/explorer/sample/sample.js)
        cls.tmp = tempfile.TemporaryDirectory(prefix="polar-sample-")
        cls.sample = os.path.join(cls.tmp.name, "population.json")
        with contextlib.redirect_stdout(io.StringIO()):
            assert cli.main(["synth", "--behind", "none", "-o", cls.sample]) == 0

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_previous_of_the_same_week_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p1 = os.path.join(d, "p1.json")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["starmap", "--synth", "12", "--at", "2026-12-12T23:59:59Z", "-o", p1]), 0)
            with contextlib.redirect_stderr(io.StringIO()) as e:
                rc = cli.main(["starmap", "--synth", "12", "--at", "2026-12-12T23:59:59Z", "-o", os.path.join(d, "p2.json"),
                               "--previous", p1])
            self.assertEqual(rc, 2)
            self.assertIn("earlier week", e.getvalue())

    def test_table_source_and_dir(self):
        SAMPLE = self.sample
        with tempfile.TemporaryDirectory() as d:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = cli.main(["starmap", "--table", SAMPLE, "--at", "2026-12-12T23:59:59Z", "--dir", d])
            self.assertEqual(rc, 0, err.getvalue())
            self.assertIn("print 2026-W50 at 2026-12-07T12:13:00Z", err.getvalue())
            with open(os.path.join(d, "starmap-2026-W50.json"), encoding="utf-8") as f:
                doc = json.load(f)
            self.assertTrue(doc["generated"])
            with open(SAMPLE, encoding="utf-8") as f:
                ids = {p["star_id"] for p in json.load(f)["people"]}
            self.assertTrue({s["star_id"] for s in doc["stars"]} <= ids)
            with contextlib.redirect_stderr(io.StringIO()) as e2:
                rc = cli.main(["starmap", "--table", SAMPLE, "--at", "2026-12-12T23:59:59Z", "--dir", d])
            self.assertEqual(rc, 2)
            self.assertIn("never rewritten", e2.getvalue())

    def test_records_source_matches_table_source(self):
        # the same people through the generator directly and through its explorer export give the same stars
        people = synth.population(12, 3)
        doc = table.build(people, as_of="2026-12-12T23:59:59Z", made_at="m", generated={"n": 12})
        a = starmap.build(starmap.people_from_table(doc)[0], "2026-12-12T23:59:59Z", made_at="m")
        b = starmap.build(starmap.people_from_records(people, "2026-12-12T23:59:59Z"), "2026-12-12T23:59:59Z", made_at="m")
        self.assertEqual(a["stars"], b["stars"])


if __name__ == "__main__":
    unittest.main()
