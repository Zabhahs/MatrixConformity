"""Read-only queries over a store: plain SQL, or a few named questions over the views.

    python3 -m uprofile query "SELECT axis, num, txt FROM v_current WHERE subject = 'A'"
    python3 -m uprofile query --current --subject A --module qcae
    python3 -m uprofile query --history raadsr.total --subject A
    python3 -m uprofile query --answers --subject A --exam qcae
    python3 -m uprofile query --population raadsr.total --min 65
    python3 -m uprofile query --pivot qcae --format csv
    python3 -m uprofile query --views

Output: an aligned table (default), csv, tsv or json. The connection is opened read-only.
"""
import csv
import io
import json
import re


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
    out.write(render(cols, rows, a.format))
    return 0
