"""What a test fixture builds, built once and kept outside the repository, for every test process to copy.

    at = kept.folder("name", build)      # build(folder) fills it, in the first process that asks; the others wait and share it

Copy from it and never write in it. It sits in a folder named by the digest of everything that could change what a build makes:
every file of server/, modules/ (the tests that say what to build among them) and docs/ (scorers read the council's
rulings there), the time zones, the Python and the packages installed, the python3 a stand-in chart engine starts with, the
MC_ and UPROFILE_ settings, and the day (the app dates what it writes, and a sign-in runs out). The digest is taken when
this file is imported: import it before any code a build runs (server/tests/__init__.py does)."""
import atexit
import contextlib
import datetime
import fcntl
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
# not read by any build, and changing while tests run: compiled files, the intake tests' own folder, a live server's data
SKIP = {"__pycache__", "node_modules", os.path.join(REPO, "modules", "intake", "tests", "tmp"), os.path.join(REPO, "server", "data")}
UNUSED_S = 2 * 3600  # a digest nobody asked for in this long is removed


def digest(repo=REPO):
    h = hashlib.sha256()
    zones = importlib.util.find_spec("tzdata")
    for base in [os.path.join(repo, b) for b in ("server", "modules", "docs")] + list(zones.submodule_search_locations if zones else ()):
        for d, dirs, files in os.walk(base):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and os.path.join(d, x) not in SKIP)
            for f in sorted(files):
                if d == os.path.join(repo, "server") and f.startswith("geonames") and ".sqlite" in f:
                    continue  # the place database a developer may have imported: the tests' places are a fixture
                with open(os.path.join(d, f), "rb") as fh:
                    h.update(("%s %o %s\n" % (os.path.relpath(os.path.join(d, f), os.path.dirname(base)), os.fstat(fh.fileno()).st_mode & 0o111,
                                              hashlib.sha256(fh.read()).hexdigest())).encode())
    installed = sorted({n for p in sys.path if os.path.isdir(p) for n in os.listdir(p) if n.endswith(".dist-info")})
    python3 = shutil.which("python3")
    started = python3 and subprocess.run([python3, "-c", "import sys; print(sys.executable, sys.version)"], capture_output=True).stdout
    settings = sorted((k, v) for k, v in os.environ.items() if k.startswith(("MC_", "UPROFILE_")) and k != "MC_TEST_KEPT")
    h.update(repr((sys.version, installed, python3, started, settings, datetime.datetime.now(datetime.timezone.utc).date())).encode())
    return h.hexdigest()


KEY = digest()  # of the source this process goes on to import


def folder(name, build):
    # tools/run_checks.py gives each test process its own TMPDIR and names the shared folder in MC_TEST_KEPT
    root = os.environ.get("MC_TEST_KEPT") or os.path.join(tempfile.gettempdir(), "mc-kept-%d" % os.getuid())
    os.makedirs(root, mode=0o700, exist_ok=True)
    if os.stat(root).st_uid != os.getuid():
        raise RuntimeError("%s belongs to another user" % root)
    home = os.path.join(root, KEY)
    os.makedirs(home, exist_ok=True)
    os.utime(home)
    at = os.path.join(home, name)
    if not os.path.isdir(at):
        with open(at + ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not os.path.isdir(at):
                for old in os.listdir(root):
                    old = os.path.join(root, old)
                    with contextlib.suppress(FileNotFoundError):  # another process has just removed it
                        if re.fullmatch("[0-9a-f]{64}", os.path.basename(old)) and time.time() - os.stat(old).st_mtime > UNUSED_S:
                            shutil.rmtree(old, ignore_errors=True)
                part = tempfile.mkdtemp(prefix="part-", dir=home)
                try:
                    build(part)
                except BaseException:
                    shutil.rmtree(part, ignore_errors=True)
                    raise
                if digest() != KEY:  # a source file was edited meanwhile: this process may use what it made, no other may
                    atexit.register(shutil.rmtree, part, ignore_errors=True)
                    return part
                os.rename(part, at)  # whole or not there
    return at
