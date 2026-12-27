"""What a test fixture builds, built once and kept outside the repository, for every test process to copy.

    at = kept.folder("name", build)      # build(folder) fills it, in the first process that asks; the others wait and share it

Copy from it and never write in it. It sits in a folder named by the digest of everything that could change what a build makes:
every file of server/, modules/ (the tests that say what to build among them) and docs/ (scorers read the council's
rulings there), the Python and the packages installed, the MC_ and UPROFILE_ settings, and the day (the app dates what it
writes, and a sign-in runs out)."""
import datetime
import fcntl
import functools
import hashlib
import os
import shutil
import sys
import tempfile
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
# not read by any build, and changing while tests run: compiled files, the intake tests' own folder, a live server's data
SKIP = {"__pycache__", "node_modules", os.path.join(REPO, "modules", "intake", "tests", "tmp"), os.path.join(REPO, "server", "data")}
UNUSED_S = 2 * 3600  # a digest nobody asked for in this long is removed


def digest(repo=REPO):
    h = hashlib.sha256()
    for base in ("server", "modules", "docs"):
        for d, dirs, files in os.walk(os.path.join(repo, base)):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and os.path.join(d, x) not in SKIP)
            for f in sorted(files):
                if d == os.path.join(repo, "server") and f.startswith("geonames") and ".sqlite" in f:
                    continue  # the place database a developer may have imported: the tests' places are a fixture
                with open(os.path.join(d, f), "rb") as fh:
                    h.update(("%s %s\n" % (os.path.relpath(os.path.join(d, f), repo),
                                           hashlib.sha256(fh.read()).hexdigest())).encode())
    installed = sorted(n for p in sys.path if os.path.isdir(p) for n in os.listdir(p) if n.endswith(".dist-info"))
    settings = sorted((k, v) for k, v in os.environ.items() if k.startswith(("MC_", "UPROFILE_")) and k != "MC_TEST_KEPT")
    h.update(repr((sys.version, installed, settings, datetime.datetime.now(datetime.timezone.utc).date())).encode())
    return h.hexdigest()


_digest = functools.lru_cache(None)(digest)  # once a process


def folder(name, build):
    # tools/run_checks.py gives each test process its own TMPDIR and names the shared folder in MC_TEST_KEPT
    root = os.environ.get("MC_TEST_KEPT") or os.path.join(tempfile.gettempdir(), "mc-kept-%d" % os.getuid())
    os.makedirs(root, mode=0o700, exist_ok=True)
    if os.stat(root).st_uid != os.getuid():
        raise RuntimeError("%s belongs to another user" % root)
    home = os.path.join(root, _digest())
    os.makedirs(home, exist_ok=True)
    os.utime(home)
    at = os.path.join(home, name)
    if not os.path.isdir(at):
        with open(at + ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not os.path.isdir(at):
                for old in os.scandir(root):
                    if time.time() - old.stat().st_mtime > UNUSED_S:
                        shutil.rmtree(old.path, ignore_errors=True)
                part = tempfile.mkdtemp(prefix="part-", dir=home)
                try:
                    build(part)
                    os.rename(part, at)  # whole or not there
                finally:
                    shutil.rmtree(part, ignore_errors=True)
    return at
