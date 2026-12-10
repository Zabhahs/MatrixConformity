"""Shared test helpers. All fixtures are synthetic (invented names and +1555 numbers)."""
import contextlib
import io
import json
import os
import shutil

from intake import cli
from intake.store import Store

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
TMP = os.path.join(HERE, "tmp")


def fresh(name):
    d = os.path.join(TMP, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d, exist_ok=True)
    return d


def run(store, *args):
    """Run the CLI; return stdout."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cli.main(["--store", store] + [str(a) for a in args])
    assert rc == 0
    return buf.getvalue()


def run_json(store, *args):
    return json.loads(run(store, *args))


def jload(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def readtext(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def readjsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def fx(*parts):
    return os.path.join(FIX, *parts)


def log(store, source, speaker):
    with open(os.path.join(store, "sources", source, "speakers", speaker + ".jsonl"), encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def speakers(store, source):
    with open(os.path.join(store, "sources", source, "source.json"), encoding="utf-8") as f:
        return {s["speaker"]: s for s in json.load(f)["speakers"]}


def rows(store, sql, args=()):
    st = Store(store)
    try:
        return [dict(r) for r in st.db.execute(sql, args)]
    finally:
        st.close()


def standard_store(name):
    """iMessage + SMS + Facebook of the same two invented people, with the actor map applied."""
    s = fresh(name)
    run(s, "ingest", fx("imessage"), "--source", "imsg", "--tz", "America/New_York")
    run(s, "ingest", fx("sms.xml"), "--source", "sms", "--tz", "America/New_York")
    run(s, "ingest", fx("facebook"), "--source", "fb", "--tz", "America/New_York")
    run(s, "actors", "apply", fx("actors.yaml"))
    return s
