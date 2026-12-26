"""Run one tree (the old build or the working tree) through the comparison's tasks and write what it
produced. Started by compare.py, never by hand: python3 -P -B run_tree.py JOB.json (with
PYTHONHASHSEED=0 and TZ=UTC, so both trees iterate sets and read local time alike).

The job names the tree, the directory the inputs are read from (always the old build's tree, so both
trees get the same files), a work directory and the tasks. The fixed clock is installed before any
project code is imported. Only the tree's own code is imported (its server/, modules/ and
modules/profile/); nothing of the other tree.
"""
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixedclock  # noqa: E402

fixedclock.install()

JOB = json.load(open(sys.argv[1], encoding="utf-8"))
TREE, INPUTS, WORK = JOB["tree"], JOB["inputs"], JOB["work"]
for _p in (os.path.join(TREE, "modules", "profile"), os.path.join(TREE, "modules"), os.path.join(TREE, "server")):
    sys.path.insert(1, _p)
os.chdir(WORK)

import scenarios as S  # noqa: E402  (the comparison's own file, beside this one)
import examrunner  # noqa: E402,F401  (puts the tree's modules on sys.path)
from examrunner.app import App  # noqa: E402
from examrunner.config import Config  # noqa: E402
from examrunner import outputs  # noqa: E402

for _m in ("examrunner", "descent", "uprofile", "insights", "writeup"):
    _f = os.path.realpath(sys.modules[_m].__file__ if _m in sys.modules else __import__(_m).__file__)
    if not _f.startswith(os.path.realpath(TREE) + os.sep):
        raise SystemExit("%s was imported from %s, outside the tree %s" % (_m, _f, TREE))


def scrub(text):
    """Error text without the tree's own path, so both trees can be compared."""
    return str(text).replace(os.path.realpath(TREE), "<tree>").replace(TREE, "<tree>")


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, default=str)


def plain(obj):
    return json.loads(dumps(obj))


# ---- answering -----------------------------------------------------------------------------------
def pick(q, n):
    """The server tests' deterministic answer (server/tests/test_e2e.py pick)."""
    r = q["response"]
    if r.get("options"):
        return r["options"][n % len(r["options"])]["value"]
    t = r["type"]
    if t in ("integer", "number", "unanchored"):
        lo, hi = r.get("min", 0), r.get("max", 20)
        return int(lo + (n * 7) % (hi - lo + 1))
    return {"date": "2000-01-01", "time": "12:00"}.get(t, "an answer")


def alt(q, n):
    return pick(q, n + 1)


def low(q, n):
    r = q["response"]
    if r.get("options"):
        return r["options"][0]["value"]
    if r["type"] in ("integer", "number", "unanchored"):
        return r.get("min", 0)
    return pick(q, n)


def contradict(q, n):
    """Contradictory answers on items the consistency registry compares (server/tests/test_pipeline.py)."""
    opts = q["response"].get("options") or []
    if q["exam"] == "qcae":
        return 4
    if q["exam"] == "raadsr" and opts and opts[0]["value"] == "now_and_young":
        return "now_and_young"
    return pick(q, n)


# PASQ answers whose first-pole share per dimension falls where the primitive's rules matter (the '+' mark from the share
# plus_at, the pole cut first_pole_at of the instruments key): ei .65 (a leaning that is not strong), rf .45 (between the
# cut and one half), au .85 (strong); the other items as pick. The shares are read from the tree's own key.
SHARES = {"ei": 0.65, "rf": 0.45, "au": 0.85}
_rank = {}


def shares(q, n):
    if q["exam"] != "pasq":
        return pick(q, n)
    if not _rank:
        from pas import pasq
        count = {}
        for iid, it in sorted(pasq.load_key()["primitive"]["items"].items(), key=lambda x: int(x[0])):
            d = it["dimension"]
            _rank[iid] = (d, count.get(d, 0))
            count[d] = count.get(d, 0) + 1
        for iid, (d, r) in list(_rank.items()):
            _rank[iid] = (d, r, count[d])
    item = str(q["item"]).split(".")[-1]
    if item not in _rank or _rank[item][0] not in SHARES:
        return pick(q, n)
    d, r, total = _rank[item]
    want = "a" if r < round(SHARES[d] * total) else "b"
    for o in q["response"].get("options") or []:
        if str(o["value"]).lower() == want:
            return o["value"]
    return pick(q, n)


ANSWERS = {"pick": pick, "alt": alt, "low": low, "contradict": contradict, "shares": shares}
SKIPS = {
    None: lambda q, n: False,
    "every5": lambda q, n: n % 5 == 2,
    "supplements_only": lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith(("pasqbs.", "pasqc.")),
    "pasqc_only": lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith("pasqc."),
    "qcae_5": lambda q, n: q["exam"] == "qcae" and q["item"] == "5",
    "aacs_6": lambda q, n: q["exam"] == "aacs" and q["item"] == "6",
    "no_dcs": lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs."),
}


# ---- reading ---------------------------------------------------------------------------------------
def opened(snap, as_of=None):
    """Every take the gather keeps, each with the values its readers get: descent.gather.as_of_view, the
    gather's first step, in both trees. In the old build that is the stored values (with legacy fills, key
    observations and the dated Jyotish readings re-read); in the new build as_of_view opens every take
    through descent/passage.py open_take (essence.md, Build plan). Key by key, this is check 1."""
    if not snap:
        return None
    from descent.gather import as_of_view
    view = as_of_view(snap, as_of)
    out = {}
    for m, b in sorted((view.get("blocks") or {}).items()):
        out[m] = {"take": take_id(b), "values": b.get("values") or {},
                  "history": [{"take": take_id(h), "values": h.get("values") or {}} for h in b.get("history") or []]}
    return plain(out)


def kept(snap, as_of=None):
    """Every reading a take of a module whose group is done still stores although its home function gives back
    another value (descent/passage.py `disagreements`). The scorer keeps such a reading so that nothing is lost, and
    the outputs then do not move; this output shows it. Empty when nothing differs, and in a tree that has no
    `disagreements` (the old build: no group done, so every take stores its readings)."""
    if not snap:
        return None
    try:
        from descent import passage
    except ImportError:  # a tree before the passage (the old build)
        return {}
    fn = getattr(passage, "disagreements", None)
    return plain(fn(snap, as_of)) if fn else {}


def take_id(b):
    o = b.get("observation") or {}
    return [o.get("observation_id"), o.get("observed_at")]


def fidelity(snap, as_of=None):
    """Da'at's clarity.* keys and each module's retest and self-observer agreement."""
    from visualizer.resolver.resolve import daat_phase
    p = daat_phase(snap, as_of)
    out = {"flat": p["flat"], "modules": {}}
    for m in sorted((p["view"].get("blocks") or {})):
        row = {}
        for f in ("a_retest", "a_self_observer"):
            try:
                row[f] = getattr(p["daat"], f)(m)
            except Exception as e:  # recorded, so a change shows
                row[f] = "error: %s: %s" % (type(e).__name__, scrub(e))
        out["modules"][m] = row
    return plain(out)


def module_outputs(loose, strict, as_of=None):
    """In process, as the server reads: the gather of the loose snapshot, insights_full, the write-up in
    three formats, and resolve() on the strict snapshot with its explain and unresolved lists."""
    import writeup
    from visualizer.resolver.resolve import resolve
    g = outputs.gathered(loose, as_of)
    ins = outputs.insights_full(g)
    doc = outputs.writeup_doc(g, ins)
    try:  # a resolver failure is an output too (the server answers 500): recorded, and compared
        scene = json.dumps(resolve(strict, as_of=as_of), ensure_ascii=False, sort_keys=True, default=str)
    except Exception as e:
        scene = "error: %s: %s" % (type(e).__name__, scrub(e))
    return {
        "gather": ("json", plain(g.to_json())),
        "module_insights": ("text", dumps(ins)),
        "module_writeup_json": ("text", dumps(doc)),
        "module_writeup_md": ("text", writeup.markdown(doc)),
        "module_writeup_html": ("text", writeup.html_document(doc)),
        "module_scene": ("text", scene),
        "module_fidelity": ("json", fidelity(loose, as_of)),
    }


def output_check(checks, name):
    if isinstance(checks, (str, int)):
        return int(checks)
    if name.endswith("kept"):  # the readings a done group's take keeps although its function differs: with them
        name = name[:-len("kept")] + "readings"
    if name.startswith("module_") or name == "gather":
        return checks.get("module", checks.get("gather"))
    return checks.get(name)


def copy_store(src, dst):
    """A consistent copy of an SQLite store, write-ahead log included (sqlite3 backup)."""
    import sqlite3
    if os.path.exists(dst):
        os.remove(dst)
    a, b = sqlite3.connect(src), sqlite3.connect(dst)
    try:
        a.backup(b)
    finally:
        a.close()
        b.close()


class Run:
    def __init__(self, task):
        self.task = task
        self.dir = os.path.join(WORK, task["id"].replace("/", "_"))
        os.makedirs(self.dir, exist_ok=True)
        if task.get("seed_from"):
            for f in ("runner.sqlite", "profile.sqlite"):
                copy_store(os.path.join(task["seed_from"], f), os.path.join(self.dir, f))
        fixedclock.seed(task["rng"])
        self.app = App(self.config(self.dir))
        self.app.quiet = True
        self.token = None
        self.sessions = {}
        self.out = {}

    @staticmethod
    def config(d):
        server = os.path.join(TREE, "server")
        c = Config(db_path=os.path.join(d, "runner.sqlite"), profile_db_path=os.path.join(d, "profile.sqlite"),
                   dev_login=True, geocoder="static", timezone_provider="static",
                   static_places_file=os.path.join(server, "tests", "fixtures", "places.json"),
                   public_url="http://test.local")
        c.jyotish_drv, c.jyotish_ephe = os.path.join(TREE, "modules", "jyotish", "stub", "drv_stub.py"), "unused"
        c.babylonian_drv, c.babylonian_ephe = os.path.join(TREE, "modules", "babylonian", "stub", "drv_stub.py"), "unused"
        c.astrolog = None  # no chart sphere in either tree: scene.armillary is null
        c.sphere_cache = os.path.join(d, "spheres")
        return c

    def record(self, label, name, kind, value):
        check = output_check(self.task["checks"], name)
        if check is None:
            return
        self.out["%s/%s" % (label, name)] = {"check": check, "kind": kind, "value": value}

    def call(self, method, path, body=None, query=None):
        headers = {"Authorization": "Bearer " + self.token} if self.token else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    @staticmethod
    def wire(status, body):
        """The response as the HTTP handler writes it (examrunner.app make_handler), with its status."""
        text = body["_text"] if "_text" in body else json.dumps(body, ensure_ascii=False)
        return "%d\n%s" % (status, text)

    def must(self, what, st, body):
        if st >= 400:
            raise RuntimeError("%s: %d %s" % (what, st, dumps(body)[:400]))

    def subject(self):
        return self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    # ---- steps ----
    def step(self, s):
        do = s["do"]
        if do == "clock":
            fixedclock.set_clock(s["at"])
        elif do == "login":
            st, out = self.call("POST", "/api/auth/dev", {"subject": s["subject"]})
            self.must("login", st, out)
            self.token = out["token"]
            if self.task.get("seed_from") and not self.app.store.has_subject(self.subject()):
                raise RuntimeError("the store copied from the old build does not hold this account's profile")
        elif do == "birth":
            st, out = self.call("PUT", "/api/me/birth", s["body"])
            self.must("birth", st, out)
            self.record("birth", "finish", "text", self.wire(st, out))
        elif do == "about":
            st, out = self.call("PUT", "/api/me/demographics", s["body"])
            self.must("about", st, out)
        elif do == "session":
            self.session(s)
        elif do == "explain":
            sid = self.sessions[s["session"]]
            st, state = self.call("GET", "/api/exam-sessions/%s" % sid)
            self.must("session state", st, state)
            f = state["follow_ups"][s["index"]]
            st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": "It changed."})
            self.record("explain_" + s["session"], "explain", "text", self.wire(st, out))
        elif do == "seed_take":
            self.seed_take(s)
        elif do == "writing":
            self.writing(s)
        elif do == "read":
            self.read(s)
        else:
            raise ValueError("unknown step %r" % do)

    def session(self, s):
        answer, skip = ANSWERS[s["answer"]], SKIPS[s["skip"]]
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": s["exams"]})
        self.must("create session", st, xs)
        sid = xs["session_id"]
        self.sessions[s["label"]] = sid
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"]}
            if skip(q, n):
                body["skip"] = True
            else:
                body["answer"] = answer(q, n)
                if q.get("part_b"):
                    body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.must("answer %s %s" % (q["exam"], q["item"]), st, nxt)
            n += 1
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.record(s["label"], "finish", "text", self.wire(st, fin))

    def seed_take(self, s):
        from anima_animus.scorer import score
        with open(os.path.join(INPUTS, s["fixture"]), encoding="utf-8") as f:
            doc = json.load(f)
        at = fixedclock.clock().strftime("%Y-%m-%dT%H:%M:%SZ")
        doc["observed_at"] = at
        doc["observers"] = [{"observer_id": "observer_%d" % i, "observed_at": at,
                             "answers": {"aa_pol_obs_%d" % k: (k + i) % 5 + 1 for k in range(1, 7)}}
                            for i in range(1, s["observers"] + 1)]
        entry = score(doc)
        entry.pop("history", None)
        entry["observation"]["observation_id"] = s["id"]
        entry["observation"].pop("retake_count", None)
        self.app.store.append(self.subject(), s["module"], entry)

    def writing(self, s):
        """The person's writing, through the profile store's ingest (no server path exists for it): an intake store
        made from the journal fixture, its `intake stats --journal` document (with each writer's entries, where the
        tree's command gives them: `--entries`), and the chat export manifest."""
        import contextlib
        import inspect
        import io
        from intake import cli as icli
        istore = os.path.join(self.dir, "intake_store")
        with contextlib.redirect_stdout(io.StringIO()):
            icli.main(["--store", istore, "ingest", os.path.join(INPUTS, s["journal"]), "--source", "journal",
                       "--tz", "UTC"])
        from intake.store import Store as IntakeStore
        st = IntakeStore(istore)
        try:
            entries = "entries" in inspect.signature(icli.journal_stats).parameters
            doc = icli.journal_stats(st, None, None, True) if entries else icli.journal_stats(st)
        finally:
            st.close()
        subject = self.subject()
        self.app.store.ingest(plain(doc), kind="journal", subject_id=subject)
        self.app.store.ingest(load_input(s["manifest"]), kind="intake", subject_id=subject)

    def read(self, s):
        label, as_of = s["label"], s.get("as_of")
        q = {"as_of": as_of} if as_of else {}
        if s.get("http"):
            for name, path, extra in (("insights", "/api/me/insights", {}), ("writeup_json", "/api/me/writeup", {}),
                                      ("writeup_md", "/api/me/writeup", {"format": "md"}),
                                      ("writeup_html", "/api/me/writeup", {"format": "html"}),
                                      ("scene", "/api/me/scene", {}), ("profile", "/api/me/profile", {})):
                st, out = self.call("GET", path, query=dict(q, **extra))
                self.record(label, name, "text", self.wire(st, out))
            st, out = self.call("GET", "/api/me/export", query=q)
            self.record(label, "export", "json", plain({"status": st, "body": out}))
        subject = self.subject()
        loose = self.app.store.snapshot(subject, as_of, strict=False)
        strict = self.app.store.snapshot(subject, as_of, strict=True)
        if s.get("readings"):
            self.record(label, "readings", "json", opened(loose, as_of))
            self.record(label, "kept", "json", kept(loose, as_of))
        if s.get("module") and loose is not None:
            for name, (kind, value) in module_outputs(loose, strict, as_of).items():
                self.record(label, name, kind, value)
        if s.get("readback"):
            self.readback(label, as_of)

    def readback(self, label, as_of):
        """The export read back into an empty store (uprofile ingest of the export's profile), then every
        output again from that store (check 5)."""
        from uprofile.store import Store
        st, ex = self.call("GET", "/api/me/export", query={"as_of": as_of} if as_of else {})
        self.must("export", st, ex)
        path = os.path.join(self.dir, "readback.sqlite")
        if os.path.exists(path):
            os.remove(path)
        store = Store(path)
        try:
            store.ingest(json.loads(json.dumps(ex["profile"])), kind="snapshot")
            subject = ex["profile"]["subject_id"]
            loose = store.snapshot(subject, as_of, strict=False)
            strict = store.snapshot(subject, as_of, strict=True)
        finally:
            store.close()
        self.record(label, "readback_readings", "json", opened(loose, as_of))
        self.record(label, "readback_kept", "json", kept(loose, as_of))
        for name, (kind, value) in module_outputs(loose, strict, as_of).items():
            self.record(label, "readback_" + name.replace("module_", ""), kind, value)


def run_scenario(task):
    r = Run(task)
    try:
        for s in task["steps"]:
            r.step(s)
    except Exception as e:
        r.out["error"] = {"check": output_check(task["checks"], "finish") or 0, "kind": "text",
                          "value": "%s: %s" % (type(e).__name__, scrub(e))}
        r.log = scrub(traceback.format_exc())
    r.app.db.close()
    if task.get("save_to"):
        os.makedirs(task["save_to"], exist_ok=True)
        for f in ("runner.sqlite", "profile.sqlite"):
            copy_store(os.path.join(r.dir, f), os.path.join(task["save_to"], f))
    return {"outputs": r.out, "log": getattr(r, "log", None)}


def load_input(rel):
    with open(os.path.join(INPUTS, rel), encoding="utf-8") as f:
        return json.load(f)


def run_samples(task):
    """Check 2: the outputs over the sample profiles and the insights fixtures (old-style takes);
    check 4: the old Jyotish take of sample_full read at later dates."""
    fixedclock.set_clock(S.READ_AT)
    out = {}

    def put(pid, as_of, check, snap):
        try:
            res = module_outputs(snap, snap, as_of)
            res["readings"] = ("json", opened(snap, as_of))
            res["kept"] = ("json", kept(snap, as_of))
        except Exception as e:
            res = {"error": ("text", "%s: %s" % (type(e).__name__, scrub(e)))}
        for name, (kind, value) in res.items():
            out["%s/%s" % (pid, name)] = {"check": check, "kind": kind, "value": value}

    for pid, rel in S.SAMPLE_PROFILES.items():
        put(pid, None, 2, load_input(rel))
    pid, base, intake = S.SAMPLE_WITH_INTAKE
    snap = load_input(base)
    snap["modules"]["intake"] = load_input(intake)
    put(pid, None, 2, snap)
    for pid, as_of in S.SAMPLE_AS_OF:
        put("%s_at_%s" % (pid, as_of), as_of, 4, load_input(S.SAMPLE_PROFILES[pid]))
    return {"outputs": out, "log": None}


def run_charts(task):
    """Check 6: the six dated Jyotish readings on every boundary date, and each chart take's opened
    values (sade_sati_cycles among them), for the sample charts, the engine fixture and a chart the
    server computed."""
    from descent.gather import as_of_view
    from uprofile.store import Store
    out = {}
    sources = {}  # name -> function(date or None) -> snapshot dated that day
    for pid, rel in S.CHART_SAMPLES.items():
        snap = load_input(rel)
        snap = dict(snap, modules={"jyotish": snap["modules"]["jyotish"]})
        sources[pid] = lambda d, snap=snap: snap if d is None or d >= snap["as_of"] else None
        early = json.loads(json.dumps(snap))  # the same chart, observed at birth: every date is on or after it
        early["modules"]["jyotish"]["observation"]["observed_at"] = "1990-01-01T20:00:00Z"
        sources[pid + "_observed_at_birth"] = lambda d, early=early: early if d is None else dict(early, as_of=d)
    fx = load_input(S.CHART_ENGINE_FIXTURE)
    stores = []

    def from_store(path, subject):
        def snap(d):
            st = Store(path)
            try:
                return st.snapshot(subject, d, strict=False)
            finally:
                st.close()
        return snap

    for pid, obs_at in (("engine_fixture", fx["current"]["as_of"] + "T00:00:00Z"),
                        ("engine_fixture_observed_at_birth", "1990-01-02T00:00:00Z")):
        path = os.path.join(WORK, pid + ".sqlite")
        if os.path.exists(path):
            os.remove(path)
        fixedclock.set_clock(obs_at)
        store = Store(path)
        try:
            store.ingest(json.loads(json.dumps(fx)), kind="jyotish", subject_id="chart-" + pid, observed_at=obs_at)
        finally:
            store.close()
        sources[pid] = from_store(path, "chart-" + pid)
    r = Run({"id": "charts_server", "rng": "charts_server", "checks": "6"})
    for s in [{"do": "clock", "at": S.D[0]}, {"do": "login", "subject": "chart"}, {"do": "birth", "body": S.SEATTLE_FULL}]:
        r.step(s)
    sources["server_seattle"] = from_store(r.app.cfg.profile_db_path, r.subject())
    r.app.db.close()
    fixedclock.set_clock(S.READ_AT)
    for pid, snap_at in sources.items():
        out["%s/opened" % pid] = {"check": 6, "kind": "json", "value": (opened(snap_at(None)) or {}).get("jyotish")}
        rows = {}
        for d in task["dates"]:
            try:
                snap = snap_at(d)
                v = as_of_view(snap, d) if snap else {}
                vals = ((v.get("blocks") or {}).get("jyotish") or {}).get("values") or {}
                rows[d] = {k: vals.get(k) for k in sorted(vals) if k in S.DATED_KEYS or "sade_sati" in k}
            except Exception as e:
                rows[d] = "error: %s: %s" % (type(e).__name__, scrub(e))
        out["%s/dated" % pid] = {"check": 6, "kind": "json", "value": plain(rows)}
    return {"outputs": out, "log": None}


def main():
    results = {}
    for task in JOB["tasks"]:
        fn = {"scenario": run_scenario, "samples": run_samples, "charts": run_charts}[task["kind"]]
        try:
            results[task["id"]] = fn(task)
        except Exception as e:
            results[task["id"]] = {"outputs": {"error": {"check": 0, "kind": "text",
                                                         "value": "%s: %s" % (type(e).__name__, scrub(e))}},
                                   "log": scrub(traceback.format_exc())}
        sys.stderr.write("  %s: %s done\n" % (os.path.basename(TREE.rstrip("/")) or TREE, task["id"]))
    with open(JOB["out"], "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, sort_keys=True)


if __name__ == "__main__":
    main()
