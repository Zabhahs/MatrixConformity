#!/usr/bin/env python3
"""Run the server and module test suites side by side, longest first: the server suite one process per test
(per class where it has a class or module fixture), each module suite one process per class.

    python3 tools/run_checks.py                  every suite, one worker per processor
    python3 tools/run_checks.py server intake    only the suites named
    -j N            workers             -v       list every test id and outcome
    --json FILE     write ids, outcomes and seconds (its timings order the next run that names it)
    --serial        each suite as one process, one at a time (the baseline to compare with)
    --pg URL        add the suites server-pg and profile-pg: the server suite and the profile store's suite
                    again with every store on this PostgreSQL server (tools/local_pg.sh start)

Each unit gets its own temporary folder (TMPDIR), removed afterwards. UPROFILE_TEST_PG* pass through.
A folder with test_*.py files that no suite below covers stops the run: add it to PKGS or SUITES.
Separate processes can hide a fault that shows only through what an earlier test left behind: run
--serial, or the ordinary one-process command of a suite, before a release.
Never two runs at once on one checkout: modules/intake/tests/helpers.py makes a tmp folder inside it."""
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, sys, tempfile, time, unittest

# name: (directory to run in, start folder, top folder) as in `python3 -m unittest discover -s start -t top`
PKGS = ("exams consistency insights anima_animus raadsr soir aacs borderline pas qcae descent writeup polar "
        "intake babylonian jyotish visualizer/resolver visualizer/astrofait").split()
# a fourth entry names the test modules of a folder that discovery would not read as one suite
SUITES = {"server": ("server", "tests", "."), "server-pg": ("server", "tests", "."),
          "profile-pg": ("modules/profile", "uprofile/tests", "."),
          "sphere": ("modules/visualizer/astrofait", ".", None, "test_sphere")}
SUITES.update({p: ("modules", p + "/tests", ".") for p in PKGS})
SUITES.update({"profile": ("modules/profile", "uprofile/tests", "."),
               "structure": (".", "modules/structure/tests", None),
               "symbols": ("modules", "symbols/tests", None),
               "compare": (".", "tools/compare", None),
               "explorer": (".", "tools/explorer/tests", None)})
ROOT = os.environ.get("MC_CHECKS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


PG_URL = None


class Record(unittest.TextTestResult):
    rows = []

    def startTest(self, test):
        self._t = time.time()
        super().startTest(test)

    def _row(self, test, outcome):
        self.rows.append([test.id(), outcome, round(time.time() - getattr(self, "_t", time.time()), 3)])
        self._t = time.time()

    def addSuccess(self, t): super().addSuccess(t); self._row(t, "ok")
    def addSkip(self, t, why): super().addSkip(t, why); self._row(t, "skip: " + why)
    def addError(self, t, e): super().addError(t, e); self._row(t, "ERROR")
    def addFailure(self, t, e): super().addFailure(t, e); self._row(t, "FAIL")
    def addExpectedFailure(self, t, e): super().addExpectedFailure(t, e); self._row(t, "xfail")
    def addUnexpectedSuccess(self, t): super().addUnexpectedSuccess(t); self._row(t, "UNEXPECTED SUCCESS")

    def addSubTest(self, t, sub, err):
        super().addSubTest(t, sub, err)
        if err:
            self._row(sub, "FAIL")


def flatten(suite):
    for t in suite:
        yield from (flatten(t) if isinstance(t, unittest.TestSuite) else [t])


def child(mode, out, start, top, names):
    """In a fresh process, inside the suite's directory."""
    top = top or None
    sys.path.insert(0, os.getcwd())
    sys.path.insert(0, os.path.abspath(top or start))
    load = unittest.defaultTestLoader
    if names:
        suite = load.loadTestsFromNames(names)
    else:
        suite = load.discover(start, top_level_dir=top)
    if mode == "list":
        data = []
        for t in flatten(suite):
            c = type(t)
            mod = sys.modules[c.__module__]
            # a class or module fixture is set up once for its tests: those stay together
            shared = hasattr(mod, "setUpModule") or any(
                getattr(c, n).__func__ is not getattr(unittest.TestCase, n).__func__
                for n in ("setUpClass", "tearDownClass"))
            data.append([t.id(), c.__module__ + "." + c.__qualname__, shared])
        ok = True
    else:
        res = unittest.TextTestRunner(resultclass=Record, verbosity=1).run(suite)
        data = {"run": res.testsRun, "ok": res.wasSuccessful(), "rows": Record.rows}
        ok = res.wasSuccessful()
    with open(out, "w") as f:
        json.dump(data, f)
    return 0 if ok else 1


def spawn(work, mode, suite, names=()):
    cwd, start, top = SUITES[suite][:3]
    names = names or SUITES[suite][3:]
    tmp = tempfile.mkdtemp(dir=work)
    out = os.path.join(tmp, "result.json")
    env = dict(os.environ, TMPDIR=tmp)
    # what the test processes build once and copy (uprofile/tests/kept.py) outlives a unit, and this run
    env.setdefault("MC_TEST_KEPT", os.path.join(tempfile.gettempdir(), "mc-kept-%d" % os.getuid()))
    if PG_URL:  # --pg: only the -pg suites see the PostgreSQL server
        if suite.endswith("-pg"):  # UPROFILE_TEST_PG_TLS, when set, stays for this suite
            env.update(UPROFILE_TEST_PG=PG_URL, UPROFILE_TEST_PG_ALL="1")
        else:
            env = {k: v for k, v in env.items() if not k.startswith("UPROFILE_TEST_PG")}
    t = time.time()
    p = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", mode, out, start, top or "", *names],
                       cwd=os.path.join(ROOT, cwd), env=env, capture_output=True, text=True, errors="replace")
    secs = time.time() - t
    data = None
    if os.path.exists(out):
        with open(out) as f:
            data = json.load(f)
    shutil.rmtree(tmp, ignore_errors=True)
    return data, secs, p.stdout + p.stderr


def unlisted():
    """Folders under modules, server and tools that hold test_*.py files and are in no suite."""
    known = {os.path.normpath(os.path.join(c[0], c[1])) for c in SUITES.values()}
    out = []
    for top in ("modules", "server", "tools"):
        for d, dirs, files in os.walk(os.path.join(ROOT, top)):
            dirs[:] = [x for x in dirs if x not in ("node_modules", "build", "__pycache__")]
            rel = os.path.relpath(d, ROOT)
            if rel not in known and any(f.startswith("test_") and f.endswith(".py") for f in files):
                out.append(rel)
    return sorted(out)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("suites", nargs="*")
    a.add_argument("-j", type=int, default=os.cpu_count())
    a.add_argument("-v", action="store_true")
    a.add_argument("--json")
    a.add_argument("--times", help="a --json file of an earlier run: orders the units longest first")
    a.add_argument("--serial", action="store_true")
    a.add_argument("--pg", metavar="URL", help="also run the server suite with both stores on this PostgreSQL server")
    args = a.parse_args()
    global PG_URL
    PG_URL = args.pg
    suites = args.suites or [s for s in SUITES if not s.endswith("-pg")]
    if PG_URL:
        suites = suites + [s for s in ("server-pg", "profile-pg") if s not in suites]
    missing = unlisted()
    if missing:
        sys.exit("test folders that no suite covers (add them to PKGS or SUITES): " + ", ".join(missing))
    began = time.time()
    with tempfile.TemporaryDirectory(prefix="checks-") as work:
        if args.serial:
            units = [(s, "", []) for s in suites]
            workers = 1
        else:
            workers, units = args.j, []
            with cf.ThreadPoolExecutor(workers) as ex:
                for s, (data, _, log) in zip(suites, ex.map(lambda s: spawn(work, "list", s), suites)):
                    if not data:  # never let a suite that found no test count as passed
                        sys.exit("could not list %s:\n%s" % (s, log))
                    classes = {}
                    for tid, cls, shared in data:
                        # a module that fails to import is listed as unittest's _FailedTest: run the whole suite
                        unit = "" if cls.startswith("unittest.") else cls if shared or not s.startswith("server") else tid
                        classes.setdefault(unit, []).append(tid)
                    if "" in classes:
                        units.append((s, "", []))
                    else:
                        units += [(s, c, [c]) for c in classes]
        old = {}
        times = args.times or args.json
        if times and os.path.exists(times):
            with open(times) as f:
                old = json.load(f)["units"]
        # unknown units first, then by the time they took last
        units.sort(key=lambda u: -old.get(u[0] + " " + u[1], old.get(u[0].replace("-pg", "") + " " + u[1], 1e9)))
        rows, ran, bad, took = [], 0, [], {}
        with cf.ThreadPoolExecutor(workers) as ex:
            jobs = {ex.submit(spawn, work, "run", u[0], u[2]): u for u in units}
            for j in cf.as_completed(jobs):
                s, c, _ = jobs[j]
                data, secs, log = j.result()
                took[s + " " + c] = round(secs, 1)
                if data is None or not data["ok"]:
                    bad.append((s, c, log))
                if data:
                    ran += data["run"]
                    rows += [[s] + r for r in data["rows"]]
    for s, c, log in bad:
        print("=" * 70, "\nFAILED: %s %s\n%s" % (s, c, log))
    if args.v:
        for r in sorted(rows):
            print(*r)
    for s in suites:
        mine = [r for r in rows if r[0] == s]
        if not mine:
            bad.append((s, "", "no test ran"))
            print("FAILED: %s ran no test" % s)
        print("%-22s %4d results, %d skipped, %d bad" % (s, len(mine), sum(r[2].startswith("skip") for r in mine),
                                                         sum(r[2] in ("FAIL", "ERROR", "UNEXPECTED SUCCESS") for r in mine)))
    wall = time.time() - began
    print("Ran %d tests in %.1fs, %d workers, %d units, %s" % (ran, wall, workers, len(units),
                                                              "FAILED" if bad else "OK"))
    if args.json:
        with open(args.json, "w") as f:
            json.dump({"wall": round(wall, 1), "run": ran, "workers": workers, "units": took, "rows": rows}, f, indent=0)
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        sys.exit(child(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6:]))
    sys.exit(main())
