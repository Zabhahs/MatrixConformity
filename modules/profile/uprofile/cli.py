"""Command line: python3 -m uprofile <command> ...   (run from modules/profile/)

  init       create or migrate the store and sync the axis registry
  ingest     store scorer observations, snapshots, jyotish.py and babylonian output, journal stats, intake manifests, responses
  export     write the profile snapshot JSON the insights engine and the visualizer read
  axes       list the axis registry (Markdown or JSON)
  series     one key's values over time for a subject
  subjects   list subjects, observation counts and saved snapshots
  schema     print the DDL for SQLite or PostgreSQL
  bench      compare storage layouts on a profile snapshot (bytes)
  rebuild-readings / drop-readings
             make the readings table again (everyone, one subject, or whoever is stale), or drop it
  query      read-only SQL, or named questions over the views (current values, history, answers, pivots)
  export-bundle / import-bundle / verify-bundle
             lossless JSONL bundle of every table, the registry and checksums (SQLite <-> PostgreSQL)
  backup / restore
             online copy of a SQLite store with SQLite's backup API, and putting one back

The store is --db (default: $UPROFILE_DB, else profile.sqlite in the current directory): a path for
SQLite, or a postgresql:// URL (needs psycopg).
"""
import argparse
import json
import os
import sys

from . import db, export as export_mod, ingest as ingest_mod
from .registry import Registry, RegistryError


def build_parser():
    ap = argparse.ArgumentParser(prog="uprofile", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.environ.get("UPROFILE_DB", "profile.sqlite"), help="SQLite store path")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create or migrate the store and sync the axis registry")
    p = sub.add_parser("ingest", help="store one or more JSON documents")
    p.add_argument("files", nargs="+", help="JSON files ('-' for stdin)")
    p.add_argument("--kind", default="auto",
                   choices=["auto", "observation", "snapshot", "jyotish", "babylonian", "journal", "intake", "responses"])
    p.add_argument("--subject", help="subject id (required unless the document names one)")
    p.add_argument("--module", help="observation: module, when the values do not show it")
    p.add_argument("--observed-at", help="jyotish / babylonian / journal / intake / responses: observation time (ISO)")
    p.add_argument("--writer", help="journal: the writer to take from stats --journal output")
    p.add_argument("--birth-time-uncertainty-min", type=float, help="jyotish: birth clock uncertainty in minutes")
    p.add_argument("--birth-time-sources", type=int, help="jyotish: independent sources that agree on the birth time")
    p.add_argument("--instrument-version", help="jyotish / babylonian: engine version")
    p = sub.add_parser("export", help="write a profile snapshot")
    p.add_argument("--subject", help="subject id")
    p.add_argument("--as-of", help="YYYY-MM-DD (default today, UTC)")
    p.add_argument("--snapshot", help="rebuild a saved snapshot by its id instead")
    p.add_argument("--save", action="store_true", help="record the snapshot and the observations it holds")
    p.add_argument("--loose", action="store_true",
                   help="keep keys and modules the schema does not name in place (output may not validate)")
    p.add_argument("--pre-ruling-names", action="store_true",
                   help="write the key names readers used before the decisions council's renames "
                        "(journal.word_count, borderline.cptsd.affect_regulation, ...)")
    p.add_argument("--no-validate", action="store_true")
    p.add_argument("-o", "--out", help="output file (default stdout)")
    p = sub.add_parser("axes", help="list the axis registry")
    p.add_argument("--module")
    p.add_argument("--format", choices=["md", "json"], default="md")
    p = sub.add_parser("series", help="one key's values over time")
    p.add_argument("--subject", required=True)
    p.add_argument("key")
    sub.add_parser("subjects", help="subjects, observation counts and snapshots")
    p = sub.add_parser("schema", help="print the DDL")
    p.add_argument("--dialect", choices=sorted(db.DIALECTS), default="sqlite")
    p = sub.add_parser("bench", help="compare storage layouts on profile snapshots")
    p.add_argument("files", nargs="+")
    p.add_argument("--subjects", type=int, default=313, help="subjects to extrapolate to")
    p = sub.add_parser("rebuild-readings", help="work the readings out again into the readings table (w_value, w_take, w_stored, w_meta, w_pooled)")
    p.add_argument("--subject", help="one subject (default: everyone)")
    p.add_argument("--as-of", dest="as_of", metavar="DATE",
                   help="the date the readings that depend on it are worked out for (default today, UTC)")
    p.add_argument("--stale", action="store_true",
                   help="only subjects never built, marked stale, or built under an older version of the reading functions")
    sub.add_parser("drop-readings", help="drop the readings table and its views (nothing else is touched)")
    from . import query
    query.add_arguments(sub.add_parser("query", help="read-only SQL or named questions over the views"))
    p = sub.add_parser("export-bundle", help="write every table, the registry and checksums to a directory")
    p.add_argument("-o", "--out", required=True, help="bundle directory (new or empty)")
    p.add_argument("--runner-db", help="also the exam runner's store (path or URL)")
    p.add_argument("--no-profile", action="store_true", help="leave the profile store out")
    p = sub.add_parser("import-bundle", help="load a bundle into empty stores (--db, --runner-db)")
    p.add_argument("bundle")
    p.add_argument("--runner-db", help="exam runner store to load the bundle's runner tables into")
    p.add_argument("--no-profile", action="store_true", help="leave the profile store out")
    p = sub.add_parser("verify-bundle", help="check a bundle's checksums and row counts")
    p.add_argument("bundle")
    p = sub.add_parser("backup", help="online copy of the SQLite store (backup API)")
    p.add_argument("dest", help="file to write")
    p = sub.add_parser("restore", help="put a backup in place of the SQLite store (stop writers first)")
    p.add_argument("src", help="backup file")
    return ap


def _read(path):
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == "schema":
        sys.stdout.write(db.schema_sql(a.dialect))
        return 0
    if a.cmd == "bench":
        from . import bench
        print(json.dumps(bench.run([_read(f) for f in a.files], a.subjects), indent=1))
        return 0
    if a.cmd in ("export-bundle", "import-bundle", "verify-bundle", "backup", "restore", "query"):
        return _tools(a)
    try:
        conn = db.open_store(a.db)
    except RegistryError as e:
        print("registry: %s" % e, file=sys.stderr)
        return 2
    if a.cmd == "init":
        n = conn.execute("SELECT count(*) FROM axis").fetchone()[0]
        v = conn.execute("SELECT max(version) FROM schema_migration").fetchone()[0]
        print("%s: schema version %s, %d axes" % (a.db, v, n))
        return 0
    if a.cmd == "rebuild-readings":
        from . import readings
        import time
        t0 = time.perf_counter()
        res = readings.rebuild(conn, [a.subject] if a.subject else None, a.as_of, a.stale)
        print("readings: %d subjects, %d rows, as of %s, %.1f s" % (res["subjects"], res["rows"], res["as_of"],
                                                                  time.perf_counter() - t0))
        for uid, msg in sorted(res["failed"].items()):
            print("readings: %s marked stale: %s" % (uid, msg), file=sys.stderr)
        readings.analyze(conn)
        return 1 if res["failed"] else 0
    if a.cmd == "drop-readings":
        from . import readings
        readings.drop(conn)
        print("readings: the readings table and its views are dropped (rebuild-readings makes them again)")
        return 0
    reg = Registry(conn)
    if a.cmd == "ingest":
        rc = 0
        touched = set()
        for f in a.files:
            try:
                ing = ingest_mod.ingest(conn, reg, _read(f), a.kind, a.subject, origin=f, module=a.module,
                                        observed_at=a.observed_at, writer=a.writer,
                                        uncertainty_min=a.birth_time_uncertainty_min, sources=a.birth_time_sources,
                                        version=a.instrument_version)
            except (ingest_mod.IngestError, RegistryError, ValueError, KeyError) as e:
                print("%s: not ingested: %s" % (f, e), file=sys.stderr)
                rc = 1
                continue
            touched |= {r[0] for r in conn.execute(
                "SELECT s.uid FROM observation o JOIN subject s ON s.id = o.subject_id WHERE o.id IN (%s)"
                % ",".join(str(int(i)) for i in ing.observation_ids or [0]))}
            counts = {}
            for status, _, _, _ in ing.log:
                counts[status] = counts.get(status, 0) + 1
            print("%s: %s" % (f, ", ".join("%d %s" % (n, s) for s, n in sorted(counts.items())) or "nothing"))
        for w in reg.warnings:
            print("warning: " + w, file=sys.stderr)
        from . import readings
        for uid in sorted(touched):  # the readings table follows the answers (a failure only marks the subject stale)
            note = readings.refresh_or_mark(conn, uid)
            if note:
                print("warning: the readings of %s were not refreshed (marked stale): %s" % (uid, note), file=sys.stderr)
        return rc
    if a.cmd == "export":
        if not a.subject and not a.snapshot:
            print("export: pass --subject or --snapshot", file=sys.stderr)
            return 2
        try:
            snap, report = export_mod.export(conn, a.subject, a.as_of, a.snapshot, strict=not a.loose, save=a.save,
                                             validate_output=not a.no_validate, pre_ruling_names=a.pre_ruling_names)
        except export_mod.ExportError as e:
            print("export: %s" % e, file=sys.stderr)
            return 2
        text = json.dumps(snap, ensure_ascii=False, indent=1) + "\n"
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(text)
        else:
            sys.stdout.write(text)
        for m, keys in report["omitted_modules"].items():
            print("omitted: module %s is not in profile.schema.json (%d keys); --loose keeps it" % (m, len(keys)),
                  file=sys.stderr)
        for m, keys in report["outside_schema"].items():
            print("moved to modules.%s.extra.values_outside_schema: %s" % (m, ", ".join(keys)), file=sys.stderr)
        errs = report.get("schema_errors")
        if errs:
            for e in errs:
                print("schema: " + e, file=sys.stderr)
            return 1
        return 0
    if a.cmd == "axes":
        rows = [r for r in conn.execute("SELECT * FROM axis ORDER BY id") if not a.module or r["module"] == a.module]
        if a.format == "json":
            print(json.dumps([dict(r) for r in rows], ensure_ascii=False, indent=1))
            return 0
        print("| key | station | type | range | unit | aggregation | retest | status |")
        print("|---|---|---|---|---|---|---|---|")
        for r in rows:
            rng = json.loads(r["levels"]) if r["levels"] else None
            rng = " ".join(rng) if rng else ("%s to %s" % (_n(r["min_value"]), _n(r["max_value"]))
                                             if r["min_value"] is not None or r["max_value"] is not None else "open")
            print("| `%s` | %s | %s | %s | %s | %s | %s | %s |" % (r["key"], r["station"], r["value_type"], rng,
                                                                  r["unit"] or "", (r["aggregation"] or "").replace("|", "/"),
                                                                  r["retest"] or "", r["status"]))
        return 0
    if a.cmd == "series":
        key = reg.canonical(a.key)
        ax = reg.get(key, register=False)
        if ax is None:
            print("no axis %s" % a.key, file=sys.stderr)
            return 2
        from . import query
        if key in query.worked_out_keys():
            # a reading worked out at a passage (docs/design/essence.md section 9): a take stored without it gets it
            # from its home module's readings.py when its vessel is opened, as `query --history` answers it
            import types
            q = types.SimpleNamespace(current=False, history=key, answers=False, population=None, pivot=None,
                                      subject=a.subject, module=None, exam=None, as_of=None, min=None, max=None,
                                      equals=None)
            cols, rows = query.worked_out(conn, q, *query.run(conn, *query.named(q)))
            at = cols.index("observed_at")
            for r in rows:
                v = ax.decode(r[cols.index("num")], r[cols.index("txt")], r[cols.index("json")])
                print("%s\t%s\t%s\t%s" % (r[at], json.dumps(v, ensure_ascii=False), r[cols.index("role")],
                                          r[cols.index("observation")] or ""))
            return 0
        for r in conn.execute("SELECT o.observed_at, o.uid, o.role, o.rater, v.num, v.txt, v.jsn FROM value v "
                              "JOIN observation o ON o.id = v.observation_id JOIN subject s ON s.id = o.subject_id "
                              "WHERE s.uid = ? AND v.axis_id = ? ORDER BY o.observed_at, o.id", (a.subject, ax.id)):
            print("%s\t%s\t%s\t%s" % (r["observed_at"], json.dumps(ax.decode(r["num"], r["txt"], r["jsn"]), ensure_ascii=False),
                                      r["role"], r["uid"]))
        return 0
    if a.cmd == "subjects":
        for s in conn.execute("SELECT * FROM subject ORDER BY uid"):
            n = conn.execute("SELECT module, count(*) AS n FROM observation WHERE subject_id = ? GROUP BY module ORDER BY module",
                             (s["id"],)).fetchall()
            snaps = [r[0] for r in conn.execute("SELECT uid FROM snapshot WHERE subject_id = ? ORDER BY as_of", (s["id"],))]
            print("%s%s: %s; snapshots: %s" % (s["uid"], " (synthetic)" if s["synthetic"] else "",
                                               ", ".join("%s %d" % (r["module"], r["n"]) for r in n) or "no observations",
                                               ", ".join(snaps) or "none"))
        return 0
    return 2


def _n(x):
    return "" if x is None else ("%g" % x)


def _tools(a):
    from . import adapter, bundle
    try:
        if a.cmd == "query":
            from . import query
            db.open_store(a.db).close()  # migrate and refresh the views first
            conn = adapter.connect(a.db, readonly=True)
            try:
                return query.main(conn, a, sys.stdout)
            finally:
                conn.close()
        if a.cmd == "export-bundle":
            m = bundle.export_bundle(a.out, None if a.no_profile else a.db, a.runner_db)
            for store, s in m["stores"].items():
                print("%s: schema %s, %s" % (store, s["schema_version"],
                                             ", ".join("%s %d" % (t, v["rows"]) for t, v in s["tables"].items())))
            print("bundle written to %s (manifest.json, SHA256SUMS)" % a.out)
            return 0
        if a.cmd == "verify-bundle":
            m = bundle.verify_bundle(a.bundle)
            print("%s: ok (%s)" % (a.bundle, ", ".join("%s: %d rows" % (k, sum(t["rows"] for t in s["tables"].values()))
                                                       for k, s in m["stores"].items())))
            return 0
        if a.cmd == "import-bundle":
            res = bundle.import_bundle(a.bundle, None if a.no_profile else a.db, a.runner_db)
            for store, counts in res.items():
                print("%s: %s" % (store, ", ".join("%s %d" % kv for kv in counts.items())))
            return 0
        if adapter.dialect_of(a.db) != "sqlite":
            print("%s: backup and restore are for SQLite; for PostgreSQL use export-bundle or pg_dump" % a.cmd,
                  file=sys.stderr)
            return 2
        if a.cmd == "backup":
            adapter.backup_sqlite(adapter.sqlite_path(a.db), a.dest)
            print("%s -> %s" % (a.db, a.dest))
            return 0
        if a.cmd == "restore":
            adapter.restore_sqlite(a.src, adapter.sqlite_path(a.db))
            print("%s -> %s" % (a.src, a.db))
            return 0
    except (bundle.BundleError, ValueError, RuntimeError) as e:
        print("%s: %s" % (a.cmd, e), file=sys.stderr)
        return 1
    return 2
