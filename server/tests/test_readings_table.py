"""The readings table through the server (docs/modules/profile.md, "Queries across profiles: the readings table"): the server
refreshes one subject's rows after each write that can change a reading (a finish, a birth save, an About-you save, an
explanation); a refresh that fails never fails the request and marks the subject stale; and the app never reads the table.

The population test builds at least 30 generated people through the app (tests/popgen.py) and holds v_now to the opened view
and to the query command for every subject and every key, then rebuilds twice and drops and rebuilds.
Run from server/: python -m unittest tests.test_readings_table
UPROFILE_TEST_PG_ALL=1 (with UPROFILE_TEST_PG) runs every case on PostgreSQL."""
import copy
import json
import os
import re
import unittest
from unittest import mock

from tests import helpers as H
from tests import popgen
from tests import test_passage as TP
from tests.test_e2e import pick
from examrunner import pipeline as P
from examrunner.app import App

from uprofile import adapter, readings
from uprofile.tests import equality

AS_OF = "2026-12-15"


def _today():
    return mock.patch.object(readings, "today", return_value=AS_OF)


class Refresh(TP.SequenceCase):
    """One signed-in account; the clock is the test's."""

    def setUp(self):
        super().setUp()
        p = _today()
        p.start()
        self.addCleanup(p.stop)

    def subject(self):
        return self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    def conn(self):
        c = adapter.connect(self.app.cfg.profile_db_path)
        self.addCleanup(c.close)
        return c

    def meta(self, subject=None):
        c = self.conn()
        return c.execute("SELECT m.stale, m.stale_note, m.as_of, m.versions FROM w_meta m JOIN subject s ON s.id = m.subject_id "
                         "WHERE s.uid = ?", (subject or self.subject(),)).fetchone()

    def spy(self):
        calls = []
        real = P.ProfileStore.refresh_readings

        def wrap(store, subject):
            calls.append(subject)
            return real(store, subject)
        p = mock.patch.object(P.ProfileStore, "refresh_readings", wrap)
        p.start()
        self.addCleanup(p.stop)
        return calls

    def test_a_finish_refreshes_that_subject(self):
        # another subject, written without a refresh: a finish touches only the subject that finished
        from uprofile.tests.test_readings import qcae_essence
        self.app.store.append("other", "qcae", qcae_essence("q-other", "2026-12-01T10:00:00Z"))
        self.session(["qcae"], day=2, birth=False)
        me = self.subject()
        stale, note, as_of, versions = self.meta()
        self.assertEqual((stale, note, as_of), (0, None, AS_OF))
        self.assertIn("qcae=1", versions)
        c = self.conn()
        self.assertGreater(c.execute("SELECT count(*) FROM v_reading WHERE subject = ? AND axis = 'qcae.cognitive'", (me,)).fetchone()[0], 0)
        self.assertEqual(c.execute("SELECT count(*) FROM w_meta").fetchone()[0], 1)    # not the other subject
        self.assertEqual(c.execute("SELECT count(*) FROM v_now WHERE subject = 'other'").fetchone()[0], 0)
        self.assertEqual(equality.problems(c, [me], AS_OF, ["qcae.cognitive", "qcae.split"]), {})
        # a second finish replaces the rows: the retake is the current take, the first an earlier one
        self.session(["qcae"], answer=TP.last_pick, day=4, birth=False)
        rows = c.execute("SELECT is_current, count(*) FROM v_reading WHERE subject = ? AND axis = 'qcae.cognitive' GROUP BY is_current "
                         "ORDER BY 1", (me,)).fetchall()
        self.assertEqual([tuple(r) for r in rows], [(0, 1), (1, 1)])
        self.assertEqual(equality.problems(c, [me], AS_OF, ["qcae.cognitive"]), {})

    def test_a_birth_save_and_an_about_you_save_refresh(self):
        calls = self.spy()
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15,
                                                   "place": {"query": "Seattle"}})
        self.assertEqual(st, 200, b)
        me = self.subject()
        self.assertEqual(calls, [me])
        c = self.conn()
        self.assertGreater(c.execute("SELECT count(*) FROM v_reading WHERE subject = ? AND module = 'jyotish'", (me,)).fetchone()[0], 0)
        self.assertEqual(equality.problems(c, [me], AS_OF), {})
        st, d = self.call("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
        self.assertEqual(st, 200, d)
        self.assertEqual(calls, [me, me])
        self.assertEqual(c.execute("SELECT txt FROM v_now WHERE subject = ? AND axis = 'subject.gender_identity'", (me,)).fetchone()[0], "woman")
        self.assertEqual(equality.problems(c, [me], AS_OF), {})

    def test_a_refresh_that_fails_never_fails_the_request(self):
        with mock.patch.object(readings, "rows_for", side_effect=RuntimeError("readings down")):
            self.session(["qcae"], day=2, birth=False)     # run_battery asserts every request, the finish included, gave 200
            stale, note, _as_of, _v = self.meta()
        self.assertEqual(stale, 1)
        self.assertIn("readings down", note)
        # the profile, the insights and the export are the same with the table stale: the app never reads it
        for path in ("/api/me/profile", "/api/me/insights", "/api/me/export", "/api/me/writeup"):
            self.assertEqual(self.call("GET", path)[0], 200, path)
        c = self.conn()
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [self.subject()])
        # the next write that works clears it
        self.session(["aacs"], day=3, birth=False)
        self.assertEqual(self.meta()[0], 0)

    def test_a_refresh_and_its_stale_mark_that_both_fail_still_leave_the_request_whole(self):
        with mock.patch.object(readings, "rows_for", side_effect=RuntimeError("readings down")), \
                mock.patch.object(readings, "mark_stale", side_effect=RuntimeError("still down")):
            self.session(["qcae"], day=2, birth=False)
        self.assertEqual(self.call("GET", "/api/me/profile")[0], 200)
        self.assertIsNone(self.meta())                       # nothing marked; a rebuild of everyone finds it by its absence
        self.assertEqual(readings.subjects_to_rebuild(self.conn(), stale_only=True), [self.subject()])

    def test_a_finish_that_fails_after_the_takes_were_stored_still_refreshes(self):
        self.at(2)
        calls = self.spy()
        real = self.app.pipeline.run

        def stores_then_fails(*a, **k):
            real(*a, **k)
            raise RuntimeError("down after the takes were stored")
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["qcae"]})
        self.assertEqual(st, 201, xs)
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid,
                                {"exam": q["exam"], "item": q["item"], "answer": pick(q, n)})
            self.assertEqual(st, 200, nxt)
            n += 1
        with mock.patch.object(self.app.pipeline, "run", stores_then_fails):
            try:
                self.call("POST", "/api/exam-sessions/%s/finish" % sid)
            except RuntimeError:
                pass
        me = self.subject()
        self.assertEqual(calls, [me])
        self.assertEqual(self.meta()[0], 0)
        self.assertGreater(self.conn().execute("SELECT count(*) FROM v_reading WHERE subject = ? AND axis = 'qcae.cognitive'",
                                               (me,)).fetchone()[0], 0)

    def test_an_unopenable_store_does_not_fail_the_request(self):
        with mock.patch.object(P.ProfileStore, "open", side_effect=RuntimeError("store down")):
            self.assertFalse(self.app.store.refresh_readings(self.subject()))     # no exception reaches the request

    def test_the_app_never_reads_the_readings_table(self):
        statements = []
        real_pg = adapter.PGCursor.execute
        real_connect = adapter.connect_sqlite

        def traced(path, *a, **kw):
            conn = real_connect(path, *a, **kw)
            conn.set_trace_callback(statements.append)
            return conn

        def pg_traced(cur, sql, params=()):
            statements.append(sql)
            return real_pg(cur, sql, params)
        with mock.patch.object(adapter, "connect_sqlite", traced), mock.patch.object(adapter.PGCursor, "execute", pg_traced):
            self.session(["qcae", "aacs"], day=2, birth=True)
            for path in ("/api/me", "/api/me/birth", "/api/me/profile", "/api/me/insights", "/api/me/writeup", "/api/me/export",
                         "/api/me/scene", "/api/exam-sessions", "/api/exams"):
                self.assertEqual(self.call("GET", path)[0], 200, path)
        self.assertGreater(len(statements), 50)
        touching = [s for s in statements if readings.uses_readings_table(s)]
        writes = [s for s in touching if s.lstrip().upper().startswith(("DELETE", "INSERT"))]
        self.assertTrue(writes)                                       # the refresh wrote it ...
        self.assertEqual([s for s in touching if s not in writes], [])  # ... and nothing selected from it, or from a view of it

    def test_no_server_or_module_output_path_names_the_table(self):
        """Where the readings table is named in code: the readings module, the command line, the bundle, the migration and the
        tests. Anywhere else (the server, the modules the outputs are made by) would be a read of it."""
        root = H.REPO
        allowed = {os.path.join("modules", "profile", "uprofile", f) for f in ("readings.py", "cli.py", "bundle.py")}
        pattern = re.compile(r"\b(w_value|w_take|w_meta|v_reading|v_now)\b")
        found = []
        for base in ("server/examrunner", "modules"):
            for dirpath, dirs, files in os.walk(os.path.join(root, base)):
                dirs[:] = [d for d in dirs if d not in ("tests", "__pycache__", "node_modules", "migrations", "samples")]
                for f in files:
                    if not f.endswith((".py", ".js", ".cjs", ".mjs")):
                        continue
                    rel = os.path.relpath(os.path.join(dirpath, f), root)
                    if rel in allowed:
                        continue
                    with open(os.path.join(dirpath, f), encoding="utf-8", errors="replace") as fh:
                        if pattern.search(fh.read()):
                            found.append(rel)
        # the registry and sync code names none of them either
        self.assertEqual(found, [])


class Explanation(TP.AppCase):
    session = TP.DaatSessionRecords.session

    def setUp(self):
        super().setUp()
        p = _today()
        p.start()
        self.addCleanup(p.stop)

    def test_an_explanation_refreshes_the_subject(self):
        sid, fin = self.session(["qcae", "raadsr"])
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        calls = []
        real = P.ProfileStore.refresh_readings
        with mock.patch.object(P.ProfileStore, "refresh_readings", lambda st, sub: calls.append(sub) or real(st, sub)):
            f = fin["follow_ups"][0]
            st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": "It changed."})
        self.assertEqual(st, 200, out)
        self.assertEqual(calls, [subject])
        c = adapter.connect(self.app.cfg.profile_db_path)
        try:
            self.assertEqual(equality.problems(c, [subject], AS_OF), {})
        finally:
            c.close()


class PasKinds(TP.SequenceCase):
    """PAS is a finished group (descent.passage.DROP_REMOVED) and a new take stores none of its 21 readings (group 5b, X22 (ii));
    the 12 the registry marks `kept_stored` are stored as key observations by a session that gives the supplements and no PAS
    take. People with every kind of PAS take, driven through the app: PASQ, PASQB, Wechsler, supplements only, an old take
    followed by a new session, and a session the replay does not reproduce. v_now must equal the opened view: the removed PAS
    keys are absent, and each of the 21 readings appears once as worked out, with the value the opened view shows
    (docs/modules/profile.md 3.10)."""

    KINDS = ("pasq", "pasqb", "wechsler", "supplements", "folded", "supplements_then_take", "old_then_new", "not_reproduced",
             "everything")

    def setUp(self):
        super().setUp()
        p = _today()
        p.start()
        self.addCleanup(p.stop)
        self.people = {}

    def person(self, name):
        st, out = self.call("POST", "/api/auth/dev", {"subject": name})
        self.assertEqual(st, 200, out)
        self.token = out["token"]
        self.people[name] = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    def build(self):
        supplements = lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith(("pasqbs.", "pasqc."))
        self.person("pasq")
        self.session(["pasq"], day=2)
        self.person("pasqb")
        self.session(["pasq", "pasqb"], day=2)
        self.person("wechsler")
        self.session(["pas_wechsler"], day=2)
        self.person("supplements")
        self.session(["borderline_pas"], day=2, skip=supplements)
        self.person("folded")  # the supplements given in the session of a PAS take: folded into the take, no key observation stored
        self.session(["pasq", "pasqb", "borderline_pas"], day=2)
        self.person("supplements_then_take")  # key observations stored by the supplements alone, then a Wechsler take that covers them
        self.session(["borderline_pas"], day=2, skip=supplements)
        self.session(["pas_wechsler"], day=4)
        self.person("old_then_new")  # an old take (stored as before step 0b: no answers), then new sessions
        with mock.patch.object(TP.passage, "DROP_REMOVED", passage_without_pas()):  # PAS not yet a finished group: it stores all
            self.session(["pasq", "pas_wechsler"], day=2)
        with self.app.store.open() as st:
            subject = self.people["old_then_new"]
            for (oid,) in st.conn.execute("SELECT o.id FROM observation o JOIN subject s ON s.id = o.subject_id "
                                          "WHERE o.module = 'pas' AND s.uid = ?", (subject,)).fetchall():
                st.conn.execute("DELETE FROM response WHERE observation_id = ?", (oid,))
                TP.drop_readings_version(st.conn, oid)
            st.conn.commit()
        self.session(["pasqb"], day=4)
        self.session(["borderline_pas"], day=6, skip=supplements)
        self.person("not_reproduced")
        with mock.patch.object(TP.passage, "session_exact", return_value=False):
            self.session(["pas_wechsler"], day=2)
        self.person("everything")
        self.session(["pas_wechsler"], day=2)
        self.session(["pasq", "pasqb"], day=4)
        self.session(["borderline_pas"], day=6)
        self.session(["pasq"], answer=lambda q, n: TP.pick(q, n + 1), day=8)
        self.session(["borderline_pas"], answer=lambda q, n: TP.pick(q, n + 1), day=10, skip=supplements)

    def conn(self):
        c = adapter.connect(self.app.cfg.profile_db_path)
        self.addCleanup(c.close)
        return c

    def test_v_now_equals_the_opened_view_for_every_kind_of_pas_take(self):
        H.once(self, "pas-kinds", self.build)
        c = self.conn()
        from uprofile import registry as R
        held = R.held()
        every = sorted(r["key"] for r in R.passages() if r.get("home") == "pas" and not r.get("polar"))  # the 21 (PolarKinds: the shares)
        kept = sorted(r["key"] for r in R.passages() if r.get("kept_stored"))
        removed = sorted(k for k, h in held.items() if h == "removed" and k.startswith("pas."))
        self.assertEqual((len(every), len(kept)), (21, 12))
        self.assertTrue(removed)
        subjects = sorted(self.people.values())
        keys = equality.population_keys(c, 12) + every
        self.assertEqual(equality.problems(c, subjects, AS_OF, keys), {})
        marks = ",".join("'%s'" % k for k in removed)
        self.assertEqual(c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        self.assertEqual(c.execute("SELECT count(*) FROM v_reading WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        self.assertEqual(equality.opened_cells(c, subjects, AS_OF).keys() & {(s, k) for s in subjects for k in removed}, set())
        # the two Wechsler readings: worked out, once each, for the people whose current PAS take is a Wechsler take (a later
        # PASQ take is current as a whole, so for the others they are rows of an earlier take: v_reading, is_current 0), and
        # stored on no take
        for k in ("pas.digit_symbol", "pas.normal_level"):
            rows = c.execute("SELECT subject, held FROM v_now WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(sorted(r[0] for r in rows),
                             sorted(self.people[n] for n in ("wechsler", "supplements_then_take", "not_reproduced")), k)
            self.assertEqual({r[1] for r in rows}, {"worked out"}, k)
            every_row = c.execute("SELECT subject, is_current, held FROM v_reading WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(sorted({r[0] for r in every_row}),
                             sorted(self.people[n] for n in ("wechsler", "supplements_then_take", "old_then_new", "not_reproduced",
                                                             "everything")), k)
            self.assertEqual({(r[0], r[1]) for r in every_row if r[1] == 0}, {(self.people[n], 0) for n in ("old_then_new", "everything")}, k)
            self.assertEqual({r[2] for r in every_row}, {"worked out"}, k)
        # each of the other 19 readings: once for each subject that shows it, as the opened view shows it, labelled 'worked out'
        opened = equality.opened_cells(c, subjects, AS_OF)
        seen = set()
        for k in every:
            rows = c.execute("SELECT subject, held FROM v_now WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(len({r[0] for r in rows}), len(rows), k)
            self.assertEqual({r[1] for r in rows}, {"worked out"} if rows else set(), k)
            self.assertEqual(sorted(r[0] for r in rows), sorted(s for s in subjects if (s, k) in opened), k)
            if rows:
                seen.add(k)
        self.assertGreaterEqual(len(seen), 17, sorted(set(every) - seen))
        # what is stored: no new take stores one of the 21 (a session the replay did not reproduce is stored as the scorer made it,
        # so nothing is lost; the old take, made while PAS was not yet a finished group, holds them all and reads as before).
        # The 12 kept readings are also stored, as key observations, by the sessions that gave the supplements and no PAS take
        def holders(names):
            return {r[0] for r in c.execute(
                "SELECT DISTINCT s.uid FROM value v JOIN axis a ON a.id = v.axis_id JOIN observation o ON o.id = v.observation_id "
                "JOIN subject s ON s.id = o.subject_id WHERE a.key IN (%s)" % ",".join("'%s'" % k for k in names))}
        held_by = lambda names, role: {r[0] for r in c.execute(
            "SELECT DISTINCT s.uid FROM value v JOIN axis a ON a.id = v.axis_id JOIN observation o ON o.id = v.observation_id "
            "JOIN subject s ON s.id = o.subject_id WHERE o.role = ? AND a.key IN (%s)" % ",".join("'%s'" % k for k in names), (role,))}
        old_or_unreproduced = {self.people["old_then_new"], self.people["not_reproduced"]}
        self.assertEqual(held_by(every, "take"), old_or_unreproduced)
        self.assertEqual(holders(("pas.digit_symbol", "pas.normal_level")), old_or_unreproduced)
        self.assertEqual(held_by(kept, "key") - old_or_unreproduced,
                         {self.people[n] for n in ("supplements", "supplements_then_take", "old_then_new", "everything")}
                         - old_or_unreproduced)
        self.assertEqual(held_by([k for k in every if k not in kept], "key"), old_or_unreproduced - {self.people["not_reproduced"]})
        self.assertEqual(holders(removed), {self.people["old_then_new"]})
        self.seen_kept = seen

    def test_a_store_built_before_group_5_is_brought_in_line_by_rebuild_stale(self):
        """Takes stored as before group 5 (PAS not yet in DROP_REMOVED: every removed key and the two Wechsler readings stored),
        their readings built under that registry. The registry change marks every subject stale, `rebuild-readings --stale` makes
        the rows again, and v_now then equals the opened view with the removed PAS keys gone."""
        before = passage_without_pas()
        with mock.patch.object(TP.passage, "DROP_REMOVED", before):
            H.once(self, "pas-kinds-before-group-5", self.build)
            c = self.conn()
            subjects = sorted(self.people.values())
            from uprofile import registry as R
            R.sync(c)                             # the registry as the earlier code synced it (a store opened by that code)
            self.assertEqual(readings.rebuild(c, as_of=AS_OF)["failed"], {})
            self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
            removed = sorted(k for k, h in R.held().items() if h == "removed" and k.startswith("pas."))
            marks = ",".join("'%s'" % k for k in removed)
            shown_before = c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0]
        self.assertGreater(shown_before, 0)       # the old store shows the removed keys it stored
        c2 = self.conn()                          # opened by the code after group 5: the registry digest has changed
        R.sync(c2)                                # what every open of the store does
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), subjects)
        self.assertGreater(c2.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)  # not yet in line
        out = readings.rebuild(c2, stale_only=True, as_of=AS_OF)
        self.assertEqual((out["failed"], out["subjects"]), ({}, len(subjects)))
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), [])
        self.assertEqual(c2.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        self.assertEqual(equality.problems(c2, subjects, AS_OF, ["pas.digit_symbol", "pas.normal_level"]), {})


    def test_a_store_built_before_group_5b_is_brought_in_line_by_rebuild_stale(self):
        """Takes stored as group 5 stored them (the 19 readings kept on the take, as key observations where a part gave key
        metadata), their readings built under the registry that marked those 19 rows kept_stored. The registry change marks every
        subject stale, `rebuild-readings --stale` makes the rows again, and v_now equals the opened view for every reading, with
        the earlier takes' stored cells left as they were (nothing stored is rewritten)."""
        from uprofile import registry as R
        old = copy.deepcopy(R.load_data())
        group5 = {"pas.digit_symbol", "pas.normal_level"}
        for r in old["passages"]:
            if r.get("home") == "pas" and r["key"] not in group5:
                r["kept_stored"] = "a PASQ part or a supplement stores this reading as a key observation (group 5, until group 5b)"
        stores_as_group_5 = lambda module, key: module == "pas" and key in group5   # worked_out_key as it was: the other 19 stay stored
        with mock.patch.object(TP.passage, "worked_out_key", stores_as_group_5):
            H.once(self, "pas-kinds-group-5", self.build)
            c = self.conn()
            subjects = sorted(self.people.values())
            R.sync(c, data=old)                   # the registry as group 5 synced it
            self.assertEqual(readings.rebuild(c, as_of=AS_OF)["failed"], {})
            self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
            every = sorted(r["key"] for r in R.passages() if r.get("home") == "pas" and not r.get("polar"))  # the 21 (PolarKinds: the shares)
            self.assertEqual(equality.problems(c, subjects, AS_OF, every), {})
            stored = c.execute("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id WHERE a.key LIKE 'pas.%'").fetchone()[0]
            self.assertGreater(c.execute("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id JOIN observation o "
                                         "ON o.id = v.observation_id WHERE o.role = 'take' AND a.key = 'pas.ei.primitive'").fetchone()[0], 2)
        c2 = self.conn()                          # opened by the code after group 5b: the registry digest has changed
        R.sync(c2)
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), subjects)
        out = readings.rebuild(c2, stale_only=True, as_of=AS_OF)
        self.assertEqual((out["failed"], out["subjects"]), ({}, len(subjects)))
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), [])
        self.assertEqual(equality.problems(c2, subjects, AS_OF, every), {})
        self.assertEqual(c2.execute("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id WHERE a.key LIKE 'pas.%'").fetchone()[0], stored)


class BorderlineKinds(TP.SequenceCase):
    """Borderline is a finished group (descent.passage.DROP_REMOVED, group 6): a new take stores its answers, the feed switches and
    the coordinate, and none of the 55 readings its answers give back or the 31 removed keys. People with Borderline takes of
    every kind, driven through the app: a new take, one with the PAI-BOR, a take with every feed module taken, one whose feeds are
    partly missing, one with no feed at all and answers skipped, a take that carried its draft answers over from an earlier take,
    and an old take (stored before group 6, readings and all) followed by new sessions. v_now must equal the opened view; no
    removed Borderline key is in v_now or v_reading; each worked-out reading appears once (docs/modules/profile.md 3.10)."""

    KINDS = ("new", "with_paibor", "everything", "feeds_partial", "no_feeds", "carried", "old_then_new")

    def setUp(self):
        super().setUp()
        p = _today()
        p.start()
        self.addCleanup(p.stop)
        self.people = {}

    def person(self, name):
        st, out = self.call("POST", "/api/auth/dev", {"subject": name})
        self.assertEqual(st, 200, out)
        self.token = out["token"]
        self.people[name] = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    def build(self):
        dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.")
        self.person("new")
        self.session(["borderline_pas"], day=2)
        self.person("with_paibor")
        self.session(["borderline_pas", "paibor"], day=2)
        self.person("everything")
        self.session(TP.ALL + ["paibor"], day=2, birth=True)
        self.person("feeds_partial")
        self.session(["qcae", "borderline_pas"], day=2)
        self.person("no_feeds")
        self.session(["borderline_pas"], day=2, skip=lambda q, n: n % 5 == 2)
        self.person("carried")
        self.session(["borderline_pas", "paibor"], day=2)
        self.session(["borderline_pas"], answer=lambda q, n: TP.pick(q, n + 1), skip=dcs, day=4)
        self.person("old_then_new")  # a take stored before group 6 (every reading stored), then sessions under the new rule
        with mock.patch.object(TP.passage, "DROP_REMOVED", without_borderline()):
            self.session(["borderline_pas", "paibor"], day=2)
        self.session(["borderline_pas"], answer=lambda q, n: TP.pick(q, n + 1), skip=dcs, day=4)
        self.session(["qcae"], day=6)   # a take of a feed module re-scores Borderline, whose answers are carried over

    def conn(self):
        c = adapter.connect(self.app.cfg.profile_db_path)
        self.addCleanup(c.close)
        return c

    @staticmethod
    def keys():
        from uprofile import registry as R
        held = R.held()
        polar = {r["key"] for r in R.passages() if r.get("polar")}  # Borderline's shares of the polar lines: PolarKinds holds them
        mine = lambda h: sorted(k for k, v in held.items() if v == h and k.startswith("borderline.") and k not in polar)
        return mine("passage"), mine("removed")

    def test_v_now_equals_the_opened_view_for_every_kind_of_borderline_take(self):
        H.once(self, "borderline-kinds", self.build)
        c = self.conn()
        worked, removed = self.keys()
        self.assertEqual((len(worked), len(removed)), (55, 31))
        subjects = sorted(self.people.values())
        keys = equality.population_keys(c, 12) + worked
        self.assertEqual(equality.problems(c, subjects, AS_OF, keys), {})
        marks = ",".join("'%s'" % k for k in removed)
        self.assertEqual(c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        self.assertEqual(c.execute("SELECT count(*) FROM v_reading WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        opened = equality.opened_cells(c, subjects, AS_OF)
        self.assertEqual(opened.keys() & {(s, k) for s in subjects for k in removed}, set())
        # each worked-out reading appears once for each subject that shows it, with the value the opened view shows
        seen = set()
        for k in worked:
            rows = c.execute("SELECT subject, held FROM v_now WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(len({r[0] for r in rows}), len(rows), k)
            self.assertEqual({r[1] for r in rows}, {"worked out"} if rows else set(), k)
            self.assertEqual(sorted(r[0] for r in rows), sorted(s for s in subjects if (s, k) in opened), k)
            if rows:
                seen.add(k)
        self.assertEqual(len(seen), 44, sorted(set(worked) - seen))  # the 11 slots with no producer are never shown
        # the coordinate and the nine feed switches are stored (made where the spheres meet, Q4): held 'stored', once each
        from uprofile import registry as R
        stored_keys = sorted(k for k, v in R.held().items() if v == "stored" and k.startswith("borderline."))
        self.assertEqual(len(stored_keys), 10, stored_keys)  # the coordinate and the nine feed switches
        for k in stored_keys:
            rows = c.execute("SELECT subject, held FROM v_now WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(sorted(r[0] for r in rows), subjects, k)
            self.assertEqual({r[1] for r in rows}, {"stored"}, k)
        # a take stored now holds none of the 55 and none of the 31 (X22 (i): no record of a removed key either); the old take
        # (made while Borderline was not yet a finished group) holds them and is read as before
        names = ",".join("'%s'" % k for k in worked + removed)
        holders = {r[0] for r in c.execute(
            "SELECT DISTINCT s.uid FROM value v JOIN axis a ON a.id = v.axis_id JOIN observation o ON o.id = v.observation_id "
            "JOIN subject s ON s.id = o.subject_id WHERE a.key IN (%s)" % names)}
        self.assertEqual(holders, {self.people["old_then_new"]})
        # the old take's readings and the takes made after it: each person's current Borderline take is the newest one
        takes = {n: self.app.store.records(self.people[n], "borderline", "take") for n in self.people}
        self.assertEqual({n: len(t) for n, t in takes.items()},
                         {"new": 1, "with_paibor": 1, "everything": 1, "feeds_partial": 1, "no_feeds": 1, "carried": 2,
                          "old_then_new": 3})
        for n, t in takes.items():
            stored = {k for k in t[-1]["values"] if k in set(worked + removed)}
            self.assertEqual(stored, set(), n)  # the newest take of every person, the old one's successors included
        # no refresh failed: rows_for raises when a shown value has no observation to attach to, and marks the subject stale
        self.assertEqual(c.execute("SELECT count(*) FROM w_meta WHERE stale <> 0").fetchone()[0], 0)
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])

    def test_a_store_built_before_group_6_is_brought_in_line_by_rebuild_stale(self):
        """Takes stored as before group 6 (Borderline not yet in DROP_REMOVED: every removed key and every reading stored), their
        readings built under that registry. The registry change marks every subject stale, `rebuild-readings --stale` makes the
        rows again, and v_now then equals the opened view with the removed Borderline keys gone."""
        with mock.patch.object(TP.passage, "DROP_REMOVED", without_borderline()):
            H.once(self, "borderline-kinds-before-group-6", self.build)
            c = self.conn()
            subjects = sorted(self.people.values())
            from uprofile import registry as R
            R.sync(c)                             # the registry as the earlier code synced it (a store opened by that code)
            self.assertEqual(readings.rebuild(c, as_of=AS_OF)["failed"], {})
            self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
            _worked, removed = self.keys()
            marks = ",".join("'%s'" % k for k in removed)
            shown_before = c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0]
        self.assertGreater(shown_before, 0)       # the old store shows the removed keys it stored
        c2 = self.conn()                          # opened by the code after group 6: the registry digest has changed
        R.sync(c2)                                # what every open of the store does
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), subjects)
        self.assertGreater(c2.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)  # not yet in line
        out = readings.rebuild(c2, stale_only=True, as_of=AS_OF)
        self.assertEqual((out["failed"], out["subjects"]), ({}, len(subjects)))
        self.assertEqual(readings.subjects_to_rebuild(c2, stale_only=True), [])
        self.assertEqual(c2.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % marks).fetchone()[0], 0)
        self.assertEqual(equality.problems(c2, subjects, AS_OF, ["borderline.dsm.1", "borderline.features.1"]), {})


class PolarKinds(TP.SequenceCase):
    """The polar readings of group 7 (X4, T1): the 6 one-sphere lines and the 40 shares, worked out by each home module when its
    vessel is opened and stored by no take. People of every kind, driven through the app: every exam, one sphere alone (PAS,
    QCAE, RAADS-R, SOI-R, Anima / Animus with the AACS), a retake, supplements given alone (no PAS take, so no PAS share), and an
    earlier store built before the polar keys. v_now must equal the opened view; each polar key appears once per subject that shows
    it, as worked out, with a take of its home to attach to; the lines equal score.py on the answers the home modules hold and the
    shares of each line, added, give score.py's position (docs/modules/profile.md 3.10)."""

    def setUp(self):
        super().setUp()
        p = _today()
        p.start()
        self.addCleanup(p.stop)
        self.people = {}

    def person(self, name):
        st, out = self.call("POST", "/api/auth/dev", {"subject": name})
        self.assertEqual(st, 200, out)
        self.token = out["token"]
        self.people[name] = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    def build(self):
        supplements = lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith(("pasqbs.", "pasqc."))
        self.person("everything")
        self.session(TP.ALL + ["paibor"], day=2, birth=True)
        self.person("pas_only")
        self.session(["pasq", "pasqb"], day=2)
        self.person("qcae_only")
        self.session(["qcae"], day=2)
        self.person("raadsr_only")
        self.session(["raadsr"], day=2)
        self.person("soir_only")
        self.session(["soir"], day=2)
        self.person("yesod_only")
        self.session(["anima_animus", "type_modes", "aacs"], day=2)
        self.person("retake")
        self.session(["qcae", "raadsr"], day=2)
        self.session(["qcae", "raadsr"], answer=lambda q, n: TP.pick(q, n + 1), day=4)
        self.person("supplements_alone")  # key observations only: no PAS take, so no PAS share
        self.session(["borderline_pas"], day=2, skip=supplements)

    def conn(self):
        c = adapter.connect(self.app.cfg.profile_db_path)
        self.addCleanup(c.close)
        return c

    @staticmethod
    def polar():
        from uprofile import registry as R
        rows = [r for r in R.passages() if r.get("polar")]
        return sorted(r["key"] for r in rows), rows

    def test_v_now_equals_the_opened_view_for_every_kind_of_person(self):
        H.once(self, "polar-kinds", self.build, shared=True)
        c = self.conn()
        keys, rows = self.polar()
        self.assertEqual((len(keys), sum(r["polar"]["as"] == "line" for r in rows), sum(r["polar"]["as"] == "share" for r in rows)),
                         (46, 6, 40))
        subjects = sorted(self.people.values())
        self.assertEqual(equality.problems(c, subjects, AS_OF, equality.population_keys(c, 12) + keys), {})
        opened = equality.opened_cells(c, subjects, AS_OF)
        seen = set()
        for k in keys:
            got = c.execute("SELECT subject, held FROM v_now WHERE axis = ?", (k,)).fetchall()
            self.assertEqual(len({r[0] for r in got}), len(got), k)
            self.assertEqual({r[1] for r in got}, {"worked out"} if got else set(), k)
            self.assertEqual(sorted(r[0] for r in got), sorted(s for s in subjects if (s, k) in opened), k)
            if got:
                seen.add(k)
        self.assertEqual(seen, set(keys))  # every one of the 46 is shown for someone
        # stored by no take and no key observation, for any person
        names = ",".join("'%s'" % k for k in keys)
        self.assertEqual(c.execute("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id WHERE a.key IN (%s)" % names).fetchone()[0], 0)
        # a share or line whose home has no take is absent: nobody who took no PAS exam has a PAS share
        who = lambda prefix: {s for s, k in opened if k.startswith(prefix)}
        # supplements given alone store no PAS take, but their answers count once on their lines, so they have a PAS share too (X27)
        self.assertEqual(who("pas.polar_share."), {self.people[n] for n in ("everything", "pas_only", "supplements_alone")})
        self.assertEqual(who("qcae.polar_share."), {self.people[n] for n in ("everything", "qcae_only", "retake")})
        self.assertEqual(who("soir.polar."), {self.people[n] for n in ("everything", "soir_only")})
        self.assertEqual(who("raadsr.polar."), {self.people[n] for n in ("everything", "raadsr_only", "retake")})
        self.assertEqual(who("anima_animus.polar"), {self.people[n] for n in ("everything", "yesod_only")})
        self.assertEqual(c.execute("SELECT count(*) FROM w_meta WHERE stale <> 0").fetchone()[0], 0)
        # the pooled positions (group 8): cells of v_now held `pooled`, no take behind them, stored nowhere; they are the gather's
        # (all gates open: the opened view has no gates), and a person has one for each line some sphere of theirs sent a share of
        from descent import descend
        pooled = c.execute("SELECT subject, axis, observation, json FROM v_now WHERE held = 'pooled'").fetchall()
        self.assertEqual({r[2] for r in pooled}, {None})
        self.assertEqual(who("polar."), {s for n, s in self.people.items() if n != "soir_only"})
        self.assertEqual(sum(r[0] == self.people["everything"] for r in pooled), 15)
        g = descend(self.app.store.snapshot(self.people["everything"], AS_OF, strict=False), as_of=AS_OF)
        for sub, axis, _, js in pooled:
            if sub == self.people["everything"]:
                self.assertEqual(json.loads(js), g.get(axis), axis)
        self.assertEqual(c.execute("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id WHERE a.key LIKE 'polar.%'").fetchone()[0], 0)

    def test_the_lines_equal_score_and_the_shares_added_give_its_position(self):
        """Each person's opened view against modules/polar score.py on the answers the home modules hold: each module's current take
        (PAS: every take and supplement set its replay reads)."""
        H.once(self, "polar-kinds", self.build, shared=True)
        checked = {"lines": 0, "pooled": 0}
        for name, subject in self.people.items():
            for k, n in self.polar_proof(subject, AS_OF).items():
                checked[k] += n
        self.assertGreater(checked["lines"], 5)
        self.assertGreater(checked["pooled"], 30)

    def test_a_store_built_before_the_polar_keys_is_brought_in_line_by_rebuild_stale(self):
        """The readings table of an earlier store (built before group 7) holds no polar row. The registry change marks every subject
        stale; `rebuild-readings --stale` makes the rows again and v_now then equals the opened view."""
        from uprofile import registry as R
        H.once(self, "polar-kinds", self.build, shared=True)
        c = self.conn()
        keys, _ = self.polar()
        subjects = sorted(self.people.values())
        names = ",".join("'%s'" % k for k in keys)
        ids = "SELECT id FROM axis WHERE key IN (%s)" % names
        old = copy.deepcopy(R.load_data())      # the registry as group 6 left it: none of the 46 keys, and no passages row for them
        old["axes"] = [a for a in old["axes"] if a["key"] not in set(keys)]
        old["passages"] = [r for r in old["passages"] if r["key"] not in set(keys)]
        R.sync(c, data=old)                     # the store opened by the earlier code: its registry digest is the old one
        c.execute("DELETE FROM w_value WHERE axis_id IN (%s)" % ids)           # the table as the earlier code built it
        c.execute("UPDATE w_meta SET versions = ?", (readings.versions_text(c),))   # built under that registry, so nothing is due yet
        c.commit()
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
        self.assertEqual(c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % names).fetchone()[0], 0)
        R.sync(c)                               # opened by the code of group 7: the registry digest has changed
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), subjects)
        out = readings.rebuild(c, stale_only=True, as_of=AS_OF)
        self.assertEqual((out["failed"], out["subjects"]), ({}, len(subjects)))
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
        self.assertGreater(c.execute("SELECT count(*) FROM v_now WHERE axis IN (%s)" % names).fetchone()[0], 20)
        self.assertEqual(equality.problems(c, subjects, AS_OF, keys), {})

    def test_a_store_built_before_the_pooled_positions_is_brought_in_line_by_rebuild_stale(self):
        """The readings table of an earlier store (built under the registry of group 7) has no pooled row and no w_pooled rows. The
        registry change marks every subject stale; `rebuild-readings --stale` makes the rows again and v_now equals the opened view."""
        from uprofile import registry as R
        H.once(self, "polar-kinds", self.build, shared=True)
        c = self.conn()
        subjects = sorted(self.people.values())
        old = copy.deepcopy(R.load_data())      # the registry as group 7 left it: none of the 15 pooled keys
        gone = {a["key"] for a in old["axes"] if a.get("held") == "pooled"}
        self.assertEqual(len(gone), 15)
        old["axes"] = [a for a in old["axes"] if a["key"] not in gone]
        old["pooled"] = []
        R.sync(c, data=old)
        c.execute("DELETE FROM w_pooled")
        c.execute("UPDATE w_meta SET versions = ?", (readings.versions_text(c),))
        c.commit()
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), [])
        self.assertEqual(c.execute("SELECT count(*) FROM v_now WHERE held = 'pooled'").fetchone()[0], 0)
        R.sync(c)
        self.assertEqual(readings.subjects_to_rebuild(c, stale_only=True), subjects)
        out = readings.rebuild(c, stale_only=True, as_of=AS_OF)
        self.assertEqual((out["failed"], out["subjects"]), ({}, len(subjects)))
        self.assertGreater(c.execute("SELECT count(*) FROM v_now WHERE held = 'pooled'").fetchone()[0], 20)
        self.assertEqual(equality.problems(c, subjects, AS_OF), {})


def without_borderline():
    return frozenset(TP.passage.DROP_REMOVED) - {"borderline"}


def passage_without_pas():
    return frozenset(TP.passage.DROP_REMOVED) - {"pas"}


class Population(unittest.TestCase):
    """At least 30 generated people (modules/polar/synth.py, seed 786), answered and finished through the app."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        from polar import synth
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        clock = ["2026-12-01T10:00:00Z"]
        patches = [mock.patch(m + ".now_iso", lambda: clock[0]) for m in ("examrunner.app", "examrunner.runner", "examrunner.pipeline")]
        patches.append(_today())
        for p in patches:
            p.start()
        try:
            cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())

            def build():
                cls.people = popgen.choose(synth.population(313, 786))
                cls.app.quiet = True
                return popgen.build(cls.app, cls.people, lambda iso: clock.__setitem__(0, iso)).problems
            cls.problems = H.once(cls, "population", build)
        finally:
            for p in patches:
                p.stop()
        cls.addClassCleanup(cls.app.db.close)
        cls.conn = adapter.connect(cls.app.cfg.profile_db_path)
        cls.addClassCleanup(cls.conn.close)
        cls.subjects = [r[0] for r in cls.conn.execute("SELECT uid FROM subject ORDER BY uid")]  # the app names each account's subject

    def test_the_population(self):
        self.assertGreaterEqual(len(self.people), 30)
        self.assertEqual(len(self.subjects), len(self.people))
        self.assertEqual(self.problems, [])
        exams = {e for p in self.people for s in p["sessions"] for e in s["exams"]}
        self.assertGreaterEqual(len(exams), 10)
        mods = {r[0] for r in self.conn.execute("SELECT DISTINCT module FROM v_now WHERE held = 'worked out'")}
        self.assertTrue({"qcae", "raadsr", "soir", "aacs", "pas", "anima_animus", "borderline", "consistency", "jyotish",
                         "babylonian"} <= mods, mods)

    def test_every_subject_was_refreshed_by_its_own_writes(self):
        rows = {r[0]: (r[1], r[2]) for r in self.conn.execute(
            "SELECT s.uid, m.stale, m.as_of FROM w_meta m JOIN subject s ON s.id = m.subject_id")}
        self.assertEqual(sorted(rows), self.subjects)
        self.assertEqual(set(rows.values()), {(0, AS_OF)})

    def test_v_now_equals_the_opened_view_and_the_query_command(self):
        keys = equality.population_keys(self.conn, 12)
        self.assertEqual(equality.problems(self.conn, self.subjects, AS_OF, keys), {})
        held = {k for k, h in __import__("uprofile.registry", fromlist=["held"]).held().items() if h == "passage"}
        shown = {r[0] for r in self.conn.execute("SELECT DISTINCT axis FROM v_now WHERE held = 'worked out'")}
        self.assertGreater(len(shown), 100)
        self.assertTrue(shown <= held)

    def test_rebuild_twice_and_drop_and_rebuild_give_identical_rows(self):
        first = equality.table_rows(self.conn)
        self.assertEqual(readings.rebuild(self.conn, as_of=AS_OF)["failed"], {})
        self.assertEqual(equality.table_rows(self.conn), first)       # what the server's refreshes made = what a rebuild makes
        self.assertEqual(readings.rebuild(self.conn, as_of=AS_OF)["failed"], {})
        self.assertEqual(equality.table_rows(self.conn), first)       # twice
        readings.drop(self.conn)
        self.assertEqual(readings.rebuild(self.conn, as_of=AS_OF)["failed"], {})
        self.assertEqual(equality.table_rows(self.conn), first)       # dropped, then made again


if __name__ == "__main__":
    unittest.main()
