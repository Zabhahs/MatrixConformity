"""Condition language: parsing and evaluation."""
import unittest

from insights import expr, profile

from .helpers import ctx_for


def snap(values, **obs):
    data = {"as_of": "2027-01-01", "modules": {}}
    for k, v in values.items():
        mod = k.split(".")[0]
        block = data["modules"].setdefault(mod, {"observation": dict(obs.get(mod, {})), "values": {}})
        block["values"][k] = v
    return profile.Snapshot(data)


def ev(text, s):
    return expr.evaluate(expr.parse(text), ctx_for(s))


class TestParse(unittest.TestCase):
    def test_precedence(self):
        s = snap({})
        self.assertEqual(ev("1 + 2 * 3", s), 7)
        self.assertEqual(ev("(1 + 2) * 3", s), 9)
        self.assertEqual(ev("-2 + 5", s), 3)
        self.assertTrue(ev("1 < 2 and not 2 < 1", s))
        self.assertTrue(ev("false or 3 >= 3", s))

    def test_lists_and_in(self):
        s = snap({"pas.ei.primitive": "E+"})
        self.assertTrue(ev("pas.ei.primitive in ['E', 'E+']", s))
        self.assertTrue(ev("pas.ei.primitive not in ['I', 'I+']", s))

    def test_parse_errors(self):
        for bad in ("1 +", "(1", "a.b ==", "foo(", "1 2"):
            with self.assertRaises(expr.ParseError, msg=bad):
                expr.parse(bad)

    def test_unknown_function(self):
        with self.assertRaises(expr.ParseError):
            ev("nosuchfn(1)", snap({}))

    def test_keys_and_thresholds_found(self):
        node = expr.parse("item_mean(qcae.cognitive) >= T.qcae_item_high and has(raadsr.total)")
        self.assertEqual(expr.keys_in(node), {"qcae.cognitive"})
        self.assertEqual(expr.all_keys(node), {"qcae.cognitive", "raadsr.total"})
        self.assertEqual(expr.thresholds_in(node), {"qcae_item_high"})
        self.assertEqual(expr.calls_in(node), {"item_mean", "has"})


class TestEvaluate(unittest.TestCase):
    def test_key_value_and_threshold(self):
        s = snap({"raadsr.social_relatedness": 40})
        self.assertTrue(ev("raadsr.social_relatedness >= T.raadsr_sr_cut", s))
        self.assertEqual(ev("T.raadsr_sr_cut", s), 31)

    def test_missing_key_raises_missing(self):
        with self.assertRaises(expr.Missing) as cm:
            ev("raadsr.total > 1", snap({}))
        self.assertEqual(cm.exception.key, "raadsr.total")

    def test_null_threshold_raises_undefined(self):
        with self.assertRaises(expr.Undefined):
            ev("T.pas_indirect", snap({}))

    def test_short_circuit_skips_missing(self):
        s = snap({"qcae.cognitive": 50})  # qcae.total is a removed key since group 3 of the storage change
        self.assertFalse(ev("qcae.cognitive > 100 and raadsr.total > 1", s))
        self.assertTrue(ev("qcae.cognitive > 1 or raadsr.total > 1", s))

    def test_item_mean_and_frac(self):
        s = snap({"qcae.cognitive": 57, "qcae.affective": 24})
        self.assertAlmostEqual(ev("item_mean(qcae.cognitive)", s), 3.0)
        self.assertAlmostEqual(ev("item_mean(qcae.affective)", s), 2.0)
        self.assertAlmostEqual(ev("frac(qcae.cognitive)", s), (57 - 19) / (76 - 19))

    def test_ramp_clamp_if(self):
        s = snap({})
        self.assertEqual(ev("ramp(5, 0, 10)", s), 0.5)
        self.assertEqual(ev("ramp(-1, 0, 10)", s), 0)
        self.assertEqual(ev("ramp(20, 0, 10)", s), 1)
        self.assertEqual(ev("clamp(2, 0, 1)", s), 1)
        self.assertEqual(ev("if(1 > 0, 'a', 'b')", s), "a")

    def test_pas_functions(self):
        s = snap({"pas.ei.primitive": "E", "pas.ei.compensation": "c", "pas.ei.modification": "u",
                  "pas.rf.primitive": "F+", "pas.rf.compensation": "u", "pas.rf.modification": "c",
                  "pas.au.primitive": "A", "pas.au.compensation": "c+", "pas.au.modification": "c"})
        self.assertEqual(ev("pas_basic()", s), "EcFuAc")
        self.assertEqual(ev("pas_cluster()", s), "ifu")
        self.assertEqual(ev("pas_appear('ei')", s), "I")
        self.assertEqual(ev("pas_dims('late_surface')", s), ["R-F"])
        self.assertEqual(ev("ds_band('u+')", snap({})), "very_low")

    def test_soir_needs_scoring_metadata(self):
        s = snap({"soir.desire": 6.0})
        with self.assertRaises(expr.Undefined):
            ev("soir_frac(soir.desire)", s)
        s = snap({"soir.desire": 6.0}, soir={"aggregation": "average", "form": "9-point"})
        self.assertAlmostEqual(ev("soir_frac(soir.desire)", s), 5 / 8)

    def test_family_functions(self):
        # Borderline's coverage is its own answered items (docs/VISION.md, seventeenth statement): a take with
        # values passes Da'at's gate, one with no item answered does not. The functions are read here on the
        # plain gather.
        from descent import descend
        data = {"as_of": "2027-01-01", "modules": {"borderline": {"observation": {}, "values": {
            "borderline.states.anxiety": 0.4, "borderline.states.depressive": 0.6}}}}
        self.assertIn("borderline.states.anxiety", snap({"borderline.states.anxiety": 0.4}).values)
        s = profile.Snapshot(gather=descend(data))
        self.assertEqual(ev("top_key(borderline.states.*)", s), "depressive")
        self.assertEqual(ev("top_value(borderline.states.*)", s), 0.6)
        self.assertEqual(ev("second_value(borderline.states.*)", s), 0.4)


if __name__ == "__main__":
    unittest.main()
