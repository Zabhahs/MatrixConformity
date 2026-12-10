"""Command line: python3 -m uprofile <command> ...   (run from modules/profile/)

  init       create or migrate the store and sync the axis registry
  ingest     store scorer observations, snapshots, jyotish.py output, journal stats, intake manifests, responses
  export     write the profile snapshot JSON the insights engine and the visualizer read
  axes       list the axis registry (Markdown or JSON)
  series     one key's values over time for a subject
  subjects   list subjects, observation counts and saved snapshots
  schema     print the DDL for SQLite or PostgreSQL
  bench      compare storage layouts on a profile snapshot (bytes)

The store is --db (default: $UPROFILE_DB, else profile.sqlite in the current directory).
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
                   choices=["auto", "observation", "snapshot", "jyotish", "journal", "intake", "responses"])
    p.add_argument("--subject", help="subject id (required unless the document names one)")
    p.add_argument("--module", help="observation: module, when the values do not show it")
    p.add_argument("--observed-at", help="jyotish / journal / intake / responses: observation time (ISO)")
    p.add_argument("--writer", help="journal: the writer to take from stats --journal output")
    p.add_argument("--birth-time-uncertainty-min", type=float, help="jyotish: birth clock uncertainty in minutes")
    p.add_argument("--birth-time-sources", type=int, help="jyotish: independent sources that agree on the birth time")
    p.add_argument("--instrument-version", help="jyotish: engine version")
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
    p.add_argument("--subjects", type=int, default=1000, help="subjects to extrapolate to")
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
    reg = Registry(conn)
    if a.cmd == "ingest":
        rc = 0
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
            counts = {}
            for status, _, _, _ in ing.log:
                counts[status] = counts.get(status, 0) + 1
            print("%s: %s" % (f, ", ".join("%d %s" % (n, s) for s, n in sorted(counts.items())) or "nothing"))
        for w in reg.warnings:
            print("warning: " + w, file=sys.stderr)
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
