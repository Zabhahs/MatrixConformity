"""Lossless export / import bundle: every table of a store as versioned JSONL, plus the axis registry
and SHA-256 checksums. Moves all data SQLite -> PostgreSQL or SQLite -> SQLite (or back).

    python3 -m uprofile --db profile.sqlite export-bundle -o bundle/ [--runner-db examrunner.sqlite]
    python3 -m uprofile --db postgresql://... import-bundle bundle/ [--runner-db postgresql://...]
    python3 -m uprofile verify-bundle bundle/

Layout of a bundle directory:

    manifest.json            format, version, created_at, source dialect, per store: schema version and
                             per table: file, columns, primary key, rows, sha256
    SHA256SUMS               the same checksums, for `sha256sum -c SHA256SUMS`
    registry/axes.json       the axis registry as it was when the bundle was made
    profile/<table>.jsonl    one JSON object per row, columns in table order, rows in primary-key order
    runner/<table>.jsonl     the exam runner's store, when it was included

The readings table (w_value, w_take, w_stored, w_meta, w_pooled) and the tree's reference rows (tree_path, module_route) are left
out of a bundle: import makes them again from the answers and tree.json, and runs ANALYZE on PostgreSQL. So are the
columns the registry sync fills at import anyway (axis.held, item.module, module.leaves_by), and the manifest names the
schema of the data it carries (CARRIED_SCHEMA), so a bundle written now can be read by the code from before the readings
table, which refuses a column or a schema version it does not have.

Import builds the target's schema from the same migrations, refuses a target that already holds
data, writes every table in one transaction per store, resets PostgreSQL identities, checks the
row counts, then syncs the registry (ids are kept; axes added to axes.json since are appended).
The GeoNames place database is reference data and is not bundled: rebuild it on the target
(docs/modules/server.md, GeoNames).
"""
import hashlib
import json
import os

from . import adapter, db

FORMAT = "matrixconformity-bundle"
VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RUNNER_MIGRATIONS = os.path.join(REPO, "server", "examrunner", "migrations")

# The profile store's schema as a bundle carries it: migration 3 added only the readings table, the tree's reference
# tables and the columns below, none of which a bundle holds, so a bundle is schema 2 data. A test builds a store
# from the migrations up to this number and checks that every column a bundle holds is in it.
CARRIED_SCHEMA = 2
# columns left out of an export: the registry sync fills them at import (registry.sync, item_modules, passage_of)
NOT_CARRIED = {"profile": {("axis", "held"), ("item", "module"), ("module", "leaves_by")}}

# every table, parents before children, with its primary key
PROFILE_TABLES = (
    ("station", ("code",)), ("module", ("code",)), ("axis", ("id",)), ("axis_level", ("axis_id", "idx")),
    ("axis_alias", ("alias",)), ("subject", ("id",)), ("instrument", ("id",)), ("observation", ("id",)),
    ("value", ("observation_id", "axis_id")), ("item", ("id",)), ("response", ("observation_id", "item_id")),
    ("time_window", ("observation_id", "kind", "seq")), ("snapshot", ("id",)),
    ("snapshot_member", ("snapshot_id", "observation_id")),
)
RUNNER_TABLES = (
    ("account", ("id",)), ("identity", ("provider", "sub")), ("auth_session", ("token_hash",)),
    ("login_state", ("state",)), ("birth", ("account_id",)), ("birth_history", ("account_id", "version")),
    ("exam_session", ("id",)),
    ("answer", ("session_id", "exam", "item")), ("activity", ("account_id", "local_date", "kind", "ref")),
    ("sky_cache", ("scope", "key", "local_date")), ("daily_card", ("account_id", "local_date", "kind")),
    ("journal_entry", ("id",)), ("journal_token", ("id",)),
    ("reminder", ("account_id",)), ("push_subscription", ("id",)),
    ("conversation", ("id",)), ("conversation_message", ("id",)), ("conversation_memory", ("id",)), ("usage_ledger", ("id",)),
)
STORES = {
    "profile": {"tables": PROFILE_TABLES, "migrations": db.MIGRATIONS, "version_table": db.VERSION_TABLE,
                "data_tables": ("subject", "observation"),
                # the readings table (docs/modules/profile.md) and the tree's reference rows are made again, not carried
                "bookkeeping": ("schema_migration", "store_meta", "w_value", "w_take", "w_stored", "w_meta", "w_pooled",
                                "tree_path", "module_route")},
    "runner": {"tables": RUNNER_TABLES, "migrations": RUNNER_MIGRATIONS, "version_table": "runner_schema_migration",
               "data_tables": ("account",),
               # SQLite's full-text index of journal_entry and its shadow tables: filled again by its triggers at import
               "bookkeeping": ("runner_schema_migration", "journal_fts", "journal_fts_data", "journal_fts_idx",
                               "journal_fts_docsize", "journal_fts_config")},
}


class BundleError(Exception):
    pass


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _line(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"


def open_source(store, target):
    if store == "profile":
        return db.open_store(target)
    conn = adapter.connect(target)
    adapter.migrate(conn, STORES[store]["migrations"], STORES[store]["version_table"])
    return conn


def check_tables(conn, store):
    """Every table of the store is in the bundle's list (a new table must be added there)."""
    listed = set()
    for spec in STORES.values():  # both stores may share one PostgreSQL database
        listed |= {t for t, _ in spec["tables"]} | set(spec["bookkeeping"])
    missing = sorted(t for t in conn.tables() if t not in listed)
    if missing:
        raise BundleError("%s store: tables %s are not in bundle.%s_TABLES" % (store, ", ".join(missing), store.upper()))


def _export_store(conn, store, out_dir):
    spec = STORES[store]
    check_tables(conn, store)
    os.makedirs(os.path.join(out_dir, store), exist_ok=True)
    conn.commit()
    if conn.dialect == "postgres":  # one consistent view of every table
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    else:
        conn.execute("BEGIN")
    tables = {}
    try:
        for table, pk in spec["tables"]:
            cur = conn.execute('SELECT * FROM "%s"' % table)
            every = [d[0] for d in cur.description]
            keep = [i for i, c in enumerate(every) if (table, c) not in NOT_CARRIED.get(store, ())]
            cols = [every[i] for i in keep]
            idx = [cols.index(k) for k in pk]
            rows = sorted((tuple(r[i] for i in keep) for r in cur.fetchall()), key=lambda r: tuple(r[i] for i in idx))
            rel = "%s/%s.jsonl" % (store, table)
            path = os.path.join(out_dir, rel)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                for r in rows:
                    f.write(_line(dict(zip(cols, r))))
            tables[table] = {"file": rel, "columns": cols, "primary_key": list(pk), "rows": len(rows),
                             "sha256": _sha256(path)}
        version = adapter.schema_version(conn, spec["version_table"])
        if store == "profile":
            version = min(version, CARRIED_SCHEMA)
    finally:
        conn.commit()
    return {"schema_version": version, "tables": tables}


def export_bundle(out_dir, profile=None, runner=None):
    """Write a bundle of the profile store (path or URL) and, if given, the runner store."""
    from .registry import AXES_JSON
    if not profile and not runner:
        raise BundleError("nothing to export: give the profile store, the runner store or both")
    os.makedirs(out_dir, exist_ok=True)
    if os.listdir(out_dir):
        raise BundleError("%s is not empty" % out_dir)
    manifest = {"format": FORMAT, "version": VERSION, "created_at": adapter.now_iso(), "stores": {}}
    for store, target in (("profile", profile), ("runner", runner)):
        if not target:
            continue
        conn = open_source(store, target)
        try:
            manifest["stores"][store] = dict(_export_store(conn, store, out_dir), dialect=conn.dialect)
        finally:
            conn.close()
    os.makedirs(os.path.join(out_dir, "registry"), exist_ok=True)
    reg = os.path.join(out_dir, "registry", "axes.json")
    with open(AXES_JSON, "rb") as src, open(reg, "wb") as dst:
        dst.write(src.read())
    manifest["registry"] = {"file": "registry/axes.json", "sha256": _sha256(reg)}
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(out_dir, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        for _file, sha in sorted(_checksums(manifest)):
            f.write("%s  %s\n" % (sha, _file))
    return manifest


def _checksums(manifest):
    out = [(manifest["registry"]["file"], manifest["registry"]["sha256"])]
    for s in manifest["stores"].values():
        out += [(t["file"], t["sha256"]) for t in s["tables"].values()]
    return out


def read_manifest(bundle_dir):
    try:
        with open(os.path.join(bundle_dir, "manifest.json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError) as e:
        raise BundleError("no readable manifest.json in %s: %s" % (bundle_dir, e))
    if m.get("format") != FORMAT:
        raise BundleError("%s is not a %s" % (bundle_dir, FORMAT))
    if m.get("version", 0) > VERSION:
        raise BundleError("bundle version %s is newer than this reader (%d)" % (m.get("version"), VERSION))
    return m


def verify_bundle(bundle_dir):
    """Check every file's SHA-256 and row count against the manifest. Returns the manifest."""
    m = read_manifest(bundle_dir)
    bad = []
    for rel, sha in _checksums(m):
        p = os.path.join(bundle_dir, rel)
        if not os.path.exists(p) or _sha256(p) != sha:
            bad.append(rel)
    for s in m["stores"].values():
        for t in s["tables"].values():
            p = os.path.join(bundle_dir, t["file"])
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    if sum(1 for _ in f) != t["rows"]:
                        bad.append(t["file"] + " (row count)")
    if bad:
        raise BundleError("checksum or row count mismatch: %s" % ", ".join(sorted(set(bad))))
    return m


def _import_store(conn, store, bundle_dir, meta, batch=2000):
    spec = STORES[store]
    adapter.migrate(conn, spec["migrations"], spec["version_table"])
    have = adapter.schema_version(conn, spec["version_table"])
    if meta["schema_version"] and have < meta["schema_version"]:
        raise BundleError("%s store: the bundle is schema version %s, the target only %s"
                          % (store, meta["schema_version"], have))
    for t in spec["data_tables"]:
        if conn.execute('SELECT count(*) FROM "%s"' % t).fetchone()[0]:
            raise BundleError("%s store: the target already holds data (table %s); import into an empty store"
                              % (store, t))
    counts = {}
    with conn.transaction():
        for table, _pk in reversed(spec["tables"]):  # registry rows a fresh open wrote
            conn.execute('DELETE FROM "%s"' % table)
        if store == "profile":
            conn.execute("DELETE FROM store_meta")
        for table, _pk in spec["tables"]:
            t = meta["tables"].get(table)
            if t is None:
                continue
            cols = t["columns"]
            target_cols = set(conn.columns(table))
            lost = [c for c in cols if c not in target_cols]
            if lost:
                raise BundleError("%s.%s: the target has no column %s" % (store, table, ", ".join(lost)))
            sql = 'INSERT INTO "%s" (%s) VALUES (%s)' % (table, ", ".join('"%s"' % c for c in cols),
                                                       ", ".join("?" * len(cols)))
            n, rows = 0, []
            with open(os.path.join(bundle_dir, t["file"]), encoding="utf-8") as f:
                for line in f:
                    r = json.loads(line)
                    rows.append(tuple(r.get(c) for c in cols))
                    if len(rows) >= batch:
                        conn.executemany(sql, rows)
                        n += len(rows)
                        rows = []
            if rows:
                conn.executemany(sql, rows)
                n += len(rows)
            got = conn.execute('SELECT count(*) FROM "%s"' % table).fetchone()[0]
            if got != t["rows"] or n != t["rows"]:
                raise BundleError("%s.%s: %d rows in the bundle, %d stored" % (store, table, t["rows"], got))
            if conn.dialect == "postgres" and table in conn.identity_tables():
                conn.reset_identity(table)
            counts[table] = got
    return counts


def import_bundle(bundle_dir, profile=None, runner=None):
    """Load a verified bundle into empty stores (paths or URLs). Returns {store: {table: rows}}."""
    m = verify_bundle(bundle_dir)
    out = {}
    for store, target in (("profile", profile), ("runner", runner)):
        if not target:
            continue
        if store not in m["stores"]:
            raise BundleError("the bundle has no %s store" % store)
        conn = adapter.connect(target)
        try:
            out[store] = _import_store(conn, store, bundle_dir, m["stores"][store])
            if store == "profile":
                from . import readings, registry
                registry.sync(conn)  # keeps the imported ids; appends axes added to axes.json since
                # the readings table is left out of a bundle and made again here, from the answers just imported;
                # then PostgreSQL's statistics (a bulk load has none until autovacuum runs: 2.81 s before, 0.11 s after)
                res = readings.rebuild(conn)
                if res["failed"]:  # the table is a copy: the move goes on; those subjects are stale for `rebuild-readings --stale`
                    import sys
                    print("warning: the readings of %d subjects could not be worked out after the import (marked stale; "
                          "`rebuild-readings --stale` tries again): %s"
                          % (len(res["failed"]), "; ".join("%s: %s" % kv for kv in sorted(res["failed"].items())[:3])),
                          file=sys.stderr)
                readings.analyze(conn)
            elif conn.dialect == "postgres":
                conn.commit()
                conn.execute("ANALYZE")   # the runner's tables too: a bulk load leaves a table without statistics
                conn.commit()
        finally:
            conn.close()
    return out
