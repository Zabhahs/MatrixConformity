"""PASQ scoring with the provisional key. Answers are synthetic."""
import json
import os
import tempfile
import unittest
from unittest import mock

from pas import observe, pasq

def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj))


KEY = pasq.load_key(official=None)


def prim_answers(share):
    """Answer every Primitive item; per dimension, choose the first pole on `share[d]` items."""
    seen = {d: 0 for d in pasq.POLES}
    out = {}
    for iid, it in sorted(KEY["primitive"]["items"].items(), key=lambda x: int(x[0])):
        d = it["dimension"]
        want_first = seen[d] < share.get(d, 0)
        seen[d] += 1
        first = pasq.POLES[d][0]
        out[iid] = "a" if (it["a"] == first) == want_first else "b"
    return out


def basic_answers(comp):
    seen = {d: 0 for d in pasq.DIMS}
    out = {}
    for iid, it in sorted(KEY["basic"]["items"].items(), key=lambda x: int(x[0])):
        d = it["dimension"]
        c = it["compensated"]
        out[iid] = c if seen[d] < comp[d] else ("a" if c == "b" else "b")
        seen[d] += 1
    return out


class ProvisionalKey(unittest.TestCase):
    def test_shape(self):
        p, b = KEY["primitive"]["items"], KEY["basic"]["items"]
        self.assertEqual(len(p), 70)
        self.assertEqual(len(b), 36)
        dims = [it["dimension"] for it in p.values()]
        self.assertEqual({d: dims.count(d) for d in set(dims)}, {"hl": 10, "ei": 20, "rf": 20, "au": 20})
        bd = [it["dimension"] for it in b.values()]
        self.assertEqual({d: bd.count(d) for d in set(bd)}, {"ei": 12, "rf": 12, "au": 12})
        for part in ("primitive", "basic"):
            self.assertEqual(KEY["meta"]["parts"][part]["status"], "provisional")

    def test_item_ids_match_the_bank(self):
        here = os.path.dirname(__file__)
        bank = os.path.join(here, "..", "..", "..", "knowledgebase", "pasf", "pasq", "pasq.js.md")
        with open(bank, encoding="utf-8") as f:
            n = sum(1 for line in f if line[:1].isdigit() and ". " in line[:5])
        self.assertEqual(n, len(KEY["primitive"]["items"]))


class Primitive(unittest.TestCase):
    def test_poles_and_strength(self):
        r = pasq.score_primitive(prim_answers({"ei": 16, "rf": 11, "au": 3}), KEY)
        self.assertEqual(r["symbols"], {"ei": "E+", "rf": "R", "au": "U+"})
        r = pasq.score_primitive(prim_answers({"ei": 9, "rf": 14, "au": 15}), KEY)
        self.assertEqual(r["symbols"], {"ei": "I", "rf": "R", "au": "A+"})

    def test_tie_is_xyz(self):
        r = pasq.score_primitive(prim_answers({"ei": 10, "rf": 10, "au": 10}), KEY)
        self.assertEqual(r["symbols"], {"ei": "X", "rf": "Y", "au": "Z"})

    def test_answer_formats(self):
        self.assertEqual(pasq.parse_answers("A,B,a"), {"1": "a", "2": "b", "3": "a"})
        self.assertEqual(pasq.parse_answers("AB"), {"1": "a", "2": "b"})
        self.assertEqual(pasq.parse_answers(["a", None, "b"]), {"1": "a", "3": "b"})
        with self.assertRaises(ValueError):
            pasq.parse_answers("A,C")

    def test_partial(self):
        r = pasq.score_primitive({"2": "a", "3": "a", "9": "b"}, KEY)
        self.assertEqual(r["counts"]["ei"]["answered"], 3)
        self.assertEqual(r["symbols"], {"ei": "E"})


class Basic(unittest.TestCase):
    POLES = {"ei": "E", "rf": "F", "au": "A"}

    def test_bands(self):
        expect = {0: "u+", 2: "u+", 3: "u", 5: "u", 6: "o", 7: "c", 9: "c", 10: "c+", 12: "c+"}
        for n, sym in expect.items():
            with self.subTest(n=n):
                r = pasq.score_basic(basic_answers({"ei": n, "rf": n, "au": n}), KEY, self.POLES)
                self.assertEqual(r["symbols"], {"ei": sym, "rf": sym, "au": sym})

    def test_six_of_twelve_is_o(self):
        r = pasq.score_basic(basic_answers({"ei": 6, "rf": 1, "au": 11}), KEY, self.POLES)
        self.assertEqual(r["symbols"], {"ei": "o", "rf": "u+", "au": "c+"})

    def test_no_pole_no_reading(self):
        r = pasq.score_basic(basic_answers({"ei": 6, "rf": 6, "au": 6}), KEY, {"ei": "E", "rf": "Y"})
        self.assertEqual(set(r["symbols"]), {"ei"})
        self.assertIn("rf", r["skipped"])
        self.assertIn("au", r["skipped"])

    def test_flagged_items_follow_pole(self):
        r = pasq.score_basic({"1": "a", "17": "a"}, KEY, {"ei": "I", "au": "U"})
        self.assertEqual(r["flagged_items_answered"], ["I1"])


class InstrumentFormat(unittest.TestCase):
    """modules/instruments/pasq_key.json layout (items as lists, per-pole Basic variants)."""

    RAW = {
        "date": "2026-12-10", "status": "proposed",
        "primitive": {"items": [
            {"item": 1, "dimension": "HL", "poles": {"a": "H", "b": "L"}},
            {"item": 2, "dimension": "EI", "poles": {"a": "E", "b": "I"}},
            {"item": 3, "dimension": "EI", "poles": {"a": "I", "b": "E"}, "flag": "reversed"},
        ]},
        "basic": {
            "scoring_rule": {"bands": {"u+": [0, 2], "u": [3, 5], "o": [6, 6], "c": [7, 9], "c+": [10, 12]}},
            "items": [
                {"position": 1, "primitive_pole": "E", "dimension": "EI", "options_read": {"a": "u", "b": "c"}},
                {"position": 1, "primitive_pole": "I", "dimension": "EI", "options_read": {"a": "c", "b": "u"},
                 "flag": "unclear"},
            ]},
    }

    def test_convert_and_score(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pasq_key.json")
            _write(p, self.RAW)
            k = pasq.load_key(p)
        self.assertEqual(k["meta"]["parts"]["basic"]["status"], "proposed")
        self.assertEqual(k["basic"]["bands"][2], [6.5, "o"])
        r = pasq.score_primitive({"2": "a", "3": "b"}, k)
        self.assertEqual(r["symbols"], {"ei": "E+"})
        self.assertEqual(r["flagged_items_answered"], ["3"])
        self.assertEqual(pasq.score_basic({"1": "b"}, k, {"ei": "E"})["counts"]["ei"]["compensated"], 1)
        rb = pasq.score_basic({"1": "b"}, k, {"ei": "I"})
        self.assertEqual(rb["counts"]["ei"]["compensated"], 0)
        self.assertEqual(rb["flagged_items_answered"], ["I1"])

    def test_repo_key_if_present(self):
        if not os.path.exists(pasq.INSTRUMENT_KEY):
            self.skipTest("modules/instruments/pasq_key.json not present")
        k = pasq.load_key()
        self.assertNotIn("fallback_reason", k["meta"])
        for part in ("primitive", "basic"):
            self.assertTrue(k["meta"]["parts"][part]["file"].endswith("instruments/pasq_key.json"))
        # It keys every item the same way as the provisional key ...
        for share in ({"ei": 16, "rf": 11, "au": 3}, {"ei": 10, "rf": 4, "au": 17}):
            a = prim_answers(share)
            mine, prov = pasq.score_primitive(a, k)["counts"], pasq.score_primitive(a, KEY)["counts"]
            for d in mine:
                self.assertEqual(mine[d]["first_pole"], prov[d]["first_pole"])
        for comp in ({"ei": 6, "rf": 1, "au": 11}, {"ei": 3, "rf": 9, "au": 12}):
            for poles in ({"ei": "E", "rf": "R", "au": "A"}, {"ei": "I", "rf": "F", "au": "U"}):
                b = basic_answers(comp)
                self.assertEqual(pasq.score_basic(b, k, poles)["counts"], pasq.score_basic(b, KEY, poles)["counts"])

    def test_repo_key_reproduces_pasf_probes(self):
        """Synthetic answer sets sent to PASF's live scorer (docs/instruments/pasq-key.md section 6)
        and the poles and strengths PASF returned."""
        if not os.path.exists(pasq.INSTRUMENT_KEY):
            self.skipTest("modules/instruments/pasq_key.json not present")
        k = pasq.load_key()
        prim = {  # probe id: (THEANS, {dim: (symbol without '+', PASF strength)})
            "p001": ("A" * 70, {"ei": ("E", 24), "rf": ("R", 24), "au": ("A", 24)}),
            "p002": ("B" * 70, {"ei": ("I", -16), "rf": ("F", -16), "au": ("U", -16)}),
            "p035": ("BAAAAAABAAAAAABAAAAAABAAAAABBBBABBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
                     {"ei": ("E", 0), "rf": ("R", 2), "au": ("U", -2)}),
            "p036": ("BBBBBABBBBBBABBBABBABBAABBABBAAAAABBAAAABABAAAABABAAAABABAAAABABAAAABA",
                     {"ei": ("E", 14), "rf": ("R", 8), "au": ("A", 4)}),
            "p075": ("BAAAAAABAAAAAABAAAAAABABAAAABBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
                     {"ei": ("I", -2), "rf": ("R", 0), "au": ("A", 0)}),
        }
        for pid, (ans, want) in prim.items():
            with self.subTest(probe=pid):
                r = pasq.score_primitive(ans, k)
                for d, (sym, st) in want.items():
                    self.assertEqual(r["symbols"][d].rstrip("+"), sym)
                    self.assertEqual(r["counts"][d]["pasf_strength"], st)
        # Basic: b answers out of 12 -> 0-5 u, 6 o, 7-12 c (p039-p042, p070-p074)
        expect = {0: "u", 2: "u", 5: "u", 6: "o", 7: "c", 10: "c", 12: "c"}
        for n, sym in expect.items():
            for poles in ({"ei": "E", "rf": "R", "au": "A"}, {"ei": "I", "rf": "F", "au": "U"}):
                with self.subTest(b=n, poles=poles):
                    r = pasq.score_basic(basic_answers({"ei": n, "rf": n, "au": n}), k, poles)
                    self.assertEqual(r["symbols"], {"ei": sym, "rf": sym, "au": sym})


class KeyResolution(unittest.TestCase):
    def test_official_key_used_when_valid(self):
        with tempfile.TemporaryDirectory() as d:
            off = os.path.join(d, "pasq_key.json")
            prov = _read(pasq.PROVISIONAL_KEY)
            official = {"key_id": "pasf-test", "status": "official", "confidence_base": 0.5,
                        "primitive": prov["primitive"]}
            _write(off, official)
            k = pasq.load_key(official=off)
            self.assertEqual(k["meta"]["parts"]["primitive"]["status"], "official")
            self.assertEqual(k["meta"]["parts"]["primitive"]["confidence_base"], 0.5)
            self.assertEqual(k["meta"]["parts"]["basic"]["status"], "provisional")
            self.assertIn("basic", k["meta"]["fallback_reason"])

    def test_unreadable_official_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            off = os.path.join(d, "pasq_key.json")
            _write(off, "{not json")
            k = pasq.load_key(official=off)
            self.assertEqual(k["meta"]["parts"]["primitive"]["status"], "provisional")
            self.assertIn("fallback_reason", k["meta"])

    def test_a_rewritten_key_file_is_read_again(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "k.json")
            for n in (1, 2):  # the same size, another time
                _write(p, dict(_read(pasq.PROVISIONAL_KEY), key_id="key %d" % n))
                os.utime(p, (n, n))
                self.assertEqual(pasq.load_key(p)["meta"]["parts"]["basic"]["key_id"], "key %d" % n)

    def test_the_schemas_symbols_are_shared_unchanged_and_read_again_after_a_rewrite(self):
        def schema(symbols):
            vals = {"pas.ei.primitive": {"enum": symbols}}
            return {"properties": {"modules": {"properties": {"pas": {"properties": {"values": {"properties": vals}}}}}}}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "schema.json")
            with mock.patch.object(observe, "SCHEMA", p), mock.patch.object(observe, "_ENUMS", {}):
                for n, symbols in enumerate((["E"], ["I"])):  # the same size, another time
                    _write(p, schema(symbols))
                    os.utime(p, (n, n))
                    for _ in range(2):
                        extra = {}
                        observe._place({"pas.ei.primitive": "X"}, extra)
                        self.assertEqual(extra, {"pending_symbols": {"pas.ei.primitive": "X"}})
                    self.assertEqual(observe._enums(), {"pas.ei.primitive": symbols})

    def test_explicit_bad_key_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "k.json")
            _write(p, {"primitive": {"items": {"1": {"dimension": "ei"}}}})
            with self.assertRaises(pasq.PasqKeyError):
                pasq.load_key(p)


if __name__ == "__main__":
    unittest.main()
