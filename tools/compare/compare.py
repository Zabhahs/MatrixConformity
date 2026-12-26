#!/usr/bin/env python3
"""The before-and-after comparison of docs/design/essence.md section 10.

Runs the old build (commit 747e637, branch claude/pre-reduction-build, extracted to a directory) and
the working tree through the same inputs with a fixed clock, then prints every difference that is not
in allowed.json, and PASS or FAIL. Run from the repository root:

    python3 tools/compare/compare.py                 # every check
    python3 tools/compare/compare.py --check 1 --check 3
    python3 tools/compare/compare.py --reuse-old     # reuse the old build's recorded outputs

Checks: 1 every reading key by key (battery and variants); 2 outputs over the sample profiles, the
insights fixtures and the battery profiles; 3 end to end through the server; 4 the sequences;
5 an old store read by the working tree, and an export read back into an empty store; 6 the running
periods and Sade Sati cycles on every boundary date. Exit status 0 on PASS, 1 on FAIL.
"""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import jsondiff  # noqa: E402
import scenarios as S  # noqa: E402

OLD_COMMIT = "747e637906eb35d30b1eedb52cb655a78e4735be"  # branch claude/pre-reduction-build; ee50738 before the Hod move
DEFAULT_BEFORE = os.environ.get("MC_COMPARE_BEFORE") or "/tmp/claude-0/s/459751242621/scratchpad/reduce/before"
MARKER = ".compare-before"
CODE_DIRS = ("server", "modules")


# ---- the old build's tree ------------------------------------------------------------------------
def git(*args, **kw):
    return subprocess.run(["git", "-C", REPO] + list(args), check=True, capture_output=True, **kw).stdout


def extract(before):
    os.makedirs(before)
    data = git("archive", OLD_COMMIT)
    subprocess.run(["tar", "-x", "-C", before], input=data, check=True)
    with open(os.path.join(before, MARKER), "w") as f:
        f.write(OLD_COMMIT + "\n")


def check_before(before, rebuild=False):
    """The directory holds commit 747e637's server/ and modules/ exactly (no file changed, none missing,
    no extra source file); extracted when missing. -> None, or the reason it is not that tree."""
    if not os.path.isdir(before):
        print("extracting %s into %s" % (OLD_COMMIT[:7], before))
        extract(before)
    rows = [ln.split(None, 3) for ln in git("ls-tree", "-r", OLD_COMMIT, "--", *CODE_DIRS).decode().splitlines()]
    want = {r[3]: r[2] for r in rows if r[1] == "blob"}
    missing = [p for p in want if not os.path.isfile(os.path.join(before, p))]
    have = [p for p in want if p not in missing]
    got = git("hash-object", "--stdin-paths", input="\n".join(os.path.join(before, p) for p in have).encode()).decode().split()
    changed = [p for p, h in zip(have, got) if want[p] != h]
    extra = []
    for d in CODE_DIRS:
        for root, dirs, files in os.walk(os.path.join(before, d)):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), before)
                if rel not in want and f.endswith((".py", ".json", ".sql")):
                    extra.append(rel)
    if not (missing or changed or extra):
        return None
    why = "missing %d, changed %d, extra %d (e.g. %s)" % (len(missing), len(changed), len(extra),
                                                          (missing + changed + extra)[:3])
    if rebuild and os.path.isfile(os.path.join(before, MARKER)):
        print("rebuilding %s: %s" % (before, why))
        shutil.rmtree(before)
        extract(before)
        return check_before(before)
    return why


# ---- check 6's dates ----------------------------------------------------------------------------
def boundary_dates(before):
    """Every start and end in the input charts' lists, with the day before and the day after, and the
    dates the audit read (essence.md section 6)."""
    def load(rel):
        with open(os.path.join(before, rel), encoding="utf-8") as f:
            return json.load(f)
    days = {"2026-12-10", "2027-03-01", "2028-06-01", "2031-01-01"}
    fx = load(S.CHART_ENGINE_FIXTURE)
    for k in ("mahadashas", "antardashas_in_current_md", "pratyantardashas_in_current_ad", "saturn_transits",
              "sade_sati_cycles"):
        for row in fx.get(k) or []:
            days.update(v for v in (row.get("start"), row.get("end")) if v)
    days.update(fx["current"].get("pratyantardasha_window") or [])
    for rel in S.CHART_SAMPLES.values():
        ex = load(rel)["modules"]["jyotish"].get("extra") or {}
        for row in ex.get("sade_sati_cycles") or []:
            days.update(v for v in (row.get("start"), row.get("end")) if v)
        days.update((ex.get("current") or {}).get("pratyantardasha_window") or [])
    out = set()
    for d in days:
        x = dt.date.fromisoformat(d[:10])
        for n in (-1, 0, 1):
            y = x + dt.timedelta(days=n)
            if y >= dt.date(1990, 1, 2):
                out.add(y.isoformat())
    return sorted(out)


# ---- tasks ----------------------------------------------------------------------------------------
def scenario_checks(sc):
    c = sc["checks"]
    return {int(c)} if isinstance(c, (str, int)) else set(c.values())


def tasks_for(checks, only, before):
    tasks, prefixes = [], []
    for sid, sc in S.SCENARIOS.items():
        if (only and sid not in only) or not (scenario_checks(sc) & checks):
            continue
        t = {"kind": "scenario", "id": sid, "steps": sc["steps"], "checks": sc["checks"], "rng": sid}
        if sc.get("prefix"):
            prefixes.append({"kind": "scenario", "id": sid + "__prefix", "steps": sc["prefix"], "checks": {},
                             "rng": sid + "__prefix"})
            t["seed_from"] = sid + "__prefix"  # resolved to the saved stores' directory
            t["rng"] = sid + "__suffix"
        tasks.append(t)
    if checks & {2, 4} and (not only or "samples" in only):
        tasks.append({"kind": "samples", "id": "samples"})
    if 6 in checks and (not only or "charts" in only):
        tasks.append({"kind": "charts", "id": "charts", "dates": boundary_dates(before)})
    return prefixes, tasks


def fingerprint(task):
    h = hashlib.sha256()
    for f in ("run_tree.py", "scenarios.py", "fixedclock.py"):
        with open(os.path.join(HERE, f), "rb") as fh:
            h.update(fh.read())
    h.update(json.dumps(task, sort_keys=True).encode())
    return h.hexdigest()


def run_job(tree, before, work, task, out):
    os.makedirs(work, exist_ok=True)
    job = {"tree": tree, "inputs": before, "work": work, "tasks": [task], "out": out}
    jf = out + ".job.json"
    with open(jf, "w", encoding="utf-8") as f:
        json.dump(job, f)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/tmp"), "TZ": "UTC",
           "LANG": "C.UTF-8", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1",
           "PYTHONIOENCODING": "utf-8"}
    t0 = time.time()
    p = subprocess.run([sys.executable, "-P", "-B", os.path.join(HERE, "run_tree.py"), jf], env=env, cwd=work,
                       capture_output=True, text=True)
    if p.returncode != 0 or not os.path.isfile(out):
        raise RuntimeError("the %s run of %s failed:\n%s" % (tree, task["id"], p.stderr[-4000:]))
    with open(out, encoding="utf-8") as f:
        res = json.load(f)[task["id"]]
    return res, time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", type=int, action="append", choices=range(1, 7), help="run only these checks")
    ap.add_argument("--scenario", action="append", help="run only these scenarios (or samples, charts)")
    ap.add_argument("--before", default=DEFAULT_BEFORE, help="the old build's tree (extracted when missing)")
    ap.add_argument("--rebuild-before", action="store_true", help="re-extract the old tree if it is not commit 747e637")
    ap.add_argument("--after", default=REPO, help="the tree to compare (default: this working tree)")
    ap.add_argument("--results", help="where outputs are recorded (default: compare-results beside --before)")
    ap.add_argument("--reuse-old", action="store_true", help="reuse the old build's recorded outputs when the tool is unchanged")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args(argv)
    t_start = time.time()
    before, after = os.path.abspath(a.before), os.path.abspath(a.after)
    why = check_before(before, a.rebuild_before)
    if why:
        print("FAIL: %s is not commit %s's tree: %s" % (before, OLD_COMMIT[:7], why))
        return 2
    results = os.path.abspath(a.results or os.path.join(os.path.dirname(before), "compare-results"))
    work = os.path.join(results, "work")
    if os.path.isdir(work):
        shutil.rmtree(work)
    for d in ("old", "new", "seeds"):
        os.makedirs(os.path.join(results, d), exist_ok=True)
    checks = set(a.check or range(1, 7))
    prefixes, tasks = tasks_for(checks, set(a.scenario or ()), before)
    with open(os.path.join(HERE, "allowed.json"), encoding="utf-8") as f:
        rules = json.load(f)["allowed"]

    pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.jobs))
    # 1. prefixes: the old build alone writes the stores a scenario continues from
    seeds = {}
    futs = {pool.submit(run_job, before, before, os.path.join(work, "old", p["id"]),
                        dict(p, save_to=os.path.join(results, "seeds", p["id"])),
                        os.path.join(work, "old", p["id"] + ".out.json")): p for p in prefixes}
    for fu in concurrent.futures.as_completed(futs):
        p = futs[fu]
        res, _ = fu.result()
        if "error" in res["outputs"]:
            print("FAIL: the old build's prefix %s failed: %s\n%s" % (p["id"], res["outputs"]["error"]["value"], res["log"]))
            return 1
        seeds[p["id"]] = os.path.join(results, "seeds", p["id"])
    # 2. every task on both trees
    jobs = {}
    for t in tasks:
        if t.get("seed_from"):
            t = dict(t, seed_from=seeds[t["seed_from"]])
        for side, tree in (("old", before), ("new", after)):
            rec = os.path.join(results, side, t["id"] + ".json")
            fp = fingerprint(dict(t, seed_from=bool(t.get("seed_from"))))
            if side == "old" and a.reuse_old and os.path.isfile(rec):
                with open(rec, encoding="utf-8") as f:
                    saved = json.load(f)
                if saved.get("fingerprint") == fp and not t.get("seed_from"):
                    jobs[(side, t["id"])] = saved["result"]
                    continue
            jobs[(side, t["id"])] = pool.submit(run_job, tree, before, os.path.join(work, side, t["id"]), t,
                                                os.path.join(work, side, t["id"] + ".out.json"))
    out = {}
    for (side, tid), fu in jobs.items():
        if isinstance(fu, dict):
            out[(side, tid)] = fu
            continue
        res, secs = fu.result()
        out[(side, tid)] = res
        t = next(x for x in tasks if x["id"] == tid)
        with open(os.path.join(results, side, tid + ".json"), "w", encoding="utf-8") as f:
            json.dump({"fingerprint": fingerprint(dict(t, seed_from=bool(t.get("seed_from")))), "seconds": round(secs, 1),
                       "result": res}, f, ensure_ascii=False, sort_keys=True)
    pool.shutdown()

    # 3. compare
    report, n_out, allowed_seen = [], 0, {}
    for t in tasks:
        old, new = out[("old", t["id"])], out[("new", t["id"])]
        ids = sorted(set(old["outputs"]) | set(new["outputs"]))
        for oid in ids:
            o, n = old["outputs"].get(oid), new["outputs"].get(oid)
            check = (o or n)["check"]
            if check not in checks and check != 0:
                continue
            n_out += 1
            full = "%s/%s" % (t["id"], oid)
            lines, allowed = jsondiff.compare_output(o, n, jsondiff.rules_for(rules, check, full))
            for name, _ in allowed:
                allowed_seen[name] = allowed_seen.get(name, 0) + 1
            if lines:
                report.append("[check %d] %s" % (check, full))
                report += ["    " + ln for ln in lines]
        for o_id, n_id in S.SCENARIOS.get(t["id"], {}).get("cross", ()):
            o, n = old["outputs"].get(o_id), new["outputs"].get(n_id)
            check = (o or n or {}).get("check", 0)
            if check not in checks:
                continue
            n_out += 1
            full = "%s/%s (old) against %s (new)" % (t["id"], o_id, n_id)
            lines, allowed = jsondiff.compare_output(o, n, jsondiff.rules_for(rules, check, "%s/%s" % (t["id"], n_id)))
            for name, _ in allowed:
                allowed_seen[name] = allowed_seen.get(name, 0) + 1
            if lines:
                report.append("[check %d] %s" % (check, full))
                report += ["    " + ln for ln in lines]
        for side, res in (("old", old), ("new", new)):
            if res.get("log"):
                report.append("[%s build log] %s\n%s" % (side, t["id"], res["log"]))
    text = "\n".join(report)
    with open(os.path.join(results, "report.txt"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    if report:
        print(text)
    for name, k in sorted(allowed_seen.items()):
        print("allowed: %s (%d set aside)" % (name, k))
    n_diff = sum(1 for ln in report if ln.startswith("[check"))
    print("%s: checks %s, %d tasks, %d outputs compared, %d with differences, %.0f s; outputs in %s"
          % ("PASS" if not report else "FAIL", ",".join(map(str, sorted(checks))), len(tasks), n_out, n_diff,
             time.time() - t_start, results))
    return 0 if not report else 1


if __name__ == "__main__":
    sys.exit(main())
