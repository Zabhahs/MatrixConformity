"""Command line: python3 -m qcae score FILE  (run from modules/)

  score   score a QCAE responses file and print the modules.qcae observation
          (modules/visualizer/schema/profile.schema.json) as JSON
"""
import argparse
import json
import sys

from . import scoring


def build_parser():
    ap = argparse.ArgumentParser(prog="qcae", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score", help="score a responses file")
    p.add_argument("file", help='responses JSON: {"qcae": {"1": 3, ...}, "ptarousal": {...}}')
    p.add_argument("--previous", help="an earlier output of this command (entry or snapshot); "
                                      "becomes this observation's history")
    p.add_argument("--at", help="observed_at (ISO date-time; default the file's _at, else now)")
    p.add_argument("--source", choices=sorted(scoring.SOURCE_FACTOR), help="observation source (default in_app)")
    p.add_argument("--snapshot", action="store_true", help="wrap the entry in a profile snapshot")
    p.add_argument("--out", help="write to this file instead of stdout")
    return ap


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _entry(obj):
    if "modules" in obj:
        return obj["modules"]["qcae"]
    return obj


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        prev = _entry(_load(args.previous)) if args.previous else None
        entry = scoring.score(_load(args.file), previous=prev, observed_at=args.at, source=args.source)
    except (scoring.ScoringError, KeyError, OSError, json.JSONDecodeError) as e:
        print(f"qcae: {e}", file=sys.stderr)
        return 2
    out = scoring.snapshot(entry) if args.snapshot else entry
    text = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0
