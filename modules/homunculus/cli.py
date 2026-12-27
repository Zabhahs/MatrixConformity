"""Command line: python3 -m homunculus eval  (run from modules/)

  eval   run eval/scenarios.json on the recorded replies of eval/recorded.json, through the fake provider and the
         grounding checks; exits 1 when a scenario does not end as it says it should
"""
import argparse
import json

from . import conversation
from .context import _read
from .provider import FakeProvider


def evaluate():
    """[(scenario id, what went wrong or None)]"""
    data = json.loads(_read("eval/scenarios.json"))
    recorded = json.loads(_read("eval/recorded.json"))["replies"]
    out = []
    for s in data["scenarios"]:
        given = dict(data["base"], **s.get("given", {}))
        day = dict(data["base"]["day"], **given.pop("day"))
        provider = FakeProvider({s["message"]: recorded[s["id"]]} if s["id"] in recorded else {})
        messages = s.get("before", []) + [{"role": "person", "text": s["message"]}]
        got = conversation.turn(provider, day, messages, **given)
        want = s["expect"]
        wrong = {k: got.get(k) for k in want if got.get(k) != want[k]}
        if (got["status"] == "scripted") == bool(provider.requests):
            wrong["provider calls"] = len(provider.requests)
        out.append((s["id"], wrong or None))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="homunculus", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_subparsers(dest="cmd", required=True).add_parser("eval", help="run the evaluation on the recorded replies")
    ap.parse_args(argv)
    results = evaluate()
    for sid, wrong in results:
        print("%-28s %s" % (sid, "ok" if wrong is None else "FAILED, got %s" % json.dumps(wrong, ensure_ascii=False)))
    failed = sum(1 for _, wrong in results if wrong is not None)
    print("%d scenarios, %d failed" % (len(results), failed))
    return 1 if failed else 0
