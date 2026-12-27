"""Wide per-module pivot views, generated from the axis registry.

`pivot_<module>` has one row per observation of the module (takes and key observations) and one
column per axis of the module, named by the key without the module prefix ("qcae.cognitive" ->
"cognitive"; "borderline.dsm.1" -> "dsm.1", quoted). Level axes show their label, numeric and
boolean axes the number, text the text, structured values their JSON. The views are rebuilt when
the registry changes (a new axis means a new column, with no change to any table), and only then:
a hash of their SQL is kept in store_meta.

The fixed views (v_value, v_current, v_history, v_observation, v_item_answer, v_time_window) are
in migrations/0002_query.sql.
"""
import hashlib
import json
import re

PREFIX = "pivot_"
LEVEL_TYPES = ("ordinal", "categorical")
NUMERIC_TYPES = ("integer", "number", "boolean")
MAX_IDENT = 63  # PostgreSQL's identifier limit
HEADER = ("subject", "observation", "role", "observed_at", "confidence")


def column_name(module, key):
    """The pivot column of an axis of the module: the key without the module prefix, the full key when that
    name is a header column, cut to the identifier limit with a hash."""
    name = key[len(module) + 1:]
    if name in HEADER:  # e.g. intake.subject: keep the full key
        name = key
    if len(name.encode("utf-8")) > MAX_IDENT:
        h = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
        name = name[:MAX_IDENT - 9] + "_" + h
    return name


def _ident(name):
    if len(name.encode("utf-8")) > MAX_IDENT:
        h = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
        name = name[:MAX_IDENT - 9] + "_" + h
    return '"%s"' % name.replace('"', '""')


def column_expr(axis_id, value_type):
    if value_type in LEVEL_TYPES:
        e = "COALESCE(l.label, v.txt, v.jsn)"
    elif value_type in NUMERIC_TYPES:
        e = "v.num"
    else:
        e = "COALESCE(v.txt, v.jsn)"
    return "MAX(CASE WHEN v.axis_id = %d THEN %s END)" % (axis_id, e)


_PIVOTS = {}


def pivot_sql(conn):
    """{view name: CREATE VIEW statement} for every module in the store. Made once for the same modules and axes (every open of
    a store asks); callers do not change what they are given."""
    modules = [r[0] for r in conn.execute("SELECT code FROM module ORDER BY code")]
    rows = [(r[0], r[1], r[2], r[3]) for r in conn.execute("SELECT id, key, module, value_type FROM axis ORDER BY id")]
    memo = (tuple(modules), tuple(rows))
    got = _PIVOTS.get(memo)  # one read: another thread may clear the entries at any time
    if got is not None:
        return got
    axes = {}
    for r in rows:
        axes.setdefault(r[2], []).append((r[0], r[1], r[3]))
    out = {}
    for m in modules:
        if not re.match(r"^[a-z][a-z0-9_]*$", m):
            continue
        cols = ["s.uid AS subject", "o.uid AS observation", "o.role", "o.observed_at", "o.confidence"]
        for aid, key, typ in axes.get(m, []):
            name = key[len(m) + 1:]
            if name in HEADER:  # e.g. intake.subject: keep the full key
                name = key
            cols.append("%s AS %s" % (column_expr(aid, typ), _ident(name)))
        out[PREFIX + m] = (
            "CREATE VIEW %s%s AS SELECT %s FROM observation o JOIN subject s ON s.id = o.subject_id "
            "LEFT JOIN value v ON v.observation_id = o.id "
            "LEFT JOIN axis_level l ON l.axis_id = v.axis_id AND l.idx = v.num AND v.txt IS NULL "
            "WHERE o.module = '%s' AND o.role IN ('take', 'key') "
            "GROUP BY o.id, s.uid, o.uid, o.role, o.observed_at, o.confidence"
            % (PREFIX, m, ",\n  ".join(cols), m))
    if len(_PIVOTS) > 8:
        _PIVOTS.clear()
    _PIVOTS[memo] = out
    return out


def refresh(conn, force=False):
    """Rebuild the pivot views when the registry changed. Returns True when they were rebuilt."""
    stmts = pivot_sql(conn)
    digest = hashlib.sha256("\n".join(stmts[k] for k in sorted(stmts)).encode("utf-8")).hexdigest()
    row = conn.execute("SELECT value FROM store_meta WHERE key = 'pivot_views'").fetchone()
    old = json.loads(row[0]) if row else {}
    existing = set(conn.views() if hasattr(conn, "views") else
                   [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'view'")])
    if not force and old.get("hash") == digest and all(n in existing for n in stmts):
        return False
    drop = sorted(n for n in existing if n.startswith(PREFIX))
    meta = json.dumps({"hash": digest, "views": sorted(stmts)}).replace("'", "''")
    script = "".join("DROP VIEW IF EXISTS %s;\n" % n for n in drop)
    script += "".join(stmts[n] + ";\n" for n in sorted(stmts))
    script += ("INSERT INTO store_meta (key, value) VALUES ('pivot_views', '%s') "
               "ON CONFLICT (key) DO UPDATE SET value = excluded.value;\n" % meta)
    conn.commit()
    if getattr(conn, "dialect", "sqlite") == "sqlite":
        conn.executescript("BEGIN IMMEDIATE;\n" + script + "COMMIT;")
    else:
        conn.executescript(script)
    return True
