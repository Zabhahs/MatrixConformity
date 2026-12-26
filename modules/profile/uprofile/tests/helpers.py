import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from uprofile import db
from uprofile.registry import Registry

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
PKG_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))        # modules/profile
MODULES = os.path.abspath(os.path.join(PKG_ROOT, ".."))           # modules
REPO = os.path.abspath(os.path.join(MODULES, ".."))
SAMPLES = os.path.join(MODULES, "visualizer", "samples")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fixture(name):
    return load(os.path.join(FIX, name))


def sample(name):
    return load(os.path.join(SAMPLES, name))


def opened(snap, module, as_of=None):
    """A module's current values as the descent reads them: every take opened through descent/passage.py (a reading
    a take does not store is worked out by its home module's readings.py), descent.gather.as_of_view."""
    if MODULES not in sys.path:
        sys.path.append(MODULES)
    from descent import as_of_view
    return as_of_view(snap, as_of)["blocks"][module]["values"]


PG = os.environ.get("UPROFILE_TEST_PG")
# UPROFILE_TEST_PG_ALL=1 (with UPROFILE_TEST_PG): every StoreCase keeps its store in a fresh PostgreSQL
# database instead of a SQLite file. Cases that read the file itself say so with sqlite_only.
PG_ALL = bool(PG) and os.environ.get("UPROFILE_TEST_PG_ALL") == "1"


def pg_url(base, dbname):
    """base's URL with its database name replaced (keeps ?sslmode=... and other parameters)."""
    import urllib.parse
    p = urllib.parse.urlsplit(base)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, "/" + dbname, p.query, p.fragment))


def sqlite_only(f):
    """A test about the SQLite file itself (backup API, PRAGMAs, sqlite3 errors): skipped under PG_ALL."""
    return unittest.skipIf(PG_ALL, "reads the SQLite file itself")(f)


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.pg_db = None
        if PG_ALL:
            import uuid
            import psycopg
            self.pg_db = "uprofile_test_%s" % uuid.uuid4().hex[:10]
            with psycopg.connect(PG, autocommit=True) as c:
                c.execute('CREATE DATABASE "%s"' % self.pg_db)
            self.path = pg_url(PG, self.pg_db)
        else:
            self.path = os.path.join(self.tmp, "p.sqlite")
        self.conn = db.open_store(self.path)
        self.reg = Registry(self.conn)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp)
        if self.pg_db:
            import psycopg
            with psycopg.connect(PG, autocommit=True) as c:
                c.execute('DROP DATABASE IF EXISTS "%s" WITH (FORCE)' % self.pg_db)

    def ingest(self, doc, kind="auto", subject=None, **opts):
        from uprofile.ingest import ingest
        return ingest(self.conn, self.reg, doc, kind, subject, **opts)

    def cli(self, *args, cwd=PKG_ROOT, check=True):
        r = subprocess.run([sys.executable, "-m", "uprofile", "--db", self.path] + list(args), cwd=cwd,
                           capture_output=True, text=True)
        if check and r.returncode != 0:
            raise AssertionError("uprofile %s failed (%d): %s" % (" ".join(args), r.returncode, r.stderr))
        return r

    def count(self, sql, *args):
        return self.conn.execute(sql, args).fetchone()[0]
