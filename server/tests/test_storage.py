"""The runner's store: migrations, views, backup and restore, the one-time owner passphrase, and the
whole flow on PostgreSQL (when UPROFILE_TEST_PG holds a server URL whose user may create databases).
Run from server/: python -m unittest discover -s tests -t . -v"""
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import unittest
import uuid

from tests import helpers as H
from tests import test_e2e
from examrunner import owner
from examrunner.app import App
from examrunner.db import DB, MIGRATIONS, VERSION_TABLE
from examrunner.pipeline import ProfileStore
from uprofile import adapter

PG = os.environ.get("UPROFILE_TEST_PG")

OLD_SCHEMA = """
CREATE TABLE account (id INTEGER PRIMARY KEY, subject_uid TEXT UNIQUE NOT NULL, email TEXT, created_at TEXT NOT NULL);
CREATE TABLE identity (provider TEXT NOT NULL, sub TEXT NOT NULL, account_id INTEGER NOT NULL REFERENCES account(id),
  email TEXT, created_at TEXT NOT NULL, PRIMARY KEY (provider, sub));
CREATE TABLE auth_session (token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES account(id),
  created_at TEXT NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE login_state (state TEXT PRIMARY KEY, provider TEXT NOT NULL, nonce TEXT NOT NULL, code_verifier TEXT,
  redirect_uri TEXT, created_at TEXT NOT NULL);
CREATE TABLE birth (account_id INTEGER PRIMARY KEY REFERENCES account(id), date TEXT NOT NULL, time TEXT,
  time_uncertainty_min REAL, place_name TEXT, lat REAL, lon REAL, tz TEXT, geocoder TEXT, country_code TEXT,
  updated_at TEXT NOT NULL);
CREATE TABLE exam_session (id TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES account(id), exams TEXT NOT NULL,
  sequence TEXT NOT NULL, plan TEXT, status TEXT NOT NULL, created_at TEXT NOT NULL, finished_at TEXT, consistency TEXT,
  scored TEXT);
CREATE TABLE answer (session_id TEXT NOT NULL REFERENCES exam_session(id), exam TEXT NOT NULL, item TEXT NOT NULL,
  answer TEXT, before_16 TEXT, skipped INTEGER NOT NULL DEFAULT 0, via TEXT, answered_at TEXT NOT NULL,
  PRIMARY KEY (session_id, exam, item));
INSERT INTO account VALUES (1, 'u-old', NULL, '2026-01-01');
"""


class RunnerStore(unittest.TestCase):
    def test_migrations_views_and_durability(self):
        d = H.tempdir(self)
        db = DB(os.path.join(d, "r.sqlite"))
        versions = [r[0] for r in db.q("SELECT version FROM %s ORDER BY version" % VERSION_TABLE)]
        files = [v for v, _, _ in adapter.migration_files(MIGRATIONS)]
        self.assertEqual(versions, files)
        self.assertEqual(db.one("PRAGMA journal_mode")[0], "wal")
        self.assertEqual(db.one("PRAGMA foreign_keys")[0], 1)
        self.assertEqual(set(db.conn.views()), {"v_answer", "v_exam_session"})
        db.close()
        db = DB(os.path.join(d, "r.sqlite"))  # reopening applies nothing
        self.assertEqual(len(db.q("SELECT * FROM %s" % VERSION_TABLE)), len(files))
        db.close()

    def test_a_store_from_before_migrations_is_adopted(self):
        d = H.tempdir(self)
        p = os.path.join(d, "old.sqlite")
        c = sqlite3.connect(p)
        c.executescript(OLD_SCHEMA)
        c.close()
        db = DB(p)
        self.assertEqual(db.one("SELECT subject_uid FROM account")[0], "u-old")
        self.assertIn("geonameid", db.conn.columns("birth"))
        self.assertEqual(db.one("SELECT max(version) FROM %s" % VERSION_TABLE)[0],
                         adapter.migration_files(MIGRATIONS)[-1][0])
        self.assertIn("sex_at_birth", db.conn.columns("account"))
        self.assertIn("shown", db.conn.columns("answer"))
        db.close()


class ProfileStoreFile(unittest.TestCase):
    """The SQLite profile store the server opens for each use."""
    DOC = {"observation": {"observation_id": "o1", "observed_at": "2026-01-01T00:00:00Z"}, "values": {"subject.gender_identity": "woman"}}

    def test_a_deleted_store_file_is_made_again(self):
        """The migrations and the registry sync run once per store file: a file deleted under a running server gets them again."""
        for form in ("%s", "sqlite:///%s"):
            with self.subTest(form):
                p = os.path.join(H.tempdir(self), "p.sqlite")
                store = ProfileStore(form % p)
                store.append("A", "subject", self.DOC)
                for f in (p, p + "-wal", p + "-shm"):
                    if os.path.exists(f):
                        os.remove(f)
                self.assertIsNone(store.snapshot("A"))
                store.append("A", "subject", self.DOC)
                self.assertIsNotNone(store.snapshot("A"))

    def test_a_person_is_read_from_the_stores_own_file(self):
        """A directory name with characters a URL gives a meaning to: the store beside it is not read, no stray file is made."""
        d = H.tempdir(self)
        ProfileStore(os.path.join(d, "aA", "p.sqlite")).append("B", "subject", self.DOC)
        for name in ("a%41", "run#2"):
            store = ProfileStore(os.path.join(d, name, "p.sqlite"))
            store.append("A", "subject", self.DOC)
            self.assertIsNotNone(store.snapshot("A"), name)
        self.assertEqual(sorted(os.listdir(d)), ["a%41", "aA", "run#2"])


class OwnerPassphrase(unittest.TestCase):
    def test_generated_once_and_only_its_hash_is_kept(self):
        d = H.tempdir(self)
        out = io.StringIO()
        stored, created = owner.bootstrap(d, out)
        self.assertTrue(created)
        shown = re.search(r"^\s{6}(\S+)$", out.getvalue(), re.M).group(1)
        self.assertTrue(owner.verify(shown, stored))
        path = os.path.join(d, owner.HASH_FILE)
        self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o600")
        with open(path) as f:
            text = f.read()
        self.assertNotIn(shown, text)
        out2 = io.StringIO()
        again, created = owner.bootstrap(d, out2)
        self.assertFalse(created)
        self.assertEqual(again, stored)
        self.assertEqual(out2.getvalue(), "")

    def test_serve_generates_when_no_hash_and_no_dev_login(self):
        d = H.tempdir(self)
        env = dict(os.environ, MC_DATA_DIR=d, MC_DEV_LOGIN="0", MC_PORT="0", MC_GEOCODER="static",
                   MC_STATIC_PLACES=H.PLACES, MC_TIMEZONE="static", MC_LOG_FILE=os.path.join(d, "log.jsonl"))
        env.pop("MC_OWNER_PASS_HASH", None)
        p = subprocess.Popen([sys.executable, "-m", "examrunner", "serve"], cwd=H.SERVER, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            lines = []
            for line in p.stderr:
                lines.append(line)
                if "listening on" in line:
                    break
        finally:
            p.terminate()
            p.wait(10)
            p.stdout.close()
            p.stderr.close()
        text = "".join(lines)
        self.assertIn("one-time owner passphrase", text)
        shown = re.search(r"^\s{6}(\S+)$", text, re.M).group(1)
        with open(os.path.join(d, owner.HASH_FILE)) as f:
            self.assertTrue(owner.verify(shown, f.read().strip()))
        with open(os.path.join(d, "log.jsonl")) as f:
            log = f.read()
        self.assertNotIn(shown, log)
        start = [json.loads(x) for x in log.splitlines() if '"server.start"' in x][0]
        self.assertEqual(start["owner_hash_source"], "generated")


@unittest.skipIf(H.PG_ALL, "the SQLite backup command, on SQLite files")
class BackupRestore(unittest.TestCase):
    def run_cli(self, env, *args):
        r = subprocess.run([sys.executable, "-m", "examrunner"] + list(args), cwd=H.SERVER, env=env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_backup_then_restore(self):
        d = H.tempdir(self)
        app = App(H.config(d), http=H.FakeHTTP())
        app.pipeline.birth("subj", {"date": "1990-01-01", "time": "12:00", "place_name": "Seattle", "lat": 47.6,
                                    "lon": -122.3, "tz": "America/Los_Angeles"})
        app.db.x("INSERT INTO account(subject_uid, created_at) VALUES ('subj', 'now')")
        app.db.close()
        env = dict(os.environ, MC_DB=app.cfg.db_path, MC_PROFILE_DB=app.cfg.profile_db_path, MC_DATA_DIR=d)
        out = self.run_cli(env, "backup", "--dest", os.path.join(d, "bk"))
        self.assertIn("backup written", out)
        with open(os.path.join(d, "bk", "manifest.json")) as f:
            man = json.load(f)
        self.assertEqual(set(man["files"]), {"examrunner.sqlite", "profile.sqlite"})
        c = sqlite3.connect(app.cfg.db_path)
        c.execute("DELETE FROM account")
        c.commit()
        c.close()
        self.run_cli(env, "restore", os.path.join(d, "bk"))
        c = sqlite3.connect(app.cfg.db_path)
        self.assertEqual(c.execute("SELECT subject_uid FROM account").fetchone()[0], "subj")
        c.close()
        rows = json.loads(self.run_cli(env, "query", "--current", "--subject", "subj", "--format", "json"))
        self.assertIn("jyotish.lagna", [r["axis"] for r in rows])
        self.assertIn("v_answer", self.run_cli(env, "query", "--runner", "--views"))
        self.run_cli(env, "export-bundle", "-o", os.path.join(d, "bundle"))
        env2 = dict(env, MC_DB=os.path.join(d, "n", "r.sqlite"), MC_PROFILE_DB=os.path.join(d, "n", "p.sqlite"))
        self.assertIn("runner: ", self.run_cli(env2, "import-bundle", os.path.join(d, "bundle")))


@unittest.skipUnless(PG, "UPROFILE_TEST_PG is not set (a PostgreSQL server URL)")
class EndToEndPostgres(test_e2e.EndToEnd):
    """The whole HTTP flow with both stores on PostgreSQL."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        cls.dbname = "examrunner_test_%s" % uuid.uuid4().hex[:10]
        with psycopg.connect(PG, autocommit=True) as c:
            c.execute('CREATE DATABASE "%s"' % cls.dbname)
        url = H.pg_url(PG, cls.dbname)  # keeps ?sslmode=... when the server URL has it
        orig = H.config

        def config(tmp, **kw):
            c = orig(tmp, **kw)
            c.db_path = c.profile_db_path = url
            return c
        H.config = config
        try:
            super().setUpClass()
        finally:
            H.config = orig
        assert cls.app.db.dialect == "postgres"

    @classmethod
    def tearDownClass(cls):
        import psycopg
        super().tearDownClass()
        with psycopg.connect(PG, autocommit=True) as c:
            c.execute('DROP DATABASE IF EXISTS "%s" WITH (FORCE)' % cls.dbname)


if __name__ == "__main__":
    unittest.main()
