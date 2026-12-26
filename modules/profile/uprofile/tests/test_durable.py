"""Durability, query views, dimensional growth and transfer (docs/modules/profile.md §3.5-3.8).

PostgreSQL cases run when UPROFILE_TEST_PG holds a server URL whose user may create databases
(e.g. postgresql://postgres@127.0.0.1:5432/postgres); otherwise they are skipped.
"""
import copy
import json
import os
import shutil
import sqlite3
import tempfile
import threading
import time
import unittest
import uuid

from uprofile import adapter, bundle, db, export, ingest, query, views
from uprofile.registry import Registry, load_data
from uprofile.store import Store

from .helpers import FIX, PKG_ROOT, REPO, StoreCase, fixture, pg_url, sample, sqlite_only

PG = os.environ.get("UPROFILE_TEST_PG")
RUNNER_SQL = os.path.join(REPO, "server", "examrunner", "migrations")


def take(oid, at, values):
    return {"observation": {"observation_id": oid, "observed_at": at, "rater": "self", "source": "in_app"},
            "values": values}


def qcae(pt):
    return {"qcae.perspective_taking": pt, "qcae.online_simulation": 25, "qcae.cognitive": pt + 25}


def table_ddl(conn):
    return sorted((r[0], r[1]) for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('table', 'index') "
                                                      "AND name NOT LIKE 'sqlite_%'"))


def dump(conn, store="profile"):
    """Every row of every bundled table, as JSON text, order-free."""
    out = {}
    for t, pk in bundle.STORES[store]["tables"]:
        cur = conn.execute('SELECT * FROM "%s"' % t)
        cols = [d[0] for d in cur.description]
        out[t] = sorted(json.dumps(dict(zip(cols, r)), sort_keys=True) for r in cur.fetchall())
    return out


class Durability(StoreCase):
    @sqlite_only
    def test_sqlite_is_opened_durable(self):
        self.assertEqual(self.conn.execute("PRAGMA journal_mode").fetchone()[0], "wal")
        self.assertEqual(self.conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)
        self.assertGreaterEqual(self.conn.execute("PRAGMA busy_timeout").fetchone()[0], 1000)
        self.assertEqual(self.conn.dialect, "sqlite")

    def test_migrations_are_versioned_and_idempotent(self):
        rows = self.conn.execute("SELECT version, name FROM schema_migration ORDER BY version").fetchall()
        self.assertEqual([r[0] for r in rows], [v for v, _, _ in db.migration_files()])
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(db.migrate(self.conn), [])

    def test_a_failing_migration_leaves_no_trace(self):
        d = tempfile.mkdtemp(dir=self.tmp)
        with open(os.path.join(d, "0001_ok.sql"), "w") as f:
            f.write("CREATE TABLE a (id {pk})")
        with open(os.path.join(d, "0002_bad.sql"), "w") as f:
            f.write("CREATE TABLE b (id {pk});\nCREATE TABLE a (id INTEGER)")  # second statement fails
        conn = adapter.connect(os.path.join(self.tmp, "m.sqlite"))
        with self.assertRaises(sqlite3.OperationalError):
            adapter.migrate(conn, d, "m")
        conn.rollback()
        self.assertEqual([r[0] for r in conn.execute("SELECT version FROM m")], [1])
        self.assertNotIn("b", conn.tables())
        conn.close()

    def test_foreign_keys_are_enforced(self):
        errors = (sqlite3.IntegrityError,)
        if self.conn.dialect == "postgres":
            import psycopg
            errors = (psycopg.IntegrityError,)
        with self.assertRaises(errors):
            self.conn.execute("INSERT INTO value (observation_id, axis_id, num) VALUES (999999, 1, 1)")
        self.conn.rollback()

    def test_a_document_goes_in_whole_or_not_at_all(self):
        bad = [take("q1", "2026-01-01T00:00:00Z", qcae(30)), take("q2", "2026-02-01T00:00:00Z", {"raadsr.total": 3})]
        with self.assertRaises(ingest.IngestError):
            self.ingest(bad, subject="A", module="qcae")
        self.assertEqual(self.count("SELECT count(*) FROM observation"), 0)

    def test_a_pipeline_stage_is_one_transaction(self):
        s = Store(self.path)
        with self.assertRaises(ingest.IngestError):
            with s.transaction():
                s.append("A", "qcae", take("t1", "2026-01-01T00:00:00Z", qcae(30)))
                s.append("A", "qcae", take("t2", "2026-01-02T00:00:00Z", {"soir.global": 3}))
        self.assertEqual(s.conn.execute("SELECT count(*) FROM observation").fetchone()[0], 0)
        with s.transaction():
            s.append("A", "qcae", take("t1", "2026-01-01T00:00:00Z", qcae(30)))
            s.append_keys("A", "qcae", [("qcae.perspective_taking_stability", 0.5,
                                         {"observation_id": "k1", "observed_at": "2026-01-03T00:00:00Z"})])
        self.assertEqual(s.conn.execute("SELECT count(*) FROM observation").fetchone()[0], 2)
        s.close()

    def test_retakes_are_kept(self):
        for i, pt in enumerate((20, 25, 30)):
            self.ingest(take("q%d" % i, "2026-0%d-01T00:00:00Z" % (i + 1), qcae(pt)), subject="A")
        rows = self.conn.execute("SELECT take_no, num FROM v_history WHERE subject = 'A' AND "
                                 "axis = 'qcae.perspective_taking' ORDER BY take_no").fetchall()
        self.assertEqual([tuple(r) for r in rows], [(1, 20.0), (2, 25.0), (3, 30.0)])
        snap = export.build(self.conn, "A", "2026-12-10", strict=False)[0]
        self.assertEqual([h["values"]["qcae.perspective_taking"] for h in snap["modules"]["qcae"]["history"]], [20, 25])
        with self.assertRaises(ingest.IngestError):  # an id is never overwritten
            self.ingest(take("q0", "2026-01-01T00:00:00Z", qcae(21)), subject="A")

    @sqlite_only
    def test_a_second_writer_waits_instead_of_failing(self):
        other = adapter.connect(self.path, check_same_thread=False)
        other.execute("BEGIN IMMEDIATE")
        other.execute("INSERT INTO subject (uid, created_at) VALUES ('W', 'now')")
        threading.Timer(0.4, other.commit).start()
        t0 = time.monotonic()
        self.ingest(take("q1", "2026-01-01T00:00:00Z", qcae(30)), subject="A")
        self.assertGreater(time.monotonic() - t0, 0.3)
        other.close()
        self.assertEqual(self.count("SELECT count(*) FROM subject"), 2)

    @sqlite_only
    def test_online_backup_and_restore(self):
        self.ingest(sample("sample_full.json"))
        reader = adapter.connect(self.path)  # a reader holding the store open does not stop the backup
        reader.execute("SELECT count(*) FROM value").fetchone()
        dest = os.path.join(self.tmp, "backup.sqlite")
        adapter.backup_sqlite(self.path, dest)
        b = sqlite3.connect(dest)
        self.assertEqual(b.execute("SELECT count(*) FROM value").fetchone()[0], self.count("SELECT count(*) FROM value"))
        b.close()
        before = dump(self.conn)
        self.ingest(take("late", "2026-12-01T00:00:00Z", qcae(40)), subject="A")
        self.conn.close()
        reader.close()
        r = self.cli("restore", dest)
        self.assertIn("->", r.stdout)
        self.conn = adapter.connect(self.path)
        self.assertEqual(dump(self.conn), before)
        self.cli("backup", os.path.join(self.tmp, "b2.sqlite"))
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "b2.sqlite")))


class Views(StoreCase):
    def setUp(self):
        super().setUp()
        self.ingest(sample("sample_full.json"))
        self.ingest(fixture("responses.json"), "responses", "R")

    def test_views_exist(self):
        have = set(self.conn.views())
        for v in ("v_value", "v_current", "v_history", "v_observation", "v_item_answer", "v_time_window"):
            self.assertIn(v, have)
        for m in self.reg.modules:
            self.assertIn("pivot_" + m, have)

    def test_current_value_reads_labels(self):
        r = self.conn.execute("SELECT num, txt FROM v_current WHERE subject = 'A' AND axis = 'pas.ei.primitive'").fetchone()
        a = self.reg.get("pas.ei.primitive")
        self.assertEqual(a.levels[int(r[0])], r[1])
        r = self.conn.execute("SELECT num FROM v_current WHERE subject = 'A' AND axis = 'qcae.total'").fetchone()
        snap = sample("sample_full.json")
        self.assertEqual(r[0], snap["modules"]["qcae"]["values"]["qcae.total"])

    def test_item_answers_per_exam(self):
        rows = self.conn.execute("SELECT exam, item, num, txt FROM v_item_answer WHERE subject = 'R' AND exam = 'qcae' "
                                 "ORDER BY CAST(item AS INTEGER)").fetchall()
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0][2], 4)

    def test_pivot_has_a_column_per_axis(self):
        cols = self.conn.columns("pivot_qcae")
        keys = [a.key[5:] for a in self.reg.by_key.values() if a.module == "qcae"]
        self.assertEqual(cols[5:], keys)
        rows = self.conn.execute('SELECT observation, cognitive FROM pivot_qcae WHERE subject = ? ORDER BY observed_at',
                                 ("A",)).fetchall()
        self.assertEqual(len(rows), 3)
        self.assertNotIn("subject", self.conn.columns("pivot_intake")[1:])  # intake.subject keeps its full key

    def test_population_index_is_used(self):
        explain = "EXPLAIN QUERY PLAN"
        if self.conn.dialect == "postgres":  # a few rows: make the planner show whether the index can serve
            self.conn.execute("SET enable_seqscan = off")
            explain = "EXPLAIN"
        plan = " ".join(str(tuple(r)) for r in self.conn.execute(
            explain + " SELECT observation_id FROM value WHERE axis_id = 5 AND num >= 3"))
        self.assertIn("value_by_axis", plan)

    def test_query_cli(self):
        r = self.cli("query", "--current", "--subject", "A", "--module", "qcae", "--format", "json")
        rows = json.loads(r.stdout)
        self.assertIn("qcae.total", [x["axis"] for x in rows])
        r = self.cli("query", "--population", "raadsr.total", "--min", "1", "--format", "csv")
        self.assertTrue(r.stdout.startswith("subject,axis,num"))
        self.assertIn("A,raadsr.total", r.stdout)
        self.assertIn("take_no", self.cli("query", "--history", "qcae.total", "--subject", "A").stdout)
        self.assertIn("cognitive", self.cli("query", "--pivot", "qcae").stdout)
        self.assertIn("v_current", self.cli("query", "--views").stdout)
        self.assertIn("(10 rows)", self.cli("query", "--answers", "--subject", "R", "--exam", "qcae").stdout)
        r = self.cli("query", "DELETE FROM value", check=False)  # read-only
        self.assertNotEqual(r.returncode, 0)
        self.assertGreater(self.count("SELECT count(*) FROM value"), 0)


class NewDimension(unittest.TestCase):
    """A new instrument needs only registry entries: register, ingest, export, query, transfer."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "p.sqlite")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_new_instrument_end_to_end(self):
        conn = db.open_store(self.path)
        conn.execute("SELECT 1")
        ddl_before = table_ddl(conn)
        conn.close()
        data = copy.deepcopy(load_data())
        data["modules"].append({"code": "bfi", "station": "hod", "route": "22 10", "doc": "docs/instruments/bfi.md",
                                "retest_interval_days": 90, "default_confidence": 0.8, "half_life_days": 1095,
                                "items_total": 44})
        data["axes"] += [
            {"key": "bfi.openness", "type": "number", "min": 1, "max": 5, "retest": "numeric", "status": "proposed"},
            {"key": "bfi.band", "type": "ordinal", "levels": ["low", "mid", "high"], "retest": "ladder", "status": "proposed"},
        ]
        conn = db.open_store(self.path, data=data)  # 1. register
        reg = Registry(conn, data)
        self.assertIsNotNone(reg.get("bfi.openness", register=False))
        ingest.ingest(conn, reg, take("bfi-1", "2026-10-01T00:00:00Z", {"bfi.openness": 3.2, "bfi.band": "mid"}),
                      subject="N")  # 2. ingest
        ingest.ingest(conn, reg, take("bfi-2", "2026-11-01T00:00:00Z", {"bfi.openness": 4.1, "bfi.band": "high"}),
                      subject="N")
        snap = export.build(conn, "N", "2026-12-10", strict=False, reg=reg)[0]  # 3. export
        self.assertEqual(snap["modules"]["bfi"]["values"], {"bfi.openness": 4.1, "bfi.band": "high"})
        self.assertEqual(snap["modules"]["bfi"]["history"][0]["values"]["bfi.band"], "mid")
        self.assertEqual(snap["modules"]["bfi"]["observation"]["confidence"], 0.8)  # the module default
        rows = conn.execute("SELECT axis, num, txt FROM v_current WHERE subject = 'N' ORDER BY axis").fetchall()  # 4. query
        self.assertEqual([tuple(r) for r in rows], [("bfi.band", 2.0, "high"), ("bfi.openness", 4.1, None)])
        piv = conn.execute("SELECT observation, openness, band FROM pivot_bfi ORDER BY observed_at").fetchall()
        self.assertEqual([tuple(r) for r in piv], [("bfi-1", 3.2, "mid"), ("bfi-2", 4.1, "high")])
        self.assertEqual(table_ddl(conn), ddl_before)  # no table or index changed
        self.assertEqual(conn.execute("SELECT max(version) FROM schema_migration").fetchone()[0],
                         db.migration_files()[-1][0])
        conn.close()
        # a later open with the shipped registry keeps the new axis and its values
        conn = db.open_store(self.path)
        self.assertEqual(conn.execute("SELECT count(*) FROM v_current WHERE module = 'bfi'").fetchone()[0], 2)
        conn.close()
        # 5. transfer: the bundle carries the new axis and its values
        out = os.path.join(self.tmp, "bundle")
        bundle.export_bundle(out, self.path)
        target = os.path.join(self.tmp, "t.sqlite")
        bundle.import_bundle(out, target)
        t = adapter.connect(target)
        self.assertEqual([tuple(r) for r in t.execute("SELECT observation, openness, band FROM pivot_bfi ORDER BY observed_at")],
                         [("bfi-1", 3.2, "mid"), ("bfi-2", 4.1, "high")])
        t.close()


class Bundle(StoreCase):
    def setUp(self):
        super().setUp()
        self.ingest(sample("sample_full.json"))
        self.ingest(fixture("responses.json"), "responses", "R")
        self.ingest(fixture("jyotish_engine_synthetic.json"), "jyotish", "J", observed_at="2026-12-10")
        export.export(self.conn, "A", "2026-12-10", save=True, validate_output=False)
        self.runner = os.path.join(self.tmp, "runner.sqlite")
        make_runner(self.runner)

    def test_sqlite_round_trip_is_lossless(self):
        out = os.path.join(self.tmp, "b1")
        r = self.cli("export-bundle", "-o", out, "--runner-db", self.runner)
        self.assertIn("bundle written", r.stdout)
        m = json.load(open(os.path.join(out, "manifest.json")))
        self.assertEqual(m["format"], bundle.FORMAT)
        self.assertEqual(set(m["stores"]), {"profile", "runner"})
        self.assertTrue(os.path.exists(os.path.join(out, "registry", "axes.json")))
        target, rtarget = os.path.join(self.tmp, "t.sqlite"), os.path.join(self.tmp, "tr.sqlite")
        bundle.import_bundle(out, target, rtarget)
        t = adapter.connect(target)
        self.assertEqual(dump(t), dump(self.conn))
        a = export.build(self.conn, "A", "2026-12-10")[0]
        self.assertEqual(export.build(t, "A", "2026-12-10")[0], a)
        self.assertEqual(export.build(t, None, snapshot="snap-A-2026-12-10")[0]["modules"], a["modules"])
        t.close()
        src, dst = adapter.connect(self.runner), adapter.connect(rtarget)
        self.assertEqual(dump(dst, "runner"), dump(src, "runner"))
        src.close()
        dst.close()
        out2 = os.path.join(self.tmp, "b2")  # re-export: identical files
        bundle.export_bundle(out2, target, rtarget)
        self.assertEqual(open(os.path.join(out, "SHA256SUMS")).read(), open(os.path.join(out2, "SHA256SUMS")).read())

    def test_tampering_and_non_empty_targets_are_refused(self):
        out = os.path.join(self.tmp, "b")
        bundle.export_bundle(out, self.path)
        with self.assertRaises(bundle.BundleError):  # the source already holds data
            bundle.import_bundle(out, self.path)
        with open(os.path.join(out, "profile", "value.jsonl"), "a") as f:
            f.write('{"observation_id": 1, "axis_id": 9999}\n')
        with self.assertRaises(bundle.BundleError):
            bundle.verify_bundle(out)
        self.assertNotEqual(self.cli("verify-bundle", out, check=False).returncode, 0)

    def test_every_table_is_bundled(self):
        bundle.check_tables(self.conn, "profile")
        r = adapter.connect(self.runner)
        bundle.check_tables(r, "runner")
        r.close()


def make_runner(path):
    conn = adapter.connect(path)
    adapter.migrate(conn, RUNNER_SQL, "runner_schema_migration")
    conn.execute("INSERT INTO account (subject_uid, email, created_at) VALUES ('A', NULL, '2026-12-10T00:00:00Z')")
    conn.execute("INSERT INTO exam_session (id, account_id, exams, sequence, status, created_at) "
                 "VALUES ('s1', 1, '[\"qcae\"]', '[]', 'finished', '2026-12-10T00:00:00Z')")
    conn.executemany("INSERT INTO answer (session_id, exam, item, answer, skipped, answered_at) VALUES (?, ?, ?, ?, ?, ?)",
                     [("s1", "qcae", str(i), json.dumps(i % 4 + 1), 0, "2026-12-10T00:00:%02dZ" % i) for i in range(1, 32)])
    conn.execute("INSERT INTO birth (account_id, date, time, lat, lon, tz, updated_at) "
                 "VALUES (1, '1990-01-01', '12:00', 47.6, -122.3, 'America/Los_Angeles', '2026-12-10T00:00:00Z')")
    conn.commit()
    conn.close()


@unittest.skipUnless(PG, "UPROFILE_TEST_PG is not set (a PostgreSQL server URL)")
class Postgres(StoreCase):
    def setUp(self):
        super().setUp()
        import psycopg
        self.dbname = "uprofile_test_%s" % uuid.uuid4().hex[:10]
        with psycopg.connect(PG, autocommit=True) as c:
            c.execute('CREATE DATABASE "%s"' % self.dbname)
        self.url = pg_url(PG, self.dbname)  # keeps ?sslmode=... when the server URL has it
        self.ingest(sample("sample_full.json"))
        self.ingest(fixture("responses.json"), "responses", "R")
        self.ingest(fixture("jyotish_engine_synthetic.json"), "jyotish", "J", observed_at="2026-12-10")

    def tearDown(self):
        import psycopg
        super().tearDown()
        with psycopg.connect(PG, autocommit=True) as c:
            c.execute('DROP DATABASE IF EXISTS "%s" WITH (FORCE)' % self.dbname)

    def test_bundle_sqlite_to_postgres_is_lossless(self):
        out = os.path.join(self.tmp, "b")
        runner = os.path.join(self.tmp, "runner.sqlite")
        make_runner(runner)
        bundle.export_bundle(out, self.path, runner)
        bundle.import_bundle(out, self.url, self.url)
        pg = adapter.connect(self.url)
        self.assertEqual(pg.dialect, "postgres")
        self.assertEqual(dump(pg), dump(self.conn))
        self.assertEqual(dump(pg, "runner"), dump(adapter.connect(runner), "runner"))
        self.assertEqual(export.build(pg, "A", "2026-12-10")[0], export.build(self.conn, "A", "2026-12-10")[0])
        out2 = os.path.join(self.tmp, "b2")  # and back out: byte-identical tables
        bundle.export_bundle(out2, self.url, self.url)
        self.assertEqual(open(os.path.join(out, "SHA256SUMS")).read(), open(os.path.join(out2, "SHA256SUMS")).read())
        back = os.path.join(self.tmp, "back.sqlite")
        bundle.import_bundle(out2, back)
        self.assertEqual(dump(adapter.connect(back)), dump(self.conn))
        pg.close()

    def test_store_runs_on_postgres(self):
        s = Store(self.url)
        s.ingest(sample("sample_full.json"))
        self.assertEqual(s.snapshot("A", "2026-12-10"), export.build(self.conn, "A", "2026-12-10")[0])
        with self.assertRaises(ingest.IngestError):
            with s.transaction():
                s.append("A", "qcae", take("t1", "2026-12-11T00:00:00Z", qcae(30)))
                s.append("A", "qcae", take("t2", "2026-12-11T00:00:00Z", {"soir.global": 3}))
        self.assertEqual(s.conn.execute("SELECT count(*) FROM observation WHERE uid = 't1'").fetchone()[0], 0)
        a = argparse_ns(current=True, subject="A", module="qcae")
        cols, rows = query.run(s.conn, *query.named(a))
        self.assertIn("qcae.total", [r[1] for r in rows])
        cols, rows = query.run(s.conn, "SELECT cognitive FROM pivot_qcae WHERE subject = ? ORDER BY observed_at", ("A",))
        self.assertEqual(len(rows), 3)
        self.assertIn("v_current", s.conn.views())
        s.close()


def argparse_ns(**kw):
    import argparse
    base = dict(current=False, history=None, answers=False, population=None, pivot=None, subject=None, module=None,
                exam=None, min=None, max=None, equals=None)
    base.update(kw)
    return argparse.Namespace(**base)


if __name__ == "__main__":
    unittest.main()
