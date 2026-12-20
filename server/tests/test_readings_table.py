"""The readings table through the server (docs/modules/profile.md, "Queries across profiles: the readings table"): the server
refreshes one subject's rows after each write that can change a reading (a finish, a birth save, an About-you save, an
explanation); a refresh that fails never fails the request and marks the subject stale; and the app never reads the table.

The population test builds at least 30 generated people through the app (tests/popgen.py) and holds v_now to the opened view
and to the query command for every subject and every key, then rebuilds twice and drops and rebuilds.
Run from server/: python -m unittest tests.test_readings_table
UPROFILE_TEST_PG_ALL=1 (with UPROFILE_TEST_PG) runs every case on PostgreSQL."""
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
            cls.people = popgen.choose(synth.population(313, 786))
            cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())
            cls.app.quiet = True
            cls.driver = popgen.build(cls.app, cls.people, lambda iso: clock.__setitem__(0, iso))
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
        self.assertEqual(self.driver.problems, [])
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
