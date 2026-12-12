"""Command line: python3 -m descent gather --profile SNAPSHOT [--asof DATE] [--daat CLARITY.json | --no-daat]

Prints the gathered snapshot as JSON (keys with value, station, route, letters; measure; closed;
unresolved; provenance). The insights engine reads such a file with `run --gathered`.
"""
import argparse
import json
import sys

from .gather import DescentError, descend


def main(argv=None):
    ap = argparse.ArgumentParser(prog="descent", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gather", help="descend a profile snapshot and print the gather")
    g.add_argument("--profile", required=True, help="profile snapshot (profile.schema.json format)")
    g.add_argument("--asof", help="as-of date (default the snapshot's)")
    g.add_argument("--daat", help="JSON object of clarity.* keys from the clarity main phase (default: run the "
                                  "letters and Da'at as every output does, visualizer.resolver.resolve.gather)")
    g.add_argument("--no-daat", action="store_true", help="gather without the letters and Da'at (every gate open)")
    g.add_argument("--values", action="store_true", help="print only {key: value}")
    a = ap.parse_args(argv)
    with open(a.profile, encoding="utf-8") as f:
        snap = json.load(f)
    daat = None
    if a.daat:
        with open(a.daat, encoding="utf-8") as f:
            daat = json.load(f)
    try:
        if a.daat or a.no_daat:
            g = descend(snap, as_of=a.asof, daat=daat)
        else:  # the gather the outputs read (docs/audit/data-chain/review.md 10)
            from visualizer.resolver.resolve import gather as outputs_gather
            g = outputs_gather(snap, as_of=a.asof)
    except DescentError as e:
        print("descent: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(g.values() if a.values else g.to_json(), ensure_ascii=False, indent=1, default=str))
    return 0
