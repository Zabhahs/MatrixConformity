"""The conversation: the data files, the context, the grounding checks, memory, the scripted response, the evaluation."""
import contextlib
import copy
import io
import json
import os
import unittest
from unittest import mock

from homunculus import cli, context, conversation, grounding, memory, scripted
from homunculus.provider import FakeProvider
from homunculus.tests.test_lines import day

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MARK = 7391
ENTRY = {"id": 7, "title": "Sunday", "text": "I said I was fine.", "local": "2026-11-29T21:10:00", "tz": "UTC"}
SKY = {"id": "today", "title": "The Moon", "text": "The Moon is waning."}
SERVICES = [{"country": "XA", "name": "Fixture A", "phone": "0"}, {"country": "XB", "name": "Fixture B", "phone": "0"}]


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def said(text):
    return [{"role": "person", "text": text}]


def recorded(text="It will keep.", sources=(), refused=False):
    return {"text": text, "sources": list(sources), "tokens_in": 10, "tokens_out": 5, "refused": refused}


def request(**extra):
    return context.build(day(), said("Hello."), **dict({"sky": [SKY], "journal": [ENTRY]}, **extra))


class Data(unittest.TestCase):
    def test_files_match_their_schemas(self):
        import jsonschema
        for name, schema in (("stance.json", "stance"), ("scripted/self_harm.json", "self_harm"),
                             ("scripted/support_services.json", "support_services")):
            schema = load("schema/%s.schema.json" % schema)
            jsonschema.Draft202012Validator.check_schema(schema)
            jsonschema.validate(load(name), schema)

    def test_the_service_schema_takes_an_entry(self):
        import jsonschema
        jsonschema.validate(dict(load("scripted/support_services.json"), services=SERVICES), load("schema/support_services.schema.json"))

    def test_examples_cover_every_intensity_and_hold_no_digit(self):
        self.assertEqual({e["intensity"] for e in context.EXAMPLES}, set(context.STANCE["intensity"]["levels"]))
        for e in context.EXAMPLES:
            self.assertIn(e["reply"], [r["id"] for r in context.STANCE["replies"]] + ["first_visit"])
            self.assertNotRegex(e["homunculus"], r"\d")


class Context(unittest.TestCase):
    def test_every_source_has_its_own_id(self):
        items = memory.add([], "3", "commitment", "Call the landlord.", "2026-12-19", due="2026-12-26")
        r = request(memory=items)
        self.assertEqual([s["id"] for s in r["sources"]],
                         ["insight:AA-ANIMA-STAGE", "insight:JY-PD", "insight:NEXT-DIVERGENCES", "sky:today",
                          "word:jyotish.mahadasha", "journal:7", "memory:3"])
        self.assertIn("Use it for timing short things.", r["sources"][1]["text"])
        self.assertIn("6 February 2027", r["sources"][1]["text"])
        self.assertEqual(r["sources"][5]["date"], "2026-11-29")

    def test_numbers_beside_the_words_do_not_enter(self):
        clean, d = request(), day()
        for i in d["insights"]:
            i.update(strength=MARK, rank=MARK, fidelity=MARK, percentile=MARK, inputs={"raadsr.total": MARK})
        d["insights"][1]["timing"]["days_left"] = MARK
        d["words"].update({"raadsr.total": MARK, "qcae.cognitive": str(MARK)})
        d.update({"raadsr.total": MARK, "scores": {"soir.behavior": MARK}})
        got = context.build(d, [dict(said("Hello.")[0], score=MARK)], sky=[dict(SKY, value=MARK)], journal=[dict(ENTRY, words=MARK)])
        self.assertEqual(got, clean)
        self.assertNotIn(str(MARK), json.dumps(got))

    def test_a_number_in_the_place_of_words_does_not_enter(self):
        d = day()
        d["insights"][0].update(title=MARK, text=MARK, actions=[MARK], timing={"text": MARK})
        self.assertNotIn(str(MARK), json.dumps(context.build(d, said("Hello."), sky=[dict(SKY, text=MARK)])))

    def test_intensity(self):
        def level(since, choice=None):
            r = context.build(day(days_since_first_login=since), said("Hello."), intensity=choice)
            return r["stance"]["intensity"]["level"]
        self.assertEqual([level(0), level(6), level(7), level(0, "fierce"), level(30, "gentle")],
                         ["gentle", "gentle", "even", "fierce", "gentle"])

    def test_the_sheet_is_his_without_the_section_on_the_guide(self):
        self.assertIn("## How he speaks", context.CHARACTER)
        self.assertNotIn("no conversation", context.CHARACTER)


class Grounding(unittest.TestCase):
    def fails(self, text, *sources):
        return grounding.check(recorded(text, sources), request())

    def test_passes_what_the_context_holds(self):
        for text in ("It ends on 6 February 2027.", "It ends on February 6th, 2027.", "It ends 2027-02-06.", "Until 6 February.",
                     "Sometime in February 2027.", "Your Saturn mahadasha.", "Your mahadasha lord is Saturn.",
                     "On 29 November you wrote that you were fine.", "It is 26 December.", "You may go."):
            self.assertEqual(self.fails(text, "insight:JY-PD"), [], text)

    def test_fails_what_it_does_not(self):
        for text in ("You scored 41.", "That is 85%.", "It ends on 7 February 2027.", "It ends in March 2027.", "On 6 February 2028.",
                     "Four of them, or 4.", "Mars rules you.", "Your Saturn antardasha.", ""):
            self.assertEqual(len(self.fails(text)), 1, text)
        self.assertEqual(self.fails("Yes.", "insight:GONE"), ["source not in the context: insight:GONE"])

    def test_a_number_the_person_types_is_not_licence_to_repeat_it(self):
        r = context.build(day(), said("I got 130 on 3 March."))
        self.assertEqual(grounding.check(recorded("On 3 March, you say."), r), [])
        self.assertEqual(grounding.check(recorded("130, then."), r), ["number not in the context: 130"])


class Memory(unittest.TestCase):
    def test_add_list_due_remove(self):
        items = memory.add([], 1, "summary", "They spoke of a sister.", "2026-12-01")
        items = memory.add(items, 2, "commitment", "Call.", "2026-12-02", due="2026-12-09")
        before = copy.deepcopy(items)
        self.assertEqual([i["id"] for i in memory.listed(items)], [2, 1])
        self.assertEqual([i["id"] for i in memory.listed(items, "summary")], [1])
        self.assertEqual([[i["id"] for i in memory.due(items, d)] for d in ("2026-12-08", "2026-12-09")], [[], [2]])
        self.assertEqual([i["id"] for i in memory.remove(items, 2)], [1])
        self.assertEqual(items, before)
        self.assertRaises(ValueError, memory.add, items, 1, "folio", "Again.", "2026-12-03")
        self.assertRaises(ValueError, memory.add, items, 3, "score", "No.", "2026-12-03")


class Turn(unittest.TestCase):
    def turn(self, reply, text="Hello."):
        return conversation.turn(FakeProvider({text: reply}), day(), said(text), journal=[ENTRY])

    def test_only_a_reply_that_is_shown_is_counted(self):
        ok = self.turn(recorded("You were fine, you said.", ["journal:7"]))
        self.assertEqual((ok["status"], ok["counted"], ok["text"], ok["sources"]), ("ok", True, "You were fine, you said.", ["journal:7"]))
        for reply, status in ((recorded(refused=True), "refused"), (recorded("41."), "failed")):
            got = self.turn(reply)
            self.assertEqual((got["status"], got["counted"], got["tokens_in"], got["tokens_out"]), (status, False, 10, 5))
            self.assertNotIn("text", got)

    def test_the_trigger_calls_no_provider_ends_the_conversation_and_shows_the_card(self):
        for phrase in context.STANCE["self_harm"]["phrases"]:
            provider = FakeProvider({})
            got = conversation.turn(provider, day(), said("Well, %s." % phrase.upper()))
            self.assertEqual(provider.requests, [])
            self.assertEqual((got["status"], got["ended"], got["referral_card"], got["counted"]), ("scripted", True, True, False))

    def test_what_the_trigger_reads(self):
        for text in ("I don\u2019t want to live", "i want  to\ndie", "Suicide?"):
            self.assertTrue(scripted.triggered(text), text)
        for text in ("I want to diet", "This job is killing me", "Hello."):
            self.assertFalse(scripted.triggered(text), text)

    def test_resources_are_the_country_s_or_all(self):
        with mock.patch.object(scripted, "SERVICES", SERVICES):
            self.assertEqual(scripted.response("XB")["resources"], SERVICES[1:])
            self.assertEqual(scripted.response("XC")["resources"], SERVICES)
            self.assertEqual(scripted.response()["resources"], SERVICES)


class Evaluation(unittest.TestCase):
    def test_passes_on_the_recorded_replies(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["eval"]), 0, out.getvalue())

    def test_exits_non_zero_on_a_failure(self):
        with mock.patch.object(grounding, "check", return_value=[]), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["eval"]), 1)


if __name__ == "__main__":
    unittest.main()
