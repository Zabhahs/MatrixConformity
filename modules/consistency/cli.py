"""Command line: python3 -m consistency <subcommand> ...  (run from modules/)

  plan EXAM [EXAM ...]          question order with ask_once duplicates removed, and the count saved
  check RESPONSES.json          derive ask_once answers, compare ask_both groups, emit consistency.*
  explain RESULT.json --id ID --text TEXT
                                store the subject's explanation with a divergence
  overlaps [--exam E] [--id ID] the overlap registry with levels, thresholds and ask_once effects
  summary                       counts of items and overlaps
  build                         regenerate registry/items.json from the documents
"""
import argparse
import json
import sys
from collections import Counter

from . import check as check_mod
from . import extract
from .plan import plan as plan_fn
from .registry import Registry


def _p(obj, out=None):
    s = json.dumps(obj, ensure_ascii=False, indent=1)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(s + "\n")
    else:
        print(s)


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _registry(args):
    reg = Registry()
    if getattr(args, "decisions", None):
        reg.apply_decisions(_load(args.decisions))
    return reg


def summary(reg):
    per_exam = Counter(e for e, _ in reg.order)
    with_text = Counter(e for (e, _), it in reg.items.items() if it["text"] is not None)
    rel, pair, lvl, pair_lvl, status = Counter(), Counter(), Counter(), Counter(), Counter()
    for o in reg.overlaps:
        d = reg.describe(o)
        ex = d["exams"]
        p = " <-> ".join(ex) if len(ex) > 1 else f"{ex[0]} (within)"
        rel[(d["relation"], d["level"])] += 1
        pair[p] += 1
        lvl[d["level"]] += 1
        pair_lvl[(p, d["level"])] += 1
        status[d["status"]] += 1
    return {"items_per_exam": dict(per_exam), "items_with_text_in_repo": dict(with_text),
            "items_total": len(reg.order), "overlaps_total": len(reg.overlaps),
            "overlaps_by_level": dict(lvl), "overlaps_by_status": dict(status),
            "overlaps_by_relation_and_level": {f"{r} / {l}": n for (r, l), n in sorted(rel.items())},
            "overlaps_by_exam_pair": dict(sorted(pair.items())),
            "overlaps_by_exam_pair_and_level": {f"{p} / {l}": n for (p, l), n in sorted(pair_lvl.items())},
            "comparable_now": sum(1 for o in reg.overlaps if not reg.not_comparable_reason(o)),
            "instruments_without_items": [i["instrument"] for i in reg.data["instruments_without_items"]]}


def build_parser():
    ap = argparse.ArgumentParser(prog="consistency", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="question order with duplicates removed")
    p.add_argument("exams", nargs="+")
    p.add_argument("--decisions", help="JSON {overlap id: ask_once|ask_both|undecided} overriding the registry")
    p.add_argument("--preview-ask-once", default="",
                   help="comma-separated relations whose undecided groups are treated as ask_once for this plan")
    p.add_argument("--cross-exam-only", action="store_true",
                   help="with --preview-ask-once: only groups whose members are in different exams")
    p.add_argument("--counts-only", action="store_true")
    p = sub.add_parser("check", help="check a set of responses")
    p.add_argument("responses")
    p.add_argument("--decisions")
    p.add_argument("--now", help="ISO time recorded as observed_at / detected_at (default: now, UTC)")
    p.add_argument("-o", "--out", help="write the observation here (default stdout)")
    p.add_argument("--filled", help="also write the responses with derived answers filled in")
    p = sub.add_parser("explain", help="store an explanation with a divergence")
    p.add_argument("result")
    p.add_argument("--id", required=True, help="divergence id (the overlap id)")
    p.add_argument("--text", required=True)
    p.add_argument("--at", help="ISO time of the explanation (default now)")
    p.add_argument("-o", "--out", help="write here (default: overwrite RESULT)")
    p = sub.add_parser("overlaps", help="list overlap groups")
    p.add_argument("--exam")
    p.add_argument("--id")
    p.add_argument("--decisions")
    sub.add_parser("summary", help="counts")
    sub.add_parser("build", help="regenerate registry/items.json")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "build":
        d = extract.write()
        _p({"written": extract.ITEMS_PATH, "items": len(d["items"])})
        return 0
    reg = _registry(args)
    if args.cmd == "plan":
        rels = tuple(r.strip() for r in args.preview_ask_once.split(",") if r.strip())
        res = plan_fn(reg, args.exams, rels, args.cross_exam_only)
        if args.counts_only:
            res = {k: v for k, v in res.items() if k not in ("order",)}
        _p(res)
    elif args.cmd == "check":
        res = check_mod.run(reg, _load(args.responses), args.now)
        if args.filled:
            _p(res["extra"]["filled_responses"], args.filled)
        _p(res, args.out)
    elif args.cmd == "explain":
        res = check_mod.explain(_load(args.result), args.id, args.text, args.at)
        _p(res, args.out or args.result)
        if args.out:
            pass
        d = next(x for x in res["values"]["consistency.divergences"] if x["id"] == args.id)
        print(json.dumps({"stored": args.id, "explained_at": d["explained_at"],
                          "unexplained": res["values"]["consistency.unexplained"]}), file=sys.stderr)
    elif args.cmd == "overlaps":
        out = [reg.describe(o) for o in reg.overlaps
               if (not args.exam or any(m["exam"] == args.exam for m in o["members"]))
               and (not args.id or o["id"] == args.id)]
        _p(out)
    elif args.cmd == "summary":
        _p(summary(reg))
    return 0
