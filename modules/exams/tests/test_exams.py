"""Tests for the exam definitions, their loader, validator and administration sequence.

Run from modules/:  python -m unittest discover -s exams/tests -t . -v
"""
import contextlib
import copy
import io
import json
import unittest
from collections import Counter

from consistency.registry import Registry
from exams import administration, load, load_all, validate, validate_all, ValidationError
from exams import build as build_mod
from exams.cli import main as cli
from exams.groups import reading
from exams.loader import card_counts, cards, givens, groups, items_in_order, read_groups
from exams.validate import groups_problems, problems

EXPECTED = ["aacs", "anima_animus", "borderline_pas", "paibor", "pas_wechsler", "pasq", "pasqb", "qcae", "raadsr", "soir",
            "type_modes"]


class Definitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.defs = load_all()
        cls.reg = Registry()

    def test_paibor(self):
        """PAI-BOR from the Pittsburgh codebooks: 24 items 0-3, each with its source line and feature."""
        d = self.defs["paibor"]
        self.assertEqual((d["module"], d["registry_exam"], d["status"]), ("borderline", "paibor", "adopted"))
        self.assertEqual([it["id"] for it in d["items"]], [str(n) for n in range(1, 25)])
        fmt = d["response_formats"]["paibor4"]
        self.assertEqual([(o["value"], o["label"]) for o in fmt["options"]],
                         [(0, "False, Not at all true"), (1, "Slightly true"), (2, "Mainly true"), (3, "Very true")])
        for it in d["items"]:
            self.assertTrue(it["source"].startswith("docs/research/pai-bor/source.md:"), it["id"])
            self.assertEqual(it["profile_key"], "borderline.features." + it["id"])
            self.assertEqual(it["text_kind"], "item wording")
        self.assertEqual(d["items"][0]["text"], "My mood can shift quite suddenly.")
        self.assertEqual(Counter(it["subscale"] for it in d["items"]),
                         {"Affective Instability": 6, "Identity Problems": 6, "Negative Relationships": 6, "Self-harm": 6})
        self.assertEqual(problems(d), [])

    def test_aacs(self):
        """The AACS self form (docs/modules/aacs.md): six items 0-10, feminine high, its own module."""
        d = self.defs["aacs"]
        self.assertEqual((d["module"], d["registry_exam"], d["status"]), ("aacs", "aacs", "adopted"))
        self.assertEqual([it["id"] for it in d["items"]], [str(n) for n in range(1, 7)])
        self.assertEqual(d["items"][3]["text"], "How masculine or feminine do you feel?")
        self.assertTrue(all(it["profile_key"] == "aacs.continuum" for it in d["items"]))
        fmt = d["response_formats"]["aacs11"]
        self.assertEqual((fmt["min"], fmt["max"]), (0, 10))
        self.assertEqual({o["value"]: o["label"] for o in fmt["options"] if o["label"]},
                         {0: "extremely masculine", 5: "equally masculine and feminine", 10: "extremely feminine"})
        self.assertIn("0 = extremely masculine, 5 = equally masculine and feminine, 10 = extremely feminine",
                      d["blocks"][0]["instructions"])
        self.assertNotIn("not_included", self.defs["anima_animus"])

    def test_profile_fill(self):
        """Demographics are answered once: these items carry the profile key that fills them."""
        fill = {(ex, it["id"]): it["profile_fill"] for ex in ("anima_animus", "raadsr")
                for it in self.defs[ex]["items"] if it.get("profile_fill")}
        self.assertEqual({k: (v["key"], v["answer"]) for k, v in fill.items()}, {
            ("anima_animus", "sex_at_birth"): ("subject.sex_at_birth", True),
            ("anima_animus", "gender_identity"): ("subject.gender_identity", True),
            ("anima_animus", "sex_now"): ("subject.gender_identity", False),
            ("raadsr", "cover.gender"): ("subject.gender_identity", False),
            ("raadsr", "cover.age"): ("subject.birth.date", False)})
        seq = administration(["anima_animus", "raadsr"], None)["sequence"]
        carried = {(q["exam"], q["item"]) for q in seq if q.get("profile_fill")}
        self.assertEqual(carried, set(fill))

    def test_profile_fill_names_the_item_it_is_derived_from(self):
        """data-chain review 11: an item that leaves the path with its answer derived elsewhere names, from the
        registry's ask-once overlaps, the item the runner fills from the profile (one list, in the defs)."""
        fill = {(ex, it["id"]): it["profile_fill"] for ex in ("anima_animus", "raadsr")
                for it in self.defs[ex]["items"] if it.get("profile_fill")}
        self.assertEqual(fill[("raadsr", "cover.gender")]["from"], {"exam": "anima_animus", "item": "gender_identity"})
        self.assertEqual(fill[("raadsr", "cover.age")]["from"], {"exam": "jyotish", "item": "birth_date"})
        self.assertNotIn("from", fill[("anima_animus", "sex_now")])  # routing answers it; nothing to derive
        for k, pf in fill.items():
            if pf["answer"]:
                self.assertNotIn("from", pf, k)

    def test_sequence_rows_carry_what_scoring_and_display_read(self):
        """data-chain review 9: a session is shown and scored by the rows frozen at its creation."""
        seq = administration(["pasqb", "borderline_pas", "anima_animus"], None)["sequence"]
        defs = {e: {i["id"]: i for i in self.defs[e]["items"]} for e in ("pasqb", "borderline_pas", "anima_animus")}
        for q in seq:
            it = defs[q["exam"]][q["item"]]
            self.assertEqual(q["order"], it["order"], q["item"])
            self.assertEqual(q["exam_title"], self.defs[q["exam"]]["title"])
            self.assertEqual(q.get("show_if"), it.get("show_if"))
            self.assertEqual(q.get("prefill"), it.get("prefill"))
            self.assertIn("block_title", q)
            self.assertIn("instructions", q)

    def test_every_exam_is_present_and_valid(self):
        self.assertEqual(sorted(self.defs), EXPECTED)
        res = validate_all(self.defs)
        self.assertEqual({k: v for k, v in res.items() if v}, {})

    def test_builder_output_is_valid(self):
        """The builder's output from the current sources validates (whether or not defs/ was rebuilt)."""
        built = {d["id"]: d for d in build_mod.build_all()}
        self.assertEqual({k: v for k, v in validate_all(built).items() if v}, {})

    def test_registry_items_carried_once_with_matching_ids(self):
        for ex in ("qcae", "raadsr", "soir", "pasq", "anima_animus", "paibor", "aacs"):
            d = self.defs[ex]
            ids = [it["id"] for it in d["items"] if it["registry"]]
            want = [i for (e, i) in self.reg.order if e == ex]
            self.assertEqual(ids, want, ex)
            for it in d["items"]:
                if it["registry"]:
                    self.assertEqual(it["text"], self.reg.item(ex, it["id"])["text"])

    def test_counts_and_status(self):
        n = {k: len(d["items"]) for k, d in self.defs.items()}
        self.assertEqual(n, {"qcae": 31, "raadsr": 92, "soir": 9, "pasq": 70, "pasqb": 75, "pas_wechsler": 11,
                             "anima_animus": 50, "type_modes": 24, "borderline_pas": 73, "paibor": 24,
                             "aacs": 6})
        for k in ("qcae", "raadsr", "soir", "pasq", "pasqb", "pas_wechsler", "paibor", "aacs"):
            self.assertEqual(self.defs[k]["status"], "adopted", k)
        for k in ("type_modes", "borderline_pas"):
            self.assertEqual(self.defs[k]["status"], "draft", k)
        aa = self.defs["anima_animus"]
        self.assertEqual(aa["status"], "mixed")
        st = {b["id"]: (b["status"], b["respondent"], len(b["items"])) for b in aa["blocks"]}
        self.assertEqual(st, {"routing": ("adopted", "subject", 6), "polarity_self": ("adopted", "subject", 6),
                              "polarity_observer": ("draft", "observer", 6), "anima_stage": ("draft", "subject", 16),
                              "animus_stage": ("draft", "subject", 16)})
        bp = Counter(it["block"] for it in self.defs["borderline_pas"]["items"])
        self.assertEqual(bp, {"dcs": 18, "icd11bp": 4, "bollas": 18, "pasqbs": 12, "pasqc": 15, "ptarousal": 6})

    def test_reverse_keys(self):
        rev = lambda ex: sorted((it["id"] for it in self.defs[ex]["items"] if it["reverse_keyed"]),
                                key=lambda x: (len(x), x))
        self.assertEqual(rev("qcae"), ["17", "24", "25", "27"])  # docs/modules/qcae.md
        self.assertEqual(rev("soir"), ["6"])
        self.assertEqual(rev("raadsr"), ["1", "6", "11", "18", "23", "26", "33", "37", "43", "47", "48", "53", "58",
                                         "62", "68", "72", "77"])
        self.assertEqual(rev("paibor"), ["7", "12", "14", "19", "20", "24"])  # docs/research/pai-bor/source.md
        self.assertEqual(rev("borderline_pas"), sorted(["bollas.2", "bollas.14", "pasqc.4", "pasqc.8", "pasqc.12",
                                                        "pasqc.15", "ptarousal.2", "ptarousal.5"], key=lambda x: (len(x), x)))
        for it in self.defs["pasq"]["items"]:  # PASQ keys per option, not by reversal
            self.assertIsNone(it["reverse_keyed"])
            self.assertEqual(set(it["keying"]["poles"]), {"a", "b"})
            self.assertIn(it["keying"]["poles"]["a"], "ERAH")

    def test_pasq_basic_variants(self):
        d = self.defs["pasqb"]
        basic = [it for it in d["items"] if it["block"] == "basic"]
        by_pos = Counter(it["order"] for it in basic)
        self.assertEqual(set(by_pos.values()), {2})
        self.assertEqual(len(by_pos), 36)
        for poles in ({"primd1": "E", "primd2": "F", "primd3": "U"}, {"primd1": "I", "primd2": "R", "primd3": "A"}):
            shown = [it for it in basic if poles[it["show_if"]["item"]] == it["show_if"]["equals"]]
            self.assertEqual(len(shown), 36)
            self.assertEqual(Counter(it["dimension"] for it in shown), {"EI": 12, "RF": 12, "AU": 12})

    def test_wechsler_form(self):
        d = self.defs["pas_wechsler"]
        self.assertEqual([it["id"] for it in items_in_order(d)],
                         ["form", "D", "A", "I", "BD", "S", "C", "PA", "PC", "OA", "DSy"])
        tables = {o["value"]: o["table"] for o in d["response_formats"]["test_form"]["options"]}
        self.assertEqual(tables["WAIS-R"], "Table 1")
        self.assertEqual(tables["WAIS"], "Table 2")

    def test_answer_values_match_the_consistency_scales(self):
        f = self.defs["raadsr"]["response_formats"]["raadsr4"]
        self.assertEqual([o["value"] for o in f["options"]], ["now_and_young", "only_now", "only_young", "never"])
        self.assertEqual([o["value"] for o in self.defs["qcae"]["response_formats"]["qcae4"]["options"]], [1, 2, 3, 4])
        self.assertEqual(self.defs["soir"]["forms"]["5-point"]["response_formats"]["agree9"], "agree5")
        pp = next(it for it in self.defs["anima_animus"]["items"] if it["id"] == "partner_presentation")
        self.assertEqual(pp["show_if"], {"item": "orientation", "in": ["homosexual", "bisexual"]})


class Validator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = Registry()
        cls.qcae = load("qcae")

    def broken(self, mutate, exam="qcae"):
        d = copy.deepcopy(load(exam) if exam != "qcae" else self.qcae)
        mutate(d)
        return problems(d, registry=self.reg)

    def test_valid(self):
        self.assertTrue(validate(self.qcae, registry=self.reg))

    def test_schema_violation(self):
        p = self.broken(lambda d: d["items"][0].update(status="final"))
        self.assertTrue(any(x.startswith("schema:") for x in p), p)
        with self.assertRaises(ValidationError):
            validate(dict(self.qcae, format="other"), registry=self.reg)

    def test_duplicate_item(self):
        def m(d):
            d["items"].append(copy.deepcopy(d["items"][0]))
        self.assertTrue(any("duplicate item id 1" in x for x in self.broken(m)))

    def test_unknown_format(self):
        self.assertTrue(any("unknown response format" in x for x in
                            self.broken(lambda d: d["items"][0].update(response_format="nope"))))

    def test_registry_wording_drift(self):
        self.assertTrue(any("wording differs" in x for x in
                            self.broken(lambda d: d["items"][0].update(text="Something else."))))

    def test_registry_reverse_key(self):
        self.assertTrue(any("reverse_keyed" in x for x in
                            self.broken(lambda d: d["items"][16].update(reverse_keyed=False))))

    def test_missing_registry_item(self):
        def m(d):
            d["items"].pop()
            d["blocks"][0]["items"].pop()
        self.assertTrue(any("missing from the exam" in x for x in self.broken(m)))

    def test_bad_show_if(self):
        def m(d):
            it = next(i for i in d["items"] if i["id"] == "partner_presentation")
            it["show_if"] = {"item": "orientation", "in": ["pansexual"]}
        self.assertTrue(any("not an option of orientation" in x for x in self.broken(m, "anima_animus")))

    def test_status_mismatch(self):
        def m(d):
            d["items"][0]["status"] = "draft"
        p = self.broken(m)
        self.assertTrue(any("draft item in adopted block" in x for x in p), p)
        self.assertTrue(any("should be 'mixed'" in x for x in p), p)


class Sequence(unittest.TestCase):
    def test_no_planning_without_decisions_beyond_the_registry(self):
        r = administration(["qcae", "raadsr"])
        self.assertEqual(len(r["sequence"]), 31 + 92)
        self.assertEqual(r["plan"]["count_total"], len(r["sequence"]))
        self.assertEqual(sum(not q["asked"] for q in r["sequence"]), r["plan"]["count_saved"])

    def test_split_response_from_the_planner(self):
        r = administration(["qcae", "raadsr"], decisions={"qcae7-raadsr68": "ask_once"})
        q7 = next(q for q in r["sequence"] if q["exam"] == "qcae" and q["item"] == "7")
        r68 = next(q for q in r["sequence"] if q["exam"] == "raadsr" and q["item"] == "68")
        self.assertEqual(q7["merged"]["part_b"]["key"], "before_16")
        self.assertEqual(q7["merged"]["answers_for"], ["raadsr.68"])
        self.assertFalse(r68["asked"])
        self.assertEqual(r68["derived_from"], {"exam": "qcae", "item": "7"})

    def test_exams_outside_the_registry_pass_through(self):
        r = administration(["pas_wechsler", "type_modes"])
        self.assertIsNone(r["plan"])
        self.assertEqual(len(r["sequence"]), 11 + 24)
        self.assertTrue(all(q["asked"] for q in r["sequence"]))
        r = administration(["borderline_pas", "anima_animus"])
        self.assertEqual(r["plan"]["exams"], ["anima_animus"])
        self.assertEqual(r["sequence"][0]["exam"], "borderline_pas")

    def test_unknown_exam(self):
        with self.assertRaises(KeyError):
            administration(["nope"])


class AboutYouPointers(unittest.TestCase):
    """The pointer row of a take that points to About you answers takes its keys from the module's own FACT_KEYS and
    names no channel of its own (T8)."""

    def test_the_row_reads_the_modules_fact_keys(self):
        from soir import readings
        rows = [r for r in build_mod.chart_pointers() if r["field"] == "about_you_from"]
        self.assertEqual([r["module"] for r in rows], ["soir"])
        self.assertEqual(rows[0]["points_to"]["reads"], list(readings.FACT_KEYS))
        self.assertNotIn("Tzadi", rows[0]["basis"])
        self.assertEqual(list(build_mod.about_you_modules()), ["soir"])


class Groups(unittest.TestCase):
    """The thematic groups (docs/modules/exams.md, The groups)."""

    @classmethod
    def setUpClass(cls):
        cls.defs = load_all()
        cls.groups = groups()

    def broken(self, mutate):
        gs = read_groups()
        mutate(gs)
        return groups_problems(self.defs, gs)

    def test_valid(self):
        self.assertEqual(groups_problems(self.defs), [])

    def test_card_counts_come_from_the_definitions(self):
        """The loop council's 361 (resolution section 4) was counted before PAI-BOR (24) and the AACS (6) became
        exams; the definitions now give 391."""
        n = card_counts(self.defs)
        self.assertEqual({e: c["dealt"] for e, c in n.items()},
                         {"aacs": 6, "anima_animus": 38, "borderline_pas": 73, "paibor": 24, "pasq": 70, "pasqb": 36,
                          "qcae": 31, "raadsr": 80, "soir": 9, "type_modes": 24})
        self.assertEqual(sum(c["dealt"] for c in n.values()), 391)
        self.assertEqual(sum(c["dealt"] for e, c in n.items() if e not in ("paibor", "aacs")), 361)
        self.assertEqual(sum(c["forced_choice"] for c in n.values()), 106)

    def test_givens_and_groups_cover_every_item(self):
        given = sum(len(b["items"]) for e, d in self.defs.items() for b in d["blocks"] if (e, b["id"]) in givens())
        self.assertEqual(given + sum(len(g["items"]) for g in self.groups.values()),
                         sum(len(d["items"]) for d in self.defs.values()))

    def test_a_group_reads_in_the_module_its_answers_are_filed_under(self):
        with open(build_mod.ITEMS_JSON, encoding="utf-8") as f:
            rows = {(r["exam"], r["item"]): r for r in json.load(f)["rows"] if r["kind"] == "item"}
        for g in self.groups.values():
            self.assertEqual({rows[(g["exam"], i)]["module"] for i in g["items"]}, {g["module"]}, g["id"])

    def test_broken_groups_are_found(self):
        def find(text, mutate):
            p = self.broken(mutate)
            self.assertTrue(any(text in x for x in p), p)
        by = lambda gs, i: next(g for g in gs if g["id"] == i)
        find("card soir.4 is in 0 groups", lambda gs: by(gs, "soir-attitude-casual")["items"].remove("4"))
        find("card soir.4 is in 2 groups", lambda gs: by(gs, "soir-desire-fantasy")["items"].append("4"))
        find("item 4 is outside soir / Desire", lambda gs: by(gs, "soir-desire-fantasy")["items"].append("4"))
        find("not a card", lambda gs: by(gs, "raadsr-language")["items"].append("cover.age"))
        find("not all shown to the same person", lambda gs: by(gs, "pasqb-e-strain")["items"].append("I1"))
        find("joined by hyphens", lambda gs: by(gs, "dcs-mood").update(id="dcs.mood"))
        find("listed twice", lambda gs: by(gs, "dcs-mood").update(id="dcs-anger"))
        find("do not pack", lambda gs: by(gs, "raadsr-language")["items"].append("2"))
        find("not in the group", lambda gs: by(gs, "paibor-reckless").update(unread=["1"]))
        find("no such section", lambda gs: by(gs, "dcs-mood").update(source="docs/modules/qcae.md, Nowhere"))
        find("proposed (with why)", lambda gs: by(gs, "qcae-simulation-shoes").pop("why"))

    def ends(self, g):
        """Answers at the group's high end and at its low end."""
        items = {i["id"]: i for i in self.defs[g["exam"]]["items"]}
        out = ({}, {})
        for i in g["items"]:
            f = self.defs[g["exam"]]["response_formats"][items[i]["response_format"]]
            v = [o["value"] for o in f["options"]]
            v = v if f["type"] in ("choice", "forced_choice") else v[::-1]
            out[bool(items[i]["reverse_keyed"])][i], out[not items[i]["reverse_keyed"]][i] = v[0], v[-1]
        return out

    def test_every_group_reads_both_ends_in_words(self):
        for gid, g in self.groups.items():
            high, low = self.ends(g)
            if g.get("reading") is False:
                self.assertEqual((reading(gid, high), reading(gid, low)), (None, None), gid)
                continue
            self.assertEqual(reading(gid, high)["band"], "clearly toward " + g["high"], gid)
            self.assertEqual(reading(gid, low)["band"], "clearly toward " + g["low"], gid)
            for a in (high, low):
                r = reading(gid, a)
                self.assertNotRegex(r["band"] + r["text"] + g["idea"] + g["insight"], r"\d", gid)

    def test_reading(self):
        # item 6 is reverse-keyed: 1 is the permissive end; other items are ignored; the order is the answering order
        r = reading("soir-attitude-casual", {"6": 3, "9": 9, "4": 7, "5": 6})
        self.assertEqual(r, {"band": "leaning toward being open to sex without commitment",
                             "text": "Your answers lean toward being open to sex without commitment.",
                             "answered": 3, "of": 3, "order": ["6", "4", "5"]})
        self.assertIsNone(reading("soir-attitude-casual", {"4": 7, "5": None}))
        self.assertEqual(reading("soir-attitude-casual", {"4": 5, "6": 5})["band"],
                         "between being open to sex without commitment and wanting commitment before sex")
        with self.assertRaises(ValueError):
            reading("soir-attitude-casual", {"4": 10, "5": 1})
        with self.assertRaises(KeyError):
            reading("nope", {})

    def test_the_scored_direction_agrees_with_the_scorer(self):
        """RAADS-R lists its options from the high end; its scorer gives the same direction for every item."""
        from exams.groups import _position
        from raadsr.key import item_score
        d = self.defs["raadsr"]
        for i in cards(self.defs)["raadsr"]:
            f = d["response_formats"][i["response_format"]]
            for o in f["options"]:
                self.assertAlmostEqual(_position(i, f, o["value"]) * 3, item_score(i["id"], o["value"]))

    def test_no_group_reading_over_self_harm(self):
        """Self-harm is handled in the analysis only: its cards are dealt and no band averages them."""
        self.assertEqual({i for i, g in self.groups.items() if g.get("reading") is False},
                         {"dcs-self-harm", "pasq-ei-reliance", "pasqb-f-guard", "pasqb-r-reach"})
        careful = {"13": 0, "21": 0, "22": 0, "23": 0, "24": 3}
        r = reading("paibor-reckless", dict(careful, **{"17": 3}))
        self.assertEqual(r, reading("paibor-reckless", careful))
        self.assertEqual((r["band"], r["of"]), ("clearly toward acting with care", 5))

    def test_forced_choice_reading(self):
        r = reading("pasq-ei-sharing", {"44": "a", "17": "b", "37": "a"})
        self.assertEqual((r["band"], r["order"]), ("leaning toward letting others see what you feel", ["44", "17", "37"]))
        self.assertEqual(r["text"], "You chose letting others see what you feel more often than keeping what you feel "
                                    "to yourself.")
        self.assertEqual(reading("pasqb-e-strain", {"E14": "a", "E25": "b"})["text"],
                         "You chose mood that swings after strain about as often as mood that does not swing after strain.")


class Cli(unittest.TestCase):
    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli(list(argv))
        return code, out.getvalue()

    def test_validate_and_list(self):
        code, out = self.run_cli("validate")
        self.assertEqual(code, 0, out)
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), len(EXPECTED))

    def test_show(self):
        code, out = self.run_cli("show", "soir")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 9)


if __name__ == "__main__":
    unittest.main()
