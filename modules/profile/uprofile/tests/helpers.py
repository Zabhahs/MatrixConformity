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


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "p.sqlite")
        self.conn = db.open_store(self.path)
        self.reg = Registry(self.conn)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp)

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
