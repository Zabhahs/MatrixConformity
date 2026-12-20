"""soir/readings.py: the norm position worked out from the answers and the About you facts a take points to
(T8 of docs/OPEN-ITEMS.md); the facets and the gap from the answers."""
import unittest

from descent.passage import ABOUT_YOU, Essence
from soir import observe, readings

AT = "2026-06-01T00:00:00Z"
ANSWERS = {str(i): (i % 9) + 1 for i in range(1, 10)}


def take(facts):
    inp = {"responses": ANSWERS, "observed_at": AT, "profile_values": facts}
    block = observe.build(inp)
    return block, Essence(module="soir", take=block["observation"], answers={
        readings.INSTRUMENT: {k: v for k, v in block["extra"]["item_codes"].items()}, **({ABOUT_YOU: facts} if facts else {})})


class NormPosition(unittest.TestCase):
    def test_the_position_equals_what_the_scorer_made(self):
        for facts in ({"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"},
                      {"subject.birth.date": "1990-01-01", "subject.gender_identity": "non-binary",
                       "subject.sex_at_birth": "male"},
                      {"subject.birth.date": "1990-01-01"},
                      {"subject.birth.date": "1950-01-01"}):
            block, ess = take(facts)
            made = {k: v for k, v in block["values"].items() if k in readings.POSITION_KEYS}
            self.assertTrue(made, facts)
            got = readings.work_out(ess)
            self.assertEqual({k: v for k, v in got.items() if k in readings.POSITION_KEYS}, made, facts)

    def test_no_birth_date_gives_no_position(self):
        block, ess = take({"subject.gender_identity": "woman"})
        self.assertFalse([k for k in readings.work_out(ess) if k.startswith("soir.norm.")])

    def test_a_birth_date_after_the_take_is_refused_in_the_scorers_words(self):
        block, ess = take({"subject.birth.date": "2027-01-01"})
        got = readings.work_out(ess)
        self.assertEqual(got["soir.norm.refused"], block["values"]["soir.norm.refused"])
        self.assertNotIn("soir.norm.sex", got)

    def test_a_take_that_stored_its_row_keeps_it_and_gets_the_published_mean(self):
        block, ess = take({"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"})
        ess.values = {k: v for k, v in block["values"].items() if k.startswith("soir.norm.") and "mean" not in k}
        ess.answers.pop(ABOUT_YOU)  # an old take points to nothing
        got = readings.work_out(ess)
        self.assertEqual({k: v for k, v in got.items() if k.startswith("soir.norm.mean.") and not k.endswith("global")},
                         {k: v for k, v in block["values"].items() if k.startswith("soir.norm.mean.")
                          and not k.endswith("global")})
        self.assertFalse([k for k in got if k.startswith("soir.norm.") and "mean" not in k])


if __name__ == "__main__":
    unittest.main()
