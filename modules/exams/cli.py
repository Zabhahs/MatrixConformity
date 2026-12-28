"""python -m exams {build [--check] | validate | list | show ID | sequence ID [ID ...]}  (run from modules/)"""
import argparse
import json
import sys

from . import build as build_mod
from .loader import items_in_order, load, load_all
from .sequence import administration
from .validate import groups_problems, validate_all


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m exams", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write defs/*.json from the sources")
    b.add_argument("--check", action="store_true", help="write nothing; exit 1 if defs/ differs from the sources")
    sub.add_parser("validate", help="validate every definition (schema and cross-references) and the thematic groups")
    sub.add_parser("list", help="one line per exam")
    s = sub.add_parser("show", help="an exam's items in administration order")
    s.add_argument("exam")
    q = sub.add_parser("sequence", help="question sequence for exams, with the consistency planner applied")
    q.add_argument("exams", nargs="+")
    q.add_argument("--decisions", help="JSON file {overlap id: decision}")
    q.add_argument("--preview-ask-once", default="", help="comma-separated relations planned as ask_once")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        stale = build_mod.write(check=a.check)
        if a.check:
            print(json.dumps({"stale": stale}))
            return 1 if stale else 0
        print(json.dumps({"written": stale}))
        return 0
    if a.cmd == "validate":
        res = dict(validate_all(), groups=groups_problems())
        bad = {k: v for k, v in res.items() if v}
        for k in sorted(res):
            print(("FAIL " if res[k] else "ok   ") + k + "".join("\n     " + p for p in res[k]))
        return 1 if bad else 0
    if a.cmd == "list":
        for k, d in load_all().items():
            print(f"{k:16} {d['status']:8} {len(d['items']):4} items  {len(d['blocks'])} blocks  {d['title']}")
        return 0
    if a.cmd == "show":
        d = load(a.exam)
        for it in items_in_order(d):
            print(f"{it['block']:18} {it['order']:3} {it['id']:22} {it['status']:8} {it['text'][:90]}")
        return 0
    if a.cmd == "sequence":
        dec = None
        if a.decisions:
            with open(a.decisions, encoding="utf-8") as f:
                dec = json.load(f)
        rels = [r.strip() for r in a.preview_ask_once.split(",") if r.strip()]
        json.dump(administration(a.exams, dec, rels), sys.stdout, indent=1, ensure_ascii=False)
        print()
        return 0


if __name__ == "__main__":
    sys.exit(main())
