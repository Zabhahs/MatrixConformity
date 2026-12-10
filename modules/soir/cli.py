"""python3 -m soir score FILE [--aggregation sum|average] [--form 9-point|5-point]
                              [--snapshot] [--rulings PATH] [--as-of DATE]

Run from the modules/ directory. FILE is an input document (docs/modules/soir-scorer.md) or
"-" for stdin. Prints the modules.soir block (or, with --snapshot, a whole profile snapshot)
as JSON on stdout.

python3 -m soir config   prints the aggregation and form that would be used, and their basis.
"""
import argparse
import json
import sys

from . import config, observe, scoring


def _parser():
    p = argparse.ArgumentParser(prog="python3 -m soir", description="SOI-R scorer")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score", help="score one SOI-R administration")
    s.add_argument("file")
    s.add_argument("--aggregation", choices=scoring.AGGREGATIONS)
    s.add_argument("--form", choices=scoring.FORMS)
    s.add_argument("--rulings", default=config.RULINGS_PATH, help="council rulings file")
    s.add_argument("--snapshot", action="store_true", help="wrap the block in a profile snapshot")
    s.add_argument("--as-of", help="snapshot as_of date (default: the observation date)")
    c = sub.add_parser("config", help="show the aggregation and form in force")
    c.add_argument("--aggregation", choices=scoring.AGGREGATIONS)
    c.add_argument("--form", choices=scoring.FORMS)
    c.add_argument("--rulings", default=config.RULINGS_PATH)
    return p


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        if args.cmd == "config":
            out = config.resolve(args.aggregation, args.form, args.rulings)
        else:
            if args.file == "-":
                inp = json.load(sys.stdin)
            else:
                with open(args.file, encoding="utf-8") as fh:
                    inp = json.load(fh)
            out = observe.build(inp, args.aggregation, args.form, args.rulings)
            if args.snapshot:
                out = observe.snapshot(out, as_of=args.as_of, subject_id=inp.get("subject_id"))
    except (scoring.ScoringError, ValueError, OSError) as e:
        print("soir: error: %s" % e, file=sys.stderr)
        return 2
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0
