"""Command line: python3 -m anima_animus <subcommand> ...  (run from modules/)

  score FILE [--previous PREV] [--config CFG] [--rulings R] [--profile] [--validate] [--out OUT]
                     score one administration; prints the modules.anima_animus block
                     (or, with --profile, a whole profile snapshot)
  config [--config CFG] [--rulings R]
                     the settings in force for the pending decisions, with their status
  route FILE         the routing steps only, from the "inputs" of FILE
"""
import argparse
import json
import os
import sys

from . import routing, scoring
from .config import REPO, RULINGS_PATH, Config, ConfigError
from .scorer import as_document, score, snapshot

SCHEMA = os.path.join(REPO, "modules", "visualizer", "schema", "profile.schema.json")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _p(obj, out=None):
    s = json.dumps(obj, ensure_ascii=False, indent=1)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(s + "\n")
    else:
        print(s)


def _cfg(args):
    over = _load(args.config) if getattr(args, "config", None) else None
    rulings = args.rulings if getattr(args, "rulings", None) else RULINGS_PATH
    return Config(rulings_path=rulings, overrides=over)


def validate(snap):
    import jsonschema
    jsonschema.validate(snap, _load(SCHEMA))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m anima_animus", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("score", "config", "route"):
        sp = sub.add_parser(name)
        if name != "config":
            sp.add_argument("file")
        sp.add_argument("--config", help="JSON file of setting overrides")
        sp.add_argument("--rulings", help="rulings file (default: %s)" % os.path.relpath(RULINGS_PATH, REPO))
        sp.add_argument("--out")
        if name == "score":
            sp.add_argument("--previous", help="an earlier output (block or snapshot) to carry into history")
            sp.add_argument("--profile", action="store_true", help="wrap the block in a profile snapshot")
            sp.add_argument("--validate", action="store_true",
                            help="validate the snapshot against the visualizer profile schema")
    args = ap.parse_args(argv)
    try:
        cfg = _cfg(args)
        if args.cmd == "config":
            _p(cfg.report(), args.out)
            return 0
        data = _load(args.file)
        if args.cmd == "route":
            inp = routing.normalise_inputs(as_document(data).get("inputs"))
            rt = routing.route(inp, cfg)
            rt["steps"] = {str(k): v for k, v in rt["steps"].items()}
            rt["step_notes"] = {str(k): v for k, v in rt["step_notes"].items()}
            _p(rt, args.out)
            return 0
        data = as_document(data)
        prev = _load(args.previous) if args.previous else None
        block = score(data, cfg, previous=prev)
        snap = snapshot(block, data)
        if args.validate:
            validate(snap)
        _p(snap if args.profile else block, args.out)
        return 0
    except (ConfigError, routing.InputError, scoring.ResponseError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
