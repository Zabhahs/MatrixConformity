"""Storage layout comparison: the same observations stored four ways in SQLite, sizes in bytes.

The observations are every take (history included) of the snapshots given, copied for N
subjects. Module `extra` blocks are left out of every layout (they are the same JSON in each).

  narrow  this store: observation header rows + value(observation_id, axis_id, num, txt, jsn) WITHOUT ROWID,
          categorical values as level indexes
  eav     one row per value: (subject, module, observed_at, key, value as JSON text), keyed by
          (subject, key, observed_at)
  json    one row per observation: header columns + values as one JSON object
  wide    one table per module, one column per key, one row per take
"""
import json
import os
import sqlite3
import tempfile

from .registry import Registry, load_data


def _observations(snapshots):
    out = []
    for snap in snapshots:
        for module, block in (snap.get("modules") or {}).items():
            takes = list(block.get("history") or []) + [{"observation": block.get("observation") or {},
                                                          "values": block.get("values") or {}}]
            for t in takes:
                out.append((module, t["observation"], t["values"]))
    return out


def _size(build):
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    try:
        conn = sqlite3.connect(path)
        build(conn)
        conn.commit()
        conn.execute("VACUUM")
        n = conn.execute("PRAGMA page_count").fetchone()[0] * conn.execute("PRAGMA page_size").fetchone()[0]
        conn.close()
        return n
    finally:
        os.remove(path)


def run(snapshots, subjects=1000):
    obs = _observations(snapshots)
    # axis ids and levels from the registry, through a throwaway store
    from . import db
    tmp = sqlite3.connect(":memory:")
    tmp.row_factory = sqlite3.Row
    db.migrate(tmp)
    from .registry import sync
    sync(tmp, load_data())
    reg = Registry(tmp)
    head = ("observed_at", "confidence", "retake_count", "rater", "source", "instrument", "items_answered", "items_total")

    def hdr(o):
        return tuple(o.get(h) for h in head) + (json.dumps({k: v for k, v in o.items() if k not in head}) or None,)

    def narrow(c):
        c.execute("CREATE TABLE observation (id INTEGER PRIMARY KEY, subject_id INTEGER, module TEXT, observed_at TEXT, "
                  "confidence REAL, retake_count INTEGER, rater TEXT, source TEXT, instrument TEXT, items_answered INTEGER, "
                  "items_total INTEGER, meta TEXT)")
        c.execute("CREATE TABLE value (observation_id INTEGER, axis_id INTEGER, num REAL, txt TEXT, jsn TEXT, "
                  "PRIMARY KEY (observation_id, axis_id)) WITHOUT ROWID")
        c.execute("CREATE INDEX observation_by_subject ON observation (subject_id, module, observed_at)")
        oid = 0
        for s in range(subjects):
            for module, o, vals in obs:
                oid += 1
                c.execute("INSERT INTO observation VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (oid, s, module) + hdr(o))
                rows = []
                for k, v in vals.items():
                    a = reg.get(reg.canonical(k), v)
                    rows.append((oid, a.id) + a.encode(v))
                c.executemany("INSERT INTO value VALUES (?, ?, ?, ?, ?)", rows)

    def eav(c):
        c.execute("CREATE TABLE value (subject TEXT, module TEXT, observed_at TEXT, key TEXT, value TEXT, "
                  "PRIMARY KEY (subject, key, observed_at))")
        c.execute("CREATE TABLE observation (subject TEXT, module TEXT, observed_at TEXT, confidence REAL, retake_count INTEGER, "
                  "rater TEXT, source TEXT, instrument TEXT, items_answered INTEGER, items_total INTEGER, meta TEXT, "
                  "PRIMARY KEY (subject, module, observed_at))")
        for s in range(subjects):
            sid = "subject-%06d" % s
            for module, o, vals in obs:
                c.execute("INSERT OR REPLACE INTO observation VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                          (sid, module, o.get("observed_at"), o.get("confidence"), o.get("retake_count"), o.get("rater"),
                           o.get("source"), o.get("instrument"), o.get("items_answered"), o.get("items_total"),
                           hdr(o)[-1]))
                c.executemany("INSERT OR REPLACE INTO value VALUES (?, ?, ?, ?, ?)",
                              [(sid, module, o.get("observed_at"), k, json.dumps(v)) for k, v in vals.items()])

    def jsondoc(c):
        c.execute("CREATE TABLE observation (id INTEGER PRIMARY KEY, subject_id INTEGER, module TEXT, observed_at TEXT, "
                  "confidence REAL, retake_count INTEGER, rater TEXT, source TEXT, instrument TEXT, items_answered INTEGER, "
                  "items_total INTEGER, meta TEXT, vals TEXT)")
        c.execute("CREATE INDEX observation_by_subject ON observation (subject_id, module, observed_at)")
        for s in range(subjects):
            for module, o, vals in obs:
                c.execute("INSERT INTO observation (subject_id, module, observed_at, confidence, retake_count, rater, source, "
                          "instrument, items_answered, items_total, meta, vals) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                          (s, module) + hdr(o) + (json.dumps(vals, separators=(",", ":")),))

    def wide(c):
        cols = {}
        for module, _, vals in obs:
            for k in vals:
                cols.setdefault(module, [])
                if k not in cols[module]:
                    cols[module].append(k)
        for module, ks in cols.items():
            c.execute("CREATE TABLE \"%s\" (id INTEGER PRIMARY KEY, subject_id INTEGER, observed_at TEXT, confidence REAL, "
                      "retake_count INTEGER, rater TEXT, source TEXT, instrument TEXT, items_answered INTEGER, "
                      "items_total INTEGER, meta TEXT, %s)" % (module, ", ".join('"%s"' % k for k in ks)))
            c.execute("CREATE INDEX \"%s_by_subject\" ON \"%s\" (subject_id, observed_at)" % (module, module))
        for s in range(subjects):
            for module, o, vals in obs:
                ks = list(vals)
                c.execute("INSERT INTO \"%s\" (subject_id, observed_at, confidence, retake_count, rater, source, instrument, "
                          "items_answered, items_total, meta%s) VALUES (%s)" % (
                              module, "".join(', "%s"' % k for k in ks), ", ".join("?" * (10 + len(ks)))),
                          (s,) + hdr(o) + tuple(v if isinstance(v, (int, float, str)) or v is None else json.dumps(v)
                                                for v in vals.values()))

    def narrow_indexed(c):
        narrow(c)
        c.execute("CREATE INDEX value_by_axis ON value (axis_id, num)")

    n_values = sum(len(v) for _, _, v in obs)
    res = {"subjects": subjects, "observations_per_subject": len(obs), "values_per_subject": n_values, "bytes": {}}
    for name, fn in (("narrow", narrow), ("eav", eav), ("json", jsondoc), ("wide", wide)):
        b = _size(fn)
        res["bytes"][name] = {"total": b, "per_subject": round(b / subjects), "per_value": round(b / (subjects * n_values), 1)}
    # the population index value(axis_id, num), which the store creates (migration 2)
    extra = _size(narrow_indexed) - res["bytes"]["narrow"]["total"]
    res["index_value_by_axis"] = {"total": extra, "per_subject": round(extra / subjects),
                                  "share_of_narrow": round(extra / res["bytes"]["narrow"]["total"], 3)}
    return res
