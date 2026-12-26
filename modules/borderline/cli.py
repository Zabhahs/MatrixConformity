"""Command line: python3 -m borderline <score|formula|feeds> ...  (run from modules/)

  score    score answers and the source modules' profile keys into the borderline module object
  formula  print the coordinate formula in force and where it came from
  feeds    list the declared feeds and the value each would take from a profile snapshot
"""
import argparse
import json
import sys

from . import feeds as feeds_mod
from . import formula as formula_mod
from . import rulings as rulings_mod
from . import scorer


def _load(path):
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _feed_args(a):
    over = _load(a.feeds) or {}
    for spec in a.feed or []:
        fid, _, rest = spec.partition("=")
        if rest == "off" or rest == "on":
            over[fid] = {"state": rest}
        elif rest.startswith("fixed:"):
            over[fid] = {"state": "fixed", "value": json.loads(rest[6:])}
        else:
            raise SystemExit("--feed %s: use ID=on, ID=off or ID=fixed:<json>" % spec)
    return over


def build_parser():
    ap = argparse.ArgumentParser(prog="borderline", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score", help="score the Borderline composite")
    p.add_argument("--answers", help="answers JSON (draft items, external instruments); see the scorer doc")
    p.add_argument("--profile", help="profile snapshot JSON (visualizer format, or a flat key object) to read feeds from")
    p.add_argument("--feeds", help="feed states JSON: {feed_id: {state: on|fixed|off, value}}")
    p.add_argument("--feed", action="append", metavar="ID=STATE",
                   help="set one feed: ID=on, ID=off, ID=fixed:<json value> (repeatable)")
    p.add_argument("--formula", help="coordinate formula JSON to use instead of the ruling or default")
    p.add_argument("--rulings", default=rulings_mod.RULINGS_PATH, help="decisions council rulings JSON")
    p.add_argument("--observed-at", help="observation time (ISO 8601); default the answers' or now")
    p.add_argument("--merge", action="store_true",
                   help="print the --profile snapshot with the borderline module merged in")
    p.add_argument("--validate", action="store_true",
                   help="validate the output (merged into a snapshot) against profile.schema.json")
    p.add_argument("--out", help="write the JSON here instead of stdout")
    p = sub.add_parser("formula", help="show the coordinate formula in force")
    p.add_argument("--formula")
    p.add_argument("--rulings", default=rulings_mod.RULINGS_PATH)
    p = sub.add_parser("feeds", help="list feeds and their values from a profile")
    p.add_argument("--profile")
    return ap


def _validate(snap):
    import jsonschema
    with open(scorer.SCHEMA_PATH, encoding="utf-8") as f:
        jsonschema.validate(snap, json.load(f))


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == "formula":
        r = rulings_mod.read(a.rulings)
        if a.formula:
            out = {"source": "file", "formula": formula_mod.load(a.formula)}
        elif r["coordinate"] and r["coordinate"]["status"] == "ruled":
            out = {"source": "ruling", "ref": r["coordinate"]["ref"], "formula": r["coordinate"]["formula"]}
        else:
            out = {"source": "default", "formula": formula_mod.load(),
                   "ruling": r["coordinate"], "rulings_file": r["file"]}
        out["components_used"] = formula_mod.components_used(out["formula"])
        print(json.dumps(out, indent=2))
        return 0
    if a.cmd == "feeds":
        params = scorer.load_params()
        fs, obs = feeds_mod.resolve(_load(a.profile), {}, params)
        print(json.dumps({"feeds": fs, "recorded_only": list(feeds_mod.RECORDED_ONLY),
                          "signals": feeds_mod.signals(fs, obs, params, feeds_mod.flatten(_load(a.profile))[0])}, indent=2))
        return 0
    snapshot = _load(a.profile)
    try:
        mod = scorer.score(_load(a.answers) or {}, snapshot, _feed_args(a), formula_path=a.formula,
                           rulings_path=a.rulings, observed_at=a.observed_at)
    except (scorer.InputError, feeds_mod.FeedError, formula_mod.FormulaError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    snap = scorer.merge_into_snapshot(snapshot or {"schema_version": "1", "snapshot_id": "borderline-only",
                                                   "as_of": mod["observation"]["observed_at"][:10],
                                                   "modules": {}}, mod) \
        if (a.merge or a.validate) else None
    if a.validate:
        if snapshot is not None and "modules" not in snapshot:
            print("error: --validate needs a visualizer-format --profile, or none", file=sys.stderr)
            return 2
        _validate(snap)
        print("valid against profile.schema.json", file=sys.stderr)
    text = json.dumps(snap if a.merge else mod, indent=2, ensure_ascii=False)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)
    flag = {k: v for k, v in mod["values"].items() if k.startswith("borderline.flags.")}
    if any(flag.values()):
        print("flag: %s" % ", ".join(k for k, v in flag.items() if v), file=sys.stderr)
    return 0
