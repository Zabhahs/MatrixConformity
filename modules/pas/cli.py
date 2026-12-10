"""Command line (run from modules/):

  python3 -m pas score FILE [--key KEY.json] [--snapshot] [--out OUT.json]
      Score a Wechsler or PASQ input file; prints a modules.pas entry (observation, values,
      key_meta, extra) in the shape of visualizer/schema/profile.schema.json. --snapshot wraps it
      in a full profile snapshot.
  python3 -m pas key [--key KEY.json]
      Show which PASQ key is in use for each part, its status and file.
"""
import argparse
import json
import sys

from . import observe, pasq, wechsler


def _dump(obj, out=None):
    s = json.dumps(obj, ensure_ascii=False, indent=1)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(s + "\n")
    else:
        print(s)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m pas", description="PAS scorer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sc = sub.add_parser("score", help="score a Wechsler or PASQ input file")
    sc.add_argument("file")
    sc.add_argument("--key", help="PASQ key file (default: instruments/pasq_key.json, else the provisional key)")
    sc.add_argument("--snapshot", action="store_true", help="wrap in a full profile snapshot")
    sc.add_argument("--subject-id")
    sc.add_argument("--out")
    k = sub.add_parser("key", help="show the PASQ key in use")
    k.add_argument("--key")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "key":
            _dump(pasq.load_key(a.key)["meta"])
            return 0
        with open(a.file, encoding="utf-8") as f:
            inp = json.load(f)
        entry = observe.score(inp, a.key)
        if a.snapshot:
            entry = observe.snapshot(entry, subject_id=a.subject_id or inp.get("subject_id"),
                                     synthetic=inp.get("synthetic"))
        _dump(entry, a.out)
        return 0
    except (OSError, json.JSONDecodeError, ValueError, KeyError, wechsler.ScoreError) as e:
        print(f"pas: error: {e}", file=sys.stderr)
        return 2
