"""Command line: python3 -m insights <run|check|catalogue> ...  (run from modules/)

  run        evaluate the rules against a profile snapshot and print JSON or Markdown
  check      validate the rule files against the module documents, the symbol lexicon and the
             tree (every required key must have a route to Yesod)
  catalogue  print the rule catalogue as a Markdown table
"""
import argparse
import json
import sys

from . import engine, profile


def build_parser():
    ap = argparse.ArgumentParser(prog="insights", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="evaluate the rules against a profile snapshot")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--profile", help="profile snapshot JSON (profile.schema.json format, or a flat key object); "
                                       "passed through the Yesod gather (descent.descend)")
    src.add_argument("--gathered", help="a gathered snapshot (python3 -m descent gather), read as is")
    p.add_argument("--asof", help="as-of date passed to the gather (YYYY-MM-DD; default the snapshot's as_of)")
    p.add_argument("--top", type=int, help="show only the N highest-ranked insights")
    p.add_argument("--format", choices=["json", "md"], default="json")
    p.add_argument("--observation", help="also write the insights.* observation to this file")
    p.add_argument("--rules", default=engine.RULES_DIR, help="rules directory (default modules/insights/rules)")
    p.add_argument("--no-basis", action="store_true", help="Markdown: leave out the id/strength/basis line")
    p = sub.add_parser("check", help="validate the rule files")
    p.add_argument("--rules", default=engine.RULES_DIR)
    p = sub.add_parser("catalogue", help="print the rule catalogue as Markdown")
    p.add_argument("--rules", default=engine.RULES_DIR)
    p.add_argument("--blocked", action="store_true", help="list only the rules blocked until a value is defined")
    return ap


def _blocked_reason(r, thresholds):
    b = engine.static_block(r, thresholds)
    return b


def catalogue(rules, thresholds, only_blocked=False):
    rows = ["| id | group | modules | inputs | condition | status |", "|---|---|---|---|---|---|"]
    if only_blocked:
        rows = ["| id | blocked by | value needed |", "|---|---|---|"]
    for r in rules:
        b = _blocked_reason(r, thresholds)
        if only_blocked:
            if b:
                rows.append("| %s | %s | %s |" % (r["id"], b["by"], b["what"]))
            continue
        st = r["status"] + (" (blocked)" if b else "")
        inputs = ", ".join("`%s`" % k for k in r["requires"]) or "none"
        rows.append("| %s | %s | %s | %s | %s | %s |" % (r["id"], r["group"], ", ".join(r["modules"]),
                                                       inputs, r["when_text"].replace("|", "\\|"), st))
    return "\n".join(rows) + "\n"


def main(argv=None):
    a = build_parser().parse_args(argv)
    rules, tables, thresholds = engine.load_rules(a.rules)
    if a.cmd == "check":
        from .keys import validate
        problems = validate(rules, tables, thresholds)
        for p in problems:
            print(p)
        print("%d rules, %d problems" % (len(rules), len(problems)))
        return 1 if problems else 0
    if a.cmd == "catalogue":
        sys.stdout.write(catalogue(rules, thresholds, a.blocked))
        return 0
    from descent import DescentError
    try:
        snap = profile.load_gathered(a.gathered) if a.gathered else profile.load(a.profile, a.asof)
    except DescentError as e:
        print("insights: %s" % e, file=sys.stderr)
        return 2
    result = engine.run(snap, rules, tables, thresholds, top=a.top)
    if a.observation:
        with open(a.observation, "w", encoding="utf-8") as f:
            json.dump(engine.observation(result), f, ensure_ascii=False, indent=1)
    if a.format == "md":
        sys.stdout.write(engine.markdown(result, show_basis=not a.no_basis))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0
