"""The polar rule applied to answers: test vectors, formats, keying, unanswered questions, placing, ideal
points, the sphere view, ghosts and the PAS view.

Run from modules/:  python3 -m unittest discover -s polar/tests -t .
"""
import math
import unittest

from polar import score as S

D = S.load()
T0 = "2026-01-01T10:00:00Z"


def row(exam, item, answer, at=T0, **kw):
    r = {"exam": exam, "item": str(item), "answer": answer, "answered_at": at}
    r.update(kw)
    return r


def line(line_id, rows, as_of=None):
    return S.score_line(D, line_id, S.latest_answers(rows, as_of))


def contribution(res, exam, item):
    for e in res["answers_behind"]:
        if (e["exam"], e["item"]) == (exam, str(item)):
            return e["contribution"]
    return None


class TestVectors(unittest.TestCase):
    def test_rule_vectors(self):
        self.assertEqual(S.run_test_vectors(D), 3)

    def test_open_worked_example(self):
        tv = D.rule["test_vectors"][0]
        rows = [row(*k.split(".", 1), v) for k, v in tv["answers"].items()] + [row("pasqb", "primd2", "F")]
        r = line("OPEN", rows)
        self.assertEqual((r["answered"], r["shown"]), (8, 8))
        self.assertAlmostEqual(r["position"], -0.3958, places=4)
        # exact arithmetic (docs/design/polar-scripts/examples.py prints sd 0.799, h 0.554, conf 0.446); the
        # spec's vector now writes the same (it wrote sd 0.7987, h 0.5535, conf 0.4465 until 2026-12-13)
        self.assertAlmostEqual(r["sd"], 0.7990, places=4)
        self.assertAlmostEqual(r["half_width"], 0.5537, places=4)
        self.assertAlmostEqual(r["confidence"], 0.4463, places=4)
        self.assertTrue(r["placed"])
        self.assertFalse(r["one_sided"])
        self.assertEqual((tv["sd"], tv["half_width"], tv["confidence"]), (0.799, 0.5537, 0.4463))

    def test_check_rule(self):
        out = S.check_rule(D)
        self.assertIn("raadsr4", out["formats_used"])


class TestFormats(unittest.TestCase):
    def y(self, exam, item, v, form=None):
        return D.fmt(exam, item, form).read(v)[0]

    def test_every_format(self):
        cases = [
            (("aacs", "2"), [(0, -1), (5, 0), (10, 1), (7, 0.4)]),
            (("anima_animus", "tmf_1"), [(1, -1), (4, 0), (7, 1), (5, 1 / 3)]),
            (("anima_animus", "presentation"), [(1, -1), (4, 0), (7, 1), ("unknown", None)]),
            (("borderline_pas", "bollas.1"), [(1, -1), (3, 0), (5, 1), (4, 0.5)]),
            (("type_modes", "aa_type_IF_2"), [(1, -1), (3, 0), (5, 1)]),
            (("borderline_pas", "dcs.1a"), [(0, -1), (2, 0), (4, 1), (3, 0.5)]),
            (("qcae", "1"), [(1, -1), (2, -1 / 3), (3, 1 / 3), (4, 1)]),
            (("paibor", "1"), [(0, -1), (1, -1 / 3), (2, 1 / 3), (3, 1)]),
            (("raadsr", "2"), [("now_and_young", 1), ("only_now", 1 / 3), ("only_young", -1 / 3), ("never", -1)]),
            (("soir", "1"), [(1, -1), (5, 0), (9, 1), (7, 0.5)]),
            (("soir", "4"), [(1, -1), (9, 1)]),
            (("soir", "7"), [(1, -1), (9, 1)]),
            (("pasq", "2"), [("a", 1), ("b", -1)]),
            (("anima_animus", "aa_anima_s1_1"), [(1, 0), (2, 0.25), (3, 0.5), (5, 1)]),
        ]
        for (exam, item), pairs in cases:
            for v, want in pairs:
                got = self.y(exam, item, v)
                if want is None:
                    self.assertIsNone(got, (exam, item, v))
                else:
                    self.assertAlmostEqual(got, want, places=9, msg=(exam, item, v))

    def test_soir_five_point_form(self):
        self.assertEqual(D.format_name("soir", "1", "5-point"), "soir_count5")
        self.assertAlmostEqual(self.y("soir", "1", 5, "5-point"), 1)
        self.assertAlmostEqual(self.y("soir", "1", 3, "5-point"), 0)
        self.assertAlmostEqual(self.y("soir", "4", 1, "5-point"), -1)
        self.assertIsNone(self.y("soir", "1", 9, "5-point"))  # not a code of the 5-point form

    def test_a_row_carries_its_own_form(self):
        # resolution X2: an answer given on the SOI-R 5-point form says so in _meta.form and is read on that scale
        nine = [row("soir", k[1], 5) for k in D.on_line["SEX"]]
        five = [dict(r, _meta={"form": "5-point"}) for r in nine]
        self.assertEqual(S.score(nine, D)["lines"]["SEX"]["position"], line("SEX", nine)["position"])
        p9 = S.score(nine, D)["lines"]["SEX"]["position"]
        p5 = S.score(five, D)["lines"]["SEX"]["position"]
        p5_caller = S.score(nine, D, forms={"soir": "5-point"})["lines"]["SEX"]["position"]
        self.assertEqual(p5, p5_caller)
        self.assertNotEqual(p5, p9)
        self.assertEqual(S.row_form(five[0]), "5-point")
        self.assertIsNone(S.row_form(nine[0]))

    def test_bad_codes_are_unanswered(self):
        for exam, item, v in (("qcae", "1", 0), ("qcae", "1", 5), ("qcae", "1", 2.5), ("pasq", "2", "c"),
                              ("raadsr", "2", "sometimes"), ("aacs", "2", True), ("aacs", "2", None)):
            self.assertIsNone(self.y(exam, item, v), (exam, item, v))
        r = line("READ", [row("qcae", "1", 9)])
        self.assertEqual(r["answered"], 0)
        self.assertEqual(r["ignored"][0]["item"], "1")

    def test_string_codes_from_a_store(self):
        self.assertAlmostEqual(self.y("qcae", "1", "4"), 1)


class TestKeying(unittest.TestCase):
    def test_reverse_keyed_statement(self):
        # qcae 17 is reverse keyed in the questionnaire; on READ its d (-1) comes from its wording: no second flip
        self.assertEqual(D.key[("qcae", "17")]["pull"], -1)
        r = line("READ", [row("qcae", "17", 4)])
        self.assertEqual(contribution(r, "qcae", "17"), -1)
        self.assertTrue(r["answers_behind"][0]["reverse_keyed"])

    def test_paibor_raw_answer_before_reversal(self):
        # PAI-BOR 7 "My mood is very steady" (reverse keyed): the raw 3 is y = +1, pulled toward MOOD's pole_a
        r = line("MOOD", [row("paibor", "7", 3)])
        self.assertEqual(contribution(r, "paibor", "7"), -1)

    def test_negated_face_items_are_not_reversed(self):
        # aa_anima_face_neg_1 is flagged reverse_keyed (the minus of positive-minus-negative face): its location +1
        # already carries it, so endorsing it pulls toward +1, not -1
        rows = [row("anima_animus", "aa_anima_face_neg_1", 5), row("anima_animus", "aa_anima_face_pos_1", 1),
                row("anima_animus", "aa_anima_face_pos_2", 1)]
        r = line("FACE", rows)
        self.assertEqual(r["position"], 1)
        self.assertTrue(next(e for e in r["answers_behind"] if e["item"] == "aa_anima_face_neg_1")["reverse_keyed"])

    def test_raadsr_toward_pole_a(self):
        r = line("MANNER", [row("raadsr", "33", "now_and_young")])
        self.assertEqual(contribution(r, "raadsr", "33"), -1)

    def test_forced_choice(self):
        d = D.key[("pasq", "17")]["pull"]
        self.assertEqual(contribution(line("OPEN", [row("pasq", "17", "a")]), "pasq", "17"), d)
        self.assertEqual(contribution(line("OPEN", [row("pasq", "17", "b")]), "pasq", "17"), -d)


class TestUnanswered(unittest.TestCase):
    def test_skipped_unknown_missing(self):
        rows = [row("anima_animus", "presentation", "unknown"), row("aacs", "2", None, skipped=True),
                row("aacs", "3", 10)]
        r = line("MF", rows)
        self.assertEqual(r["answered"], 1)
        self.assertEqual(r["shown"], 11)
        self.assertEqual(r["position"], 1)
        self.assertNotIn("ignored", r)

    def test_latest_answer_wins_and_a_later_skip_is_no_answer(self):
        rows = [row("aacs", "3", 0, "2026-01-01T00:00:00Z"), row("aacs", "3", 10, "2026-02-01T00:00:00Z"),
                row("aacs", "3", None, "2026-03-01T00:00:00Z", skipped=True)]
        self.assertEqual(line("MF", rows)["position"], 1)
        self.assertEqual(line("MF", rows, as_of="2026-01-15T00:00:00Z")["position"], -1)
        self.assertIsNone(line("MF", rows, as_of="2025-12-31T00:00:00Z")["position"])

    def test_equal_times_the_later_row_in_the_list_counts(self):
        # MF: five AACS answers of 10 and a second aacs 2 row of 0 at the same time. The row written later (later in
        # the list) counts, as the stores list rows in the order they were written.
        five = [row("aacs", i, 10) for i in ("2", "3", "4", "5", "6") if ("aacs", i) in D.on_line["MF"]]
        zero = row("aacs", five[0]["item"], 0)
        last = line("MF", five + [zero])
        first = line("MF", [zero] + five)
        self.assertEqual(contribution(last, "aacs", five[0]["item"]), -1.0)
        self.assertEqual(contribution(first, "aacs", five[0]["item"]), 1.0)

    def test_untimed_rows_are_left_out_when_an_as_of_is_given(self):
        rows = [{"exam": "aacs", "item": k[1], "answer": 10} for k in D.on_line["MF"] if k[0] == "aacs"]
        self.assertEqual(line("MF", rows, as_of="1900-01-01T00:00:00Z")["answered"], 0)
        self.assertEqual(line("MF", rows)["answered"], len(rows))  # no as-of: every row counts
        timed = [dict(r, answered_at=T0) for r in rows]
        self.assertEqual(line("MF", timed, as_of="1900-01-01T00:00:00Z")["answered"], 0)
        self.assertEqual(line("MF", timed, as_of="2026-12-31T00:00:00Z")["answered"], len(rows))

    def test_via_rows_count_once(self):
        r = line("MF", [row("aacs", "3", 10, via="anima_animus.tmf_1")])
        self.assertEqual(r["answered"], 0)

    def test_hidden_pasqb_variants(self):
        # an answer to the F variant does not count for an R-pole person, and is not shown to them
        rows = [row("pasqb", "primd2", "R"), row("pasqb", "F21", "b")]
        r = line("OPEN", rows)
        self.assertEqual((r["answered"], r["shown"]), (0, 5))
        self.assertEqual(line("OPEN", [row("pasqb", "primd2", "F"), row("pasqb", "F21", "b")])["shown"], 8)
        # no pole entered: no PASQB variant can be shown yet
        self.assertEqual(line("OPEN", [])["shown"], 5)


class TestPlaced(unittest.TestCase):
    def test_half_the_shown_items(self):
        # PEOPLE for an E-pole, A-pole person: count the shown items, answer one fewer than half, then half
        base = [row("pasqb", "primd1", "E"), row("pasqb", "primd3", "A")]
        shown = [k for k in D.on_line["PEOPLE"] if S.shown(D, k, S.latest_answers(base))]
        need = math.ceil(len(shown) / 2)
        plain = [k for k in shown if D.fmt(*k).kind == "numeric" or k[0] in ("pasq", "pasqb", "raadsr")]

        def ans(k):
            f = D.fmt(*k)
            return "a" if f.kind == "named" and "a" in f.values else ("never" if f.kind == "named" else f.hi)
        rows = base + [row(k[0], k[1], ans(k)) for k in plain[:need - 1]]
        r = line("PEOPLE", rows)
        self.assertEqual((r["answered"], r["shown"]), (need - 1, len(shown)))
        self.assertFalse(r["placed"])
        self.assertIsNotNone(r["position"])  # the partial position is still given (drawn hollow and faint)
        r = line("PEOPLE", base + [row(k[0], k[1], ans(k)) for k in plain[:need]])
        self.assertTrue(r["placed"])

    def test_never_fewer_than_three(self):
        rows = [row("pasq", "17", "a"), row("pasq", "44", "b")]  # OPEN for a person with no F pole: 5 shown
        r = line("OPEN", rows)
        self.assertEqual(r["shown"], 5)
        self.assertFalse(r["placed"])
        r = line("OPEN", rows + [row("raadsr", "43", "never")])
        self.assertTrue(r["placed"])

    def test_ideal_point_needs_endorsement(self):
        rows = [row("anima_animus", k[1], 1) for k in D.on_line["DRAW"]]
        r = line("DRAW", rows)
        self.assertEqual(r["answered"], 24)
        self.assertFalse(r["placed"])
        self.assertIsNone(r["position"])
        self.assertEqual(r["confidence"], 0)


class TestIdealPoint(unittest.TestCase):
    def test_only_stage_one_gives_minus_one(self):
        rows = [row("anima_animus", k[1], 5 if "_s1_" in k[1] else 1) for k in D.on_line["DRAW"]]
        r = line("DRAW", rows)
        self.assertEqual(r["position"], -1)
        self.assertEqual(r["sd"], 0)
        self.assertTrue(r["placed"])

    def test_only_stage_four(self):
        rows = [row("anima_animus", "aa_anima_s4_%d" % i, 3) for i in (1, 2, 3)]
        self.assertEqual(line("DRAW", rows)["position"], 1)

    def test_unendorsed_bank_adds_nothing(self):
        anima = [row("anima_animus", "aa_anima_s%d_%d" % (s, i), v)
                 for s, v in ((1, 2), (2, 4), (3, 4), (4, 2)) for i in (1, 2, 3)]
        animus = [row("anima_animus", "aa_animus_s%d_%d" % (s, i), 1) for s in range(1, 5) for i in (1, 2, 3)]
        self.assertEqual(line("DRAW", anima)["position"], line("DRAW", anima + animus)["position"])

    def test_draw_vector(self):
        ans = S.draw_vector_answers(D.rule["test_vectors"][1]["answers"])
        r = line("DRAW", ans)
        self.assertAlmostEqual(r["sum_e"], 5.5)
        self.assertAlmostEqual(r["position"], 0.5 / 5.5, places=4)


class TestOneSided(unittest.TestCase):
    def test_all_toward_one_pole(self):
        r = line("SENSES", [row("raadsr", "10", "never"), row("raadsr", "19", "only_now")])
        self.assertTrue(r["one_sided"])
        r = line("SENSES", [row("raadsr", "10", "never"), row("raadsr", "59", "only_now")])  # 59 is worded the other way
        self.assertFalse(r["one_sided"])

    def test_forced_or_bipolar_clears_it(self):
        self.assertFalse(line("SELF", [row("paibor", "2", 3), row("pasqb", "primd1", "E"), row("pasqb", "E20", "a")])["one_sided"])
        self.assertFalse(line("MF", [row("aacs", "2", 3)])["one_sided"])
        self.assertTrue(line("SELF", [row("paibor", "2", 3), row("paibor", "5", 0)])["one_sided"])

    def test_not_for_ideal_point_or_nothing_answered(self):
        self.assertFalse(line("DRAW", [row("anima_animus", "aa_anima_s1_1", 5)])["one_sided"])
        self.assertFalse(line("SENSES", [])["one_sided"])


def _random_positions(seed):
    import random
    rng = random.Random(seed)
    return {i: round(rng.uniform(-1, 1), 4) for i in D.line}


class TestSphere(unittest.TestCase):
    def test_all_lines_is_the_mean_of_the_seven_group_scatters(self):
        pos = _random_positions(13)
        x = S.sphere(D, pos)["x"]
        groups = []
        for g in D.groups:  # each group's scatter, turned to its place: sum of p_k u_k over its three lines
            groups.append([sum(pos[i] * D.line_direction(i)[r] for i in g["lines"]) for r in range(3)])
        mean = [sum(v[r] for v in groups) / 7 for r in range(3)]
        for a, b in zip(x, mean):
            self.assertAlmostEqual(a, b, places=4)

    def test_missing_lines_are_left_out(self):
        pos = _random_positions(786)
        for gone in (["SEX", "DRAW", "FACE"], ["PEOPLE"], ["MF", "CARE", "SELF", "OPEN"]):
            part = {k: v for k, v in pos.items() if k not in gone}
            s = S.sphere(D, part)
            self.assertEqual(s["lines_placed"], 21 - len(gone))
            x = s["x"]
            # least squares: the residual is at right angles to every direction used
            for r in range(3):
                g = sum((p - sum(D.line_direction(i)[c] * x[c] for c in range(3))) * D.line_direction(i)[r]
                        for i, p in part.items())
                self.assertAlmostEqual(g, 0, places=3)
            # not the same as counting the missing lines as 0
            zero = S.sphere(D, dict(part, **{k: 0 for k in gone}))["x"]
            self.assertNotEqual([round(v, 3) for v in x], [round(v, 3) for v in zero])

    def test_fit_and_shares(self):
        tv = D.rule["test_vectors"][2]
        s = S.sphere(D, tv["sphere_positions"])
        self.assertAlmostEqual(s["fit"] + s["hidden_share"], 1, places=4)
        u = D.line_direction("PEOPLE")
        one = S.sphere(D, {i: (1 if i == "PEOPLE" else 0) for i in D.line})
        self.assertAlmostEqual(one["visible_share"], 1, places=4)
        self.assertEqual([round(v, 4) for v in one["x"]], [round(c / 7, 4) for c in u])

    def test_needs_three_lines_not_in_one_plane(self):
        self.assertIsNone(S.sphere(D, {"PEOPLE": 0.5, "EASE": 0.2})["x"])
        self.assertIsNotNone(S.sphere(D, {"PEOPLE": 0.5, "EASE": 0.2, "OPEN": 0.1})["x"])

    def test_only_placed_lines_enter(self):
        rows = [row("aacs", str(i), 10) for i in range(2, 7)] + [row("anima_animus", "tmf_%d" % i, 7) for i in (1, 3, 4, 5, 6)]
        res = S.score(rows, D)
        self.assertTrue(res["lines"]["MF"]["placed"])
        self.assertEqual(res["sphere"]["lines_placed"], 1)
        self.assertIsNone(res["sphere"]["x"])


class TestGhosts(unittest.TestCase):
    def test_observer_and_ideal(self):
        rows = [row("anima_animus", "aa_pol_obs_%d" % i, 7) for i in range(1, 7)] + [
            row("aacs", "1", 0), row("anima_animus", "tmf_2", 4)]
        g = S.score(rows, D)["ghosts"]
        self.assertEqual(g["observer_MF"], 1)
        self.assertEqual(g["ideal_MF"], -0.5)
        self.assertEqual(S.score(rows, D)["lines"]["MF"]["answered"], 0)  # never in the person's own position

    def test_before16(self):
        rows = [row("raadsr", "10", "only_young"), row("raadsr", "19", "only_now"), row("raadsr", "59", "now_and_young")]
        g = S.score(rows, D)["ghosts"]
        # 10: true before 16 (+1, d +1); 19: not (-1, d +1); 59: true before 16 (+1) on d -1
        self.assertAlmostEqual(g["before16_SENSES"], round(-1 / 3, 4))
        self.assertIsNone(g["before16_MANNER"])
        # a split response's Part B decides when it is there
        g = S.score([row("raadsr", "10", "only_now", before_16="Yes")], D)["ghosts"]
        self.assertEqual(g["before16_SENSES"], 1)

    def test_keys(self):
        self.assertEqual(list(S.score([], D)["ghosts"]),
                         ["observer_MF", "ideal_MF", "before16_SENSES", "before16_MANNER"])


class TestPasView(unittest.TestCase):
    def pasq(self, value_of):
        return [row("pasq", k["item"], value_of(k)) for k in D.views[0]["key"]]

    def test_signed_mean_of_the_pas_key(self):
        v = S.score(self.pasq(lambda k: "a"), D)["views"]["PAS"]
        self.assertEqual(v["x"], [-1, -1, -1])
        self.assertTrue(v["outside_frame"])
        self.assertTrue(all(l["placed"] and l["shown"] == 20 for l in v["lines"].values()))
        ei = [k for k in D.views[0]["key"] if k["line"] == "E-I"]
        firsts = {k["item"] for k in ei[:8]}
        v = S.score(self.pasq(lambda k: "a" if k["item"] in firsts or k["line"] != "E-I" else "b"), D)["views"]["PAS"]
        self.assertAlmostEqual(v["lines"]["E-I"]["position"], 0.2)  # PASF's dividing line, 8 of 20 (a)

    def test_placed_at_ten_of_twenty(self):
        ei = [k for k in D.views[0]["key"] if k["line"] == "E-I"]
        rows = [row("pasq", k["item"], "b") for k in ei[:9]]
        self.assertFalse(S.score(rows, D)["views"]["PAS"]["lines"]["E-I"]["placed"])
        rows.append(row("pasq", ei[9]["item"], "b"))
        self.assertTrue(S.score(rows, D)["views"]["PAS"]["lines"]["E-I"]["placed"])

    def test_not_in_the_sphere_view(self):
        base = [row("raadsr", k[1], "never") for k in D.on_line["MANNER"]]
        base += [row("raadsr", k[1], "now_and_young") for k in D.on_line["SENSES"]]
        base += [row("aacs", str(i), 2) for i in range(2, 7)]
        left = [k for k in D.views[0]["key"] if not D.key[("pasq", k["item"])]["line"]]
        self.assertTrue(left)
        a = S.score(base + [row("pasq", k["item"], "a") for k in left], D)
        b = S.score(base + [row("pasq", k["item"], "b") for k in left], D)
        self.assertEqual(a["sphere"], b["sphere"])
        self.assertNotEqual(a["views"]["PAS"]["lines"], b["views"]["PAS"]["lines"])

    def test_counts_on_a_second_line_only_here(self):
        on_line = [k for k in D.views[0]["key"] if D.key[("pasq", k["item"])]["line"]]
        self.assertEqual(len(on_line), 49)
        k = on_line[0]
        res = S.score([row("pasq", k["item"], "a")], D)
        own = D.key[("pasq", k["item"])]["line"]
        self.assertEqual(res["lines"][own]["answered"], 1)
        self.assertEqual(res["views"]["PAS"]["lines"][k["line"]]["answered"], 1)
        self.assertEqual(sum(r["answered"] for r in res["lines"].values()), 1)


if __name__ == "__main__":
    unittest.main()
