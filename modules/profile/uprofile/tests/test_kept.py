"""What the tests build once and copy (kept.py): made once, never half made, and never the one of another source."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from uprofile.tests import kept


class Kept(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        p = mock.patch.dict(os.environ, MC_TEST_KEPT=os.path.join(self.dir, "kept"))
        p.start()
        self.addCleanup(p.stop)

    def test_made_once_and_a_build_that_fails_is_not_kept(self):
        def fails(folder):
            open(os.path.join(folder, "half"), "w").close()
            raise ValueError("down")
        with self.assertRaises(ValueError):
            kept.folder("x", fails)
        made = []
        first = kept.folder("x", made.append)
        self.assertEqual((kept.folder("x", made.append), len(made), os.listdir(first)), (first, 1, []))

    def test_the_digest_follows_every_source_file(self):
        seen = set()
        for path in ("server/examrunner/app.py", "server/tests/popgen.py", "modules/exams/definitions/x.json", "docs/rulings.json"):
            f = os.path.join(self.dir, path)
            os.makedirs(os.path.dirname(f), exist_ok=True)
            for text in ("1", "2"):  # a new file, then the same file changed
                with open(f, "w") as out:
                    out.write(text)
                seen.add(kept.digest(self.dir))
        self.assertEqual(len(seen), 8)

    def test_a_set_another_process_removes_and_a_folder_not_ours(self):
        root = os.environ["MC_TEST_KEPT"]
        gone, mine, other = (os.path.join(root, n) for n in ("0" * 64, "1" * 64, "notes"))
        for d in (gone, mine, other):
            os.makedirs(d)
            os.utime(d, (1, 1))
        real = os.stat

        def stat(path, *a, **kw):  # removed between the listing and the look at its age
            if path == gone:
                shutil.rmtree(gone, ignore_errors=True)
            return real(path, *a, **kw)
        listing = [mock.Mock(path=d, stat=lambda d=d: stat(d)) for d in (gone, mine, other)]
        with mock.patch.object(os, "stat", stat), mock.patch.object(os, "scandir", lambda p: listing if p == root else SCANDIR(p)):
            kept.folder("x", lambda folder: None)
        self.assertEqual([os.path.exists(d) for d in (gone, mine, other)], [False, False, True])


SCANDIR = os.scandir

# a test process of a small repository: it imports the source, someone edits it (or not), and it asks for what the source makes
PROCESS = """
import os, subprocess, sys
sys.path.insert(0, sys.argv[1] + "/modules/profile/uprofile/tests")
import kept
source = sys.argv[1] + "/server/source"
code = open(source).read()
def edit():
    with open(source, "w") as f:
        f.write("new")
if sys.argv[2] == "before":
    edit()
def build(folder):
    drv = subprocess.run([sys.argv[1] + "/server/drv"], capture_output=True, text=True).stdout if os.access(sys.argv[1] + "/server/drv", os.X_OK) else "refused"
    import tzdata
    with open(os.path.join(folder, "made"), "w") as f:
        f.write(" ".join((code, drv.strip(), open(os.path.dirname(tzdata.__file__) + "/zone").read())))
    if sys.argv[2] == "during":
        edit()
print(open(os.path.join(kept.folder("x", build), "made")).read())
"""


class AcrossProcesses(unittest.TestCase):
    """What a process is given is what its own source and surroundings make, whatever another process kept before it."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        self.write("modules/profile/uprofile/tests/kept.py", open(kept.__file__).read())
        self.write("server/source", "old")
        self.write("server/drv", "#!/usr/bin/env python3\n")
        os.chmod(os.path.join(self.dir, "server/drv"), 0o755)
        self.write("site/tzdata/__init__.py", "")
        self.write("site/tzdata/zone", "zone-1")
        for name in ("a", "b"):
            self.write("bin-%s/python3" % name, "#!/bin/sh\necho python-%s\n" % name)
            os.chmod(os.path.join(self.dir, "bin-%s/python3" % name), 0o755)

    def write(self, path, text):
        path = os.path.join(self.dir, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def ask(self, edited="no", python3="a"):
        env = dict(os.environ, MC_TEST_KEPT=os.path.join(self.dir, "kept"), PYTHONPATH=os.path.join(self.dir, "site"),
                   PATH=os.path.join(self.dir, "bin-" + python3) + os.pathsep + os.environ["PATH"])
        r = subprocess.run([sys.executable, "-c", PROCESS, self.dir, edited], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_an_edit_after_the_source_was_imported(self):
        for when in ("before", "during"):  # before, or during, the build
            with self.subTest(when):
                self.write("server/source", "old")
                shutil.rmtree(os.path.join(self.dir, "kept"), ignore_errors=True)
                self.assertEqual(self.ask(edited=when), "old python-a zone-1")
                self.assertEqual(self.ask(), "new python-a zone-1")

    def test_the_execute_bit(self):
        self.assertEqual(self.ask(), "old python-a zone-1")
        os.chmod(os.path.join(self.dir, "server/drv"), 0o644)
        self.assertEqual(self.ask(), "old refused zone-1")

    def test_another_python3_on_the_path(self):
        self.assertEqual(self.ask(), "old python-a zone-1")
        self.assertEqual(self.ask(python3="b"), "old python-b zone-1")

    def test_the_time_zones(self):
        self.assertEqual(self.ask(), "old python-a zone-1")
        self.write("site/tzdata/zone", "zone-2")
        self.assertEqual(self.ask(), "old python-a zone-2")

    def test_the_server_tests_take_the_digest_before_any_product_code(self):
        code = ("import sys, tests; print('uprofile.tests.kept' in sys.modules, [m for m in sorted(sys.modules) if m.startswith"
                "(('examrunner.', 'uprofile.')) and not m.startswith('uprofile.tests')])")
        r = subprocess.run([sys.executable, "-c", code], cwd=os.path.join(kept.REPO, "server"), capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "True []", r.stderr)


if __name__ == "__main__":
    unittest.main()
