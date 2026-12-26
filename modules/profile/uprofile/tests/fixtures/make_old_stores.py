"""Makes the two old stores of test_readings.py (OldStores) and what each reads as, from the code of another commit.

    python3 -I make_old_stores.py store TREE OUT.sqlite [essence]   # write a store with the code of TREE
    python3 -I make_old_stores.py outputs TREE STORE.sqlite         # print what TREE's code reads out of a store, as JSON

TREE is a folder holding `modules/` as of a commit (git archive COMMIT modules | tar -x -C TREE). The two fixtures were
made so:

    old_store_before_step.sqlite   commit fc438b1 (the commit before the readings table), `essence`: each take stores only
                                   what the group's function does not work out (descent.passage.stored_part)
    old_store_old_build.sqlite     commit 747e637 (the build before the storage reduction): each take stores every reading
    old_store_expected.json        `outputs` of the fc438b1 code on each of the two, the way they read before migration 3

Both files are in rollback-journal mode (journal_mode=DELETE): the generator leaves them so, and reading one makes no
-shm or -wal file.

Three subjects, each with a QCAE take (two for one of them), an AACS take, a Jyotish and a Babylonian chart, and an
About-you key observation. Nothing here names a station or a path.
"""
import json
import os
import subprocess
import sys

MODE, TREE = sys.argv[1], os.path.abspath(sys.argv[2])
AS_OF = "2026-12-10"
sys.path[:0] = [os.path.join(TREE, "modules", "profile"), os.path.join(TREE, "modules")]
FIX = os.path.join(TREE, "modules", "profile", "uprofile", "tests", "fixtures")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def make(out, essence):
    from uprofile import db
    from uprofile.ingest import ingest
    from uprofile.registry import Registry
    from qcae import scoring as qs
    from aacs import scoring as acs
    if essence:
        from descent import passage
    conn = db.open_store(out)
    reg = Registry(conn)

    def put(subject, module, take, kind="observation", **kw):
        if essence:
            take = dict(take, values=passage.stored_part(module, take))
        ingest(conn, reg, take, kind, subject, module=module, **kw)

    for i, subject in enumerate(("A", "B", "C")):
        for n, shift in enumerate((0, 1) if subject == "A" else (i,)):
            doc = load(os.path.join(TREE, "modules", "qcae", "tests", "fixtures", "responses_example.json"))
            doc["qcae"] = {k: (v if k.startswith("_") else max(1, min(4, v - shift))) for k, v in doc["qcae"].items()}
            at = "2026-12-0%dT10:00:00Z" % (1 + 2 * n + i)
            e = qs.score(doc, observed_at=at, source="in_app")
            e["observation"]["observation_id"] = "qcae-%s-%d" % (subject, n)
            e["observation"].pop("retake_count", None)
            put(subject, "qcae", e)
        adoc = load(os.path.join(TREE, "modules", "aacs", "tests", "fixtures", "responses_example.json"))
        adoc["aacs"] = {k: (v if k.startswith("_") else max(1, min(6, v + i))) for k, v in adoc["aacs"].items()}
        e = acs.score(adoc, observed_at="2026-12-04T10:00:00Z", source="in_app", observation_id="aacs-%s" % subject)
        put(subject, "aacs", e)
        ingest(conn, reg, load(os.path.join(FIX, "jyotish_engine_synthetic.json")), "jyotish", subject,
               observed_at="2026-12-05T10:00:00Z")
        ingest(conn, reg, load(os.path.join(FIX, "babylonian_engine_synthetic.json")), "babylonian", subject,
               observed_at="2026-12-05T10:00:00Z")
        ingest(conn, reg, {"observation": {"observation_id": "about-%s" % subject, "observed_at": "2026-12-01T09:00:00Z",
                                           "rater": "self", "source": "in_app", "instrument": "about you"},
                           "values": {"subject.gender_identity": ("woman", "man", "non-binary")[i]}},
               "observation", subject, module="subject")
    conn.commit()
    # the store is a fixture kept in git: rollback-journal mode, so that reading it makes no -shm or -wal file beside it
    conn.execute("PRAGMA journal_mode=DELETE")
    conn.close()


def outputs(store):
    """What the code of TREE reads out of the store: the profile snapshot of each subject, every current value, the pivot
    and one population question, as JSON text (its own command line, so the code is the code of TREE)."""
    def cli(*args):
        r = subprocess.run([sys.executable, "-m", "uprofile", "--db", store] + list(args),
                           cwd=os.path.join(TREE, "modules", "profile"), capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path[:2])))
        if r.returncode != 0:
            raise SystemExit("uprofile %s: %s" % (" ".join(args), r.stderr))
        return json.loads(r.stdout)
    res = {}
    for s in ("A", "B", "C"):
        snap = cli("export", "--subject", s, "--as-of", AS_OF, "--loose")
        for k in ("snapshot_id", "exported_at", "generated_at"):
            snap.pop(k, None)
        res["export " + s] = snap
    res["current"] = cli("query", "--current", "--as-of", AS_OF, "--format", "json")
    res["pivot qcae"] = cli("query", "--pivot", "qcae", "--as-of", AS_OF, "--format", "json")
    res["population qcae.cognitive"] = cli("query", "--population", "qcae.cognitive", "--as-of", AS_OF, "--format", "json")
    return res


if __name__ == "__main__":
    if MODE == "store":
        make(os.path.abspath(sys.argv[3]), len(sys.argv) > 4 and sys.argv[4] == "essence")
    else:
        json.dump(outputs(os.path.abspath(sys.argv[3])), sys.stdout, ensure_ascii=False, sort_keys=True, indent=1)
