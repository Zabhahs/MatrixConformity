"""What the readings table must equal: the opened view (query.opened) and the query command, key by key, subject by subject.
Used by the uprofile and server tests; nothing here is the app's."""
import argparse
import json

from uprofile import query, readings
from uprofile import registry as registry_mod


def _norm(num, txt, jsn):
    return (None if num is None else float(num), txt, None if jsn is None else (json.loads(jsn) if isinstance(jsn, str) else jsn))


def v_now_cells(conn):
    """{(subject, axis): (num, txt, json, held)} of v_now, and the (subject, axis) pairs it holds more than once."""
    out, twice = {}, []
    for r in conn.execute("SELECT subject, axis, num, txt, json, held FROM v_now"):
        k = (r[0], r[1])
        if k in out:
            twice.append(k)
        out[k] = _norm(r[2], r[3], r[4]) + (r[5],)
    return out, twice


def opened_cells(conn, subjects, as_of):
    """The same cells from the opened view (descent.passage.open_snapshot through query.opened), key by key."""
    docs, reg = query.opened(conn, subjects, as_of)
    held = registry_mod.held()
    out = {}
    for sub, d in docs.items():
        for m, b in d["modules"].items():
            for k, v in b["values"].items():
                if v is not None:
                    out[(sub, k)] = _norm(*query._cells(reg.get(k, register=False), v)) + (
                        "worked out" if held.get(k) == "passage" else "stored",)
        for k, v in d["pooled"].items():  # the polar positions made of shares: no take holds them
            out[(sub, k)] = _norm(*query._cells(reg.get(k, register=False), v)) + ("pooled",)
    return out


def _ask(conn, as_of, **kw):
    a = argparse.Namespace(current=False, history=None, answers=False, population=None, pivot=None, subject=None, module=None,
                           exam=None, min=None, max=None, equals=None, as_of=as_of)
    for k, v in kw.items():
        setattr(a, k, v)
    return query.worked_out(conn, a, *query.run(conn, *query.named(a)))[1]


def command_cells(conn, as_of, population_keys=(), subjects=None):
    """({key: {subject: (num, txt, json)}} of `query --current` for every worked-out reading,
    {key: {subject: (num, txt)}} of `query --population KEY` for each key in population_keys)."""
    passage_keys = {k for k, h in registry_mod.held().items() if h == "passage"}
    cur = {}
    for r in _ask(conn, as_of, current=True):
        if r[1] in passage_keys and (subjects is None or r[0] in subjects):
            cur.setdefault(r[1], {})[r[0]] = _norm(r[2], r[3], r[4])
    pop = {k: {r[0]: _norm(r[2], r[3], None)[:2] for r in _ask(conn, as_of, population=k)
               if subjects is None or r[0] in subjects} for k in population_keys}
    return cur, pop


def problems(conn, subjects, as_of, population_keys=None):
    """{} when v_now equals the opened view and the query command for every subject and every key (the readings held
    'passage' and the stored keys alike); else what differs."""
    got, twice = v_now_cells(conn)
    want = opened_cells(conn, subjects, as_of)
    res = {}
    if twice:
        res["held twice"] = twice[:5]
    if set(want) - set(got):
        res["missing from v_now"] = sorted(set(want) - set(got))[:5]
    if set(got) - set(want):
        res["only in v_now"] = sorted(set(got) - set(want))[:5]
    diff = [(k, got[k], want[k]) for k in want if k in got and got[k] != want[k]]
    if diff:
        res["differ from the opened view"] = diff[:5]
    cur, pop = command_cells(conn, as_of, population_keys if population_keys is not None else (), set(subjects))
    worked = {}
    for (sub, axis), cell in got.items():
        if cell[3] == "worked out":
            worked.setdefault(axis, {})[sub] = cell[:3]
    if cur != worked:
        res["differ from query --current"] = sorted(set(cur) ^ set(worked))[:5] or \
            [k for k in cur if cur[k] != worked.get(k)][:5]
    for k, rows in pop.items():
        mine = {s: c[:2] for s, c in worked.get(k, {}).items()}
        if rows != mine:
            res["differ from query --population " + k] = sorted(set(rows) ^ set(mine))[:5] or [s for s in rows if rows[s] != mine[s]][:5]
    return res


def population_keys(conn, n=8):
    """A spread of worked-out keys to put to `query --population`: the first of each module that has any in v_now."""
    seen, out = set(), []
    for axis, in conn.execute("SELECT DISTINCT axis FROM v_now WHERE held = 'worked out' ORDER BY axis"):
        m = axis.split(".", 1)[0]
        if m not in seen:
            seen.add(m)
            out.append(axis)
    return out[:n]


def table_rows(conn):
    """The readings table as comparable rows: (w_value, w_take, w_stored, w_meta without built_at, w_pooled)."""
    w = [tuple(r) for r in conn.execute(
        "SELECT s.uid, o.uid, a.key, w.num, w.txt, w.jsn, w.is_current FROM w_value w JOIN observation o ON o.id = w.observation_id "
        "JOIN subject s ON s.id = o.subject_id JOIN axis a ON a.id = w.axis_id ORDER BY s.uid, o.uid, a.key")]
    t = [tuple(r) for r in conn.execute(
        "SELECT s.uid, o.uid, t.is_current FROM w_take t JOIN observation o ON o.id = t.observation_id "
        "JOIN subject s ON s.id = o.subject_id ORDER BY s.uid, o.uid")]
    c = [tuple(r) for r in conn.execute(
        "SELECT s.uid, o.uid, a.key FROM w_stored c JOIN observation o ON o.id = c.observation_id "
        "JOIN subject s ON s.id = o.subject_id JOIN axis a ON a.id = c.axis_id ORDER BY s.uid, o.uid, a.key")]
    m = [tuple(r) for r in conn.execute(
        "SELECT s.uid, m.as_of, m.versions, m.stale FROM w_meta m JOIN subject s ON s.id = m.subject_id ORDER BY s.uid")]
    p = [tuple(r) for r in conn.execute(
        "SELECT s.uid, a.key, w.jsn FROM w_pooled w JOIN subject s ON s.id = w.subject_id JOIN axis a ON a.id = w.axis_id "
        "ORDER BY s.uid, a.key")]
    return w, t, c, m, p


__all__ = ["problems", "population_keys", "table_rows", "v_now_cells", "opened_cells", "command_cells", "readings"]
