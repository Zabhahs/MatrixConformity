"""Read-only queries over a store: plain SQL, or a few named questions over the views.

    python3 -m uprofile query "SELECT axis, num, txt FROM v_current WHERE subject = 'A'"
    python3 -m uprofile query --current --subject A --module qcae
    python3 -m uprofile query --history raadsr.total --subject A
    python3 -m uprofile query --answers --subject A --exam qcae
    python3 -m uprofile query --population raadsr.total --min 65
    python3 -m uprofile query --pivot qcae --format csv
    python3 -m uprofile query --views

Output: an aligned table (default), csv, tsv or json. The connection is opened read-only.

Readings worked out at a passage (registry `held: "passage"`, docs/design/essence.md section 9) are answered by
opening each subject's vessels through descent.passage.open_snapshot, as of --as-of (default today): a take
that stores the reading gives it as stored, a take that lacks it gets it from its home module's readings.py.
--current, --history, --population and --pivot do this for those keys; every other key is read from the views
as before. The SQL views themselves hold only what is stored.
"""
import csv
import io
import json
import os
import re
import sys

from . import registry as registry_mod
from . import views as views_mod


def _passage():
    try:
        from descent import passage
    except ImportError:  # run from outside modules/
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        from descent import passage
    return passage


def worked_out_keys():
    """The keys the registry holds as worked out at a passage."""
    return {k for k, h in registry_mod.held().items() if h == "passage"}


def _subjects(conn, subject=None):
    if subject is not None:
        return [subject]
    return [r[0] for r in conn.execute("SELECT uid FROM subject ORDER BY uid")]


def opened(conn, subjects, as_of=None, modules=None, reg=None):
    """subject -> the snapshot-shaped document of passage.open_snapshot: every take opened, as of as_of.
    The readings table (uprofile/readings.py) is filled from this function, so it holds what the query command gives."""
    from . import export
    from .registry import Registry
    reg = reg or Registry(conn)
    out = {}
    for sub in subjects:
        try:
            snap, _report, _ids = export.build(conn, sub, as_of, strict=False, reg=reg)
        except export.ExportError:
            continue
        out[sub] = _passage().open_snapshot(snap, as_of, modules)
        if modules is None:  # a filtered view holds one sphere's shares only: no pooled position can be made from them
            from descent import pool
            out[sub]["pooled"] = pool.of_modules(out[sub]["modules"])  # beside the modules, not in them: no take holds one
    return out, reg


def _cells(axis, v):
    """(num, txt, json) of a value as the views show it: numbers, booleans (0/1) and level indexes in num; text
    and level labels in txt; objects and lists in json."""
    if axis is None:
        return (None, v, None) if isinstance(v, str) else (v, None, None) if isinstance(v, (int, float)) \
            else (None, None, json.dumps(v, ensure_ascii=False))
    num, txt, jsn = axis.encode(v)
    if axis.type in views_mod.LEVEL_TYPES and num is not None and txt is None and axis.levels:
        txt = str(axis.levels[int(num)])
    return num, txt, jsn


def _pivot_cell(axis, v):
    num, txt, jsn = _cells(axis, v)
    if axis is not None and axis.type in views_mod.LEVEL_TYPES:
        return txt if txt is not None else jsn
    if axis is not None and axis.type in views_mod.NUMERIC_TYPES:
        return num
    return txt if txt is not None else jsn


def _current_rows(doc, reg, keys, module=None):
    """[(subject, axis, num, txt, json, observed_at, observation)] of the worked-out keys `keys` in each opened
    current take (a key observation's own provenance for a key it gave)."""
    rows = []
    for sub, d in doc.items():
        for m, b in (d.get("modules") or {}).items():
            if module is not None and m != module:
                continue
            obs = b.get("observation") or {}
            for k, v in (b.get("values") or {}).items():
                if k not in keys or v is None:
                    continue
                o = (b.get("key_meta") or {}).get(k) or obs
                rows.append((sub, k) + _cells(reg.get(k, register=False), v) + (o.get("observed_at"), o.get("observation_id")))
    return rows


def named(a):
    """(sql, params) for the named questions on parsed arguments `a`, or None."""
    where, params = [], []

    def add(cond, val):
        if val is not None:
            where.append(cond)
            params.append(val)

    if a.current:
        add("subject = ?", a.subject)
        add("module = ?", a.module)
        sql = "SELECT subject, axis, num, txt, json, observed_at, observation FROM v_current"
        order = " ORDER BY subject, axis"
    elif a.history:
        add("axis = ?", a.history)
        add("subject = ?", a.subject)
        sql = "SELECT subject, axis, take_no, observed_at, num, txt, json, observation, role FROM v_history"
        order = " ORDER BY subject, take_no"
    elif a.answers:
        add("subject = ?", a.subject)
        add("exam = ?", a.exam)
        sql = "SELECT subject, exam, item, num, txt, observation, observed_at FROM v_item_answer"
        order = " ORDER BY subject, observed_at, exam, item"
    elif a.population:
        add("axis = ?", a.population)
        add("num >= ?", a.min)
        add("num <= ?", a.max)
        add("txt = ?", a.equals)
        sql = "SELECT subject, axis, num, txt, observed_at FROM v_current"
        order = " ORDER BY num DESC, subject"
    elif a.pivot:
        if not re.match(r"^[a-z][a-z0-9_]*$", a.pivot):
            raise ValueError("not a module name: %s" % a.pivot)
        add("subject = ?", a.subject)
        sql = "SELECT * FROM pivot_%s" % a.pivot
        order = " ORDER BY subject, observed_at"
    else:
        return None
    if where:
        sql += " WHERE " + " AND ".join(where)
    return sql + order, params


def run(conn, sql, params=()):
    """-> (column names, rows as tuples)."""
    cur = conn.execute(sql, params)
    cols = [d[0] for d in (cur.description or [])]
    return cols, [tuple(r) for r in cur.fetchall()]


def views(conn):
    out = []
    for v in conn.views():
        out.append((v, ", ".join(conn.columns(v))))
    return ["view", "columns"], out


def _cell(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def render(cols, rows, fmt="table"):
    if fmt == "json":
        return json.dumps([dict(zip(cols, r)) for r in rows], ensure_ascii=False, indent=1) + "\n"
    if fmt in ("csv", "tsv"):
        buf = io.StringIO()
        w = csv.writer(buf, delimiter="," if fmt == "csv" else "\t", lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([_cell(v) for v in r])
        return buf.getvalue()
    cells = [[_cell(v) for v in r] for r in rows]
    width = [min(60, max([len(c)] + [len(r[i]) for r in cells])) for i, c in enumerate(cols)]
    line = lambda vals: "  ".join(v[:60].ljust(width[i]) for i, v in enumerate(vals)).rstrip()
    out = [line(cols), line(["-" * w for w in width])] + [line(r) for r in cells]
    out.append("(%d row%s)" % (len(rows), "" if len(rows) == 1 else "s"))
    return "\n".join(out) + "\n"


def add_arguments(p):
    p.add_argument("sql", nargs="?", help="a SELECT statement (read-only)")
    p.add_argument("--current", action="store_true", help="latest value of every axis (v_current)")
    p.add_argument("--history", metavar="KEY", help="every value an axis has had (v_history)")
    p.add_argument("--answers", action="store_true", help="item answers (v_item_answer)")
    p.add_argument("--population", metavar="KEY", help="subjects by their current value of KEY (v_current)")
    p.add_argument("--pivot", metavar="MODULE", help="the module's wide view, one column per axis (pivot_<module>)")
    p.add_argument("--views", action="store_true", help="list the views and their columns")
    p.add_argument("--subject")
    p.add_argument("--module")
    p.add_argument("--exam")
    p.add_argument("--min", type=float)
    p.add_argument("--max", type=float)
    p.add_argument("--equals", help="--population: the level or text value")
    p.add_argument("--format", choices=["table", "csv", "tsv", "json"], default="table")
    p.add_argument("--as-of", dest="as_of", metavar="DATE",
                   help="the date the worked-out readings are opened for (default today)")


def worked_out(conn, a, cols, rows):
    """The named question's (cols, rows) with the worked-out keys answered by opening the subjects' vessels."""
    keys = worked_out_keys()
    as_of = getattr(a, "as_of", None)
    if a.current:
        doc, reg = opened(conn, _subjects(conn, a.subject), as_of)
        kept = [r for r in rows if r[1] not in keys]
        return cols, sorted(kept + _current_rows(doc, reg, keys, a.module), key=lambda r: (str(r[0]), str(r[1])))
    if a.population and a.population in keys:
        doc, reg = opened(conn, _subjects(conn), as_of)
        got = []
        for sub, axis, num, txt, jsn, at, _oid in _current_rows(doc, reg, {a.population}):
            if (a.min is not None and (num is None or num < a.min)) or (a.max is not None and (num is None or num > a.max)) \
                    or (a.equals is not None and txt != a.equals):
                continue
            got.append((sub, axis, num, txt, at))
        return cols, sorted(got, key=lambda r: (r[2] is None, -(r[2] or 0), str(r[0])))
    if a.history and a.history in keys:
        doc, reg = opened(conn, _subjects(conn, a.subject), as_of)
        axis = reg.get(a.history, register=False)
        m = a.history.split(".", 1)[0]
        got = []
        for sub, d in doc.items():
            b = (d.get("modules") or {}).get(m) or {}
            # the current take's value of a key a key observation gave is that observation's row below
            cur = {} if a.history in (b.get("key_meta") or {}) else b.get("values")
            takes = list(b.get("history") or []) + ([{"observation": b.get("observation"), "values": cur}]
                                                    if b.get("observation") else [])
            line = [(t["observation"] or {}, (t.get("values") or {}).get(a.history), "take") for t in takes]
            line += [({"observation_id": r[cols.index("observation")], "observed_at": r[cols.index("observed_at")]},
                      None, "key") + (r,) for r in rows if r[0] == sub and r[cols.index("role")] == "key"]
            line = [x for x in line if x[1] is not None or x[2] == "key"]
            line.sort(key=lambda x: str(x[0].get("observed_at") or ""))
            for n, x in enumerate(line, 1):
                if x[2] == "key":  # a key observation of the key, as the view gives it
                    r = x[3]
                    got.append((sub, a.history, n) + tuple(r[cols.index(c)] for c in cols[3:]))
                else:
                    num, txt, jsn = _cells(axis, x[1])
                    got.append((sub, a.history, n, x[0].get("observed_at"), num, txt, jsn, x[0].get("observation_id"), "take"))
        return cols, got
    if a.pivot:
        doc, reg = opened(conn, _subjects(conn, a.subject), as_of, [a.pivot])
        by_obs = {}
        for sub, d in doc.items():
            b = (d.get("modules") or {}).get(a.pivot) or {}
            for t in list(b.get("history") or []) + [b]:
                oid = (t.get("observation") or {}).get("observation_id")
                if oid:
                    by_obs[(sub, oid)] = t.get("values") or {}
        col_of = {views_mod.column_name(a.pivot, k): k for k in keys if k.split(".", 1)[0] == a.pivot}
        out = []
        for r in rows:
            r = list(r)
            vals = by_obs.get((r[0], r[1])) if r[2] == "take" else None
            if vals is not None:
                for i, c in enumerate(cols):
                    k = col_of.get(c)
                    if k is not None and vals.get(k) is not None:
                        r[i] = _pivot_cell(reg.get(k, register=False), vals[k])
            out.append(tuple(r))
        return cols, out
    return cols, rows


def main(conn, a, out):
    if a.views:
        cols, rows = views(conn)
    else:
        q = named(a)
        if q is None:
            if not a.sql:
                raise ValueError("give a SELECT statement or one of --current, --history, --answers, --population, "
                                 "--pivot, --views")
            q = (a.sql, ())
        cols, rows = run(conn, *q)
        if q is not None and (a.current or a.history or a.population or a.pivot):
            cols, rows = worked_out(conn, a, cols, rows)
    out.write(render(cols, rows, a.format))
    return 0
