"""The polar data files: complete, consistent with the spec and the key scripts, and the frame's geometry.

Run from modules/:  python -m unittest discover -s polar/tests -t . -v
"""
import json
import os
import unittest

from polar import build_data as B


def _read(name):
    with open(os.path.join(B.DATA, name), encoding="utf-8") as f:
        return json.load(f)


class TestData(unittest.TestCase):
    def test_mechanical_checks(self):
        counts = B.check()
        self.assertEqual(len(counts), 21)
        self.assertEqual(sum(counts.values()), 358)

    def test_files_are_what_the_builder_writes(self):
        spec = B._read(B.SPEC)
        self.assertEqual(_read("lines.json"), json.loads(json.dumps(B.build_lines(spec))))
        self.assertEqual(_read("key.json"), json.loads(json.dumps(B.build_key(spec))))
        self.assertEqual(_read("rule.json"), json.loads(json.dumps(B.build_rule(spec))))
        self.assertEqual(_read("frame.json"), json.loads(json.dumps(B.build_frame(spec))))
        self.assertEqual(_read("views.json"), json.loads(json.dumps(B.build_views())))

    def test_key_matches_scripts_and_spec(self):
        key = _read("key.json")["items"]
        fmap, fleft = B._read(B.FMAP), B._read(B.FLEFT)
        self.assertEqual(len(fmap) + len(fleft), 465)
        for r in key:
            k = "%s|%s" % (r["exam"], r["item"])
            if r["line"]:
                self.assertEqual([r["line"], r["pull"]], fmap[k])
            else:
                self.assertEqual(r["left_out"], fleft[k])
        spec = B._read(B.SPEC)
        per = {}
        for r in key:
            if r["line"]:
                per[r["line"]] = per.get(r["line"], 0) + 1
        self.assertEqual(per, {a["id"]: a["definitions"] for a in spec["axes"]})
        self.assertEqual(spec["counts"]["placed"], sum(per.values()))

    def test_key_review_decisions(self):
        key = {(r["exam"], r["item"]): r for r in _read("key.json")["items"]}
        expect = {
            ("pasq", "59"): ("CARE", 1), ("pasq", "68"): ("MOOD", -1), ("pasq", "26"): (None, None),
            ("pasqb", "F9"): ("FEEL", 1), ("pasqb", "E14"): ("PEOPLE", -1), ("pasqb", "R3"): ("READ", -1),
            ("pasqb", "R21"): (None, None), ("raadsr", "52"): (None, None), ("raadsr", "70"): (None, None),
            ("raadsr", "12"): ("MANNER", 1), ("borderline_pas", "pasqc.5"): ("MIND", -1),
            ("borderline_pas", "bollas.6"): (None, None), ("borderline_pas", "bollas.17"): (None, None),
            ("borderline_pas", "bollas.12"): ("FITS", -1), ("anima_animus", "aa_animus_face_neg_2"): (None, None),
            ("type_modes", "aa_type_IS_3"): ("MIND", -1), ("paibor", "14"): (None, None), ("qcae", "27"): ("READ", -1),
        }
        for k, (line, pull) in expect.items():
            self.assertEqual((key[k]["line"], key[k]["pull"]), (line, pull), k)

    def test_lines_and_groups(self):
        L = _read("lines.json")
        self.assertEqual(L["default_group"], "T1")
        self.assertEqual([g["lines"] for g in L["groups"]][0], ["PEOPLE", "EASE", "OPEN"])
        one_sided = sorted(l["id"] for l in L["lines"] if l["one_sided"])
        self.assertEqual(one_sided, ["MANNER", "SELF", "SENSES", "SEX"])
        kinds = {l["id"]: l["scoring_kind"] for l in L["lines"]}
        self.assertEqual(sorted(i for i, k in kinds.items() if k == "ideal_point"), ["DRAW", "FACE"])

    def test_where_made_and_face_poles(self):
        # resolutions T1 (the 15 pooled at the Yesod gather, namespace polar, route Tav), X4 (the 6 in their home
        # modules, on their exit channels) and P-24 (FACE's pole words); lines-3
        L = _read("lines.json")
        self.assertEqual(L["version"], "lines-3")
        self.assertIn("modules/descent/pool.py", L["made_at_note"])
        by = {l["id"]: l for l in L["lines"]}
        home = {"MF": ("anima_animus.polar", "Tav"), "DRAW": ("anima_animus.polar", "Tav"),
                "FACE": ("anima_animus.polar", "Tav"), "SEX": ("soir.polar", "Tzadi"),
                "SENSES": ("raadsr.polar", "Nun"), "MANNER": ("raadsr.polar", "Nun")}
        for i, l in by.items():
            if i in home:
                self.assertEqual((l["made_at"], l["namespace"], l["channel"]), ("read time",) + home[i], i)
            else:
                self.assertEqual((l["made_at"], l["namespace"], l["channel"]), ("Yesod gather", "polar", "Tav"), i)
        self.assertNotIn("Da'at", json.dumps(L))
        self.assertEqual((by["FACE"]["pole_a"], by["FACE"]["pole_b"]),
                         ("My feminine or masculine side brings out my best",
                          "My feminine or masculine side brings out my worst"))
        spec = B._read(B.SPEC)
        made = {a["id"]: a["made_at"] for a in spec["axes"]}
        self.assertEqual(sorted(i for i, m in made.items() if m == "Yesod (pooled at the gather, not stored)"),
                         sorted(spec["counts"]["cross_sphere_lines"]))
        with self.assertRaises(ValueError):
            B.made_at_label("Da'at (cross-sphere)")

    def test_pas_view(self):
        V = _read("views.json")["views"]
        self.assertEqual(len(V), 1)
        v = V[0]
        self.assertTrue(v["outside_frame"])
        self.assertEqual([(l["id"], l["pole_a"], l["pole_b"]) for l in v["lines"]],
                         [("E-I", "Externalizer", "Internalizer"), ("R-F", "Rigid", "Flexible"),
                          ("A-U", "Acceptable", "Unacceptable")])
        pasq = {str(it["id"]): it for it in B._read(os.path.join(B.DEFS, "pasq.json"))["items"]}
        dim = {"E-I": "EI", "R-F": "RF", "A-U": "AU"}
        for k in v["key"]:
            it = pasq[k["item"]]
            self.assertEqual(it["dimension"], dim[k["line"]])
            self.assertEqual(it["keying"]["poles"]["a"], dim[k["line"]][0])
            self.assertEqual(k["pull"], -1)
        # all (a) answers on E-I give -1 (Externalizer); PASF's dividing line (8 of 20 (a)) gives +0.2
        ei = [k for k in v["key"] if k["line"] == "E-I"]
        self.assertEqual(sum(k["pull"] * 1 for k in ei) / len(ei), -1)
        ys = [1] * 8 + [-1] * 12
        self.assertAlmostEqual(sum(k["pull"] * y for k, y in zip(ei, ys)) / 20, 0.2)


if __name__ == "__main__":
    unittest.main()
