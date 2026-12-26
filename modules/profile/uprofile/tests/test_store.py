"""Ingest and export: round trips, every input kind, as-of selection, retakes, pinning, the CLI,
and the insights engine reading an export."""
import copy
import json
import os
import subprocess
import sys
import unittest

from uprofile import adapter, export, registry
from uprofile.ingest import IngestError
from uprofile.store import Store

from .helpers import FIX, MODULES, SAMPLES, StoreCase, fixture, load, opened, sample


PRE_RULING = {"journal.word_count", "journal.entry_count", "borderline.cptsd.affect_regulation",
              "borderline.cptsd.relationship_difficulty", "borderline.icd11.borderline_pattern"}


def uses_pre_ruling_names(snap):
    """True when a snapshot still carries the names used before the decisions council's renames."""
    return any(k in PRE_RULING for b in snap["modules"].values() for k in (b.get("values") or {}))


class RoundTrip(StoreCase):
    def test_pinned_snapshot_reproduces_sample(self):
        for name in ("sample_full.json", "sample_jyotish_only.json"):
            with self.subTest(name):
                s = sample(name)
                self.ingest(s, subject=s["subject_id"] + "-" + name)
                snap, report = export.export(self.conn, snapshot=s["snapshot_id"],
                                             pre_ruling_names=uses_pre_ruling_names(s))
                s["subject_id"] = snap["subject_id"]
                # the sample is a schema_version 1 document; the store exports the current format, with no other
                # change for takes that carry no answers (docs/design/essence.md section 9)
                self.assertEqual(s["schema_version"], "1")
                s["schema_version"] = export.SCHEMA_VERSION
                self.assertEqual(snap, s)
                self.assertEqual(report["schema_errors"], [])

    def test_old_names_map_to_ruled_names_and_back(self):
        old = {"observation": {"instrument": "x", "observed_at": "2026-12-01", "confidence": 0.7, "retake_count": 0},
               "values": {"journal.word_count": 100, "journal.entry_count": 4}}
        self.ingest(old, subject="N")
        snap, report = export.export(self.conn, "N", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        self.assertEqual(snap["modules"]["journal"]["values"], {"journal.words": 100, "journal.entries_count": 4})
        pre, _ = export.export(self.conn, "N", "2026-12-10", pre_ruling_names=True, validate_output=False)
        self.assertEqual(pre["modules"]["journal"]["values"], old["values"])

    def test_as_of_export_matches_sample_modules(self):
        s = sample("sample_full.json")
        self.ingest(s)
        snap, report = export.export(self.conn, "A", "2026-12-10", pre_ruling_names=uses_pre_ruling_names(s))
        self.assertEqual(report["schema_errors"], [])
        notes = {m: b.pop("note") for m, b in s["modules"].items() if "note" in b}
        self.assertTrue(notes)
        self.assertEqual(snap["modules"], s["modules"])
        self.assertEqual(snap["snapshot_id"], "snap-A-2026-12-10")

    def test_reingest_is_unchanged_and_conflict_is_refused(self):
        s = sample("sample_full.json")
        self.ingest(s)
        n = self.count("SELECT count(*) FROM value")
        ing = self.ingest(s)
        self.assertEqual({x[0] for x in ing.log}, {"unchanged"})
        self.assertEqual(self.count("SELECT count(*) FROM value"), n)
        t = copy.deepcopy(s)
        t["modules"]["qcae"]["values"]["qcae.total"] = 90
        with self.assertRaises(IngestError):
            self.ingest(t)
        self.assertEqual(self.count("SELECT count(*) FROM value"), n)  # rolled back

    def test_new_export_read_into_a_store_that_holds_the_old_export(self):
        # An export of format 1 gave each earlier take its values only; format 2 gives its side block and
        # answers too. A store that took in the old export keeps its rows and takes in the new one.
        s = sample("sample_full.json")
        s["modules"]["jyotish"]["history"][0]["extra"] = {"engine": "an earlier engine block"}
        s["modules"]["raadsr"]["history"][0]["answers"] = {"RAADS-R": {"1": 3}}
        old = copy.deepcopy(s)
        for b in old["modules"].values():
            for h in b.get("history") or []:
                h.pop("extra", None)
                h.pop("answers", None)
        self.ingest(old)
        n = self.count("SELECT count(*) FROM observation")
        ing = self.ingest(s)
        self.assertEqual({x[0] for x in ing.log}, {"unchanged"})
        self.assertEqual(self.count("SELECT count(*) FROM observation"), n)
        # an earlier take whose values differ is still refused
        t = copy.deepcopy(s)
        t["modules"]["qcae"]["history"][0]["values"]["qcae.total"] = 1
        with self.assertRaises(IngestError):
            self.ingest(t)


class AsOfAndRetakes(StoreCase):
    def setUp(self):
        super().setUp()
        self.ingest(sample("sample_full.json"))

    def test_earlier_as_of_takes_earlier_observation(self):
        snap, report = export.export(self.conn, "A", "2026-08-01")
        self.assertEqual(report["schema_errors"], [])
        q = snap["modules"]["qcae"]
        self.assertEqual(q["observation"]["observation_id"], "obs-qcae-2")
        self.assertEqual(len(q["history"]), 1)
        self.assertNotIn("borderline", snap["modules"])        # first observed 2026-11-28
        self.assertNotIn("key_meta", snap["modules"]["anima_animus"])  # observer rating 2026-11-28
        self.assertNotIn("anima_animus.polarity.observer", snap["modules"]["anima_animus"]["values"])

    def test_retake_count_computed_when_not_supplied(self):
        st = Store(self.path)
        try:
            for i, (day, total) in enumerate([("2026-01-01", 80), ("2026-02-01", 82), ("2026-03-01", 84)]):
                st.append("C", "qcae", {"observation": {"instrument": "QCAE", "observed_at": day, "rater": "self"},
                                        "values": {"qcae.total": total}})
            snap = st.snapshot("C", "2026-12-10")
        finally:
            st.close()
        q = snap["modules"]["qcae"]
        self.assertEqual(q["observation"]["retake_count"], 2)
        self.assertEqual([h["observation"]["retake_count"] for h in q["history"]], [0, 1])
        self.assertEqual(q["observation"]["confidence"], 0.8)  # module default
        self.assertIn("confidence_basis", q["observation"])

    def test_pinned_snapshot_ignores_later_and_backdated_takes(self):
        snap1, _ = export.export(self.conn, "A", "2026-12-10", save=True)
        self.ingest({"observation": {"observation_id": "obs-qcae-backdated", "instrument": "QCAE",
                                     "observed_at": "2026-12-09T10:00:00Z", "confidence": 0.8, "retake_count": 3},
                     "values": {"qcae.total": 100}}, subject="A")
        later, _ = export.export(self.conn, "A", "2026-12-10")
        self.assertEqual(later["modules"]["qcae"]["values"], {"qcae.total": 100})
        again, _ = export.export(self.conn, snapshot=snap1["snapshot_id"])
        self.assertEqual(again, snap1)

    def test_previous_snapshot_id_chains(self):
        a, _ = export.export(self.conn, "A", "2026-08-01", save=True)
        self.assertIsNone(a["previous_snapshot_id"])
        b, _ = export.export(self.conn, "A", "2026-12-11", save=True)
        self.assertEqual(b["previous_snapshot_id"], "snap-full-synthetic-2026-12-10")  # the ingested sample
        c, _ = export.export(self.conn, "A", "2026-12-12")
        self.assertEqual(c["previous_snapshot_id"], b["snapshot_id"])


class Superseded(StoreCase):
    """A key observation overriding a take's own value: the export keeps the take's value (finding 5)."""

    def _obs(self, oid, day, instrument="PAS"):
        return {"observation_id": oid, "instrument": instrument, "observed_at": "2026-01-%02dT00:00:00Z" % day,
                "confidence": 0.8, "retake_count": 0, "rater": "self", "source": "in_app"}

    def _fill(self, conn=None):
        st = Store(self.path)
        try:
            st.append("K", "pas", {"observation": self._obs("obs-pas-d1", 1),
                                   "values": {"pas.ei.primitive": "E", "pas.normal_level": 15}})
            st.append_keys("K", "pas", [("pas.ei.primitive", "I", self._obs("obs-pasqbs-d3", 3, "pasqbs")),
                                        ("pas.ei.primitive", "X", self._obs("obs-pasqbs-d5", 5, "pasqbs"))])
        finally:
            st.close()

    def test_take_value_and_earlier_key_observations_kept(self):
        self._fill()
        snap, report = export.export(self.conn, "K", "2026-01-31")
        self.assertEqual(report["schema_errors"], [])
        pas = snap["modules"]["pas"]
        self.assertEqual(pas["values"]["pas.ei.primitive"], "X")
        self.assertEqual(pas["key_meta"]["pas.ei.primitive"]["observation_id"], "obs-pasqbs-d5")
        sup = pas["observation"][export.SUPERSEDED]["pas.ei.primitive"]
        self.assertEqual(sup[0], {"role": "take", "value": "E"})
        self.assertEqual([(e["role"], e["observation"]["observation_id"], e["value"]) for e in sup[1:]],
                         [("key", "obs-pasqbs-d3", "I")])

    def test_superseded_values_round_trip(self):
        self._fill()
        snap, _ = export.export(self.conn, "K", "2026-01-31")
        self.ingest(copy.deepcopy(snap), subject="K")
        self.assertEqual({x[0] for x in self.ingest(copy.deepcopy(snap), subject="K").log}, {"unchanged"})
        st = Store(os.path.join(self.tmp, "q.sqlite"))
        try:
            st.ingest(copy.deepcopy(snap))
            again = st.snapshot("K", "2026-01-31")
        finally:
            st.close()
        self.assertEqual(again["modules"], snap["modules"])

    def test_take_later_than_key_observation_keeps_it(self):
        self._fill()
        st = Store(self.path)
        try:
            st.append("K", "pas", {"observation": self._obs("obs-pas-d7", 7), "values": {"pas.ei.primitive": "E+"}})
        finally:
            st.close()
        snap, report = export.export(self.conn, "K", "2026-01-31")
        self.assertEqual(report["schema_errors"], [])
        pas = snap["modules"]["pas"]
        self.assertEqual(pas["values"]["pas.ei.primitive"], "E+")
        self.assertNotIn("key_meta", pas)
        self.assertEqual([e["value"] for e in pas["observation"][export.SUPERSEDED]["pas.ei.primitive"]], ["I", "X"])


class Sources(StoreCase):
    def test_jyotish_engine_output(self):
        doc = fixture("jyotish_engine_synthetic.json")
        self.ingest(doc, subject="J", observed_at="2026-12-10T00:00:00Z", uncertainty_min=15)
        # the period lists are profile values (docs/VISION.md, fifteenth statement), no longer window rows
        self.assertEqual(self.count("SELECT count(*) FROM time_window"), 0)
        snap, report = export.export(self.conn, "J", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        jy = snap["modules"]["jyotish"]
        # Build plan group 2: the take stores the sky's first readings; a reading its function works out equal from
        # them is not stored (registry held "passage") and comes back when the vessel is opened. A reading this
        # synthetic document gives that the function does not give back equal stays stored.
        values = opened(snap, "jyotish", "2026-12-10")
        held = registry.held()
        self.assertIn("jyotish.lagna", doc["profile"])
        self.assertNotIn("jyotish.lagna", jy["values"])
        for k, v in doc["profile"].items():
            self.assertEqual(values[k], v, k)
        for f, k in (("mahadashas", "jyotish.periods.mahadasha"), ("antardashas_in_current_md", "jyotish.periods.antardasha"),
                     ("pratyantardashas_in_current_ad", "jyotish.periods.pratyantardasha"),
                     ("saturn_transits", "jyotish.saturn.transits"), ("sade_sati_cycles", "jyotish.saturn.sade_sati_cycles")):
            self.assertEqual(values[k], doc[f], k)
            if held[k] == "stored":
                self.assertEqual(jy["values"][k], doc[f], k)
            self.assertNotIn(f, jy["extra"])
        self.assertEqual(values["jyotish.pratyantardasha_window"], doc["current"]["pratyantardasha_window"])
        self.assertEqual(jy["observation"]["readings_version"], "1")
        # no pointer to the birth observation was given: the side block keeps the input it ran on (provenance)
        self.assertEqual(jy["extra"]["birth_local"], doc["birth_local"])
        self.assertNotIn("current", jy["extra"])
        self.assertNotIn("name", jy["extra"])
        self.assertEqual(jy["observation"]["confidence"], 0.925)
        self.assertEqual(jy["observation"]["as_of"], "2026-12-10")

    def test_a_chart_take_that_points_to_the_birth_observation(self):
        """Build plan group 2 (essence.md sections 1.4 and 9, C3): a chart take that points to the subject.birth
        observation its engine ran on stores no reading made from the birth latitude: it is worked out through the
        pointer, found in the store. Its side block keeps no copy of the birth input (X18 of docs/OPEN-ITEMS.md: the
        birth data are Keter's answers, the chart take keeps the pointer); the rest of its provenance stays."""
        st = Store(self.path)
        try:
            st.append("P", "subject", {"observation": {"observation_id": "subject-birth-1", "observed_at": "2026-12-01T10:00:00Z",
                                                       "rater": "self", "source": "in_app", "instrument": "birth data"},
                                       "values": {"subject.birth.date": "1990-01-01", "subject.birth.lat": 47.6,
                                                  "subject.birth.lon": -122.3}})
            for kind in ("jyotish", "babylonian"):
                st.ingest(fixture("%s_engine_synthetic.json" % kind), kind=kind, subject_id="P",
                          observed_at="2026-12-01T10:00:00Z", birth_observation="subject-birth-1")
            snap = st.snapshot("P", "2026-12-10", strict=False)
        finally:
            st.close()
        jy, bab = snap["modules"]["jyotish"], snap["modules"]["babylonian"]
        jdoc, bdoc = fixture("jyotish_engine_synthetic.json"), fixture("babylonian_engine_synthetic.json")
        from jyotish.jyotish import BIRTH_INPUT as JY_BIRTH
        from babylonian.engine import BIRTH_INPUT as BAB_BIRTH
        self.assertTrue(all(k in jdoc for k in JY_BIRTH) and all(k in bdoc for k in BAB_BIRTH))
        for k in JY_BIRTH:
            self.assertNotIn(k, jy["extra"])
        for k in BAB_BIRTH:
            self.assertNotIn(k, bab["extra"])
        self.assertEqual(bab["extra"]["tradition"], "babylonian")  # the rest of its provenance stays
        for b in (jy, bab):
            self.assertEqual(b["observation"]["birth_observation"], "subject-birth-1")
            self.assertEqual(b["observation"]["readings_version"], "1")
        self.assertNotIn("babylonian.frame.lat", bab["values"])
        self.assertEqual(opened(snap, "babylonian", "2026-12-10")["babylonian.frame.lat"], 47.6)
        self.assertNotIn("jyotish.lagna", jy["values"])
        self.assertEqual(opened(snap, "jyotish", "2026-12-10")["jyotish.lagna"], fixture("jyotish_engine_synthetic.json")["lagna"])

    def test_an_export_read_back_gives_the_dated_readings_back_equal(self):
        """X17 of docs/OPEN-ITEMS.md: a Jyotish take stores none of the six dated readings. An export of the store read
        back into an empty store opens to the same dated readings as the store it came from, and to the values the old
        build stored: the engine's own values on the take's date, re-read from its lists on a later date (the current
        take), and its own date's values for an earlier take (birth data corrected, a second chart)."""
        import copy
        from jyotish.jyotish import profile_keys
        from jyotish.readings import DATED, jyotish_at
        from jyotish.tests.test_jyotish import CHARTS, run
        st = Store(self.path)
        try:
            for i, name in enumerate(("seattle", "sydney"), 1):
                args = CHARTS[name]
                at = "2026-12-0%dT10:00:00Z" % i
                st.append("P", "subject", {"observation": {"observation_id": "subject-birth-%d" % i, "observed_at": at,
                                                           "rater": "self", "source": "in_app", "instrument": "birth data"},
                                           "values": {"subject.birth.date": args[1][:10],
                                                      "subject.birth.lat": float(args[args.index("--lat") + 1]),
                                                      "subject.birth.lon": float(args[args.index("--lon") + 1])}})
                st.ingest(run(name), kind="jyotish", subject_id="P", observed_at=at,
                          birth_observation="subject-birth-%d" % i)
            snap = st.snapshot("P", "2026-12-10", strict=False)
        finally:
            st.close()
        jy = snap["modules"]["jyotish"]
        self.assertEqual(len(jy["history"]), 1)
        for take in (jy, jy["history"][0]):
            self.assertFalse(set(DATED) & set(take["values"]))
        back_store = Store(os.path.join(self.tmp, "back.sqlite"))
        try:
            back_store.ingest(copy.deepcopy(snap), kind="snapshot")
            back = back_store.snapshot("P", "2026-12-10", strict=False)
        finally:
            back_store.close()
        sys.path.insert(0, MODULES)
        try:
            from descent import as_of_view
        finally:
            sys.path.remove(MODULES)
        engine = {n: dict(profile_keys(run(n)), **(run(n).get("profile") or {})) for n in ("seattle", "sydney")}
        for d in ("2026-12-10", "2028-06-01", "2031-01-01"):
            want_now = engine["sydney"] if d == "2026-12-10" else jyotish_at(engine["sydney"], d)[0]
            for doc in (snap, back):
                b = as_of_view(doc, d)["blocks"]["jyotish"]
                self.assertEqual({k: b["values"].get(k) for k in DATED}, {k: want_now[k] for k in DATED}, d)
                earlier = b["history"][0]["values"]
                self.assertEqual({k: earlier.get(k) for k in DATED}, {k: engine["seattle"][k] for k in DATED}, d)

    def test_jyotish_take_stored_with_window_rows_still_exports(self):
        """Read-forward of the store: a Jyotish take ingested before the lists were keys kept them as window rows
        and its extra; the export joins them back into extra, and the gather lifts them to keys."""
        from uprofile import ingest as ing
        doc = fixture("jyotish_engine_synthetic.json")
        extra = {k: v for k, v in doc.items() if k not in ("profile", "positions", "lagna", "moon_sign",
                                                            "janma_nakshatra", "name")}
        rest, windows = ing.split_windows(extra)
        self.assertEqual(len(windows), 9 + 9 + 9 + 4 + 4)
        self.assertEqual(ing.join_windows(rest, windows)["mahadashas"], doc["mahadashas"])
        sys.path.insert(0, MODULES)
        try:
            from descent.legacy import lift
        finally:
            sys.path.remove(MODULES)
        v = lift("jyotish", dict(doc["profile"]), ing.join_windows(rest, windows))
        self.assertEqual(v["jyotish.periods.mahadasha"], doc["mahadashas"])
        self.assertEqual(v["jyotish.saturn.transits"], doc["saturn_transits"])

    def test_jyotish_positions_kept_as_values(self):
        """Points of the engine's positions table that its profile block lacks are kept as profile values."""
        doc = fixture("jyotish_engine_synthetic.json")
        doc["positions"]["Mars"] = {"lon": 226.514, "sign_pos": "Vrischika 16\u00b030'", "nakshatra": "Anuradha",
                                    "pada": 4, "retro": False}
        doc["profile"].pop("jyotish.positions.Moon")
        self.ingest(doc, subject="J", observed_at="2026-12-10T00:00:00Z")
        snap, report = export.export(self.conn, "J", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        vals = snap["modules"]["jyotish"]["values"]
        self.assertEqual(vals["jyotish.positions.Mars"], doc["positions"]["Mars"])
        self.assertEqual(vals["jyotish.positions.Moon"], doc["positions"]["Moon"])
        self.assertNotIn("positions", snap["modules"]["jyotish"]["extra"])

    def test_journal_stats_mapped_to_profile(self):
        self.ingest(fixture("journal_stats.json"), subject="W")
        snap, report = export.export(self.conn, "W", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        j = snap["modules"]["journal"]
        self.assertEqual(j["values"]["journal.words"], 28)
        # a stats document without its entries keeps the counts that are read; the counts nothing reads are not
        # kept (T11 of docs/OPEN-ITEMS.md: the entries are the journal's essence, `stats --journal --entries`)
        self.assertEqual(set(j["values"]), {"journal.entries_count", "journal.words", "journal.span_days"})
        self.assertNotIn("journal.by_year", j["values"])
        self.assertEqual(j["observation"]["observed_at"], "2026-01-05T12:00:00Z")
        with self.assertRaises(IngestError):
            self.ingest(fixture("journal_stats.json"), subject="W", writer="nobody")

    def test_journal_and_intake_takes_record_the_reading_version(self):
        """A journal or chat intake take records the version of intake/readings.py it was made under (TC3-18), as
        the exam runner's takes do, so a later version cannot move the readings worked out from it."""
        sys.path.insert(0, MODULES)
        try:
            from intake import readings as ir
        finally:
            sys.path.remove(MODULES)
        self.ingest(fixture("journal_stats.json"), subject="V")
        self.ingest(fixture("intake_manifest.json"), subject="V")
        snap, _ = export.export(self.conn, "V", "2026-12-10", strict=False, validate_output=False)
        for module in ("journal", "intake"):
            self.assertEqual(snap["modules"][module]["observation"].get("readings_version"), ir.VERSION, module)

    def test_consistency_check_output(self):
        doc = fixture("consistency_check.json")
        self.ingest(doc, subject="K")
        snap, report = export.export(self.conn, "K", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        c = snap["modules"]["consistency"]
        self.assertEqual(c["values"], doc["values"])
        self.assertEqual(c["extra"], doc["extra"])

    def test_intake_manifest(self):
        self.ingest(fixture("intake_manifest.json"), subject="I")
        # six values: intake.span_days is worked out from the first and last day when the vessel is opened
        # (group 1 of docs/design/essence.md's Build plan), not stored
        self.assertEqual(self.count("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id "
                                    "WHERE a.module = 'intake'"), 6)
        snap, report = export.export(self.conn, "I", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        if export.schema_allows(export.load_schema(), "intake", "intake.messages"):
            self.assertNotIn("intake.span_days", snap["modules"]["intake"]["values"])
            sys.path.insert(0, MODULES)
            try:
                from descent import as_of_view
                self.assertEqual(as_of_view(snap, "2026-12-10")["blocks"]["intake"]["values"]["intake.span_days"], 365)
            finally:
                sys.path.remove(MODULES)
        else:
            self.assertIn("intake", report["omitted_modules"])

    def test_module_not_in_schema_omitted_unless_loose(self):
        self.ingest({"observation": {"instrument": "resolver", "observed_at": "2026-12-01", "rater": "computed"},
                     "values": {"clarity.total": 0.5}}, subject="D")
        snap, report = export.export(self.conn, "D", "2026-12-10")
        self.assertNotIn("clarity", snap["modules"])
        self.assertIn("clarity", report["omitted_modules"])
        loose, _ = export.export(self.conn, "D", "2026-12-10", strict=False, validate_output=False)
        self.assertEqual(loose["modules"]["clarity"]["values"], {"clarity.total": 0.5})

    def test_responses_kept_apart_from_scores(self):
        self.ingest(fixture("responses.json"), "responses", "R")
        self.assertEqual(self.count("SELECT count(*) FROM observation WHERE role = 'responses'"), 2)
        self.assertEqual(self.count("SELECT count(*) FROM response"), 10 + 5 + 1)
        r = self.conn.execute("SELECT r.txt, r.answered_at FROM response r JOIN item i ON i.id = r.item_id "
                              "WHERE i.instrument = 'raadsr' AND i.code = '20.before_16'").fetchone()
        self.assertEqual(r[0], "Yes")
        snap, _ = export.export(self.conn, "R", "2026-12-10")
        self.assertEqual(snap["modules"], {})

    def test_scorer_item_maps_move_to_responses_and_back(self):
        doc = {"observation": {"observation_id": "q1", "instrument": "QCAE", "observed_at": "2026-12-01T10:00:00Z",
                               "confidence": 0.8, "retake_count": 0},
               "values": {"qcae.total": 94},
               "extra": {"responses": {str(i): (i % 4) + 1 for i in range(1, 32)}, "ptarousal_responses": {"1": 2},
                         "missing_items": []}}
        self.ingest(doc, subject="Q")
        self.assertEqual(self.count("SELECT count(*) FROM response"), 32)
        stored = json.loads(self.conn.execute("SELECT extra FROM observation").fetchone()[0])
        self.assertEqual(stored["responses"], {"$responses": "QCAE"})
        snap, _ = export.export(self.conn, "Q", "2026-12-10")
        self.assertEqual(snap["modules"]["qcae"]["extra"], doc["extra"])

    def test_aacs_answers_are_response_rows_not_a_second_copy(self):
        """The AACS answers are filed as response rows like the QCAE and SOI-R answers, so the store does not
        hold them twice (docs/VISION.md, fifteenth statement); the export puts them back."""
        doc = {"observation": {"observation_id": "a1", "instrument": "AACS", "observed_at": "2026-12-01T10:00:00Z",
                               "confidence": 1.0, "retake_count": 0},
               "values": {"aacs.continuum": 0.55},
               "extra": {"form": "self", "responses": {str(i): 5 + (i % 2) for i in range(1, 7)}, "missing_items": []}}
        self.ingest(doc, subject="A")
        self.assertEqual(self.count("SELECT count(*) FROM response"), 6)
        stored = json.loads(self.conn.execute("SELECT extra FROM observation").fetchone()[0])
        self.assertEqual(stored["responses"], {"$responses": "AACS"})
        snap, _ = export.export(self.conn, "A", "2026-12-10")
        self.assertEqual(snap["modules"]["aacs"]["extra"], doc["extra"])

    def test_key_outside_schema_moves_to_extra(self):
        self.ingest({"observation": {"instrument": "x", "observed_at": "2026-12-01", "confidence": 0.8, "retake_count": 0},
                     "values": {"pas.unlisted_probe": 0.4, "pas.normal_level": 15.1}}, subject="P")
        snap, report = export.export(self.conn, "P", "2026-12-10")
        self.assertEqual(report["schema_errors"], [])
        p = snap["modules"]["pas"]
        self.assertEqual(p["values"], {"pas.normal_level": 15.1})
        self.assertEqual(p["extra"]["values_outside_schema"], {"pas.unlisted_probe": 0.4})

    def test_namespace_mismatch_refused(self):
        with self.assertRaises(IngestError):
            self.ingest({"observation": {"observed_at": "2026-12-01"}, "values": {"qcae.total": 1}}, subject="X",
                        module="raadsr")

    def test_insights_namespace_never_exported(self):
        self.ingest({"observation": {"instrument": "insights", "observed_at": "2026-12-01", "rater": "computed"},
                     "values": {"insights.blocked": ["R1"]}}, subject="M")
        snap, report = export.export(self.conn, "M", "2026-12-10", strict=False)
        self.assertNotIn("insights", snap["modules"])


class Scorers(StoreCase):
    """The scorer modules built alongside this one, run on their own fixtures."""
    RUNS = [("pas", ["score", "pas/examples/case1_wais.json"]),
            ("qcae", ["score", "qcae/tests/fixtures/responses_example.json"]),
            ("soir", ["score", "soir/tests/fixtures/sample_9point.json"]),
            ("anima_animus", ["score", "anima_animus/tests/fixtures/straight_man.json"]),
            ("borderline", ["score", "--answers", "borderline/tests/fixtures/answers_full.json",
                            "--profile", "visualizer/samples/sample_full.json"])]

    def test_scorer_outputs_ingest_and_export_valid(self):
        ran = []
        for module, args in self.RUNS:
            if not os.path.exists(os.path.join(MODULES, module, "__main__.py")):
                continue
            r = subprocess.run([sys.executable, "-m", module] + args, cwd=MODULES, capture_output=True, text=True)
            if r.returncode != 0:
                continue  # a scorer still being built; its own tests report it
            doc = json.loads(r.stdout)
            self.ingest(doc, subject="S")
            ran.append(module)
        if os.path.exists(os.path.join(MODULES, "raadsr", "__main__.py")):
            answers = os.path.join(self.tmp, "raadsr.json")
            with open(answers, "w") as f:
                json.dump({"raadsr": {"_at": "2026-12-01T10:00:00Z", **{str(i): "only_now" for i in range(1, 81)}}}, f)
            r = subprocess.run([sys.executable, "-m", "raadsr", "score", answers], cwd=MODULES, capture_output=True, text=True)
            if r.returncode == 0:
                self.ingest(json.loads(r.stdout), subject="S", module="raadsr")
                ran.append("raadsr")
        if not ran:
            self.skipTest("no scorer module runs in this checkout")
        snap, report = export.export(self.conn, "S", "2030-01-01")
        self.assertEqual(report["schema_errors"], [])
        for m in ran:
            self.assertIn(m, snap["modules"])


class CommandLine(StoreCase):
    def test_ingest_export_and_insights_run(self):
        self.conn.close()
        self.cli("ingest", os.path.join(SAMPLES, "sample_full.json"))
        out = os.path.join(self.tmp, "snap.json")
        self.cli("export", "--subject", "A", "--as-of", "2026-12-10", "-o", out)
        snap = load(out)
        import jsonschema
        jsonschema.validate(snap, load(os.path.join(MODULES, "visualizer", "schema", "profile.schema.json")))
        r = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", out], cwd=MODULES,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(json.loads(r.stdout)["summary"]["fired"], 0)
        # the pinned export gives the same insights output as the sample itself
        out2 = os.path.join(self.tmp, "snap_pinned.json")
        names = ["--pre-ruling-names"] if uses_pre_ruling_names(sample("sample_full.json")) else []
        self.cli("export", "--snapshot", "snap-full-synthetic-2026-12-10", "-o", out2, *names)
        a = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", out2], cwd=MODULES,
                           capture_output=True, text=True).stdout
        b = subprocess.run([sys.executable, "-m", "insights", "run", "--profile",
                            os.path.join(SAMPLES, "sample_full.json")], cwd=MODULES, capture_output=True, text=True).stdout
        self.assertEqual(a, b)
        self.conn = adapter.connect(self.path)  # for tearDown

    def test_other_commands(self):
        self.conn.close()
        self.cli("ingest", "--kind", "jyotish", "--subject", "J", "--observed-at", "2026-12-10",
                 os.path.join(FIX, "jyotish_engine_synthetic.json"))
        self.assertIn("jyotish.lagna", self.cli("axes", "--module", "jyotish").stdout)
        self.assertIn("Meena", self.cli("series", "--subject", "J", "jyotish.lagna").stdout)
        self.assertIn("J:", self.cli("subjects").stdout)
        self.assertIn("CREATE TABLE value", self.cli("schema", "--dialect", "postgres").stdout)
        r = self.cli("ingest", os.path.join(FIX, "responses.json"), check=False)
        self.assertEqual(r.returncode, 1)  # not detected without --kind
        b = json.loads(self.cli("bench", os.path.join(SAMPLES, "sample_full.json"), "--subjects", "5").stdout)
        self.assertEqual(set(b["bytes"]), {"narrow", "eav", "json", "wide"})
        self.conn = adapter.connect(self.path)  # for tearDown


if __name__ == "__main__":
    unittest.main()
