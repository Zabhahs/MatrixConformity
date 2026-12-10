"""Command line: python3 -m raadsr score FILE  (run from modules/)

  score   score a responses file (or a consistency check result) and print the raadsr observation
"""
import argparse
import json
import sys

from consistency.registry import Registry

from . import scorer


def build_parser():
    ap = argparse.ArgumentParser(prog="raadsr", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score", help="score one RAADS-R administration")
    p.add_argument("file", help="responses JSON (consistency format) or a `consistency check` result")
    p.add_argument("--decisions", help="overlap decisions JSON applied for this run, as in `consistency check`")
    p.add_argument("--no-derive", action="store_true", help="score the answers as given; derive nothing")
    p.add_argument("--now", help="ISO time used when no answer carries one")
    p.add_argument("--retake-count", type=int, default=0, help="number of earlier RAADS-R takes (default 0)")
    p.add_argument("--source", default="in_app", choices=["in_app", "transcribed", "synthetic"],
                   help="observation source (default in_app)")
    p.add_argument("--snapshot", action="store_true", help="wrap the observation in a profile snapshot")
    p.add_argument("--as-of", help="snapshot as_of date (with --snapshot; default the observation date)")
    p.add_argument("-o", "--out", help="write JSON here instead of stdout")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    with open(a.file, encoding="utf-8") as f:
        data = json.load(f)
    reg = Registry()
    if a.decisions:
        with open(a.decisions, encoding="utf-8") as f:
            reg.apply_decisions(json.load(f))
    try:
        res = scorer.score(data, reg, derive=not a.no_derive, now=a.now, retake_count=a.retake_count,
                           source=a.source)
    except ValueError as e:
        print("raadsr: %s" % e, file=sys.stderr)
        return 2
    if a.snapshot:
        res = scorer.snapshot(res, a.as_of)
    text = json.dumps(res, indent=1, ensure_ascii=False) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0
