"""The readings table: worked-out readings in the database, so plain SQL (psql, the Supabase table editor) can
answer questions across many profiles.

    python3 -m uprofile --db profile.sqlite rebuild-readings [--subject S] [--as-of DATE] [--stale]
    python3 -m uprofile --db profile.sqlite drop-readings

What it is. A rebuildable copy of what the app works out when it opens a profile: never a source. The rows are made
from the stored answers by the same code the query command opens a profile with (query.opened, which is
descent.passage.open_snapshot): no reading formula is written a second time, in Python or in SQL. The app never reads
these tables, export-bundle leaves them out and import-bundle makes them again, and they can be dropped and rebuilt at
any time. docs/modules/profile.md, "Queries across profiles: the readings table".

    w_value  one row per worked-out reading of a take (observation, axis, num, txt, jsn, is_current)
    w_take   which observation is each module's current take for a subject, chosen as the opened view chooses it
    w_stored the stored cells the opened view shows now (observation, axis), taken from the opened document itself, so
             v_now joins on it and does not restate the opened view's rule for which stored value is current
    w_pooled the polar positions made at the gather from several spheres' shares (held 'pooled'): they have no take, so one
             row per subject and key (migration 4)
    w_meta   per subject: when its rows were built, the as-of date they were worked out for, the reading functions'
             versions, and whether the last refresh failed (stale)
    v_reading, v_now   views over them (migrations/0003_readings.sql)

Every row of v_now is as fresh as its subject's last refresh (the value table and v_current stay live).
A reading that depends on the date (Jyotish's running periods) is worked out as of the build date kept in w_meta.as_of.
"""
import datetime as dt
import os
import re

from . import query
from . import registry as registry_mod
from .adapter import begin_write, now_iso, render
from .db import MIGRATIONS

TABLES = ("w_value", "w_take", "w_stored", "w_meta", "w_pooled")
VIEWS = ("v_reading", "v_now")
MARKER = "-- ==== the readings table"


def today():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def versions():
    """{module: the VERSION of its reading functions} for every module that works a reading out (registry `passages`)."""
    passage = query._passage()
    out = {}
    for row in passage.registry_passages()["passages"]:
        home = row.get("home")
        if home and home not in out:
            rm = passage.readings_module(home)
            out[home] = str(getattr(rm, "VERSION", row.get("version")))
    return out


def versions_text(conn=None):
    """What w_meta.versions records: the reading functions' versions and, when a store is given, the digest of the registry
    sync (store_meta 'registry', which covers axes.json's held, the tree, the item-to-module map and DROP_REMOVED), so a
    change of any of them marks every subject for `rebuild-readings --stale`."""
    text = ";".join("%s=%s" % kv for kv in sorted(versions().items()))
    if conn is not None:
        row = conn.execute("SELECT value FROM store_meta WHERE key = 'registry'").fetchone()
        if row is not None:
            text += ";registry=%s" % str(row[0])[:16]
    return text


def enabled(conn):
    """Whether the readings table exists (it may have been dropped: `drop-readings`)."""
    return all(t in conn.tables() for t in TABLES)


def ddl(dialect="sqlite"):
    """The statements that make the w_ tables and the two views: the part of migrations 3 and 4 after their marker line."""
    text = ""
    for name in sorted(n for n in os.listdir(MIGRATIONS) if n.endswith(".sql")):
        with open(os.path.join(MIGRATIONS, name), encoding="utf-8") as f:
            t = f.read()
        if MARKER in t:
            text += t[t.index(MARKER):].rstrip() + ";\n"
    return render(text, dialect)


def create(conn):
    """Make the w_ tables and views when they are not there (a new store has them from migration 3)."""
    if enabled(conn) and all(v in conn.views() for v in VIEWS):
        return False
    conn.commit()
    conn.executescript(ddl(conn.dialect))
    conn.commit()
    return True


def drop(conn):
    """Drop the readings table and its views. Nothing else is touched: the answers are the source."""
    conn.commit()
    for v in VIEWS:
        conn.execute("DROP VIEW IF EXISTS %s" % v)
    for t in TABLES:
        conn.execute("DROP TABLE IF EXISTS %s" % t)
    conn.commit()


def _observation_ids(conn, subject):
    """(by uid, by (module, observed_at) of takes, by (key, observed_at) of key observations) -> observation id, for one
    subject. The snapshot names a key observation's id only when it was given one: a key observation stored without
    an id (its id is a hash) is found by the key it holds and its time."""
    by_uid, by_take, by_key = {}, {}, {}
    for oid, uid, mod, at, role in conn.execute(
            "SELECT o.id, o.uid, o.module, o.observed_at, o.role FROM observation o JOIN subject s ON s.id = o.subject_id "
            "WHERE s.uid = ?", (subject,)).fetchall():
        by_uid[uid] = oid
        if role == "take":  # an engine take's entry in the snapshot carries no observation id: found by module and time
            by_take[(mod, at)] = oid
    for oid, key, at in conn.execute(
            "SELECT o.id, a.key, o.observed_at FROM observation o JOIN subject s ON s.id = o.subject_id "
            "JOIN value v ON v.observation_id = o.id JOIN axis a ON a.id = v.axis_id WHERE s.uid = ? AND o.role = 'key' "
            "ORDER BY o.id", (subject,)).fetchall():
        by_key[(key, at)] = oid
    return by_uid, by_take, by_key


def rows_for(conn, subject, as_of, reg=None):
    """([w_value rows], [w_take rows], [w_stored rows], [w_pooled rows]) of one subject, from the opened view (query.opened), as of `as_of`.
    A w_value row is (observation_id, axis_id, num, txt, jsn, is_current), a w_take row (observation_id, is_current), a
    w_stored row (observation_id, axis_id): the stored cell the opened document shows for a key, found by the key's own
    provenance (key_meta) or, without one, the module's current take. A w_pooled row is (axis_id, jsn): a polar position made of
    shares has no take, so it is the subject's own row (jsn: the record)."""
    held = registry_mod.held()
    docs, reg = query.opened(conn, [subject], as_of, reg=reg)
    doc = docs.get(subject) or {}
    by_uid, by_take, by_key = _observation_ids(conn, subject)
    values, takes, stored = {}, {}, set()
    in_store = {(r[0], r[1]) for r in conn.execute(
        "SELECT v.observation_id, v.axis_id FROM value v JOIN observation o ON o.id = v.observation_id "
        "JOIN subject s ON s.id = o.subject_id WHERE s.uid = ?", (subject,))}

    def oid_of(module, obs, key=None):
        obs = obs or {}
        return (by_uid.get(obs.get("observation_id")) or (by_key.get((key, obs.get("observed_at"))) if key else None)
                or by_take.get((module, obs.get("observed_at"))))

    def put(oid, key, v, current):
        if oid is None:
            raise RuntimeError("the reading %s of %s has no observation in the store" % (key, subject))
        a = reg.get(key, register=False)
        num, txt, jsn = a.encode(v)
        values[(oid, a.id)] = (oid, a.id, num, txt, jsn, current)

    for module, b in (doc.get("modules") or {}).items():
        meta = b.get("key_meta") or {}
        for t in b.get("history") or []:  # earlier takes, each opened
            oid = oid_of(module, t.get("observation"))
            if oid is not None:
                takes.setdefault(oid, 0)
            for k, v in (t.get("values") or {}).items():
                if v is not None and held.get(k) == "passage":
                    put(oid, k, v, 0)
        cur = oid_of(module, b.get("observation"))
        if cur is not None:
            takes[cur] = 1
        for k, v in (b.get("values") or {}).items():
            if v is None:
                continue
            src = oid_of(module, meta[k], k) if k in meta else cur  # a key observation's own provenance for a key it gave
            if held.get(k) == "passage":
                put(src, k, v, 1)
            else:  # a stored value the opened document shows: its cell is the one v_now shows
                a = reg.get(k, register=False)
                if (src, a.id) not in in_store:  # the opened document shows it, so v_now must: a miss is a fault, not a gap
                    raise RuntimeError("the stored value %s of %s has no cell in the store" % (k, subject))
                stored.add((src, a.id))
        for k, m in meta.items():  # the key observations the current values came from
            oid = by_uid.get((m or {}).get("observation_id")) or by_key.get((k, (m or {}).get("observed_at")))
            if oid is not None:
                takes[oid] = 1
    pooled = []
    for k, v in sorted((doc.get("pooled") or {}).items()):
        a = reg.get(k, register=False)
        pooled.append((a.id, a.encode(v)[2]))
    return [values[k] for k in sorted(values)], sorted(takes.items()), sorted(stored), pooled


def _subject_id(conn, uid):
    r = conn.execute("SELECT id FROM subject WHERE uid = ?", (uid,)).fetchone()
    return None if r is None else r[0]


def refresh(conn, subject, as_of=None, reg=None, commit=True):
    """Work one subject's readings out again and replace its rows: delete, insert, and stamp w_meta, in one transaction.
    -> the number of w_value rows, or None when the subject is unknown or the readings table has been dropped.
    Reads nothing from the w_ tables."""
    if not enabled(conn):
        return None
    sid = _subject_id(conn, subject)
    if sid is None:
        return None
    as_of = as_of or today()
    begin_write(conn)
    try:
        wrows, trows, srows, prows = rows_for(conn, subject, as_of, reg)
        conn.execute("DELETE FROM w_value WHERE observation_id IN (SELECT id FROM observation WHERE subject_id = ?)", (sid,))
        conn.execute("DELETE FROM w_take WHERE observation_id IN (SELECT id FROM observation WHERE subject_id = ?)", (sid,))
        conn.execute("DELETE FROM w_stored WHERE observation_id IN (SELECT id FROM observation WHERE subject_id = ?)", (sid,))
        conn.execute("DELETE FROM w_pooled WHERE subject_id = ?", (sid,))
        conn.executemany("INSERT INTO w_value (observation_id, axis_id, num, txt, jsn, is_current) VALUES (?, ?, ?, ?, ?, ?)",
                         wrows)
        conn.executemany("INSERT INTO w_take (observation_id, is_current) VALUES (?, ?)", trows)
        conn.executemany("INSERT INTO w_stored (observation_id, axis_id) VALUES (?, ?)", srows)
        conn.executemany("INSERT INTO w_pooled (subject_id, axis_id, jsn) VALUES (?, ?, ?)",
                         [(sid,) + r for r in prows])
        conn.execute("INSERT INTO w_meta (subject_id, built_at, as_of, versions, stale, stale_note) VALUES (?, ?, ?, ?, 0, NULL) "
                     "ON CONFLICT (subject_id) DO UPDATE SET built_at = excluded.built_at, as_of = excluded.as_of, "
                     "versions = excluded.versions, stale = 0, stale_note = NULL",
                     (sid, now_iso(), as_of, versions_text(conn)))
    except BaseException:
        conn.rollback()
        raise
    if commit:
        conn.commit()
    return len(wrows)


def mark_stale(conn, subject, note=None):
    """Record that the subject's rows may not match its answers (a refresh failed). A subject never built gets a row."""
    if not enabled(conn):
        return False
    sid = _subject_id(conn, subject)
    if sid is None:
        return False
    conn.rollback()
    begin_write(conn)
    conn.execute("INSERT INTO w_meta (subject_id, built_at, as_of, versions, stale, stale_note) VALUES (?, ?, ?, '', 1, ?) "
                 "ON CONFLICT (subject_id) DO UPDATE SET stale = 1, stale_note = excluded.stale_note",
                 (sid, now_iso(), today(), (note or "")[:500]))
    conn.commit()
    return True


def refresh_or_mark(conn, subject, as_of=None, reg=None):
    """refresh(), for a write that must not fail because of it: when the readings cannot be worked out the subject is
    marked stale in w_meta and the error is returned (None when it went well or the table is dropped)."""
    try:
        refresh(conn, subject, as_of, reg)
        return None
    except Exception as e:
        note = "%s: %s" % (type(e).__name__, e)
        try:
            mark_stale(conn, subject, note)
        except Exception:
            pass
        return note


def subjects_to_rebuild(conn, stale_only=False):
    """Every subject's uid; with stale_only, those never built, marked stale, or built under other reading versions."""
    if not stale_only:
        return [r[0] for r in conn.execute("SELECT uid FROM subject ORDER BY uid")]
    now = versions_text(conn)
    return [r[0] for r in conn.execute(
        "SELECT s.uid FROM subject s LEFT JOIN w_meta m ON m.subject_id = s.id "
        "WHERE m.subject_id IS NULL OR m.stale <> 0 OR m.versions <> ? ORDER BY s.uid", (now,))]


def rebuild(conn, subjects=None, as_of=None, stale_only=False, progress=None):
    """Rebuild the readings of `subjects` (default: everyone; stale_only: those never built, stale or built under an older
    version of the reading functions). A subject whose readings cannot be worked out is marked stale and the rest go on.
    -> {"subjects": n, "rows": n, "failed": {uid: message}, "as_of": date}."""
    create(conn)
    as_of = as_of or today()
    reg = registry_mod.Registry(conn)
    uids = list(subjects) if subjects is not None else subjects_to_rebuild(conn, stale_only)
    n, failed = 0, {}
    for i, uid in enumerate(uids):
        try:
            got = refresh(conn, uid, as_of, reg)
            n += got or 0
        except Exception as e:
            failed[uid] = "%s: %s" % (type(e).__name__, e)
            try:
                mark_stale(conn, uid, failed[uid])
            except Exception:
                pass
        if progress:
            progress(i + 1, len(uids))
    return {"subjects": len(uids) - len(failed), "rows": n, "failed": failed, "as_of": as_of}


def analyze(conn):
    """PostgreSQL only: the planner's statistics (a table made by a bulk load has none until autovacuum runs; measured:
    a reading across everyone took 2.81 s before ANALYZE and 0.11 s after)."""
    if getattr(conn, "dialect", "sqlite") != "postgres":
        return False
    conn.commit()
    conn.execute("ANALYZE")
    conn.commit()
    return True


def uses_readings_table(sql):
    """Whether a SQL text reads one of the readings tables or views (used by the test that the app never does)."""
    return re.search(r"\b(w_value|w_take|w_stored|w_meta|v_reading|v_now)\b", sql, re.I) is not None
