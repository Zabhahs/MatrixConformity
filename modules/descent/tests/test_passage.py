"""The passage (docs/design/essence.md, Build plan, step 0a): the Essence, open_take, open_snapshot, resolve_pointer,
the as-of view built on them, one opening per descent, and each module's readings.work_out against its own
scorer. The battery through the server is in server/tests/test_passage.py.

Run from modules/:  python3 -m unittest discover -s descent/tests -t .
"""
import copy
import dataclasses
import json
import os
import unittest
from unittest import mock

from descent import as_of_view, passage
from descent.passage import Essence

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.abspath(os.path.join(HERE, "..", ".."))
SAMPLES = os.path.join(MODULES, "visualizer", "samples")
FIX = os.path.join(MODULES, "profile", "uprofile", "tests", "fixtures")
HELD = passage.registry_passages()["held"]
# readings whose passages row says the function does not make them yet: the scorer keeps storing them
NOT_MADE = {r["key"] for r in passage.registry_passages()["passages"] if r.get("not_made")}
# the polar lines and shares (group 7, X4 and T1): readings no scorer stores, so a comparison with what a scorer stored leaves them out
POLAR = {r["key"] for r in passage.registry_passages()["passages"] if r.get("polar")}


def without_polar(values):
    return {k: v for k, v in values.items() if k not in POLAR}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def essence_keys(values):
    """A take's stored keys as the change keeps them: without the readings (held passage or removed)."""
    return {k: v for k, v in values.items() if HELD.get(k) not in ("passage", "removed")}


def readings(values):
    return {k: v for k, v in values.items() if HELD.get(k) == "passage" and v is not None and k not in NOT_MADE
            and k not in POLAR}


class EssenceObject(unittest.TestCase):
    def test_fields_are_the_designs(self):
        self.assertEqual([f.name for f in dataclasses.fields(Essence)],
                         ["module", "take", "answers", "answer_sets", "values", "extra", "history"])

    def test_answers_from_the_side_block_and_answer_rows(self):
        take = {"observation": {"observation_id": "q1"}, "values": {},
                "extra": {"responses": {"1": 3, "2": 4}, "ptarousal_responses": {"1": 2}},
                "answers": {"QCAE": {"3": 1}}}
        e = passage.essence_of("qcae", take)
        self.assertEqual(e.answers, {"QCAE": {"1": 3, "2": 4, "3": 1}, "QCAE:ptarousal_responses": {"1": 2}})
        r = passage.essence_of("raadsr", {"observation": {}, "values": {},
                                          "extra": {"items": {"1": {"answer": "never", "score": 3}}}})
        self.assertEqual(r.answers, {"RAADS-R": {"1": "never"}})


class Pointers(unittest.TestCase):
    VIEW = {"modules": {
        "subject": {"observation": {"observation_id": "about-1"}, "values": {"subject.gender_identity": "woman",
                                                                             "subject.birth.lat": 47.6}},
        "anima_animus": {"observation": {"observation_id": "aa-1"}, "values": {},
                         "answers": {"anima_animus": {"gender_identity": {"pointer": {
                             "observation_id": "about-1", "item": "subject.gender_identity", "via": "About you"}}}}},
        "raadsr": {"observation": {"observation_id": "rr-1"}, "values": {},
                   "answers": {"RAADS-R": {"cover.gender": {"pointer": {
                       "observation_id": "aa-1", "instrument": "anima_animus", "item": "gender_identity",
                       "via": "anima_animus.gender_identity"}}}}},
    }}

    def test_a_chain_ends_at_the_first_stored_answer(self):
        p = {"observation_id": "rr-1", "instrument": "RAADS-R", "item": "cover.gender"}
        self.assertEqual(passage.resolve_pointer(self.VIEW, p), "woman")

    def test_a_missing_or_circular_pointer_gives_none(self):
        self.assertIsNone(passage.resolve_pointer(self.VIEW, {"observation_id": "nowhere", "item": "x"}))
        loop = {"modules": {"a": {"observation": {"observation_id": "a1"}, "values": {},
                                  "answers": {"x": {"i": {"pointer": {"observation_id": "a1", "item": "i"}}}}}}}
        self.assertIsNone(passage.resolve_pointer(loop, {"observation_id": "a1", "item": "i"}))

    def test_the_essence_holds_the_resolved_values(self):
        e = passage.essence_of("raadsr", dict(self.VIEW["modules"]["raadsr"]), view=self.VIEW)
        self.assertEqual(e.answers["RAADS-R"]["cover.gender"], "woman")
        chart = {"observation": {"observation_id": "jy-1", "birth_observation": "about-1"}, "values": {}}
        self.assertEqual(passage.essence_of("jyotish", chart, view=self.VIEW).answers["subject.birth"], {"lat": 47.6})


class OldTakes(unittest.TestCase):
    """A take stored with its readings is read as stored; only what it lacks is filled (essence.md section 6)."""

    def test_stored_readings_stand(self):
        for name in sorted(os.listdir(SAMPLES)):
            if not name.endswith(".json"):
                continue
            s = load(os.path.join(SAMPLES, name))
            for mod, block in s["modules"].items():
                stored = block.get("values") or {}
                take = {"observation": block.get("observation"), "values": stored, "extra": block.get("extra") or {}}
                opened = passage.open_take(mod, take, block, s.get("as_of"), current=False)
                for k, v in stored.items():
                    if mod in passage.DROP_REMOVED and HELD.get(k) == "removed":
                        self.assertNotIn(k, opened, "%s %s %s" % (name, mod, k))  # section 6: dropped on opening
                        continue
                    o = opened.get(k)
                    if isinstance(v, dict) and isinstance(o, dict):  # an older position gains its detail fields
                        o = {f: o.get(f) for f in v}
                    self.assertEqual(o, v, "%s %s %s" % (name, mod, k))

    def test_a_reading_the_take_lacks_is_filled(self):
        take = {"observation": {"observed_at": "2026-01-01"}, "values": {"journal.first": "2025-03-01T12:00:00Z",
                                                                          "journal.last": "2026-01-05T12:00:00Z"}}
        self.assertEqual(passage.open_take("journal", take)["journal.span_days"], 310.0)
        take["values"]["journal.span_days"] = 1.0
        self.assertEqual(passage.open_take("journal", take)["journal.span_days"], 1.0)

    def test_a_reading_filled_into_an_old_take_keeps_the_functions_form(self):
        """A take that records no version of the reading functions was stored with its readings: a reading it lacks
        is filled as the function returns it, as before group 1 (310.0 stays a float). A take that records the
        version may have been stored without its readings by a done group: the reading comes back in the form the
        store reads a stored value back in (a whole number as an int, uprofile.registry number_as_read)."""
        old = {"observation": {"observed_at": "2026-01-01"}, "values": {"journal.first": "2025-03-01T12:00:00Z",
                                                                         "journal.last": "2026-01-05T12:00:00Z"}}
        got = passage.open_take("journal", old)["journal.span_days"]
        self.assertEqual((got, type(got)), (310.0, float))
        new = copy.deepcopy(old)
        new["observation"]["readings_version"] = "1"
        got = passage.open_take("journal", new)["journal.span_days"]
        self.assertEqual((got, type(got)), (310, int))

    def test_an_old_journal_take_keeps_its_three_readings_and_drops_the_counts_nothing_reads(self):
        """A journal take stored before T11 of docs/OPEN-ITEMS.md holds all 19 counts. Opened, it gives the three
        that are read (registry held "passage"), as stored; the 16 the registry holds "removed" leave it (section
        6). Nothing stored changes."""
        p = load(os.path.join(FIX, "journal_stats.json"))["profiles"][0]
        values = {k: v for k, v in p.items() if k.startswith("journal.")}
        self.assertEqual(len(values), 19)
        take = {"observation": {"observed_at": "2026-01-05T12:00:00Z"}, "values": values}
        before = copy.deepcopy(take)
        opened = passage.open_take("journal", take)
        self.assertEqual(opened, {k: values[k] for k in ("journal.entries_count", "journal.words", "journal.span_days")})
        self.assertEqual(type(opened["journal.span_days"]), type(values["journal.span_days"]))
        self.assertEqual(take, before)

    def test_removed_keys_dropped_only_for_the_groups_done(self):
        """Groups 1 to 6 are done (Da'at, the journal, the chat intake; the two chart engines, which hold no removed
        key; QCAE, RAADS-R, SOI-R and the AACS; Anima / Animus; PAS; Borderline): their removed keys leave every take
        when it is opened."""
        self.assertEqual(passage.DROP_REMOVED,
                         frozenset({"consistency", "journal", "intake", "jyotish", "babylonian",
                                    "qcae", "raadsr", "soir", "aacs", "anima_animus", "pas", "borderline"}))
        self.assertEqual(passage.removed_keys("jyotish") | passage.removed_keys("babylonian"), set())
        self.assertEqual(passage.removed_keys("qcae") | passage.removed_keys("raadsr") | passage.removed_keys("aacs"),
                         {"qcae.total"})
        self.assertEqual(passage.removed_keys("soir"), {"soir.norm.z.global", "soir.norm.mean.global"})
        self.assertEqual(len(passage.removed_keys("anima_animus")), 13)
        self.assertEqual(len(passage.removed_keys("pas")), 16)
        self.assertEqual(len(passage.removed_keys("borderline")), 31)
        for module, key in (("consistency", "consistency.severity"), ("journal", "journal.mean_words"),
                            ("qcae", "qcae.total"), ("soir", "soir.norm.z.global"), ("soir", "soir.norm.mean.global"),
                            ("anima_animus", "anima_animus.input.sex_at_birth"),
                            ("anima_animus", "anima_animus.anima.stage_mean.1"),
                            ("anima_animus", "anima_animus.polarity.observer_scores"),
                            ("pas", "pas.ei.first_pole_share"), ("pas", "pas.hl.first_pole_share"),
                            ("pas", "pas.rf.compensation_scaled"), ("pas", "pas.au.modification_score"),
                            ("pas", "pas.ei.awareness"), ("pas", "pas.au.defended_tension"),
                            ("borderline", "borderline.icd11.severity"), ("borderline", "borderline.paibor.total"),
                            ("borderline", "borderline.msi_bpd.criteria")):
            self.assertIn(key, passage.removed_keys(module))
            self.assertNotIn(key, passage.open_take(module, {"observation": {}, "values": {key: 1}}))

    def test_a_take_scored_under_another_version_keeps_its_readings(self):
        take = {"observation": {"readings_version": "0"}, "values": {"journal.first": "2025-03-01T12:00:00Z",
                                                                      "journal.last": "2026-01-05T12:00:00Z"}}
        self.assertNotIn("journal.span_days", passage.open_take("journal", take))

    def test_readings_found_through_the_registry(self):
        import intake.readings
        import qcae.readings
        self.assertIs(passage.readings_module("journal"), intake.readings)
        self.assertIs(passage.readings_module("qcae"), qcae.readings)
        self.assertIsNone(passage.readings_module("subject"))
        for home in {r.get("home") for r in passage.registry_passages()["passages"]}:
            row = next(r for r in passage.registry_passages()["passages"] if r.get("home") == home and r.get("function"))
            self.assertEqual(passage.readings_module(home).__name__, row["function"].rsplit(".", 1)[0])


class AsOfView(unittest.TestCase):
    def test_an_answer_set_is_never_the_current_take(self):
        s = {"as_of": "2026-12-10", "modules": {"pas": {
            "observation": {"observation_id": "pas-s2", "observed_at": "2026-12-01", "role": "responses"},
            "values": {"pas.contact_stability": 0.5},
            "history": [{"observation": {"observation_id": "pas-s1", "observed_at": "2026-11-01"},
                         "values": {"pas.ei.primitive": "E"}}]}}}
        b = as_of_view(s)["blocks"]["pas"]
        self.assertEqual(b["observation"]["observation_id"], "pas-s1")
        self.assertEqual(b["values"].get("pas.ei.primitive"), "E")

    def test_each_earlier_take_keeps_its_own_side_block(self):
        s = {"as_of": "2026-12-10", "modules": {"qcae": {
            "observation": {"observation_id": "q2", "observed_at": "2026-12-01"}, "values": {},
            "extra": {"responses": {}},
            "history": [{"observation": {"observation_id": "q1", "observed_at": "2026-11-01"}, "values": {},
                         "extra": {"responses": {str(i): 3 for i in range(1, 32)}}}]}}}
        b = as_of_view(s)["blocks"]["qcae"]
        self.assertEqual(b["history"][0]["extra"]["responses"]["1"], 3)
        self.assertEqual(b["history"][0]["values"]["qcae.perspective_taking"], 30)  # worked out from its answers

    def test_a_change_to_an_opened_document_does_not_reach_the_snapshot(self):
        def wreck(x):
            for v in list(x.values() if isinstance(x, dict) else x):
                if isinstance(v, (dict, list)):
                    wreck(v)
            x.clear()
        snap = load(os.path.join(SAMPLES, "sample_full.json"))
        before = json.dumps(snap)
        wreck(passage.open_snapshot(snap))
        self.assertEqual(json.dumps(snap), before)
        for module, block in snap["modules"].items():
            e = passage.essence_of(module, block)
            wreck(e.take)
            wreck(e.extra)
        self.assertEqual(json.dumps(snap), before)

    def test_open_snapshot_has_the_snapshot_shape(self):
        doc = passage.open_snapshot(load(os.path.join(SAMPLES, "sample_full.json")), None, ["qcae", "pas"])
        self.assertEqual(set(doc["modules"]), {"qcae", "pas"})
        for b in doc["modules"].values():
            self.assertEqual(set(b), {"observation", "values", "key_meta", "history", "extra"})
        self.assertIn("qcae.contagion_vs_perspective", doc["modules"]["qcae"]["values"])

    def test_a_module_opened_alone_is_as_in_the_whole_view(self):
        """Only the modules asked for are opened, and each still reads the others' answers (here the AACS, for MF)."""
        made = {"as_of": "2026-12-10", "modules": {
            "anima_animus": {"observation": {"observation_id": "aa-1", "observed_at": "2026-06-03", "readings_version": "1"},
                             "values": {}, "answers": {"anima_animus": {"tmf_%d" % k: 1 + k for k in range(1, 7)}}},
            "aacs": {"observation": {"observation_id": "ac-1", "observed_at": "2026-06-02", "readings_version": "1"},
                     "values": {}, "answers": {"AACS": {str(k): 2 + k for k in range(1, 7)}}}}}
        for snap in (made, load(os.path.join(SAMPLES, "sample_full.json"))):
            whole = passage.open_snapshot(snap)["modules"]
            for m in whole:
                with mock.patch.object(passage, "open_take", side_effect=passage.open_take) as opened:
                    self.assertEqual(passage.open_snapshot(snap, None, {m})["modules"], {m: whole[m]})
                self.assertEqual({c.args[0] for c in opened.call_args_list}, {m})


class OneOpening(unittest.TestCase):
    def test_each_take_is_opened_once_per_descent(self):
        import importlib
        resolve = importlib.import_module("visualizer.resolver.resolve")
        s = load(os.path.join(SAMPLES, "sample_full.json"))
        real = passage.open_take
        with mock.patch.object(passage, "open_take", side_effect=real) as m:
            resolve.gather(copy.deepcopy(s))
        takes = sum(1 + len(b.get("history") or []) for b in s["modules"].values())
        self.assertEqual(m.call_count, takes)
        with mock.patch.object(passage, "open_take", side_effect=real) as m:
            resolve.resolve(copy.deepcopy(s))
        self.assertEqual(m.call_count, takes)  # the scene's descent too


class NoStationInCode(unittest.TestCase):
    """A module's station and channel are data (tree.json, the registry): the passage finds a module's readings
    by its registry rows and asks the module what it needs, so moving a module needs no change of code."""

    def test_each_module_declares_what_it_needs(self):
        import jyotish.readings
        import pas.readings
        import qcae.readings
        self.assertIs(passage._declared("jyotish", "reread"), jyotish.readings.reread)
        self.assertTrue(passage._declared("pas", "EARLIER_TAKES") and passage._declared("pas", "ALL_ANSWER_SETS"))
        self.assertEqual(passage._declared("qcae", "SIDE_BLOCK_ANSWERS"), qcae.readings.SIDE_BLOCK_ANSWERS)
        self.assertIsNone(passage._declared("subject", "reread"))


class WorkOutEqualsTheScorer(unittest.TestCase):
    """For each module: work_out on the essence of a freshly scored take returns exactly what the scorer stored
    for every reading (held passage)."""

    def check(self, module, take, as_of=None, answers=None, answer_sets=None):
        e = passage.essence_of(module, take, values=essence_keys(take["values"]))
        for inst, rows in (answers or {}).items():
            e.answers[inst] = rows
        e.answer_sets = answer_sets or []
        got = passage.work_out(module, e, as_of)
        self.assertEqual({k: v for k, v in got.items() if HELD.get(k) == "passage" and k not in POLAR},
                         readings(take["values"]), module)
        return got

    def test_qcae(self):
        from qcae import scoring
        full = {str(i): (i % 4) + 1 for i in range(1, 32)}
        self.check("qcae", scoring.score({"qcae": full, "ptarousal": {str(i): (i % 4) + 1 for i in range(1, 7)}}))
        skipped = dict(full)
        del skipped["5"]
        got = self.check("qcae", scoring.score({"qcae": skipped}))
        self.assertNotIn("qcae.perspective_taking", got)

    def test_raadsr(self):
        from raadsr import key
        from raadsr.scorer import score
        resp = {"raadsr": {str(i): key.OPTIONS[i % 4] for i in range(1, 81)}}
        self.check("raadsr", score(resp, derive=False))
        del resp["raadsr"]["14"]
        self.check("raadsr", score(resp, derive=False))

    def test_soir(self):
        from soir import observe
        inp = {"responses": {str(i): (i % 9) + 1 for i in range(1, 10)}, "observed_at": "2026-06-01T00:00:00Z",
               "profile_values": {"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"}}
        about = {passage.ABOUT_YOU: dict(inp["profile_values"])}  # the facts the take points to (T8)
        got = self.check("soir", observe.build(inp), answers=about)
        self.assertEqual(got["soir.norm.sex"], "female")
        inp["profile_values"] = {"subject.birth.date": "1950-01-01"}
        self.check("soir", observe.build(inp), answers={passage.ABOUT_YOU: dict(inp["profile_values"])})
        inp["profile_values"] = {"subject.birth.date": "2027-01-01"}  # after the take: the position is refused
        got = self.check("soir", observe.build(inp), answers={passage.ABOUT_YOU: dict(inp["profile_values"])})
        self.assertIn("soir.norm.refused", got)
        inp["profile_values"] = {}  # no birth date: no position, and no pointer to work one out from
        self.check("soir", observe.build(inp))

    def test_aacs(self):
        from aacs import scoring
        self.check("aacs", scoring.score({"aacs": {"1": 4, "2": 6, "3": 5, "4": 7, "5": 3}}))
        self.check("aacs", scoring.score({"aacs": {"1": 4, "2": 6, "3": 5, "4": 7}}))

    def test_anima_animus_with_observers(self):
        from anima_animus import scorer
        from anima_animus.scoring import ItemBank
        bank = ItemBank()
        own = {i: 1 + (n % 5) for n, i in enumerate(sorted(bank.self_items())) if not i.startswith("tmf_")}
        own.update({"tmf_%d" % k: 1 + k % 7 for k in range(1, 7)})
        obs = [{"observer_id": "o1", "answers": {"aa_pol_obs_%d" % k: 1 + (k * 2) % 7 for k in range(1, 7)}},
               {"observer_id": "o2", "answers": {"aa_pol_obs_%d" % k: 7 - k for k in range(1, 7)}}]
        inputs = {"sex_at_birth": "female", "gender_identity": "woman", "orientation": "heterosexual"}
        block = scorer.score({"inputs": inputs, "responses": own, "observers": obs})
        types = {k: v for k, v in own.items() if k.startswith("aa_type_")}
        self_form = {k: v for k, v in own.items() if not k.startswith("aa_type_")}
        sets = [{"observation": {"rater": "observer", "observer_id": o["observer_id"]},
                 "answers": {"anima_animus": o["answers"]}} for o in obs]
        got = self.check("anima_animus", block, answers={"anima_animus": dict(self_form, **inputs),
                                                         "type_modes": types}, answer_sets=sets)
        self.assertIn("anima_animus.polarity.observer", got)

    def test_borderline(self):
        from borderline import scorer
        params = scorer.load_params()
        known, scales = scorer.load_items(params)
        items = {i: scales[it["response_scale"]]["values"][n % len(scales[it["response_scale"]]["values"])]
                 for n, (i, it) in enumerate(sorted(known.items()))}
        pai = {str(k): k % 4 for k in range(1, 25)}
        take = scorer.score({"items": items, "paibor": {"items": pai, "reverse_applied": False}}, None)
        for k, v in (take["extra"].get("keys_outside_schema") or {}).items():
            if v is not None:
                take["values"].setdefault(k, v)
        got = self.check("borderline", take, answers={"borderline_pas": items, "paibor": pai})
        self.assertIn("borderline.features.24", got)
        self.assertIn("borderline.flags.self_harm_positive", got)
        nopai = scorer.score({"items": items}, None)
        self.check("borderline", nopai, answers={"borderline_pas": items})

    def test_consistency(self):
        take = load(os.path.join(FIX, "consistency_check.json"))
        self.check("consistency", take)

    def test_journal_and_intake(self):
        """The journal's readings from its entries (T11 of docs/OPEN-ITEMS.md): the counts intake/readings.py
        journal_counts makes, which `intake stats --journal` reports (intake/tests/test_journal.py checks them
        through an intake store and the profile store). The chat intake's span from its days."""
        from intake import readings as ir
        entries = [{"text": "One two three.\n\n> quoted words here", "title": "A", "ts_utc": "2025-03-01T12:00:00Z",
                    "local": "2025-03-01T07:00:00", "epoch": 1740830400.0, "time_inferred": 0, "source": "j",
                    "conversation": "j", "quoted_paragraphs": 1},
                   {"text": "Four five.", "ts_utc": "2026-01-05T12:00:00Z", "local": "2026-01-05T07:00:00",
                    "epoch": 1767614400.0, "time_inferred": 1, "source": "j", "conversation": "j"}]
        counts = ir.journal_counts(entries)
        self.assertEqual((counts["journal.entries_count"], counts["journal.words"], counts["journal.span_days"]),
                         (2, 5, 310.0))
        self.check("journal", {"observation": {}, "values": counts}, answers={ir.ENTRIES: ir.entry_rows(entries)})
        self.assertEqual(ir.entries_of(ir.entry_rows(entries)), entries)
        self.check("intake", {"observation": {}, "values": {"intake.first_day": "2026-01-01",
                                                            "intake.last_day": "2026-01-31", "intake.span_days": 31}})

    def test_jyotish_charts(self):
        from jyotish.jyotish import CONSUMED, profile_keys
        from jyotish.tests.test_jyotish import CHARTS, run
        for name in CHARTS:
            doc = run(name)
            values = dict(profile_keys(doc), **(doc.get("profile") or {}))
            take = {"observation": {"as_of": doc["current"]["as_of"]}, "values": values,
                    "extra": {k: v for k, v in doc.items() if k not in CONSUMED}}
            got = self.check("jyotish", take, as_of=doc["current"]["as_of"])
            self.assertIn("jyotish.frame.ecliptic_tilt", got, name)

    def test_babylonian_charts(self):
        from babylonian.engine import CONSUMED, profile_keys
        from babylonian.tests.test_babylonian import BIRTHS, LEVELS, run
        for name in BIRTHS:
            for level in LEVELS:
                doc = run(name, level)
                values = dict(doc.get("profile") or {})
                values.update(profile_keys(doc))
                for k in NOT_MADE:
                    values.pop(k, None)
                take = {"observation": {"input_level": doc.get("input_level")}, "values": values,
                        "extra": {k: v for k, v in doc.items() if k not in CONSUMED}}
                self.check("babylonian", take)

    def test_pas_one_session(self):
        from pas import observe, readings
        pasq = {str(i): "ab"[i % 2] for i in range(1, 71)}
        entry = observe.score({"kind": "pasq", "source": "in_app", "observed_at": "2026-06-01T00:00:00Z",
                               "primitive": {"answers": pasq}, "pasqc": {"answers": {"pasqc.%d" % i: 1 + i % 5
                                                                                     for i in range(1, 16)}}})
        take = {"observation": dict(entry["observation"], observation_id="pas-s1"), "values": entry["values"]}
        e = passage.essence_of("pas", take, values=essence_keys(entry["values"]))
        e.answers = {"pasq": pasq, "pasqc": {"pasqc.%d" % i: 1 + i % 5 for i in range(1, 16)}}
        got = readings.work_out(e)
        self.assertEqual({k: v for k, v in got.items() if HELD.get(k) == "passage" and k not in POLAR}, readings_of(entry))

    def test_pas_a_stored_take_enters_the_replay_as_stored(self):
        from pas import readings
        e = Essence("pas", take={"observed_at": "2026-01-01"}, values={"pas.ei.primitive": "E", "pas.stress": 0.25})
        self.assertEqual(readings.work_out(e), {"pas.ei.primitive": "E", "pas.stress": 0.25})


class GroupSevenWorksOutThePolarReadings(unittest.TestCase):
    """Group 7 (X4 and T1 of docs/OPEN-ITEMS.md): each home module works out the polar lines of its own answers and its share of the
    lines that draw on several spheres, by calling modules/polar as a library; held 'passage', stored by no take, attached to the
    home's own take. The values are the rule and key of modules/polar applied to the answers the essence holds."""

    def rows(self):
        from polar import home
        return {r["key"]: r for r in home.keys()}

    def test_the_registry_has_a_row_and_an_axis_for_each_of_the_46(self):
        from polar import home
        reg = {r["key"]: r for r in passage.registry_passages()["passages"]}
        types = passage.registry_passages()["types"]
        self.assertEqual(len(self.rows()), 46)
        for k, r in self.rows().items():
            self.assertEqual(HELD.get(k), "passage", k)
            self.assertEqual(types.get(k), "vector", k)
            row = reg[k]
            self.assertEqual((row["home"], row["function"], row["polar"]), (r["home"], r["home"] + ".readings.work_out",
                                                                          {"line": r["line"], "as": r["kind"]}), k)
            made = {m["answers"]: set(m["items"].split(",")) for m in row["made_from"] if "answers" in m}
            for inst, codes in r["instruments"].items():
                self.assertTrue(set(codes) <= made[inst], (k, inst))
        self.assertEqual(passage.polar_keys(), set(self.rows()))
        for module in {r["home"] for r in self.rows().values()}:
            rm = passage.readings_module(module)
            self.assertTrue(set(home.readings_map(module)) <= set(rm.READINGS), module)
            self.assertEqual(rm.VERSION, "1")  # nothing an earlier take was scored under changed

    def test_a_new_take_stores_none_and_opens_to_all_its_home_gives(self):
        from polar import home
        from qcae import scoring
        from raadsr import key
        from raadsr.scorer import score as raadsr
        full = {str(i): (i % 4) + 1 for i in range(1, 32)}
        takes = {"qcae": scoring.score({"qcae": full, "ptarousal": {str(i): (i % 4) + 1 for i in range(1, 7)}}),
                 "raadsr": raadsr({"raadsr": {str(i): key.OPTIONS[i % 4] for i in range(1, 81)}}, derive=False)}
        for module, take in takes.items():
            take["observation"].update(observation_id=module + "-1", readings_version="1")
            kept = passage.stored_part(module, take)
            self.assertFalse(set(kept) & passage.polar_keys(), module)
            self.assertTrue(all(passage.worked_out_key(module, k) for k in home.readings_map(module)), module)
            opened = passage.open_take(module, dict(take, values=kept))
            got = {k: v for k, v in opened.items() if k in passage.polar_keys()}
            self.assertEqual(set(got), set(home.readings_map(module)), module)
            self.assertEqual(got, home.readings(module, passage.take_answers(module, take)), module)

    def test_the_numbers_are_the_rule_applied_to_the_answers(self):
        from polar import home, score as S
        from qcae import scoring
        take = scoring.score({"qcae": {str(i): (i % 4) + 1 for i in range(1, 32)}})
        take["observation"].update(observation_id="qcae-1", readings_version="1")
        opened = passage.open_take("qcae", dict(take, values=passage.stored_part("qcae", take)))
        share = opened["qcae.polar_share.READ"]
        m = home.load()
        keys = [r for r in home.keys("qcae") if r["line"] == "READ"][0]["items"]
        latest = home.latest_of(passage.take_answers("qcae", take), m)
        shown, entries, _ = S.item_entries(m.data, keys, {k: m.data.key[k]["pull"] for k in keys}, latest)
        self.assertEqual((share["answered"], share["shown"]), (len(entries), len(shown)))
        self.assertAlmostEqual(share["pull_sum"], sum(e["contribution"] for e in entries), 9)
        # this take answered no perspective-under-arousal question: the share of STRESS is nothing answered, of six that could be shown
        self.assertEqual(opened["qcae.polar_share.STRESS"], {"pull_sum": 0, "answered": 0, "shown": 6, "pull_square_sum": 0,
                                                              "toward_a": 0, "toward_b": 0})

    def test_a_take_with_no_answers_has_no_polar_reading(self):
        from qcae import scoring
        take = scoring.score({"qcae": {str(i): (i % 4) + 1 for i in range(1, 32)}})
        old = {"observation": dict(take["observation"], observation_id="qcae-1"), "values": take["values"]}  # before answers were kept
        self.assertFalse(set(passage.open_take("qcae", old)) & passage.polar_keys())
        self.assertFalse(set(passage.open_take("qcae", dict(old, answers={"QCAE": {}}))) & passage.polar_keys())

    def test_soir_reads_the_form_it_was_answered_on(self):
        from soir import observe
        for form in ("9-point", "5-point"):
            top = 9 if form == "9-point" else 5
            take = observe.build({"responses": {str(i): 1 + i % top for i in range(1, 10)}, "form": form,
                                  "observed_at": "2026-06-01T00:00:00Z"})
            take["observation"].update(observation_id="soir-1", readings_version="1")
            got = passage.open_take("soir", dict(take, values=passage.stored_part("soir", take)))["soir.polar.sex"]
            self.assertEqual((got["answered"], got["shown"], got["placed"]), (9, 9, True), form)

    def test_mf_is_made_of_the_aacs_answers_and_the_anima_animus_answers(self):
        tmf = {"tmf_%d" % k: 1 + k % 7 for k in range(1, 7)}
        aacs = {str(k): 2 + k for k in range(1, 7)}
        aa = {"observation": {"observation_id": "aa-1", "observed_at": "2026-06-01T10:00:00Z", "readings_version": "1"},
              "values": {}, "answers": {"anima_animus": dict(tmf, presentation=4)}}
        ac = {"observation": {"observation_id": "ac-1", "observed_at": "2026-06-02T10:00:00Z", "readings_version": "1"},
              "values": {}, "answers": {"AACS": aacs}}
        snap = {"as_of": "2026-12-10", "modules": {"anima_animus": aa, "aacs": ac}}
        got = passage.open_snapshot(snap, "2026-12-10")["modules"]["anima_animus"]["values"]["anima_animus.polar.mf"]
        self.assertEqual((got["answered"], got["shown"]), (11, 11))  # TMF 1, 3 to 6 and own presentation, AACS 2 to 6
        earlier = dict(snap, as_of="2026-06-01")
        before = passage.open_snapshot(earlier, "2026-06-01")["modules"]["anima_animus"]["values"]["anima_animus.polar.mf"]
        self.assertEqual((before["answered"], before["shown"]), (6, 11))  # the AACS take is dated after: not yet there
        alone = {"as_of": "2026-12-10", "modules": {"anima_animus": aa}}
        self.assertEqual(passage.open_snapshot(alone, "2026-12-10")["modules"]["anima_animus"]["values"]["anima_animus.polar.mf"]["answered"], 6)

    def test_an_earlier_anima_animus_take_reads_the_aacs_take_on_or_before_its_own_date(self):
        tmf = {"tmf_%d" % k: 1 + k % 7 for k in range(1, 7)}
        aa = {"observation": {"observation_id": "aa-1", "observed_at": "2026-06-01T10:00:00Z", "readings_version": "1"},
              "values": {}, "answers": {"anima_animus": dict(tmf, presentation=4)}}
        ac = {"observation": {"observation_id": "ac-1", "observed_at": "2026-06-15T10:00:00Z", "readings_version": "1"},
              "values": {}, "answers": {"AACS": {str(k): 2 + k for k in range(1, 7)}}}
        view = {"as_of": "2026-12-10", "modules": {"anima_animus": aa, "aacs": ac}}
        mf = "anima_animus.polar.mf"
        now = passage.open_take("anima_animus", aa, view=view, as_of="2026-12-10")[mf]
        earlier = passage.open_take("anima_animus", aa, view=view, as_of="2026-12-10", current=False)[mf]
        self.assertEqual((now["answered"], earlier["answered"]), (11, 6))  # the AACS take is dated after the earlier take

    def test_an_answer_held_by_pointer_is_counted_where_it_was_given(self):
        from polar import home
        from raadsr import key
        m = home.load()
        shared = [r for r in home.keys("raadsr") if r["line"] == "READ" and r["kind"] == "share"][0]
        inst = next(iter(shared["instruments"]))
        codes = shared["instruments"][inst]
        own = {c: key.OPTIONS[1] for c in codes}
        other = {"observation": {"observation_id": "q-1", "observed_at": "2026-06-01T00:00:00Z", "readings_version": "1"},
                 "values": {}, "answers": {"QCAE": {"7": key.OPTIONS[1]}}}
        ptr = dict(own, **{codes[0]: {passage.POINTER: {"observation_id": "q-1", "instrument": "QCAE", "item": "7", "via": "x.1"}}})
        take = lambda a: {"observation": {"observation_id": "r-1", "observed_at": "2026-06-02T00:00:00Z", "readings_version": "1"},
                          "values": {}, "answers": {inst: a}}
        k = shared["key"]
        got = lambda a: passage.open_take("raadsr", take(a), view={"as_of": "2026-12-10", "modules": {"raadsr": take(a), "qcae": other}})[k]
        self.assertEqual(got(own)["answered"] - got(ptr)["answered"], 1)
        self.assertEqual(got(own)["shown"], got(ptr)["shown"])

    def test_pas_makes_a_share_of_supplements_given_alone(self):
        """X27: an answer given counts once on its line wherever it was given, so the supplements of a session with no PAS take
        give a PAS share, the one the same answers give in a take."""
        from pas import readings
        sup = {"pasqc.%d" % i: 1 + i % 5 for i in range(1, 16)}
        sets = [{"observation": {"observation_id": "set-1", "observed_at": "2026-06-02T00:00:00Z"}, "answers": {"pasqc": sup}}]
        polar = lambda e: {k: v for k, v in readings.work_out(e).items() if k in passage.polar_keys()}
        alone = polar(Essence("pas", take={}, answers={}, answer_sets=sets))
        self.assertEqual(alone, polar(Essence("pas", take={"observation_id": "pas-1", "observed_at": "2026-06-01T00:00:00Z"},
                                              answers={"pasq": {}}, answer_sets=sets)))
        self.assertEqual(len(alone), 15)
        self.assertGreater(sum(v["answered"] for v in alone.values()), 0)
        self.assertFalse(polar(Essence("pas", take={}, answers={})))  # no answer at all: nothing to make a share of
        pasq = {str(i): "ab"[i % 2] for i in range(1, 71)}
        take = {"observation_id": "pas-1", "observed_at": "2026-06-01T00:00:00Z", "readings_version": "1"}
        self.assertEqual(polar(Essence("pas", take=take, answers={"pasq": pasq}))["pas.polar_share.PEOPLE"]["answered"], 6)

    def test_da_ats_coverage_does_not_count_a_polar_reading_as_a_reading_to_show(self):
        from visualizer.resolver.fidelity import Daat
        polar = {"qcae.polar_share.READ": {"answered": 3}}
        view = {"blocks": {"qcae": {"values": dict(polar), "observation": {}}}, "as_of": __import__("datetime").date(2026, 12, 10)}
        self.assertFalse(Daat(view, {"tables": {}}).has_data("qcae"))
        view["blocks"]["qcae"]["values"]["qcae.cognitive"] = 40
        self.assertTrue(Daat(view, {"tables": {}}).has_data("qcae"))


def readings_of(entry):
    """What the profile shows of a PAS entry once stored (a key observation of the same take wins a tie)."""
    return readings(entry["values"])


if __name__ == "__main__":
    unittest.main()


class BirthPointer(unittest.TestCase):
    """A chart take keeps a pointer to the subject.birth observation its engine ran on (essence.md section 1.4,
    C3); the readings that need the latitude read it through the pointer when the vessel is opened."""

    def snap(self, module, take, lat=47.6):
        return {"as_of": "2026-12-10", "modules": {
            "subject": {"observation": {"observation_id": "subject-birth-1", "observed_at": "2026-12-01T10:00:00Z"},
                        "values": {"subject.birth.lat": lat, "subject.birth.date": "1990-01-01"}},
            module: take}}

    def test_babylonian_frame_lat_through_the_pointer(self):
        take = {"observation": {"observation_id": "bab-1", "observed_at": "2026-12-01T10:00:00Z",
                                "input_level": "full", "birth_observation": "subject-birth-1"},
                "values": {"babylonian.input_level": "full"},
                "extra": {"birth": {"lat": 1.0}}}  # the copy the side block keeps: the pointer is read first
        got = as_of_view(self.snap("babylonian", take))["blocks"]["babylonian"]["values"]
        self.assertEqual(got["babylonian.frame.lat"], 47.6)
        self.assertTrue(got["babylonian.frame.known"])
        take["observation"].pop("birth_observation")  # a take written before the pointer: its side block's copy
        got = as_of_view(self.snap("babylonian", take))["blocks"]["babylonian"]["values"]
        self.assertEqual(got["babylonian.frame.lat"], 1.0)

    def test_jyotish_frame_angles_through_the_pointer(self):
        from jyotish.jyotish import CONSUMED, profile_keys
        from jyotish.tests.test_jyotish import CHARTS, run
        doc = run(sorted(CHARTS)[0])
        values = {k: v for k, v in dict(profile_keys(doc), **(doc.get("profile") or {})).items()
                  if not k.startswith("jyotish.frame.asc_azimuth") and not k.startswith("jyotish.frame.ecliptic_tilt")}
        extra = {k: v for k, v in doc.items() if k not in CONSUMED}
        want = passage.work_out("jyotish", Essence("jyotish", take={"as_of": doc["current"]["as_of"]},
                                                   values=values, extra=extra), doc["current"]["as_of"])
        lat = extra.pop("lat")  # the latitude only through the pointer
        take = {"observation": {"observation_id": "jy-1", "observed_at": "2026-12-01T10:00:00Z",
                                "as_of": doc["current"]["as_of"], "birth_observation": "subject-birth-1"},
                "values": values, "extra": extra}
        got = as_of_view(self.snap("jyotish", take, lat), doc["current"]["as_of"])["blocks"]["jyotish"]["values"]
        for k in ("jyotish.frame.asc_azimuth", "jyotish.frame.ecliptic_tilt"):
            self.assertEqual(got[k], want[k], k)
        take["observation"]["birth_observation"] = "no-such-observation"
        got = as_of_view(self.snap("jyotish", take, lat), doc["current"]["as_of"])["blocks"]["jyotish"]["values"]
        self.assertNotIn("jyotish.frame.ecliptic_tilt", got)  # nothing to read the latitude from: left out


class DaatSessionRecords(unittest.TestCase):
    """Da'at's session records (essence.md section 5, C20, TC3-12): one per session, combined on Bet by today's
    check.combine in the order the sessions finished."""

    def checks(self):
        a = load(os.path.join(FIX, "consistency_check.json"))
        a["observation"]["observation_id"] = "consistency-s1"
        b = copy.deepcopy(a)
        b["observation"].update(observation_id="consistency-s2", observed_at="2026-12-02T10:00:00Z")
        comps = b["extra"]["comparisons"]
        comps[0] = dict(comps[0], magnitude=0.0, flagged=False)
        b["values"]["consistency.divergences"] = [d for d in b["values"]["consistency.divergences"]
                                                  if d["id"] != comps[0]["id"]]
        return a, b

    def test_a_record_keeps_no_copy_of_the_answers(self):
        from consistency import readings
        a, _ = self.checks()
        self.assertIn("filled_responses", a["extra"])
        r = readings.make_record(a, "s1", "2026-11-28T12:10:00Z")
        self.assertEqual(set(r["values"]), set(readings.RECORD_KEYS))
        self.assertEqual(r["values"]["consistency.comparisons"], a["extra"]["comparisons"])
        self.assertNotIn("filled_responses", r["extra"])
        self.assertEqual(r["observation"]["observation_id"], "consistency-record-s1")
        self.assertEqual((r["observation"]["session"], r["observation"]["session_finished_at"]),
                         ("s1", "2026-11-28T12:10:00Z"))

    def test_the_combination_is_todays(self):
        from consistency import check, readings
        a, b = self.checks()
        want = check.combine([a, b])
        recs = [readings.make_record(a, "s1", "2026-11-28T12:10:00Z"),
                readings.make_record(b, "s2", "2026-12-02T10:00:00Z")]
        got = readings.combined(recs)
        self.assertEqual(got["values"], want["values"])
        self.assertEqual(got["extra"]["sources"], want["extra"]["sources"])  # named by the sessions' check ids
        self.assertEqual({k: v for k, v in got["observation"].items()}, want["observation"])

    def test_the_latest_record_of_each_session_in_finish_order(self):
        from consistency import check, readings
        a, b = self.checks()
        r1 = readings.make_record(a, "s1", "2026-11-28T12:10:00Z")
        r2 = readings.make_record(b, "s2", "2026-12-02T10:00:00Z")
        d = r1["values"]["consistency.comparisons"][0]["id"]
        r1["values"]["consistency.divergences"] = [{"id": d, "explanation": None, "explained_at": None}]
        x1 = readings.make_record(check.explain(r1, d, "It changed."), "s1", "2026-11-28T12:10:00Z",
                                  oid=readings.record_id("s1", "x1-abc"), observed_at="2026-12-05T10:00:00Z")
        got = readings.latest_per_session([r1, r2, x1])
        self.assertEqual([r["observation"]["observation_id"] for r in got],
                         ["consistency-record-s1-x1-abc", "consistency-record-s2"])

    def test_work_out_combines_the_records_and_an_old_combined_take(self):
        from consistency import check, readings
        a, b = self.checks()
        r1 = readings.make_record(a, "s1", "2026-11-28T12:10:00Z")
        r2 = readings.make_record(b, "s2", "2026-12-02T10:00:00Z")
        want = check.combine([a, b])["values"]
        e = Essence("consistency", take=r2["observation"], values=r2["values"], extra=r2["extra"],
                    history=[Essence("consistency", take=r1["observation"], values=r1["values"], extra=r1["extra"])])
        got = readings.work_out(e)
        self.assertEqual(got["consistency.score.total"], want["consistency.score.total"])
        self.assertEqual(got["consistency.count"], want["consistency.count"])
        old = check.combine([a])  # a profile written before the records: its combined take enters as one record
        e = Essence("consistency", take=old["observation"], values=old["values"], extra=old["extra"],
                    history=[r2])
        self.assertEqual(readings.work_out(e)["consistency.unexplained"], want["consistency.unexplained"])


class GroupOneStoresTheEssence(unittest.TestCase):
    """Group 1 of the Build plan: a new take of Da'at's combined consistency, the journal or the chat intake stores
    only what is not worked out when its vessel is opened (passage.stored_part, the sets read from the registry),
    and opening it gives back every value that is read, equal to what the scorer made."""

    def combined(self, results):
        from consistency import check
        doc = check.combine(results)
        doc["observation"] = dict(doc["observation"], observation_id="consistency-s", readings_version="1")
        return doc

    def assert_round_trip(self, module, take):
        kept = passage.stored_part(module, take)
        held = passage.registry_passages()["held"]
        self.assertFalse([k for k in kept if held.get(k) == "removed"], module)
        opened = passage.open_take(module, dict(take, values=kept))
        want = {k: v for k, v in take["values"].items() if held.get(k) != "removed"}
        self.assertEqual(opened, want, module)
        return kept

    def test_the_combined_consistency_keeps_the_meeting_values_only(self):
        take = self.combined([load(os.path.join(FIX, "consistency_check.json"))])
        kept = self.assert_round_trip("consistency", take)
        self.assertEqual(set(kept), {"consistency.comparisons", "consistency.divergences", "consistency.asked_once"})

    def test_nothing_compared_gives_back_a_none_total(self):
        from consistency import check
        res = check.combine([{"observation": {}, "values": {"consistency.comparisons": [], "consistency.divergences": [],
                                                            "consistency.asked_once": []}}])
        take = dict(res, observation={"observation_id": "consistency-s", "readings_version": "1"})
        self.assertIsNone(take["values"]["consistency.score.total"])
        kept = self.assert_round_trip("consistency", take)
        self.assertNotIn("consistency.score.total", kept)

    def test_every_exam_score_including_those_no_session_makes_today(self):
        """consistency.score.jyotish and .aacs: no session of the battery compares those exams (the jyotish overlap
        is ask-once, the AACS one is skipped), so they are proven here on comparisons that name them."""
        from consistency import check
        base = load(os.path.join(FIX, "consistency_check.json"))
        comps = check.comparisons_of(base)
        self.assertTrue(comps)
        named = []
        for n, exam in enumerate(("jyotish", "aacs", "paibor")):
            c = copy.deepcopy(comps[n % len(comps)])
            c["id"] = "synthetic-%s" % exam
            c["items"] = [dict(c["items"][0], exam=exam)] + c["items"][1:]
            named.append(c)
        rec = copy.deepcopy(base)
        rec["values"]["consistency.comparisons"] = comps + named
        take = self.combined([rec])
        for exam in ("jyotish", "aacs", "paibor"):
            self.assertIsNotNone(take["values"].get("consistency.score." + exam), exam)
        kept = self.assert_round_trip("consistency", take)
        self.assertFalse([k for k in kept if k.startswith("consistency.score.")])

    def test_a_journal_take_with_its_entries_stores_no_count(self):
        from intake import readings as ir
        entries = [{"text": "Alpha beta.", "ts_utc": "2025-03-01T12:00:00Z", "local": "2025-03-01T12:00:00",
                    "epoch": 1740830400.0, "time_inferred": 0, "source": "j", "conversation": "j"},
                   {"text": "Gamma.", "ts_utc": "2025-03-04T00:00:00Z", "local": "2025-03-04T00:00:00",
                    "epoch": 1741046400.0, "time_inferred": 0, "source": "j", "conversation": "j"}]
        take = {"observation": {}, "values": ir.journal_counts(entries), "answers": {ir.ENTRIES: ir.entry_rows(entries)}}
        self.assertEqual(passage.stored_part("journal", take), {})
        opened = passage.open_take("journal", dict(take, values={}))
        self.assertEqual(opened, {"journal.entries_count": 2, "journal.words": 3, "journal.span_days": 2.5})

    def test_a_journal_stats_document_without_entries_keeps_the_counts_that_are_read(self):
        p = load(os.path.join(FIX, "journal_stats.json"))["profiles"][0]
        take = {"observation": {}, "values": {k: v for k, v in p.items() if k.startswith("journal.")}}
        kept = passage.stored_part("journal", take)
        self.assertEqual(kept, {k: p[k] for k in ("journal.entries_count", "journal.words", "journal.span_days")})
        self.assertEqual(passage.open_take("journal", dict(take, values=kept)), kept)

    def test_the_chat_intake_works_out_its_span(self):
        take = {"observation": {}, "values": {"intake.messages": 10, "intake.first_day": "2026-01-01",
                                              "intake.last_day": "2026-01-31", "intake.span_days": 31}}
        kept = self.assert_round_trip("intake", take)
        self.assertNotIn("intake.span_days", kept)

    def test_a_module_of_a_group_not_done_keeps_every_value(self):
        """stored_part leaves a module whose group is not done as it is (Borderline was the last module of the
        groups; the check is made with it left out of DROP_REMOVED)."""
        take = {"observation": {}, "values": {"borderline.icd11.severity": 0.5, "borderline.paibor.total": 2.0}}
        with mock.patch.object(passage, "DROP_REMOVED", passage.DROP_REMOVED - {"borderline"}):
            self.assertEqual(passage.stored_part("borderline", take), take["values"])
        self.assertEqual(passage.stored_part("borderline", take), {})  # group 6 done: the two removed keys leave

    def test_pas_drops_its_removed_keys_and_keeps_a_take_without_answers(self):
        """Group 5: a new take stores none of the 16 removed keys. A take that holds no answers keeps every reading it
        was stored with (nothing can work them out), the removed keys apart, which are never read. (This tests
        stored_part, which the other groups' ingests use; PAS goes through the exam runner's essence_only.)"""
        take = {"observation": {}, "values": {"pas.ei.first_pole_share": 0.5, "pas.ei.awareness": 2.0,
                                              "pas.ei.primitive": "E"}}
        self.assertEqual(passage.stored_part("pas", take), {"pas.ei.primitive": "E"})

    def test_anima_animus_drops_its_removed_keys_and_keeps_a_take_without_answers(self):
        """Group 4: a new take stores none of the 13 removed keys. A take that holds no answers keeps every reading
        it was stored with (nothing can work them out), the removed keys apart, which are never read."""
        take = {"observation": {}, "values": {"anima_animus.input.sex_at_birth": "female",
                                              "anima_animus.anima.stage_mean.1": 2.0,
                                              "anima_animus.polarity.self": 5.0}}
        self.assertEqual(passage.stored_part("anima_animus", take), {"anima_animus.polarity.self": 5.0})

    def test_a_reading_its_function_does_not_give_back_is_kept_and_listed(self):
        """stored_part keeps a reading the home function does not give back equal, so nothing is lost; disagreements
        lists it, so the before-and-after comparison (tools/compare, the `kept` outputs) shows the function moved.
        A take whose readings it gives back equal, and a module whose group is not done, are not listed."""
        take = self.combined([load(os.path.join(FIX, "consistency_check.json"))])
        snap = {"modules": {"consistency": copy.deepcopy(take),
                            "qcae": {"observation": {"observation_id": "q"}, "values": {"qcae.perspective_taking": -1}}}}
        self.assertEqual(passage.disagreements(snap), {})
        wrong = snap["modules"]["consistency"]["values"]
        wrong["consistency.count"] += 1
        self.assertEqual(passage.disagreements(snap), {"consistency": [
            {"take": "consistency-s", "key": "consistency.count", "stored": wrong["consistency.count"],
             "worked_out": wrong["consistency.count"] - 1}]})
        self.assertEqual(passage.stored_part("consistency", dict(take, values=wrong))["consistency.count"],
                         wrong["consistency.count"])
        # an earlier take is read too
        snap["modules"]["consistency"]["history"] = [copy.deepcopy(snap["modules"]["consistency"])]
        self.assertEqual(len(passage.disagreements(snap)["consistency"]), 2)


class GroupTwoStoresTheEssence(unittest.TestCase):
    """Group 2 of the Build plan: a new chart take (it records readings_version and points to the birth observation)
    stores the sky's first readings and its bookkeeping, and no reading its function works out equal on opening
    (passage.stored_part, the sets read from the registry); opening it gives back every reading the engine made."""

    BIRTH = {"observation": {"observation_id": "subject-birth-1", "observed_at": "2026-12-01T10:00:00Z"},
             "values": {"subject.birth.date": "1990-01-01"}}

    def snap(self, module, take, lat):
        subject = copy.deepcopy(self.BIRTH)
        if lat is not None:
            subject["values"]["subject.birth.lat"] = float(lat)
        return {"as_of": "2026-12-10", "modules": {"subject": subject, module: take}}

    def round_trip(self, module, doc, values, extra, obs, lat):
        obs = dict(obs, observation_id="%s-1" % module, observed_at="2026-12-01T10:00:00Z",
                   birth_observation="subject-birth-1", readings_version="1")
        take = {"observation": obs, "values": values, "extra": extra}
        snap = self.snap(module, take, lat)
        kept = passage.stored_part(module, take, view=snap)
        held = passage.registry_passages()["held"]
        self.assertFalse([k for k in kept if held.get(k) in ("passage", "removed")], (module, sorted(kept)))
        self.assertEqual(kept, {k: v for k, v in values.items() if held.get(k) == "stored"})
        snap["modules"][module] = dict(take, values=kept)
        opened = as_of_view(snap, obs.get("as_of"))["blocks"][module]["values"]
        made = readings(values)
        self.assertTrue(made, module)
        self.assertEqual({k: opened.get(k) for k in made}, made, module)
        self.assertEqual(passage.disagreements(dict(snap, modules=dict(snap["modules"], **{module: take}))), {})
        return kept

    def test_jyotish_charts(self):
        from jyotish.jyotish import BIRTH_INPUT, CONSUMED, profile_keys
        from jyotish.tests.test_jyotish import CHARTS, run
        for name in sorted(CHARTS):
            doc = run(name)
            values = dict(profile_keys(doc), **(doc.get("profile") or {}))
            extra = {k: v for k, v in doc.items() if k not in CONSUMED and k not in BIRTH_INPUT}
            self.assertEqual(extra, {}, name)  # the engine's document holds nothing else besides the birth input
            lat = CHARTS[name][CHARTS[name].index("--lat") + 1]
            self.round_trip("jyotish", doc, values, extra, {"as_of": doc["current"]["as_of"]}, lat)

    def test_babylonian_charts(self):
        from babylonian.engine import BIRTH_INPUT, CONSUMED, profile_keys
        from babylonian.tests.test_babylonian import BIRTHS, LEVELS, run
        for name in BIRTHS:
            for level in LEVELS:
                doc = run(name, level)
                values = dict(doc.get("profile") or {})
                values.update(profile_keys(doc))
                self.assertIn("babylonian.omens", values)
                extra = {k: v for k, v in doc.items() if k not in CONSUMED and k not in BIRTH_INPUT}
                lat = BIRTHS[name][3] if level != "date" else None
                kept = self.round_trip("babylonian", doc, values, extra, {"input_level": doc.get("input_level")}, lat)
                # held stored (X13 of docs/OPEN-ITEMS.md): the omen rules read what a take does not keep
                self.assertEqual(kept["babylonian.omens"], values["babylonian.omens"])

    def test_a_reading_the_pointer_cannot_give_stays_stored(self):
        """No birth observation behind the pointer: the frame angles cannot be worked out, so they stay stored."""
        from jyotish.jyotish import CONSUMED, profile_keys
        from jyotish.tests.test_jyotish import CHARTS, run
        doc = run(sorted(CHARTS)[0])
        values = dict(profile_keys(doc), **(doc.get("profile") or {}))
        take = {"observation": {"observation_id": "jyotish-1", "as_of": doc["current"]["as_of"],
                                "birth_observation": "subject-birth-1", "readings_version": "1"},
                "values": values, "extra": {}}
        kept = passage.stored_part("jyotish", take, view=self.snap("jyotish", take, None))
        self.assertIn("jyotish.frame.ecliptic_tilt", kept)
        self.assertNotIn("jyotish.lagna", kept)

    def test_the_six_dated_readings_are_not_stored(self):
        """X17 of docs/OPEN-ITEMS.md: the six dated Jyotish readings (essence.md section 6, C22) are made by the function
        and a new take no longer stores them; no Jyotish passages row marks a reading kept_stored (the PAS rows that do
        are group 5's)."""
        from jyotish.readings import DATED
        self.assertEqual({r["key"] for r in passage.registry_passages()["passages"]
                          if r.get("kept_stored") and r.get("home") == "jyotish"}, set())
        self.assertTrue(set(DATED) <= {k for k, h in HELD.items() if h == "passage"})

    def test_a_take_without_its_dated_readings_opens_as_the_old_build_stored_it(self):
        """X17: a Jyotish take stored without the six dated readings opens to the values a take of the old build
        (every value stored, no readings_version, the birth input in its side block, no pointer) opens to: on the
        take's own date and on later dates (2028-06-01, 2031-01-01 and every boundary of its period lists and Saturn's
        transits after that date), as the current take (re-dated) and as an earlier take (its own date)."""
        from jyotish.jyotish import BIRTH_INPUT, CONSUMED, profile_keys
        from jyotish.readings import DATED, LIST_KEYS, to_date
        from jyotish.tests.test_jyotish import CHARTS, run
        for name in sorted(CHARTS):
            doc = run(name)
            values = dict(profile_keys(doc), **(doc.get("profile") or {}))
            self.assertTrue(set(DATED) <= set(values), name)
            ref = doc["current"]["as_of"]
            lat = CHARTS[name][CHARTS[name].index("--lat") + 1]
            old = {"observation": {"observation_id": "jyotish-old", "observed_at": "2026-12-01T10:00:00Z", "as_of": ref},
                   "values": dict(values), "extra": {k: doc[k] for k in BIRTH_INPUT}}
            obs = {"observation_id": "jyotish-new", "observed_at": "2026-12-01T10:00:00Z", "as_of": ref,
                   "birth_observation": "subject-birth-1", "readings_version": "1"}
            new = {"observation": obs, "values": values, "extra": {}}
            view = self.snap("jyotish", new, lat)
            new["values"] = passage.stored_part("jyotish", new, view=view)
            self.assertFalse(set(DATED) & set(new["values"]), name)
            dates = {ref, "2028-06-01", "2031-01-01"}
            for k in set(LIST_KEYS.values()) & set(values):
                for row in values[k] or []:
                    for f in ("start", "end"):
                        if row.get(f) and to_date(row[f]) > to_date(ref):
                            dates.add(str(row[f])[:10])
            self.assertGreater(len(dates), 10, name)
            for d in sorted(dates):
                for current in (True, False):
                    want = passage.open_take("jyotish", old, None, d, view=view, current=current)
                    got = passage.open_take("jyotish", new, None, d, view=view, current=current)
                    self.assertEqual({k: got.get(k) for k in DATED}, {k: want.get(k) for k in DATED},
                                     (name, d, current))
                    self.assertEqual({k: got.get(k) for k in readings(values)}, {k: want.get(k) for k in readings(values)},
                                     (name, d, current))
                # through the gather's as-of view as well, the new take as the current take
                v = as_of_view(dict(view, modules=dict(view["modules"], jyotish=new)), d)["blocks"]["jyotish"]["values"]
                want = passage.open_take("jyotish", old, None, d, view=view)
                self.assertEqual({k: v.get(k) for k in DATED}, {k: want.get(k) for k in DATED}, (name, d))
            # on its own date the take opens to exactly what the engine stored
            got = passage.open_take("jyotish", new, None, ref, view=view)
            self.assertEqual({k: got.get(k) for k in DATED}, {k: values[k] for k in DATED}, name)

    def test_a_reading_left_out_comes_back_from_the_take_as_it_is_stored(self):
        """The synthetic engine document's pratyantardasha window is not the one its lists give, so it stays stored.
        A Jyotish take that keeps one dated reading has the others read as stored, not worked out (jyotish.readings
        work_out), so stored_part keeps them too: every reading comes back equal when the take is opened."""
        from jyotish.jyotish import CONSUMED, profile_keys
        doc = load(os.path.join(FIX, "jyotish_engine_synthetic.json"))
        values = dict(profile_keys(doc), **(doc.get("profile") or {}))
        take = {"observation": {"observation_id": "jyotish-1", "as_of": doc["current"]["as_of"],
                                "readings_version": "1"}, "values": values, "extra": {}}
        kept = passage.stored_part("jyotish", take)
        self.assertIn("jyotish.pratyantardasha_window", kept)
        self.assertIn("jyotish.mahadasha", kept)
        self.assertNotIn("jyotish.lagna", kept)
        got = passage.open_take("jyotish", dict(take, values=kept))
        self.assertEqual({k: got.get(k) for k in readings(values)}, readings(values))

    def test_the_feeds_see_the_running_periods_as_scored(self):
        """passage.as_scored: the Borderline feeds read the raw snapshot at a finish (until M2, group 6). A new Jyotish
        take that stores no running period (X17) shows them as the engine made them, for its own date, also when the
        finish is on a later date; an old take, and a module whose group is not done, stay as stored."""
        from jyotish.jyotish import CONSUMED, profile_keys
        from jyotish.readings import DATED
        from jyotish.tests.test_jyotish import CHARTS, run
        doc = run(sorted(CHARTS)[0])
        values = dict(profile_keys(doc), **(doc.get("profile") or {}))
        obs = {"observation_id": "jyotish-1", "observed_at": "2026-12-01T10:00:00Z", "as_of": doc["current"]["as_of"],
               "birth_observation": "subject-birth-1", "readings_version": "1"}
        take = {"observation": obs, "values": values, "extra": {}}
        snap = self.snap("jyotish", take, CHARTS[sorted(CHARTS)[0]][CHARTS[sorted(CHARTS)[0]].index("--lat") + 1])
        snap["as_of"] = "2031-01-01"  # a finish long after the chart was made
        snap["modules"]["jyotish"]["values"] = passage.stored_part("jyotish", take, view=snap)
        for k in DATED:
            self.assertNotIn(k, snap["modules"]["jyotish"]["values"])
        snap["modules"]["qcae"] = {"observation": {"observation_id": "q"}, "values": {"qcae.total": 80}}
        before = copy.deepcopy(snap)
        got = passage.as_scored(snap, ("jyotish", "qcae"))
        self.assertEqual(snap, before)
        for k in DATED:
            self.assertEqual(got["modules"]["jyotish"]["values"][k], values[k], k)
        self.assertEqual(got["modules"]["qcae"], snap["modules"]["qcae"])
        old = copy.deepcopy(snap)
        old["modules"]["jyotish"]["observation"].pop("readings_version")
        self.assertEqual(passage.as_scored(old, ("jyotish",)), old)


class GroupThreeStoresTheEssence(unittest.TestCase):
    """Group 3 of the Build plan: a new QCAE, RAADS-R, SOI-R or AACS take (it records readings_version) stores its
    answers, its bookkeeping and pointers, and no reading its function works out equal on opening; opening it gives back
    every reading its scorer made but the removed keys (qcae.total, soir.norm.z.global, soir.norm.mean.global). The SOI-R
    norm position is worked out from the birth date and the sex the take points to (T8 of docs/OPEN-ITEMS.md)."""

    ABOUT = {"observation": {"observation_id": "about-1", "observed_at": "2026-05-01T10:00:00Z"},
             "values": {"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"}}

    def soir_take(self, profile_values, pointers, at="2026-06-01T00:00:00Z"):
        from soir import observe
        inp = {"responses": {str(i): (i % 9) + 1 for i in range(1, 10)}, "observed_at": at,
               "profile_values": profile_values}
        take = observe.build(inp)
        take["observation"].update(observation_id="soir-1", readings_version="1")
        if pointers:
            take["observation"][passage.FACTS_FROM] = pointers
        return take

    def snap(self, take, about=None):
        return {"as_of": "2026-12-10", "modules": {"subject": copy.deepcopy(about or self.ABOUT), "soir": take}}

    def test_the_questionnaires_store_no_reading_and_open_to_what_the_scorer_made(self):
        from aacs import scoring as aacs
        from qcae import scoring as qcae
        from raadsr import key
        from raadsr.scorer import score as raadsr
        full = {str(i): (i % 4) + 1 for i in range(1, 32)}
        takes = {"qcae": qcae.score({"qcae": full, "ptarousal": {str(i): (i % 4) + 1 for i in range(1, 7)}}),
                 "raadsr": raadsr({"raadsr": {str(i): key.OPTIONS[i % 4] for i in range(1, 81)}}, derive=False),
                 "aacs": aacs.score({"aacs": {"1": 4, "2": 6, "3": 5, "4": 7, "5": 3, "6": 2}})}
        for module, take in takes.items():
            take["observation"].update(observation_id=module + "-1", readings_version="1")
            made = dict(take["values"])
            kept = passage.stored_part(module, take)
            self.assertFalse([k for k in kept if HELD.get(k) in ("passage", "removed")], (module, sorted(kept)))
            opened = passage.open_take(module, dict(take, values=kept))
            self.assertEqual(without_polar(opened), {k: v for k, v in made.items() if HELD.get(k) != "removed"}, module)
        self.assertIn("qcae.total", takes["qcae"]["values"])  # the scorer still makes it; nothing keeps it

    def test_the_norm_position_is_worked_out_from_the_pointers(self):
        pv = {"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"}
        take = self.soir_take(pv, {k: "about-1" for k in pv})
        made = dict(take["values"])
        self.assertEqual(made["soir.norm.sex"], "female")
        view = self.snap(take)
        kept = passage.stored_part("soir", take, view=view)
        self.assertEqual(kept, {})  # the facets and the whole norm position come back from the answers and pointers
        self.assertEqual(passage.disagreements(self.snap(take)), {})
        got = passage.open_take("soir", dict(take, values=kept), view=view)
        self.assertEqual(without_polar(got), {k: v for k, v in made.items() if HELD.get(k) != "removed"})
        self.assertEqual({k for k in made if k.startswith("soir.norm.")} - set(got),
                         {"soir.norm.z.global", "soir.norm.mean.global"})

    def test_an_answer_given_or_changed_later_does_not_move_the_position(self):
        """The take points to the observation the answer was given in, so a later identity, or a birth date entered
        again, changes nothing it was scored with (the pooled row without an identity, as before)."""
        take = self.soir_take({"subject.birth.date": "1990-01-01"}, {"subject.birth.date": "about-1"})
        self.assertEqual(take["values"]["soir.norm.sex"], "pooled")
        later = {"observation": {"observation_id": "about-2", "observed_at": "2026-09-01T10:00:00Z"},
                 "values": {"subject.birth.date": "1980-03-03", "subject.gender_identity": "man"},
                 "history": [copy.deepcopy(self.ABOUT)]}
        view = self.snap(take, later)
        kept = passage.stored_part("soir", take, view=view)
        got = passage.open_take("soir", dict(take, values=kept), view=view)
        self.assertEqual({k: v for k, v in got.items() if k.startswith("soir.norm.")},
                         {k: v for k, v in take["values"].items() if k.startswith("soir.norm.") and HELD.get(k) == "passage"})

    def test_a_take_scored_without_a_birth_date_has_no_position(self):
        take = self.soir_take({}, None)
        self.assertFalse([k for k in take["values"] if k.startswith("soir.norm.")])
        self.assertEqual(passage.stored_part("soir", take), {})
        self.assertFalse([k for k in passage.open_take("soir", dict(take, values={})) if k.startswith("soir.norm.")])

    def test_a_refusal_is_worked_out_too(self):
        pv = {"subject.birth.date": "2027-01-01"}
        take = self.soir_take(pv, {"subject.birth.date": "about-1"})
        about = dict(copy.deepcopy(self.ABOUT), values=pv)
        self.assertIn("negative", take["values"]["soir.norm.refused"])
        view = self.snap(take, about)
        self.assertEqual(passage.stored_part("soir", take, view=view), {})
        self.assertEqual(passage.open_take("soir", dict(take, values={}), view=view)["soir.norm.refused"],
                         take["values"]["soir.norm.refused"])

    def test_a_position_the_pointers_cannot_give_stays_stored(self):
        """The observation the take points to is not in the profile: its norm position stays stored, so nothing is lost."""
        pv = {"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"}
        take = self.soir_take(pv, {k: "nowhere" for k in pv})
        kept = passage.stored_part("soir", take, view=self.snap(take))
        norm = {k: v for k, v in take["values"].items() if k.startswith("soir.norm.") and HELD.get(k) == "passage"}
        self.assertEqual({k: v for k, v in kept.items() if k.startswith("soir.norm.")}, norm)
        self.assertNotIn("soir.norm.z.global", kept)  # removed: never kept
        got = passage.open_take("soir", dict(take, values=kept), view=self.snap(take))
        self.assertEqual({k: got[k] for k in norm}, norm)

    def test_a_take_stored_before_the_pointers_keeps_the_position_it_stored(self):
        """An SOI-R take of the old build holds its norm keys and no pointer; it opens to them as stored (the removed
        z.global and mean.global leave it), and the published mean is still read from the row it recorded."""
        pv = {"subject.birth.date": "1990-01-01", "subject.gender_identity": "woman"}
        old = self.soir_take(pv, None)
        old["observation"].pop("readings_version")
        stored = dict(old["values"])
        got = passage.open_take("soir", old, view=self.snap(old))
        self.assertEqual(without_polar(got), {k: v for k, v in stored.items() if HELD.get(k) != "removed"})
        self.assertEqual(old["values"], stored)
        # a take that records its version but no pointer (a norm made before the pointers, as stored) keeps it too
        old["observation"]["readings_version"] = "1"
        self.assertEqual(passage.open_take("soir", old, view=self.snap(old)), got)

    def test_the_feeds_see_the_questionnaire_readings_as_scored(self):
        """passage.as_scored: the Borderline feeds read the raw snapshot at a finish (until M2, group 6). A new QCAE or
        RAADS-R take that stores no reading shows them as its scorer made them (but not qcae.total, which nothing reads);
        an old take stays as stored."""
        from qcae import scoring as qcae
        from raadsr import key
        from raadsr.scorer import score as raadsr
        full = {str(i): (i % 4) + 1 for i in range(1, 32)}
        takes = {"qcae": qcae.score({"qcae": full, "ptarousal": {str(i): (i % 4) + 1 for i in range(1, 7)}}),
                 "raadsr": raadsr({"raadsr": {str(i): key.OPTIONS[i % 4] for i in range(1, 81)}}, derive=False)}
        snap = {"as_of": "2026-12-10", "modules": {}}
        for module, take in takes.items():
            take["observation"].update(observation_id=module + "-1", readings_version="1")
            snap["modules"][module] = dict(take, values=passage.stored_part(module, take))
            self.assertEqual(snap["modules"][module]["values"], {})
        before = copy.deepcopy(snap)
        got = passage.as_scored(snap, ("qcae", "raadsr"))
        self.assertEqual(snap, before)
        for module, take in takes.items():
            self.assertEqual(without_polar(got["modules"][module]["values"]),
                             {k: v for k, v in take["values"].items() if HELD.get(k) != "removed"}, module)
        old = copy.deepcopy(snap)
        old["modules"]["qcae"]["observation"].pop("readings_version")
        self.assertEqual(passage.as_scored(old, ("qcae",))["modules"]["qcae"], old["modules"]["qcae"])


class PrototypeData(unittest.TestCase):
    def test_the_prototype_reads_the_gather_and_the_readings_block(self):
        import importlib.util
        path = os.path.join(MODULES, "..", "ui", "prototype", "build_data.py")
        spec = importlib.util.spec_from_file_location("prototype_build_data", path)
        bd = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bd)
        snap = load(os.path.join(SAMPLES, "sample_full.json"))
        got = bd.gathered(snap)
        self.assertEqual(set(got), {"as_of", "values", "history", "readings"})
        self.assertEqual(got["values"]["qcae.cognitive"], snap["modules"]["qcae"]["values"]["qcae.cognitive"])
        r = got["readings"]["qcae.cognitive"]
        self.assertEqual((r["home"], r["worked_out"]), ("qcae", False))  # stored by the old take: read as stored
        self.assertTrue(all(HELD.get(k) == "passage" for k in got["readings"]))
        self.assertIn("qcae", got["history"])


class StepZeroB(unittest.TestCase):
    """Step 0b (Build plan): the opening reads what an observation keeps besides its answer rows."""

    def test_a_carried_over_group_is_read_from_the_observation_it_came_from(self):
        earlier = {"observation": {"observation_id": "borderline-s1", "observed_at": "2026-12-01T10:00:00Z"},
                   "values": {}, "answers": {"borderline_pas": {"dcs.1a": 3, "dcs.1b": 2, "bollas.1": 4}}}
        later = {"observation": {"observation_id": "borderline-s2", "observed_at": "2026-12-03T10:00:00Z",
                                 passage.CARRIED_OVER: [{"instrument": "borderline_pas", "items": "dcs.",
                                                         "from": "borderline-s1"}]},
                 "values": {}, "answers": {"borderline_pas": {"bollas.1": 1}}}
        view = {"modules": {"borderline": dict(later, history=[earlier])}}
        a = passage.take_answers("borderline", later, view)
        self.assertEqual(a["borderline_pas"], {"bollas.1": 1, "dcs.1a": 3, "dcs.1b": 2})  # its own Bollas stands
        gone = dict(later, observation=dict(later["observation"],
                                            **{passage.CARRIED_OVER: [{"instrument": "borderline_pas",
                                                                       "items": "dcs.", "from": None}]}))
        self.assertEqual(passage.take_answers("borderline", gone, view)["borderline_pas"], {"bollas.1": 1})

    def test_a_pointer_finds_an_answer_a_later_one_covered(self):
        view = {"modules": {"subject": {
            "observation": {"observation_id": "birth-1", "superseded_values": {"subject.gender_identity": [
                {"role": "key", "observation": {"observation_id": "about-1"}, "value": "woman"}]}},
            "values": {"subject.gender_identity": "non_binary"},
            "key_meta": {"subject.gender_identity": {"observation_id": "about-2"}}}}}
        self.assertEqual(passage.resolve_pointer(view, {"observation_id": "about-1", "item": "subject.gender_identity"}),
                         "woman")
        self.assertEqual(passage.resolve_pointer(view, {"observation_id": "about-2", "item": "subject.gender_identity"}),
                         "non_binary")

    def test_a_take_scored_under_the_functions_keeps_its_none_readings(self):
        from anima_animus.scorer import score
        doc = load(os.path.join(MODULES, "anima_animus", "tests", "fixtures", "straight_man.json"))
        doc["observers"] = []
        entry = score(doc)
        nones = {k for k, v in entry["values"].items() if v is None and HELD.get(k) == "passage"}
        self.assertTrue(nones)
        take = {"observation": entry["observation"], "values": essence_keys(entry["values"]),
                "answers": entry["answers"]}
        self.assertEqual(readings(passage.open_take("anima_animus", take)) | {k: None for k in nones},
                         {k: v for k, v in entry["values"].items() if HELD.get(k) == "passage"})
        self.assertTrue(nones <= set(passage.open_take("anima_animus", take)))
        old = dict(take, observation={k: v for k, v in entry["observation"].items() if k != passage.VERSION_FIELD})
        self.assertFalse(nones & set(passage.open_take("anima_animus", old)))  # an old take: nothing added at None

    def test_the_four_routing_answers_are_made_again_from_the_answer_rows(self):
        """X21 (statement 28): a take that holds the routing answers as answer rows and no value for them opens to the
        same four values the scorer made; a take that holds only the routing answers (no self form) gives them too; a
        take stored before, with the values and no rows, is read as before."""
        from anima_animus.scorer import score
        keys = ["anima_animus.input." + k for k in ("sex_now", "orientation", "presentation", "partner_presentation")]
        self.assertEqual({HELD[k] for k in keys}, {"passage"})
        doc = load(os.path.join(MODULES, "anima_animus", "tests", "fixtures", "straight_man.json"))
        doc["observers"] = []
        entry = score(doc)
        take = {"observation": entry["observation"], "values": essence_keys(entry["values"]), "answers": entry["answers"]}
        self.assertFalse(set(keys) & set(take["values"]))
        got = passage.open_take("anima_animus", take)
        self.assertEqual({k: got[k] for k in keys}, {k: entry["values"][k] for k in keys})
        only = {"observation": entry["observation"], "values": {},
                "answers": {"anima_animus": {k: v for k, v in entry["answers"]["anima_animus"].items()
                                             if k in ("sex_now", "orientation", "presentation", "partner_presentation")}}}
        got = passage.open_take("anima_animus", only)
        self.assertTrue(set(keys) <= set(got))
        for k in keys:
            self.assertEqual(got[k], entry["values"][k], k)
        old = {"observation": {k: v for k, v in entry["observation"].items() if k != passage.VERSION_FIELD},
               "values": {k: entry["values"][k] for k in keys}}
        self.assertEqual({k: passage.open_take("anima_animus", old)[k] for k in keys}, {k: entry["values"][k] for k in keys})

    def test_observers_on_answer_sets_linked_to_their_take(self):
        from anima_animus.scorer import score
        doc = load(os.path.join(MODULES, "anima_animus", "tests", "fixtures", "straight_man.json"))
        doc["observers"] = [{"observer_id": "o%d" % i, "answers": {"aa_pol_obs_%d" % k: (k + i) % 5 + 1
                                                                    for k in range(1, 7)}} for i in (1, 2)]
        entry = score(doc)
        self.assertEqual([s["observation"]["rater"] for s in entry["answer_sets"]], ["observer", "observer"])
        oid = entry["observation"]["observation_id"]
        sets = [dict(s, observation=dict(s["observation"], take=oid)) for s in entry["answer_sets"]]
        take = {"observation": entry["observation"], "values": essence_keys(entry["values"]),
                "answers": entry["answers"]}
        opened = passage.open_take("anima_animus", take, {"answer_sets": sets})
        self.assertEqual(opened["anima_animus.polarity.observer"], entry["values"]["anima_animus.polarity.observer"])
        self.assertNotIn("anima_animus.polarity.observer", passage.open_take("anima_animus", take, {}))

    def test_pas_a_key_observation_shows_again_under_a_later_take_that_lacks_its_key(self):
        from pas.readings import fold
        b = fold(None, {"observation": {"observed_at": "2026-12-02"}, "values": {"pas.ei.modification": "u"},
                        "key_meta": {"pas.ei.modification": {"observed_at": "2026-12-02"}}}, keys_only=True)
        b = fold(b, {"observation": {"observed_at": "2026-12-04"}, "values": {"pas.ei.modification": "c",
                                                                              "pas.normal_level": 9.1}})
        self.assertEqual(b["values"]["pas.ei.modification"], "c")  # the later take holds the key: its own stands
        b = fold(b, {"observation": {"observed_at": "2026-12-06"}, "values": {"pas.ei.primitive": "E"}})
        self.assertEqual(b["values"]["pas.ei.modification"], "u")  # the key observation was never removed
        self.assertEqual(b["key_meta"]["pas.ei.modification"]["observed_at"], "2026-12-02")

    def test_pas_an_earlier_take_of_a_session_is_scored_as_the_session_scored_it(self):
        from pas import observe, readings
        pasq = {str(i): "ab"[i % 3 == 0] for i in range(1, 71)}
        from pas.wechsler import SUBTESTS
        w = {t: 8 + (i * 3) % 7 for i, t in enumerate(SUBTESTS)}
        e1 = Essence("pas", take={"observation_id": "pas-xs-a", "observed_at": "2026-12-02T10:00:00Z"},
                     answers={"pasq": pasq})
        e2 = Essence("pas", take={"observation_id": "pas-xs-a-1", "observed_at": "2026-12-02T10:00:00Z",
                                  "test_form": "WAIS"}, answers={"pas_wechsler": w})
        alone = observe.score({"kind": "pasq", "source": "in_app", "observed_at": "2026-12-02T10:00:00Z",
                               "primitive": {"answers": pasq}})
        e1.history = [e2]  # the gather hands an earlier take every other take it keeps
        # supplements given a day before (an answer set): the profile's block the session's last take was handed
        e1.answer_sets = [{"observation": {"observation_id": "pas-xs-0-set", "observed_at": "2026-12-01T10:00:00Z"},
                           "answers": {"pasqc": {"pasqc.%d" % i: 1 + i % 5 for i in range(1, 16)}}}]
        self.assertNotEqual(readings.work_out(e1).get("pas.formula"), alone["values"].get("pas.formula"))
        got = readings.work_out_earlier(e1)
        km = alone.get("key_meta") or {}
        self.assertEqual(got, {k: v for k, v in alone["values"].items() if k in readings.READINGS and k not in km})

    def test_pas_a_session_id_ending_in_digits_keeps_its_takes_together(self):
        from pas.readings import same_session
        e = lambda oid: Essence("pas", take={"observation_id": oid})
        self.assertTrue(same_session(e("pas-xs-Ab-7"), e("pas-xs-Ab-7-1")))  # the session "xs-Ab-7", two takes
        self.assertFalse(same_session(e("pas-xs-Ab"), e("pas-xs-Ab-cd")))
        self.assertTrue(same_session(Essence("pas", take={"session": "s1", "observation_id": "a"}),
                                     Essence("pas", take={"session": "s1", "observation_id": "b"})))


class GroupFiveStoresTheEssence(unittest.TestCase):
    """Group 5 (PAS): the keys a new take leaves out, the side-block copies it leaves out (X21), and the profile block
    the scorer is handed when the takes store no reading."""

    def test_removed_and_passage_keys_are_told_apart(self):
        self.assertTrue(passage.removed_key("pas", "pas.ei.awareness"))
        self.assertFalse(passage.removed_key("pas", "pas.ei.primitive"))
        self.assertTrue(passage.removed_key("borderline", "borderline.icd11.severity"))  # group 6 is done
        self.assertFalse(passage.removed_key("borderline", "borderline.coordinate"))
        self.assertTrue(passage.worked_out_key("pas", "pas.digit_symbol"))  # worked out, no key observation covers it
        self.assertTrue(passage.worked_out_key("pas", "pas.ei.primitive"))  # worked out: a take stores none (group 5b, X22 (ii))
        self.assertTrue(passage.worked_out_key("pas", "pas.ei.modification"))  # a take leaves it out as well
        self.assertFalse(passage.key_observation_kept("pas", "pas.ei.primitive"))  # no session without a take gives it
        self.assertTrue(passage.key_observation_kept("pas", "pas.ei.modification"))  # a supplements-only session stores it
        self.assertFalse(passage.key_observation_kept("qcae", "pas.ei.modification"))  # another module's key
        self.assertFalse(passage.worked_out_key("pas", "pas.ei.awareness"))  # removed, not worked out
        self.assertFalse(passage.worked_out_key("qcae", "pas.ei.primitive"))  # another module's key
        self.assertFalse(passage.worked_out_key("borderline", "borderline.coordinate"))

    def test_the_registry_marks_the_pas_readings_a_supplements_only_session_stores(self):
        """X22 (ii), group 5b: no PAS take stores a reading its function works out (all 21 passages rows are worked out of
        a take). The 12 readings a session that gives the supplements and no PAS take stores as key observations are
        marked kept_stored, with the reason: they are the keys the scorer gives such a session, read here from the
        scorer (modification, compensation state and contact stability, the formula and the signals made from them), not a
        list. With no take, they are all the profile's PAS block has."""
        from pas import observe
        rows = {r["key"]: r for r in passage.registry_passages()["passages"] if r.get("home") == "pas" and not r.get("polar")}
        kept = {k for k, r in rows.items() if r.get("kept_stored")}
        self.assertEqual(len(rows), 21)  # the 15 polar shares of group 7 are readings no scorer stores
        pole = {"ei": "E", "rf": "R", "au": "A"}
        prior = {"values": {"pas.%s.%s" % (d, l): v for d in pole for l, v in (("primitive", pole[d]), ("compensation", "c"))},
                 "key_meta": {"pas.%s.%s" % (d, l): {"observed_at": "2026-01-01T00:00:00Z"} for d in pole
                              for l in ("primitive", "compensation")}}
        e = observe.score({"kind": "pasq", "observed_at": "2026-12-02T10:00:00Z", "source": "in_app", "prior": prior,
                           "pasqc": {"answers": {"pasqc.%d" % i: i % 5 + 1 for i in range(1, 16)}},
                           "pasqbs": {"answers": {"pasqbs.%d" % i: i * 2 % 5 + 1 for i in range(1, 13)}, "primitive_poles": pole}})
        gave = {k for k in e["key_meta"] if k in rows}  # the readings of a take-less entry (the removed keys are not rows)
        self.assertEqual(kept, gave)
        self.assertEqual(len(kept), 12)
        self.assertTrue(all(len(rows[k]["kept_stored"]) > 40 for k in kept))  # a reason, not a flag
        self.assertTrue(all(passage.worked_out_key("pas", k) for k in rows))  # a take stores none of the 21
        self.assertFalse(hasattr(passage.readings_module("pas"), "KEY_OBSERVED"))  # one list: the registry

    def test_a_version_one_pas_take_that_holds_every_reading_opens_as_stored(self):
        """A PAS take scored since readings_version was recorded but before its group was done holds all its readings
        (LEGACY_FILL = False skips the first legacy fill for it): it opens to the readings it stores, except its removed
        keys, which an open take drops."""
        from pas import observe
        pasq = {str(i): "ab"[i % 3 == 0] for i in range(1, 71)}
        basic = {str(i): "ab"[i % 2] for i in range(1, 37)}
        e = observe.score({"kind": "pasq", "source": "in_app", "observed_at": "2026-12-02T10:00:00Z",
                           "primitive": {"answers": pasq}, "basic": {"answers": basic, "primitive_poles": {}}})
        take = {"observation": dict(e["observation"], observation_id="pas-xs-a", readings_version="1"),
                "values": e["values"], "extra": e["extra"], "answers": {}}
        opened = passage.open_take("pas", take, None, None)
        for k, v in e["values"].items():
            if passage.removed_key("pas", k):
                self.assertNotIn(k, opened)
            elif k in passage.readings_module("pas").READINGS:
                self.assertEqual(opened[k], v, k)

    def test_side_copies_go_only_when_they_equal_what_they_repeat(self):
        extra = {"primitive": {"symbols": {"ei": "E", "rf": "R", "au": "A"}, "counts": {"ei": {"answered": 20}}},
                 "basic": {"symbols": {"ei": "u", "rf": "c"}},
                 "basic_primitive_poles": {"ei": "E", "rf": "R", "au": "A"},
                 "supplement": {"pasqc": {"modification": {"ei": {"symbol": "c", "answered": 4}},
                                          "contact_stability": {"value": 0.5, "answered": 3}, "skipped": {}},
                                "pasqbs": {"state": {"ei": {"pole": "E", "state": "none", "compensation": "u"}},
                                           "primitive_poles": {"ei": "E"}}}}
        entry = {"values": {"pas.ei.primitive": "E", "pas.rf.primitive": "F", "pas.au.primitive": "A",
                            "pas.ei.compensation": "u", "pas.rf.compensation": "c",
                            "pas.ei.modification": "c", "pas.contact_stability": 0.5,
                            "pas.ei.compensation_state": "none"},
                 "answers": {"pasqb": {"primd1": "E", "primd2": "R", "primd3": "A"}}, "extra": copy.deepcopy(extra)}
        gone = passage.drop_side_copies("pas", entry)
        e = entry["extra"]
        # equal: dropped; rf.primitive differs (F against R): stays; a level emptied goes, one empty before stays
        self.assertEqual(e["primitive"], {"symbols": {"rf": "R"}, "counts": {"ei": {"answered": 20}}})
        self.assertNotIn("basic", e)  # its only field was the symbols: the level goes
        self.assertNotIn("basic_primitive_poles", e)  # the three poles are the three answers
        self.assertEqual(e["supplement"]["pasqc"], {"modification": {"ei": {"answered": 4}},
                                                    "contact_stability": {"answered": 3}, "skipped": {}})
        self.assertEqual(e["supplement"]["pasqbs"]["state"], {"ei": {"pole": "E", "compensation": "u"}})
        self.assertEqual(e["supplement"]["pasqbs"]["primitive_poles"], {"ei": "E"})  # the replay reads it: stays
        self.assertIn(("primitive", "symbols", "ei"), gone)
        # a take that holds none of the values drops none
        bare = {"values": {}, "answers": {}, "extra": copy.deepcopy(extra)}
        self.assertEqual(passage.drop_side_copies("pas", bare), [])
        self.assertEqual(bare["extra"], extra)
        # a module that declares none drops none
        other = {"values": {"qcae.cognitive": 3}, "extra": {"symbols": {"ei": "E"}}}
        self.assertEqual(passage.drop_side_copies("qcae", other), [])

    def test_the_side_copies_are_the_scorers_own_fields(self):
        """Every path SIDE_BLOCK_COPIES names is one the PAS scorer writes, and each repeats a value the take holds."""
        from pas import observe, readings
        pasq = {str(i): "ab"[i % 3 == 0] for i in range(1, 71)}
        basic = {str(i): "ab"[i % 2] for i in range(1, 37)}
        pasqc = {"pasqc.%d" % i: 1 + i % 5 for i in range(1, 16)}
        pasqbs = {"pasqbs.%d" % i: 1 + i % 5 for i in range(1, 13)}
        e = observe.score({"kind": "pasq", "source": "in_app", "observed_at": "2026-12-02T10:00:00Z",
                           "primitive": {"answers": pasq}, "basic": {"answers": basic, "primitive_poles": {}},
                           "pasqc": {"answers": pasqc}, "pasqbs": {"answers": pasqbs,
                                                                  "primitive_poles": {"ei": "E", "rf": "R", "au": "A"}}})
        before = copy.deepcopy(e["extra"])
        entry = {"values": e["values"], "extra": e["extra"], "answers": {}}
        gone = passage.drop_side_copies("pas", entry)
        paths = {path for path, _ in readings.SIDE_BLOCK_COPIES}
        self.assertTrue(gone)
        for p in gone:
            self.assertTrue(any(len(p) == len(q) and all(b in ("*", a) for a, b in zip(p, q)) for q in paths), p)
        # nothing but the named fields left the side block: each dropped value is one the take holds
        self.assertEqual({"symbols"} & set(entry["extra"].get("primitive", {})), set())
        self.assertEqual(before["primitive"]["counts"], entry["extra"]["primitive"]["counts"])
        self.assertEqual(before["supplement"]["pasqbs"]["primitive_poles"],
                         entry["extra"]["supplement"]["pasqbs"]["primitive_poles"])

    def test_the_profile_block_the_scorer_is_handed_is_made_again_from_the_takes(self):
        """shown_block gives the block of the takes as the profile showed it (a take's readings and the key observations
        that outlive it) when the takes store none: here a Wechsler take that stores nothing, then a PASQ take."""
        from pas import observe
        from pas.wechsler import SUBTESTS
        w = {t: 8 + (i * 3) % 7 for i, t in enumerate(SUBTESTS)}
        score = observe.score({"kind": "wechsler", "test_form": "WAIS", "scores": w, "source": "in_app",
                               "observed_at": "2026-12-02T10:00:00Z"})
        take = {"observation": dict(score["observation"], observation_id="pas-xs-a", readings_version="1"),
                "values": {}, "extra": {}, "answers": {"pas_wechsler": w}}
        snap = {"modules": {"pas": dict(take, history=[], key_meta={})}}
        block = passage.shown_block("pas", snap)
        self.assertEqual({k: v for k, v in block["values"].items() if k in score["values"]},
                         {k: v for k, v in score["values"].items() if k in block["values"]})
        self.assertEqual(block["values"]["pas.normal_level"], score["values"]["pas.normal_level"])
        self.assertEqual(set(block), {"values", "key_meta"})
        # a profile whose takes all hold their readings is handed its stored block, as before
        old = {"modules": {"pas": {"observation": {"observation_id": "pas-1"}, "values": score["values"],
                                   "history": [], "key_meta": {}}}}
        self.assertIsNone(passage.shown_block("pas", old))
        self.assertIsNone(passage.shown_block("qcae", snap))  # a module that declares none


class GroupSixStoresTheEssence(unittest.TestCase):
    """Group 6 (Borderline): a new take stores its answers, the feed switches and the coordinate (made where the spheres
    meet, question Q4), and none of the 55 readings its answers give back and none of the 31 removed keys."""

    @staticmethod
    def take(with_pai=True, skip=()):
        from borderline import scorer
        params = scorer.load_params()
        known, scales = scorer.load_items(params)
        items = {i: scales[it["response_scale"]]["values"][n % len(scales[it["response_scale"]]["values"])]
                 for n, (i, it) in enumerate(sorted(known.items())) if i not in skip}
        pai = {str(k): k % 4 for k in range(1, 25)}
        inp = {"items": items}
        if with_pai:
            inp["paibor"] = {"items": pai, "reverse_applied": False}
        block = scorer.score(inp, None, observed_at="2026-12-02T10:00:00Z")
        rows = {"borderline_pas": items}
        if with_pai:
            rows["paibor"] = pai
        return dict(block, observation=dict(block["observation"], readings_version="1"), answers=rows)

    def test_a_new_take_keeps_the_coordinate_and_the_feed_switches(self):
        t = self.take()
        kept = passage.stored_part("borderline", t)
        self.assertEqual(sorted(kept), sorted(k for k in t["values"] if HELD.get(k) == "stored"))
        self.assertIn("borderline.coordinate", kept)
        self.assertEqual(len([k for k in kept if k.startswith("borderline.feeds.")]), 9)
        self.assertEqual(len(kept), 10)
        left = {k for k in t["values"] if k not in kept}
        self.assertTrue(left)
        self.assertEqual({HELD.get(k) for k in left}, {"passage", "removed"})

    def test_what_a_take_leaves_out_comes_back_equal_when_it_is_opened(self):
        for t in (self.take(), self.take(with_pai=False), self.take(skip=("dcs.1a", "dcs.5b", "bollas.3"))):
            kept = passage.stored_part("borderline", t)
            opened = passage.open_take("borderline", dict(t, values=kept))
            want = {k: v for k, v in t["values"].items() if HELD.get(k) != "removed"}
            self.assertEqual(without_polar(opened), want)

    def test_a_take_whose_answers_cannot_be_followed_keeps_its_readings(self):
        """An answer group carried over from an earlier session that left no observation (from None): the opening cannot
        give the group, so the readings made from it stay stored."""
        t = self.take()   # scored from every answer, as the session scored it with the group carried over
        t["answers"] = dict(t["answers"], borderline_pas={i: a for i, a in t["answers"]["borderline_pas"].items()
                                                          if not i.startswith("dcs.")})
        t["observation"][passage.CARRIED_OVER] = [{"instrument": "borderline_pas", "items": "dcs.", "from": None}]
        kept = passage.stored_part("borderline", t)
        self.assertEqual({k for k in kept if k.startswith("borderline.dsm.")}, {"borderline.dsm.%d" % i for i in range(1, 10)} | {"borderline.dsm.count"})
        self.assertFalse([k for k in kept if k.startswith(("borderline.bollas.", "borderline.features."))])  # their answers are held
        self.assertEqual(without_polar(passage.open_take("borderline", dict(t, values=kept))),
                         {k: v for k, v in t["values"].items() if HELD.get(k) != "removed"})

    def test_a_take_stored_before_group_six_is_read_as_stored(self):
        """An old take holds every reading and the removed keys: the readings stand as stored, the removed keys are not shown."""
        t = self.take()
        old = dict(t, observation={k: v for k, v in t["observation"].items() if k != "readings_version"})
        opened = passage.open_take("borderline", old)
        self.assertEqual(without_polar(opened), {k: v for k, v in t["values"].items() if HELD.get(k) != "removed"})
        noanswers = dict(old, answers={})
        self.assertEqual(passage.open_take("borderline", noanswers), without_polar(opened))  # no answers: no polar reading either

    def test_the_registry_marks_no_borderline_reading_kept_stored(self):
        """Borderline's readings are not key observations, so none is marked kept_stored (X22 (ii) has nothing to hold back);
        the coordinate and the nine feed switches are held stored."""
        rows = [r for r in passage.registry_passages()["passages"] if r.get("home") == "borderline" and not r.get("polar")]
        self.assertEqual(len(rows), 55)
        self.assertEqual([r["key"] for r in rows if r.get("kept_stored") or r.get("not_made")], [])
        self.assertTrue(all(passage.worked_out_key("borderline", r["key"]) for r in rows))
        stored = sorted(k for k, h in passage.registry_passages()["held"].items() if k.startswith("borderline.") and h == "stored")
        self.assertEqual(len(stored), 10)
        self.assertIn("borderline.coordinate", stored)


class TiferetTakesInWhatDescendsToIt(unittest.TestCase):
    """M2 (essence.md section 2.2; X24 of docs/OPEN-ITEMS.md): the spheres whose readings reach Tiferet are read from
    tree.json and the registry, never written in code."""

    def test_the_spheres_that_reach_tiferet(self):
        self.assertEqual(passage.reaching("borderline"), {"jyotish", "pas", "qcae", "raadsr", "borderline"})
        for below in ("soir", "anima_animus", "aacs", "babylonian", "intake", "journal", "consistency", "subject"):
            self.assertNotIn(below, passage.reaching("borderline"), below)  # below Tiferet, on a channel (Da'at) or Keter's
        self.assertEqual(passage.reaching("pas"), {"pas"})  # nothing ends at Binah
        self.assertEqual(passage.reaching("no_such_module"), {"no_such_module"})

    def test_the_set_follows_the_tree(self):
        """Move Chesed's first channel off Tiferet (to the channel between Hod and Yesod) and QCAE no longer reaches it."""
        registry = passage._uregistry()
        tree = copy.deepcopy(registry.load_tree())
        tree["ruling"]["routes"]["chesed"] = [22, 9]
        with mock.patch.object(registry, "load_tree", return_value=tree):
            got = passage.reaching("borderline")
        self.assertEqual(got, {"jyotish", "pas", "raadsr", "borderline"})
        self.assertEqual(passage.reaching("borderline"), {"jyotish", "pas", "qcae", "raadsr", "borderline"})
