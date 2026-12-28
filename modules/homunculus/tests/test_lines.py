"""The guide's lines: the data, what is said when, and that no score is ever in it."""
import copy
import datetime
import json
import os
import re
import unittest

from homunculus import lines
from insights import keys
from insights.tests import helpers as I

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = {"arrival": [], "before_hand": ["horoscope"], "after_hand": ["horoscope", "hand"],
         "after_reveal": ["horoscope", "hand", "reveal"], "done": ["horoscope", "hand", "reveal", "journal"]}
HANDS = {"lingered": [4, 5, 4, 31, 6, 4, 5], "quick": [1, 1, 2, 1, 1, 2, 1], "even": [5, 6, 5, 7, 6, 5, 6]}
INSIGHTS = [
    {"id": "AA-ANIMA-STAGE", "title": "Where your anima stands", "text": "It weighs most on Helen.",
     "actions": ["Look at the images you are drawn to."]},
    {"id": "JY-PD", "title": "Your running pratyantardasha", "text": "The finest running period is Saturn's.",
     "actions": ["Use it for timing short things."], "timing": {"text": "Saturn pratyantardasha: 4 December 2026 to 6 February 2027."}},
    {"id": "NEXT-DIVERGENCES", "title": "Revisit the answers that disagree",
     "text": "Some answers disagree across exams: two of your SOI-R answers.", "actions": ["Go back to each pair."]},
]


def day(state="arrival", **over):
    d = {"account_id": "acct", "date": "2026-12-26", "local_hour": 12, "days_since_first_login": 30,
         "done": STEPS[state], "in_hand": False, "seconds_on_card": HANDS["lingered"],
         "insights": copy.deepcopy(INSIGHTS), "new_insights": [], "words": {"jyotish.mahadasha": "Saturn"}, "name": "Ash"}
    d.update(over)
    return d


def every_day():
    """Every state, week, hand, hour and new insight, over enough dates for every variant to have its turn."""
    for state in STEPS:
        for since in (0, 6, 7, 30):
            for hand in HANDS.values():
                for hour in (2, 12, 20):
                    for new in ([], ["AA-ANIMA-STAGE"], ["NEXT-DIVERGENCES"]):
                        for n in range(6):
                            date = (datetime.date(2026, 12, 26) + datetime.timedelta(n)).isoformat()
                            yield day(state, days_since_first_login=since, seconds_on_card=hand, local_hour=hour,
                                      new_insights=new, date=date, name="Ash" if n % 2 else "", reminder_unset=n == 5)


def spoken(out):
    return [l for l in out["lines"] + [out["idle"]["line"], out["invitation"]] + list(out["interface"].values()) if l]


class Data(unittest.TestCase):
    def test_matches_its_schema(self):
        import jsonschema
        with open(os.path.join(HERE, "..", "lines", "guide.schema.json"), encoding="utf-8") as f:
            schema = json.load(f)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(lines.GUIDE, schema)

    def test_ids_are_unique(self):
        ids = [l["id"] for l in lines.GUIDE["lines"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_no_line_holds_a_digit_or_asks_a_question(self):
        for l in lines.GUIDE["lines"]:
            self.assertNotRegex(lines.SLOT.sub("", l["text"]), r"[\d?%]", l["id"])

    def test_every_placeholder_resolves_and_names_something_real(self):
        rules, known = {r["id"] for r in I.rules()[0]}, keys.doc_keys()
        d = day(new_insights=["AA-ANIMA-STAGE"])
        for l in lines.GUIDE["lines"]:
            self.assertTrue(lines._fill(l["text"], d), l["id"])
            for ref in lines.SLOT.findall(l["text"]):
                if ref.startswith("insight.") and not ref.startswith("insight.new."):
                    self.assertIn(ref.split(".")[1], rules)
                if ref.startswith("profile."):
                    self.assertTrue(keys.key_known(ref.partition(".")[2], known), ref)
            if "insight" in l["when"]:
                self.assertIn(l["when"]["insight"], rules)


class Today(unittest.TestCase):
    def test_an_insight_without_a_title_is_only_said_to_be_new(self):
        out = lines.today(day("after_reveal", insights=[{"id": "X"}], new_insights=["X"]))
        self.assertEqual((out["invitation"]["id"], out["invitation"]["insight"]), ("invitation.new.plain.1", "X"))

    def test_every_line_has_its_turn(self):
        said = {l["id"] for d in every_day() for l in spoken(lines.today(d))}
        said.add(lines.today(day("after_reveal", insights=[{"id": "X"}], new_insights=["X"]))["invitation"]["id"])
        self.assertEqual({l["id"] for l in lines.GUIDE["lines"]} - said, set())

    def test_every_slot_and_state_has_a_line_with_nothing_to_go_on(self):
        """No insights, no words, no name: the plain lines carry the day."""
        slots = {"arrival": ["greeting"], "before_hand": ["greeting", "before_hand"],
                 "after_hand": ["greeting", "hand_reaction"], "after_reveal": ["greeting", "after_reveal"], "done": ["greeting"]}
        for d in every_day():
            d.update(insights=[], words={}, name="")
            out = lines.today(d)
            self.assertEqual([l["slot"] for l in out["lines"]], slots[out["state"]])
            self.assertTrue(out["idle"]["line"])
            self.assertEqual(set(out["interface"]), set(lines.THINGS))
            self.assertTrue(all(out["interface"].values()))
            for l in spoken(out):
                self.assertNotRegex(l["text"], r"[{}]|None")

    def test_a_line_with_an_unfilled_placeholder_is_dropped(self):
        self.assertIsNone(lines._fill("{insight.JY-PD.timing} Read on.", day(insights=[])))
        self.assertIsNone(lines._fill("Your {profile.jyotish.mahadasha} years.", day(words={})))
        self.assertIsNone(lines._fill("The {hand.longest_card} card.", day(seconds_on_card=[1] * 8 + [9])))
        self.assertIsNone(lines._fill("{name}, says the label.", day(name="")))

    def test_unknown_new_insights_say_nothing_of_what_is_new(self):
        d = day("after_reveal")
        self.assertIn("after_reveal", [l["slot"] for l in lines.today(d)["lines"]])     # [] is known: none
        del d["new_insights"]
        for hour, idle in ((2, "asleep"), (12, "at_rest")):
            out = lines.today(dict(d, local_hour=hour))
            self.assertEqual([l["slot"] for l in out["lines"]], ["greeting"])
            self.assertEqual(out["idle"]["state"], idle)

    def test_only_a_non_blank_string_without_braces_fills_a_placeholder(self):
        for bad in (7, "", "  ", "{name}", "a } b", ["T"], None):
            d = day(name=bad, insights=[{"id": "X", "title": bad}], new_insights=["X"])
            self.assertIsNone(lines._fill("{insight.new.title}.", d), repr(bad))
            if bad:
                self.assertIsNone(lines._fill("{name}.", d), repr(bad))
            lines.today(dict(d, done=STEPS["after_reveal"]))

    def test_silent_during_the_hand(self):
        out = lines.today(day("before_hand", in_hand=True, new_insights=["JY-PD"]))
        self.assertEqual(spoken(out), [])
        self.assertEqual(out["idle"]["state"], "watching")

    def test_the_first_week_is_its_own_register(self):
        week = {l["id"]: l["when"].get("week") for l in lines.GUIDE["lines"]}
        for d in every_day():
            other = "later" if d["days_since_first_login"] < 7 else "first"
            out = lines.today(d)
            self.assertNotIn(other, [week[l["id"]] for l in spoken(out)])
            self.assertTrue(all(week[l["id"]] for l in out["lines"]))

    def test_same_day_same_lines_and_the_next_day_another_variant(self):
        self.assertEqual(lines.today(day()), lines.today(day()))
        self.assertNotEqual(lines.today(day())["lines"], lines.today(day(date="2026-12-27"))["lines"])

    def test_one_reaction_keyed_on_time_on_card(self):
        for kind, seconds in HANDS.items():
            got = [l["id"] for l in lines.today(day("after_hand", seconds_on_card=seconds))["lines"] if l["slot"] == "hand_reaction"]
            self.assertEqual(len(got), 1)
            self.assertTrue(got[0].startswith("hand_reaction.%s.later" % kind))
        self.assertIn("fourth", lines._fill("The {hand.longest_card} card", day()))
        self.assertEqual([l["slot"] for l in lines.today(day("after_hand", seconds_on_card=None))["lines"]], ["greeting"])

    def test_idle(self):
        cases = [(dict(local_hour=2), "asleep"), (dict(local_hour=23), "asleep"), (dict(local_hour=20), "reading"),
                 (dict(local_hour=12), "at_rest"), (dict(done=STEPS["done"]), "turning_page"),
                 (dict(local_hour=2, new_insights=["JY-PD"]), "pressed_to_glass")]
        for over, state in cases:
            self.assertEqual(lines.today(day(**over))["idle"]["state"], state)

    def test_invitation_has_a_reason_or_is_not_made(self):
        def inv(state="after_reveal", **over):
            i = lines.today(day(state, **over))["invitation"]
            return i and (i["reason"], i["insight"])
        self.assertEqual(inv(new_insights=["JY-PD"]), ("new_insight", "JY-PD"))
        self.assertEqual(inv(), ("lingered", None))
        self.assertEqual(inv(days_since_first_login=7, name=""), ("unnamed", None))
        self.assertEqual(inv("done", new_insights=["GONE"]), None)
        self.assertEqual(inv("arrival", new_insights=["JY-PD"]), None)
        self.assertEqual(inv(seconds_on_card=HANDS["even"]), None)


class NoScores(unittest.TestCase):
    MARK = 7391

    def test_numbers_beside_the_words_reach_no_line(self):
        for d in every_day():
            clean = lines.today(d)
            for i in d["insights"]:
                i.update(strength=self.MARK, rank=self.MARK, fidelity=self.MARK, percentile=self.MARK,
                         inputs={"raadsr.total": self.MARK})
            d["words"].update({"raadsr.total": self.MARK, "qcae.cognitive": str(self.MARK)})
            d.update({"raadsr.total": self.MARK, "scores": {"soir.behavior": self.MARK}, "percentiles": [self.MARK]})
            out = lines.today(d)
            self.assertEqual(out, clean)
            self.assertNotRegex(json.dumps(out), r"%d|raadsr|qcae|soir\.|percentile|strength" % self.MARK)

    def test_a_number_under_a_key_a_line_reads_drops_the_line(self):
        for value in (self.MARK, str(self.MARK), 0.5):
            for n in range(6):
                out = lines.today(day(words={"jyotish.mahadasha": value}, date="2026-12-%d" % (20 + n)))
                self.assertNotIn(str(value), json.dumps(out))

    def test_on_a_whole_engine_result_only_engine_text_brings_digits(self):
        """The real insights result, machine fields and all, for every insight as the new one."""
        fired = list(I.fired(I.run(I.SAMPLE_FULL)).values())
        self.assertTrue(fired)
        for new in fired:
            for state in STEPS:
                texts = [l["text"] for l in spoken(lines.today(day(state, insights=fired, new_insights=[new["id"]])))]
                for t in texts:
                    for i in fired:
                        for words in [i["title"], i["text"], (i.get("timing") or {}).get("text")]:
                            t = t.replace(words or "\0", "")
                    self.assertIsNone(re.search(r"\d", t), t)


if __name__ == "__main__":
    unittest.main()
