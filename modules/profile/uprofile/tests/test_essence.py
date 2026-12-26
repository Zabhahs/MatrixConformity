"""The store side of step 0a of docs/design/essence.md (Build plan; section 9): each take's answers and side
block, earlier takes included, out in the snapshot (schema_version 2) and back in; answer sets; observations of
another role (Da'at's session records) kept out of the snapshot; the chart takes' pointer to the birth
observation; and the query tool answering worked-out readings by opening the vessels."""
import copy
import json
import os
import sys

from uprofile import export, query
from uprofile.store import Store

from .helpers import MODULES, StoreCase, fixture, load

if MODULES not in sys.path:
    sys.path.insert(0, MODULES)


def qcae_take(oid, at, shift=0):
    from qcae import scoring
    doc = load(os.path.join(MODULES, "qcae", "tests", "fixtures", "responses_example.json"))
    doc["qcae"] = {k: (v if k.startswith("_") else max(1, min(4, v - shift))) for k, v in doc["qcae"].items()}
    e = scoring.score(doc, observed_at=at, source="in_app")
    e["observation"]["observation_id"] = oid
    e["observation"].pop("retake_count", None)
    return e


class Answers(StoreCase):
    def test_every_take_carries_its_answers_and_side_block(self):
        self.ingest(qcae_take("q1", "2026-12-01T10:00:00Z"), "observation", "S")
        self.ingest(qcae_take("q2", "2026-12-03T10:00:00Z", shift=1), "observation", "S")
        snap, report = export.export(self.conn, "S", "2026-12-10")
        self.assertEqual(snap["schema_version"], "2")
        self.assertEqual(report["schema_errors"], [])
        b = snap["modules"]["qcae"]
        self.assertEqual(b["answers"]["QCAE"]["1"], 3)          # the latest take's answer rows
        self.assertEqual(b["answers"]["QCAE"], b["extra"]["responses"])
        h = b["history"][0]
        self.assertEqual(h["answers"]["QCAE"]["1"], 4)          # the earlier take's own answers ...
        self.assertEqual(h["extra"]["responses"]["1"], 4)       # ... and its own side block
        self.assertIn("item_order", h["extra"])

    def test_export_read_back_keeps_earlier_takes_whole(self):
        self.ingest(qcae_take("q1", "2026-12-01T10:00:00Z"), "observation", "S")
        self.ingest(qcae_take("q2", "2026-12-03T10:00:00Z", shift=1), "observation", "S")
        snap, _ = export.export(self.conn, "S", "2026-12-10")
        other = os.path.join(self.tmp, "back.sqlite")
        st = Store(other)
        try:
            st.ingest(copy.deepcopy(snap), kind="snapshot")
            back = st.snapshot("S", "2026-12-10")
        finally:
            st.close()
        self.assertEqual(back["modules"], snap["modules"])

    def test_a_snapshot_of_version_1_reads_in_unchanged(self):
        old = qcae_take("q1", "2026-12-01T10:00:00Z")
        doc = {"schema_version": "1", "snapshot_id": "s1", "subject_id": "S", "as_of": "2026-12-10",
               "modules": {"qcae": old}}
        self.ingest(doc, "snapshot")
        snap, report = export.export(self.conn, "S", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        self.assertEqual(snap["modules"]["qcae"]["values"], old["values"])
        # the side block's answer map and the answers are the same rows, stored once
        self.assertEqual(self.count("SELECT count(*) FROM response"), 37)

    def test_answer_sets_are_never_the_current_take(self):
        self.ingest(qcae_take("q1", "2026-12-01T10:00:00Z"), "observation", "S")
        from uprofile.ingest import Ingestor
        ing = Ingestor(self.conn, self.reg)
        ing.store("S", "qcae", {"observation_id": "qcae-set-1", "observed_at": "2026-12-02T10:00:00Z", "rater": "self",
                                "source": "in_app", "instrument": "QCAE", "session": "xs-2"}, {}, role="responses",
                  answers={"QCAE:ptarousal_responses": {"1": 2, "2": 2}})
        self.conn.commit()
        snap, report = export.export(self.conn, "S", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        b = snap["modules"]["qcae"]
        self.assertEqual(b["observation"]["observation_id"], "q1")
        self.assertEqual(b["answer_sets"][0]["observation"]["observation_id"], "qcae-set-1")
        self.assertEqual(b["answer_sets"][0]["answers"], {"QCAE:ptarousal_responses": {"1": 2, "2": 2}})
        other = os.path.join(self.tmp, "back.sqlite")
        st = Store(other)
        try:
            st.ingest(copy.deepcopy(snap), kind="snapshot")
            self.assertEqual(st.snapshot("S", "2026-12-10")["modules"]["qcae"]["answer_sets"], b["answer_sets"])
        finally:
            st.close()


class Records(StoreCase):
    def test_a_record_is_kept_apart_from_the_takes(self):
        st = Store(self.path)
        try:
            rec = {"observation": {"observation_id": "consistency-record-xs-1", "observed_at": "2026-12-02T10:00:00Z",
                                   "instrument": "consistency", "rater": "computed", "source": "computed",
                                   "session": "xs-1", "session_finished_at": "2026-12-02T10:00:00Z"},
                   "values": {"consistency.comparisons": [], "consistency.divergences": [],
                              "consistency.asked_once": []},
                   "extra": {"skipped": []}}
            self.assertEqual(st.append_record("S", "consistency", rec), "consistency-record-xs-1")
            st.append("S", "qcae", qcae_take("q1", "2026-12-01T10:00:00Z"))
            snap = st.snapshot("S", "2026-12-10")
            self.assertNotIn("consistency", snap["modules"])
            got = st.records("S", "consistency")
            self.assertEqual(len(got), 1)
            self.assertEqual(got[0]["observation"]["session"], "xs-1")
            self.assertEqual(got[0]["values"], rec["values"])
            self.assertEqual(got[0]["extra"], {"skipped": []})
            self.assertEqual(st.records("S", "consistency", as_of="2026-12-01"), [])
        finally:
            st.close()


class BirthPointer(StoreCase):
    def test_chart_takes_keep_the_birth_observation_they_ran_on(self):
        doc = fixture("jyotish_engine_synthetic.json")
        self.ingest(doc, "jyotish", "S", observed_at="2026-12-01T10:00:00Z", birth_observation="subject-birth-1")
        snap, report = export.export(self.conn, "S", "2026-12-10")
        self.assertEqual(snap["modules"]["jyotish"]["observation"]["birth_observation"], "subject-birth-1")
        self.assertEqual(report["schema_errors"], [])


class QueryWorkedOut(StoreCase):
    """A take that keeps only its answers: the query tool answers its readings by opening it."""

    def setUp(self):
        super().setUp()
        e = qcae_take("q1", "2026-12-01T10:00:00Z")
        self.stored = dict(e["values"])
        e["values"] = {}
        self.ingest(e, "observation", "S", module="qcae")

    def ask(self, **kw):
        import argparse
        p = argparse.ArgumentParser()
        query.add_arguments(p)
        args = p.parse_args([])
        for k, v in kw.items():
            setattr(args, k, v)
        cols, rows = query.run(self.conn, *query.named(args))
        return query.worked_out(self.conn, args, cols, rows)

    def test_current(self):
        cols, rows = self.ask(current=True, subject="S", module="qcae", as_of="2026-12-10")
        got = {r[1]: r[2] for r in rows}
        self.assertEqual(got["qcae.perspective_taking"], self.stored["qcae.perspective_taking"])
        self.assertEqual(got["qcae.cognitive"], self.stored["qcae.cognitive"])
        self.assertNotIn("qcae.total", got)  # removed: nothing works it out

    def test_history_population_and_pivot(self):
        cols, rows = self.ask(history="qcae.cognitive", subject="S", as_of="2026-12-10")
        self.assertEqual([(r[2], r[4], r[-1]) for r in rows], [(1, self.stored["qcae.cognitive"], "take")])
        cols, rows = self.ask(population="qcae.cognitive", min=1.0, as_of="2026-12-10")
        self.assertEqual([r[:3] for r in rows], [("S", "qcae.cognitive", self.stored["qcae.cognitive"])])
        cols, rows = self.ask(pivot="qcae", as_of="2026-12-10")
        self.assertEqual(rows[0][cols.index("cognitive")], self.stored["qcae.cognitive"])

    def test_cli(self):
        r = self.cli("query", "--current", "--subject", "S", "--module", "qcae", "--as-of", "2026-12-10",
                     "--format", "json")
        rows = {x["axis"]: x["num"] for x in json.loads(r.stdout)}
        self.assertEqual(rows["qcae.split"], self.stored["qcae.split"])


class PointerAnswers(StoreCase):
    def test_an_answer_held_by_pointer_reads_back_as_the_pointer(self):
        ptr = {"pointer": {"observation_id": "subject-about-1", "item": "subject.gender_identity", "via": "About you"}}
        st = Store(self.path)
        try:
            st.append("S", "qcae", qcae_take("q1", "2026-12-01T10:00:00Z"))
            st.append_record("S", "anima_animus", {
                "observation": {"observation_id": "aa-set-1", "observed_at": "2026-12-02T10:00:00Z", "rater": "self",
                                "source": "in_app", "instrument": "anima_animus", "session": "xs-1"},
                "answers": {"anima_animus": {"gender_identity": ptr, "sex_now": "male"}}}, role="responses")
            snap = st.snapshot("S", "2026-12-10")
        finally:
            st.close()
        self.assertNotIn("anima_animus", snap["modules"])  # an answer set alone makes no block (step 0b decides)
        rows = dict(self.conn.execute("SELECT i.code, r.txt FROM response r JOIN item i ON i.id = r.item_id "
                                      "JOIN observation o ON o.id = r.observation_id WHERE o.uid = 'aa-set-1'").fetchall())
        self.assertEqual(export.answers_of([("anima_animus", c, None, t) for c, t in rows.items()]),
                         {"anima_animus": {"gender_identity": ptr, "sex_now": "male"}})
