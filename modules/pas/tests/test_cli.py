"""CLI and observation shape: outputs validate against the visualizer profile schema."""
import contextlib
import io
import json
import os
import tempfile
import unittest

import jsonschema

from pas import cli, observe

def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def wechsler_nl(inp):
    """The rounded NL the scorer reads the symbols against (computed, not stored)."""
    from pas import wechsler
    return wechsler.read(inp["scores"], inp.get("test_form", "WAIS"), inp.get("norms"), inp.get("chart"),
                         inp.get("nl_rounding") or "half_up")["nl"]["rounded"]


def _write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj))


HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "..", "examples")
with open(observe.SCHEMA, encoding="utf-8") as f:
    SCHEMA = json.load(f)


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cli.main(list(argv))
    return rc, buf.getvalue()


def example(name):
    return os.path.join(EXAMPLES, name)


class Cli(unittest.TestCase):
    def test_cases_score_and_validate(self):
        expect = {"case1_wais.json": "15.1(EccF+ucAcc+)", "case2_wais.json": "8.9(I+u+cFccAuu+)",
                  "case3_waisr.json": "11.5(EucRucAuu+)"}
        for f, formula in expect.items():
            with self.subTest(f):
                rc, out = run("score", example(f), "--snapshot")
                self.assertEqual(rc, 0)
                snap = json.loads(out)
                jsonschema.validate(snap, SCHEMA)
                pas = snap["modules"]["pas"]
                self.assertEqual(pas["values"]["pas.formula"], formula)
                self.assertIn(pas["observation"]["chart"], ("Table 2 (WAIS)", "Table 1 (WAIS-R)"))

    def test_case1_values(self):
        rc, out = run("score", example("case1_wais.json"))
        v = json.loads(out)["values"]
        self.assertEqual(v["pas.normal_level"], 15.1)   # unrounded (decisions council)
        self.assertEqual(v["pas.digit_symbol"], "m")
        self.assertEqual(v["pas.rf.primitive"], "F+")

    def test_pasq_example(self):
        rc, out = run("score", example("pasq_synthetic.json"), "--snapshot")
        self.assertEqual(rc, 0)
        snap = json.loads(out)
        jsonschema.validate(snap, SCHEMA)
        pas = snap["modules"]["pas"]
        obs = pas["observation"]
        self.assertEqual(obs["derived_from"], "PASQ")
        self.assertEqual(obs["source"], "in_app")
        self.assertIn(obs["key_status"], ("provisional", "proposed", "probed"))
        self.assertTrue(obs["key_provisional"])
        self.assertEqual(obs["items_total"], 106)
        self.assertAlmostEqual(obs["confidence"], 0.3)
        # 6/12 on E-I reads o; the schema lists o, so it goes straight into values.
        self.assertEqual(pas["values"]["pas.ei.compensation"], "o")
        self.assertFalse(pas.get("extra", {}).get("pending_symbols"))
        self.assertTrue(pas["values"]["pas.formula"].startswith("(E+o?"))
        for k in pas["key_meta"]:
            self.assertIn(k, pas["values"])

    def test_o_enters_values_when_schema_lists_it(self):
        orig = observe._enums
        try:
            observe._enums = lambda: {"pas.ei.compensation": ["u+", "u", "o", "c", "c+"]}
            entry = observe.score(_read(example("pasq_synthetic.json")), None)
            self.assertEqual(entry["values"]["pas.ei.compensation"], "o")
            self.assertEqual(entry["key_meta"]["pas.ei.compensation"]["derived_from"], "PASQ")
        finally:
            observe._enums = orig

    def test_partial_pasq_confidence(self):
        inp = {"kind": "pasq", "observed_at": "2026-12-10T00:00:00Z",
               "primitive": {"answers": "A,A,A,B,B,A,A"}}
        e = observe.score(inp, None)
        self.assertAlmostEqual(e["observation"]["confidence"], round(0.3 * 7 / 70, 4))
        self.assertNotIn("basic", e["extra"])

    def test_published_strings_for_cases_2_and_3(self):
        # The Case Studies page prints 8.9(IucFccAuu) and 11.5(EucRucAuu).
        # pas.formula is the one stored string; the plus-free spelling is a rendering of it (formula(plus=False))
        from pas import wechsler
        for f, pub in (("case2_wais.json", "8.9(IucFccAuu)"), ("case3_waisr.json", "11.5(EucRucAuu)")):
            inp = _read(example(f))
            r = wechsler.read(inp["scores"], inp.get("test_form", "WAIS"))
            self.assertEqual(wechsler.formula(round(r["nl"]["unrounded"], 1), r["symbols"], plus=False), pub)
            e = observe.score(inp)
            self.assertNotIn("formula_letters", e["extra"])
            self.assertNotIn("nl29", e["extra"])  # the NL working is not stored (VISION.md, nineteenth statement)

    def test_nl_rounding_parameter(self):
        inp = _read(example("case3_waisr.json"))
        self.assertEqual(wechsler_nl(dict(inp, nl_rounding="half_even")), 12)   # 11.5 -> 12 under half_even too
        e = observe.score(dict(inp, nl_rounding="floor"))       # 11 -> Digit Span -2 reads I
        self.assertEqual(e["values"]["pas.ei.primitive"], "I")
        self.assertEqual(observe.params().get("pas.normal_level_rounding", "half_up"), "half_up")

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bad.json")
            _write(p, {"kind": "wechsler", "test_form": "WAIS", "scores": {"DS": 10}})
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc, _ = run("score", p)
            self.assertEqual(rc, 2)
            self.assertIn("missing", err.getvalue())

    def test_key_command(self):
        rc, out = run("key")
        self.assertEqual(rc, 0)
        self.assertIn("primitive", json.loads(out)["parts"])


if __name__ == "__main__":
    unittest.main()
