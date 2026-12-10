import unittest

from anima_animus import routing
from anima_animus.config import Config
from anima_animus.tests.helpers import cfg


def inp(**kw):
    return routing.normalise_inputs(kw)


def R(c=None, polarity=None, **kw):
    return routing.route(inp(**kw), c or cfg(), polarity=polarity)


class CaseTable(unittest.TestCase):
    """The case table of docs/modules/anima-animus.md, Routing."""

    def check(self, r, operative, basis, divergent_steps):
        self.assertEqual(r["operative"], operative)
        self.assertEqual(r["basis"], basis)
        self.assertEqual(r["divergent_steps"], divergent_steps)
        self.assertEqual(r["divergent"], bool(divergent_steps))

    def test_straight_man_masculine(self):
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="man",
                     orientation="heterosexual", presentation=2), "anima", 2, [])

    def test_straight_woman_feminine(self):
        self.check(R(sex_at_birth="female", sex_now="female", gender_identity="woman",
                     orientation="heterosexual", presentation=6), "animus", 2, [])

    def test_straight_man_feminine(self):
        # The table lists 3, 4, 6; step 5 (sex now male) also gives the anima.
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="man",
                     orientation="heterosexual", presentation=6), "animus", 2, [3, 4, 5, 6])

    def test_gay_man_masculine_prefers_masculine(self):
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="man", orientation="homosexual",
                     presentation=2, partner_presentation=2), "animus", 1, [2, 4, 5, 6])

    def test_gay_man_masculine_prefers_feminine(self):
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="man", orientation="homosexual",
                     presentation=2, partner_presentation=6), "anima", 1, [3])

    def test_gay_man_feminine_prefers_masculine(self):
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="man", orientation="homosexual",
                     presentation=6, partner_presentation=2), "animus", 1, [4, 5, 6])

    def test_lesbian_feminine_prefers_masculine(self):
        self.check(R(sex_at_birth="female", sex_now="female", gender_identity="woman",
                     orientation="homosexual", presentation=6, partner_presentation=2), "animus", 1, [3])

    def test_lesbian_masculine_prefers_feminine(self):
        self.check(R(sex_at_birth="female", sex_now="female", gender_identity="woman",
                     orientation="homosexual", presentation=2, partner_presentation=6), "anima", 1, [4, 5, 6])

    def test_bisexual_no_preference(self):
        r = R(sex_at_birth="female", sex_now="female", gender_identity="woman", orientation="bisexual",
              presentation=2, partner_presentation=4)
        self.check(r, "anima", 2, [4, 5, 6])
        self.assertIsNone(r["steps"][3])

    def test_straight_trans_woman_feminine(self):
        self.check(R(sex_at_birth="male", sex_now="female", gender_identity="woman",
                     orientation="heterosexual", presentation=6), "animus", 2, [6])
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="woman",
                     orientation="heterosexual", presentation=6), "animus", 2, [5, 6])

    def test_lesbian_trans_woman_prefers_feminine(self):
        self.check(R(sex_at_birth="male", sex_now="female", gender_identity="woman", orientation="homosexual",
                     presentation=6, partner_presentation=6), "anima", 1, [2, 4, 5])

    def test_straight_trans_man_masculine(self):
        self.check(R(sex_at_birth="female", sex_now="male", gender_identity="man",
                     orientation="heterosexual", presentation=2), "anima", 2, [6])

    def test_non_binary_neutral(self):
        self.check(R(sex_at_birth="male", sex_now="male", gender_identity="non-binary", orientation="other",
                     presentation=4), "anima", 5, [])
        self.check(R(sex_at_birth="female", gender_identity="non-binary", presentation=4), "animus", 6, [])

    def test_asexual(self):
        self.check(R(sex_at_birth="male", gender_identity="man", orientation="asexual", presentation=6),
                   "animus", 2, [4, 6])
        self.check(R(sex_at_birth="male", gender_identity="man", orientation="asexual"), "anima", 4, [])

    def test_all_unknown(self):
        r = R()
        self.check(r, "both", 7, [])
        self.assertEqual([r["steps"][k] for k in range(1, 7)], [None] * 6)


class Determinations(unittest.TestCase):
    def test_same_sex_figure(self):
        r = R(sex_at_birth="male", gender_identity="man", orientation="homosexual",
              presentation=2, partner_presentation=2)
        self.assertTrue(r["same_sex_figure"])
        self.assertEqual(r["eros"], "animus")
        self.assertEqual(r["compensatory"], "anima")
        self.assertEqual(r["classical"], "anima")
        r = R(sex_at_birth="male", gender_identity="man", presentation=2)
        self.assertFalse(r["same_sex_figure"])

    def test_same_sex_unknown_without_own_gender(self):
        self.assertIsNone(R(presentation=2)["same_sex_figure"])


class Configurable(unittest.TestCase):
    GAY_CONFORMING = dict(sex_at_birth="male", sex_now="male", gender_identity="man", orientation="homosexual",
                          presentation=2, partner_presentation=2)
    STRAIGHT_MAN_FEMININE = dict(sex_at_birth="male", sex_now="male", gender_identity="man",
                                 orientation="heterosexual", presentation=6)

    def test_default_order_is_written_order(self):
        c = cfg()
        self.assertEqual(c.step_order(), [1, 2, 3, 4, 5, 6])
        self.assertEqual(c.status["c1"]["status"], "proposed")
        self.assertEqual(c.status["c2"]["status"], "proposed")

    def test_c2_compensation_first(self):
        r = R(cfg(c2="compensation_first"), **self.GAY_CONFORMING)
        self.assertEqual((r["operative"], r["basis"]), ("anima", 2))
        self.assertEqual(r["divergent_steps"], [1, 3])

    def test_c2_plural(self):
        r = R(cfg(c2="plural"), **self.GAY_CONFORMING)
        self.assertEqual(r["operative"], "both")
        self.assertTrue(r["plural_both"])
        self.assertEqual(r["basis"], 1)
        self.assertTrue(r["divergent"])
        # Plural only acts when eros and compensatory disagree.
        r = R(cfg(c2="plural"), sex_at_birth="male", gender_identity="man", orientation="heterosexual",
              presentation=2)
        self.assertEqual(r["operative"], "anima")

    def test_c1_identity(self):
        c = cfg(c1="identity")
        self.assertEqual(c.step_order(), [1, 3, 4, 2, 5, 6])
        r = R(c, **self.STRAIGHT_MAN_FEMININE)
        self.assertEqual((r["operative"], r["basis"]), ("anima", 3))
        self.assertEqual(r["divergent_steps"], [2])
        self.assertEqual(cfg(c1="identity", c2="compensation_first").step_order(), [4, 2, 1, 3, 5, 6])

    def test_conscious_position_from_polarity(self):
        c = cfg(conscious_position="polarity_self")
        # Presentation says masculine (anima); the self polarity read says feminine.
        r = R(c, polarity={"self": 0.9}, sex_at_birth="male", gender_identity="man", presentation=2)
        self.assertEqual((r["operative"], r["basis"]), ("animus", 2))
        # Inside the neutral band: step 2 gives no answer.
        r = R(c, polarity={"self": 0.5}, sex_at_birth="male", gender_identity="man", presentation=2)
        self.assertEqual((r["operative"], r["basis"]), ("anima", 4))
        # Missing polarity: presentation is used.
        r = R(c, polarity={}, sex_at_birth="male", gender_identity="man", presentation=6)
        self.assertEqual(r["steps"][2], "animus")
        self.assertIn("missing", r["step_notes"][2])

    def test_conscious_position_masculine_high(self):
        c = cfg(conscious_position="polarity_observer", polarity_feminine_high=False)
        r = R(c, polarity={"observer": 0.9}, gender_identity="woman")
        self.assertEqual(r["steps"][2], "anima")


class Inputs(unittest.TestCase):
    def test_bad_inputs(self):
        for kw in ({"sex_at_birth": "m"}, {"presentation": 8}, {"presentation": 2.5}, {"orientation": "x"}):
            with self.assertRaises(routing.InputError):
                inp(**kw)

    def test_defaults_and_strings(self):
        i = inp(presentation="3", gender_identity="Non-Binary")
        self.assertEqual(i["presentation"], 3)
        self.assertEqual(i["gender_identity"], "non-binary")
        self.assertEqual(i["sex_now"], "unknown")


if __name__ == "__main__":
    unittest.main()
