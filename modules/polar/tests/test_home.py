"""modules/polar/home.py: what a home module works out of the polar rule and key (resolutions X4 and T1).

The home functions call score.py as a library. These tests hold them to it: each one-sphere line equals what score.py gives for
the same answers, and the shares of a line of several spheres, added as the gather's pooling step adds them (C8), give what
score.py gives for the whole line. Run from modules/:  python3 -m unittest discover -s polar/tests -t .
"""
import json
import os
import unittest
from collections import OrderedDict

from polar import home, score as S, synth


def answers_by_home(rows, m):
    """{module: {instrument: {code: answer}}} from answer rows {exam, item, answer}: each answer goes to the module that owns the
    question, under the instrument and code the profile files it under."""
    out = {}
    for r in rows:
        k = (r["exam"], str(r["item"]))
        if k in m.owner and not r.get("skipped") and not r.get("via") and r.get("answer") is not None:
            out.setdefault(m.owner[k], {}).setdefault(m.instrument[k], {})[m.code[k]] = r["answer"]
    return out


class WhatThereIs(unittest.TestCase):
    def test_46_readings_6_lines_and_40_shares(self):
        ks = home.keys()
        self.assertEqual(len(ks), 46)
        self.assertEqual(sum(r["kind"] == "line" for r in ks), 6)
        self.assertEqual(sum(r["kind"] == "share" for r in ks), 40)
        self.assertEqual(len({r["key"] for r in ks}), 46)

    def test_a_one_sphere_line_is_named_under_its_home_namespace(self):
        d = S.load()
        lines = {r["line"]: r["key"] for r in home.keys() if r["kind"] == "line"}
        self.assertEqual(lines, {"MF": "anima_animus.polar.mf", "DRAW": "anima_animus.polar.draw", "FACE": "anima_animus.polar.face",
                                 "SEX": "soir.polar.sex", "SENSES": "raadsr.polar.senses", "MANNER": "raadsr.polar.manner"})
        for lid, key in lines.items():
            self.assertEqual(d.line[lid]["namespace"] + "." + lid.lower(), key)

    def test_each_line_of_several_spheres_has_one_share_per_sphere_that_asks_on_it(self):
        with open(os.path.join(os.path.dirname(home.HERE), "structure", "tree.json"), encoding="utf-8") as f:
            stations = json.load(f)["ruling"]["namespace_stations"]
        d = S.load()
        shares = {}
        for r in home.keys():
            if r["kind"] == "share":
                shares.setdefault(r["line"], set()).add(r["home"])
        self.assertEqual(len(shares), 15)
        every_home = set().union(*shares.values())
        for lid, homes in shares.items():
            at = {s.lower() for s in d.line[lid]["spheres"]}
            self.assertEqual(homes, {ns for ns in every_home if stations[ns] in at}, lid)
        self.assertEqual(sum(len(h) for h in shares.values()), 40)

    def test_each_question_of_a_line_is_in_exactly_one_reading_of_its_owner(self):
        m = home.load()
        for lid, keys in m.data.on_line.items():
            found = [k for r in home.keys() if r["line"] == lid for k in r["items"]]
            self.assertEqual(sorted(found), sorted(keys), lid)  # a one-sphere line holds all of them, a shared line splits them
            self.assertEqual(len(found), len(set(found)), lid)  # and each question is in one reading only

    def test_the_specification_lists_the_same_readings_for_each_line(self):
        with open(os.path.join(os.path.dirname(os.path.dirname(home.HERE)), "docs", "design", "polar-spec.json"), encoding="utf-8") as f:
            spec = json.load(f)
        want = {}
        for r in home.keys():
            want.setdefault(r["line"], []).append(r["key"])
        for a in spec["axes"]:
            self.assertEqual(sorted(a.get("readings") or []), sorted(want.get(a["id"], [])), a["id"])

    def test_the_readings_map_names_what_each_reading_is_made_from(self):
        got = home.readings_map("soir")
        self.assertEqual(got, {"soir.polar.sex": (("SOI-R", "1,2,3,4,5,6,7,8,9"),)})


class ShareNumbers(unittest.TestCase):
    def test_a_share_holds_the_six_numbers_by_hand(self):
        m = home.load()
        # SOI-R is one sphere (SEX); use a line of several spheres on a small, known set: QCAE's share of FEEL
        d = m.data
        keys = [r for r in home.keys("qcae") if r["line"] == "FEEL"][0]["items"]
        rows = {}
        for k in keys:
            rows.setdefault(m.instrument[k], {})[m.code[k]] = 4  # every FEEL question of QCAE answered "strongly agree"
        got = home.readings("qcae", rows)["qcae.polar_share.FEEL"]
        latest = home.latest_of(rows, m)
        shown, entries, _ = S.item_entries(d, keys, {k: d.key[k]["pull"] for k in keys}, latest)
        self.assertEqual(got["answered"], len(entries))
        self.assertEqual(got["shown"], len(keys))
        self.assertAlmostEqual(got["pull_sum"], sum(e["contribution"] for e in entries), 9)
        self.assertAlmostEqual(got["pull_square_sum"], sum(e["contribution"] ** 2 for e in entries), 9)
        self.assertEqual(got["toward_a"] + got["toward_b"], got["answered"])  # QCAE items are one-sided statements
        self.assertEqual(got["toward_a"], sum(e["d"] < 0 for e in entries))

    def test_a_two_way_question_is_worded_toward_both_poles(self):
        m = home.load()
        d = m.data
        # PASQ items are forced choices: each answered one counts toward both poles, so the line is never one-sided
        pas = [r for r in home.keys("pas") if r["line"] == "PEOPLE"][0]["items"]
        first = [k for k in pas if k[0] == "pasq"][0]
        got = home.readings("pas", {"pasq": {m.code[first]: "a"}})["pas.polar_share.PEOPLE"]
        self.assertEqual((got["answered"], got["toward_a"], got["toward_b"]), (1, 1, 1))

    def test_an_answer_the_module_did_not_give_is_not_counted_but_the_question_is_still_shown(self):
        got = home.readings("raadsr", {"RAADS-R": {"1": "never"}})
        for k, v in got.items():
            if ".polar_share." in k:
                self.assertEqual(v["answered"] <= 1, True)
                self.assertGreater(v["shown"], 0)

    def test_an_answer_held_only_by_pointer_is_not_counted_in_the_sphere_that_holds_the_pointer(self):
        # score.py does not count a row filled `via` another item: the answer counts once, where it was given (TC3-7 item 9)
        d = S.load()
        qk = [r for r in home.keys("qcae") if r["kind"] == "share"][0]
        codes = {home.load().code[k]: k for k in qk["items"]}
        some = sorted(codes)[:3]
        ans = {"QCAE": {c: 3 for c in some}}
        full = home.readings("qcae", ans)[qk["key"]]
        part = home.readings("qcae", ans, pointed={"QCAE": {some[0]}})[qk["key"]]
        self.assertEqual(full["answered"] - part["answered"], 1)
        self.assertEqual(part["shown"], full["shown"])
        # a take whose only answers are pointers has no answer of its own, so no reading
        self.assertEqual(home.readings("qcae", {"QCAE": {some[0]: 3}}, pointed={"QCAE": {some[0]}}), {})

    def test_no_answer_of_the_module_gives_no_reading(self):
        self.assertEqual(home.readings("qcae", {}), {})
        self.assertEqual(home.readings("qcae", {"RAADS-R": {"1": "never"}}), {})  # an answer of another module
        self.assertEqual(home.readings("soir", {"SOI-R": {}}), {})


class AgainstScore(unittest.TestCase):
    """The proof, on generated people (modules/polar/synth.py): the home functions are score.py's rule and key, applied to what
    each module holds."""

    @classmethod
    def setUpClass(cls):
        cls.m = home.load()
        cls.people = synth.population(60, 786)

    def rows_of(self, person):
        rows = []
        for s in person["sessions"]:
            if s.get("status") in ("finishing", "scored"):
                rows += s["answers"]
        return [r for r in rows if not r.get("skipped") and not r.get("via")]

    def test_every_one_sphere_line_equals_scores(self):
        n = 0
        for p in self.people:
            rows = self.rows_of(p)
            want = S.score(rows, self.m.data, behind=False)["lines"]
            by = answers_by_home(S.latest_answers(rows).values(), self.m)
            by_all = {}
            for mod, a in by.items():
                for inst, rr in a.items():
                    by_all.setdefault(mod, {}).setdefault(inst, {}).update(rr)
            # a line made inside Yesod reads the AACS answers beside the Anima / Animus ones
            for mod in ("anima_animus",):
                for inst, rr in by.get("aacs", {}).items():
                    by_all.setdefault(mod, {}).setdefault(inst, {}).update(rr)
            forms = {"soir": "5-point"} if any(S.row_form(r) == "5-point" for r in rows if r["exam"] == "soir") else None
            for mod in ("anima_animus", "soir", "raadsr"):
                got = home.readings(mod, by_all.get(mod, {}), forms)
                for r in home.keys(mod):
                    if r["kind"] != "line" or r["key"] not in got:
                        continue
                    expect = {f: want[r["line"]][f] for f in home.LINE_FIELDS if f in want[r["line"]]}
                    self.assertEqual(got[r["key"]], expect, (p["person_id"], r["key"]))
                    n += 1
        self.assertGreater(n, 100)

    def test_the_shares_of_a_line_added_give_scores_position_and_the_rest(self):
        n = 0
        for p in self.people:
            rows = self.rows_of(p)
            want = S.score(rows, self.m.data, behind=False)["lines"]
            by = answers_by_home(S.latest_answers(rows).values(), self.m)
            forms = None
            shares = {}
            for mod, a in by.items():
                for k, v in home.readings(mod, a, forms).items():
                    if ".polar_share." in k:
                        shares.setdefault(k.rsplit(".", 1)[1], []).append(v)
            for lid, sh in shares.items():
                got = home.pooled(sh, lid)
                homes_with_questions = {r["home"] for r in home.keys() if r["line"] == lid and r["kind"] == "share"}
                have = {k.split(".")[0] for k in (kk for mod, a in by.items() for kk in home.readings(mod, a)) if k.endswith("." + lid) and ".polar_share." in k}
                expect = {f: want[lid][f] for f in home.LINE_FIELDS if f in want[lid]}
                self.assertEqual(got["position"], expect["position"], (p["person_id"], lid))
                self.assertEqual(got["answered"], expect["answered"], (p["person_id"], lid))
                if have == homes_with_questions:  # every sphere that asks on the line has its share: the whole record
                    self.assertEqual(got, expect, (p["person_id"], lid))
                n += 1
        self.assertGreater(n, 300)


if __name__ == "__main__":
    unittest.main()
