"""Reflection: the data, how today's exercise is chosen, and what never reaches the screen."""
import datetime
import json
import os
import re
import unittest
import unittest.mock

from insights import keys
from insights.tests import helpers as I
from reflection import select

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = select.MAPPING["rows"]
SIGNALS = [s for r in ROWS for v in r["when"].values() if v is not True for s in v]
INSIGHTS = sorted({s["insight"] for s in SIGNALS if "insight" in s})
PROFILE = sorted({s["profile"] for s in SIGNALS if "profile" in s})


def day(**over):
    d = {"account_id": "acct", "date": "2026-12-27", "insights": []}
    d.update(over)
    return d


def dates(n=40):
    return [(datetime.date(2026, 12, 27) + datetime.timedelta(i)).isoformat() for i in range(n)]


def hand(line, slow=20000):
    """Seven timed cards, the slow one on the line."""
    exam, item = next(k for k, v in select.LINES.items() if v == line)
    return [{"exam": "x", "item": str(i), "ms_on_card": 4000} for i in range(6)] + \
           [{"exam": exam, "item": item, "ms_on_card": slow}]


PROMPT = {"id": "D-QCAE-RAADS-3", "text": "Two answers point different ways.", "input": "short_text", "explanation": None}


def every_day():
    for insights in [[]] + [[i] for i in INSIGHTS] + [INSIGHTS]:
        for extra in ({}, {"prompts": [PROMPT]}, {"hand": hand("BONDS")}):
            for date in dates(6):
                yield day(insights=insights, date=date, **extra)


class Data(unittest.TestCase):
    def test_matches_its_schema(self):
        import jsonschema
        for name in ("exercises", "mapping"):
            with open(os.path.join(HERE, "..", name + ".json"), encoding="utf-8") as f:
                data = json.load(f)
            with open(os.path.join(HERE, "..", name + ".schema.json"), encoding="utf-8") as f:
                schema = json.load(f)
            jsonschema.Draft202012Validator.check_schema(schema)
            jsonschema.validate(data, schema)

    def test_the_table_is_whole(self):
        self.assertEqual([r["id"] for r in ROWS], ["row-%d" % n for n in range(1, 28)])

    def test_worded_text_must_say_where_it_is_from(self):
        import jsonschema
        with open(os.path.join(HERE, "..", "exercises.schema.json"), encoding="utf-8") as f:
            valid = jsonschema.Draft202012Validator(json.load(f)).is_valid
        with open(os.path.join(HERE, "..", "exercises.json"), encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(valid(json.loads(text)))
        for bad in (None, "", "missing"):
            data = json.loads(text)
            step = data["exercises"][0]["steps"][0]
            step["wording_from"] = bad
            if bad == "missing":
                del step["wording_from"]
            self.assertFalse(valid(data), bad)
        for bad in ({}, {"title": ""}):
            data = json.loads(text)
            data["exercises"][0]["source"] = bad
            self.assertFalse(valid(data), bad)

    def test_every_exercise_named_exists(self):
        for entry in ROWS + [select.MAPPING["open_prompt"]]:
            self.assertIn(entry["first"], select.EXERCISES)
            self.assertIn(entry["second"], select.EXERCISES)

    def test_a_prompt_is_empty_exactly_where_the_owner_supplies_it(self):
        for e in select.EXERCISES.values():
            for s in e["steps"]:
                self.assertEqual(not s["prompt"], s["wording_status"] == "owner_to_supply", e["id"])

    def test_every_insight_and_profile_key_is_real(self):
        self.assertEqual(set(INSIGHTS) - {r["id"] for r in I.rules()[0]}, set())
        with open(os.path.join(keys.REPO, "modules", "profile", "uprofile", "registry", "axes.json"),
                  encoding="utf-8") as f:
            registry = {a["key"] for a in json.load(f)["axes"]}
        self.assertEqual(set(PROFILE) - registry, set())


class Today(unittest.TestCase):
    def setUp(self):  # the table's logic is tested as it will run once the owner approves it
        patch = unittest.mock.patch.dict(select.MAPPING, status="approved")
        patch.start()
        self.addCleanup(patch.stop)

    def test_every_prompt_returned_has_wording(self):
        for d in every_day():
            out = select.today(d)
            self.assertTrue(all(s["prompt"] and s["fields"] for s in out["steps"]), out["id"])

    def test_nothing_on_gives_the_default_row(self):
        out = select.today(day())
        self.assertEqual((out["id"], out["reason"]), ("activity_plan", "row-27"))
        self.assertEqual(set(out), {"id", "title", "minutes", "steps", "reason"})
        self.assertEqual(select.today(day(insights=["BL-DSM-8-HIGH"]))["reason"], "row-27")  # both unworded

    def test_an_insight_turns_its_row_on(self):
        out = select.today(day(insights=["QCAE-PT-LOW"]))
        self.assertEqual(out["reason"], "row-23")
        self.assertEqual(out["id"], "request_script")

    def test_same_day_same_exercise_and_other_days_vary(self):
        over = dict(insights=["BL-DSM-7-HIGH", "QCAE-PT-LOW", "JOURNAL-SPARSE"])
        self.assertEqual(select.today(day(**over)), select.today(day(**over)))
        self.assertGreater(len({select.today(day(date=x, **over))["id"] for x in dates()}), 1)

    def test_yesterdays_is_not_repeated_when_another_qualifies(self):
        for x in dates():
            yesterday = (datetime.date.fromisoformat(x) - datetime.timedelta(1)).isoformat()
            over = dict(date=x, insights=["BL-DSM-7-HIGH", "QCAE-PT-LOW"])
            first = select.today(day(**over))["id"]
            self.assertNotEqual(select.today(day(done={yesterday: [first]}, **over))["id"], first)

    def test_the_second_is_offered_after_the_first(self):
        out = select.today(day(insights=["BL-DSM-7-HIGH"], done={"2026-12-26": ["bulls_eye"]}))
        self.assertEqual((out["id"], out["reason"]), ("activity_record", "row-14"))

    def test_the_only_one_is_repeated(self):
        self.assertEqual(select.today(day(done={"2026-12-26": ["activity_plan"]}))["id"], "activity_plan")

    def test_profile_rows_are_off(self):
        """A profile key in the input changes nothing, and no row is reached by one."""
        words = {k: "high" for k in PROFILE}
        self.assertEqual(select.today(day(words=words)), select.today(day()))
        for r in ROWS[:-1]:
            (mode, signals), = r["when"].items()
            if mode == "all" or all("profile" in s for s in signals):
                self.assertFalse(select._on(r, set(INSIGHTS)), r["id"])

    def test_an_open_prompt_goes_first(self):
        out = select.today(day(insights=["QCAE-PT-LOW"], prompts=[PROMPT]))
        self.assertEqual((out["id"], out["reason"]), ("abc_log", "open_prompt"))  # check_facts is unworded
        explained = dict(PROMPT, explanation="Because.")
        self.assertEqual(select.today(day(insights=["QCAE-PT-LOW"], prompts=[explained]))["reason"], "row-23")

    def test_the_hesitated_card_points_to_a_row(self):
        out = select.today(day(insights=["QCAE-PT-LOW"], hand=hand("FITS")))
        self.assertEqual((out["id"], out["reason"]), ("toward_away", "row-21"))
        self.assertEqual(select.today(day(insights=["QCAE-PT-LOW"], hand=hand("FITS", slow=5000)))["reason"], "row-23")
        self.assertEqual(select.today(day(hand=hand("SENSES")))["reason"], "row-17")
        self.assertEqual(select.today(day(hand=hand("EASE")))["reason"], "row-27")  # row 15 is unworded
        # row 8 needs its insight as well as the line
        self.assertEqual(select.today(day(hand=hand("STRESS")))["reason"], "row-16")
        self.assertIn(select.today(day(insights=["RAADSR-TOTAL"], hand=hand("STRESS")))["reason"], ("row-8", "row-16"))


class Screen(unittest.TestCase):
    def setUp(self):  # the table's logic is tested as it will run once the owner approves it
        patch = unittest.mock.patch.dict(select.MAPPING, status="approved")
        patch.start()
        self.addCleanup(patch.stop)

    def test_no_method_family_or_source(self):
        for d in every_day():
            text = json.dumps(select.today(d))
            self.assertIsNone(re.search(r"(?i)\b(dbt|cbt|aba|act)\b|therapy|treatment", text))
            self.assertNotRegex(text, r'"(family|source|primary_text|wording_from|wording_status|range_note)":|[Tt]he source')
        for x in select.EXERCISES.values():   # worded or not, as it would be shown
            text = json.dumps(select._screen(x, "row-1"))
            self.assertIsNone(re.search(r"(?i)\b(dbt|cbt|aba|act)\b|therapy|treatment|range_note|the source", text), x["id"])

    def test_no_score_from_the_input(self):
        mark = 7391
        for d in every_day():
            clean = select.today(d)
            d.update({"strength": mark, "scores": {"raadsr.total": mark}, "words": {"qcae.cognitive": mark}})
            for c in d.get("hand", []):
                c["answer"] = mark
            self.assertEqual(select.today(d), clean)
            self.assertNotIn(str(mark), json.dumps(clean))



class Proposed(unittest.TestCase):
    def test_while_the_table_is_proposed_only_the_default_row_chooses(self):
        patch = unittest.mock.patch.dict(select.MAPPING, status="proposed")
        patch.start()
        self.addCleanup(patch.stop)
        fired = [s["insight"] for r in ROWS for v in r["when"].values() if isinstance(v, list)
                 for s in v if "insight" in s]
        got = select.today(day(insights=fired, prompts=[{"id": "p", "text": "t", "input": "short_text", "explanation": None}]))
        default = [r["id"] for r in ROWS if "none_of_the_above" in r["when"]]
        self.assertIn(got["reason"], default)

if __name__ == "__main__":
    unittest.main()
