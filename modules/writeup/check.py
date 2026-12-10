"""Validation of the write-up templates: the words-not-numbers rule of the insights engine
(insights.keys.disclosure_problems, reused as is), expressions that parse, tables that exist,
and every required key routed to Yesod (insights.keys.route_problems)."""
import re

from insights import engine as ins
from insights import expr
from insights.keys import disclosure_problems, route_problems

from .engine import load_templates, paragraphs

LOOKUP = re.compile(r"lookup\('([^']+)'")


def validate(templates=None):
    sections, wtables = templates or load_templates()
    _rules, itables, thresholds = ins.load_rules()
    tables = dict(itables, **wtables)
    paras = paragraphs(sections)
    problems = []
    for p in paras:
        for f in ("id", "says", "status", "basis", "requires"):
            if f not in p:
                problems.append("%s: missing field %s" % (p.get("id", "?"), f))
        if p.get("kind", "p") not in ("p", "li"):
            problems.append("%s: kind must be p or li" % p["id"])
        texts = [p.get("when") or "true"] + [s[1:] for s in ins.SLOT.findall(p.get("says", ""))
                                             if s.strip().startswith("=")]
        for t in texts:
            try:
                node = expr.parse(t.strip().lstrip("="))
            except expr.ParseError as e:
                problems.append("%s: %s" % (p["id"], e))
                continue
            for th in expr.thresholds_in(node):
                if th not in thresholds:
                    problems.append("%s: unknown threshold T.%s" % (p["id"], th))
            for fn in expr.calls_in(node):
                if not hasattr(ins.Context, "f_" + fn):
                    problems.append("%s: unknown function %s()" % (p["id"], fn))
        for t in LOOKUP.findall(p.get("says", "") + " " + (p.get("when") or "")):
            if t not in tables:
                problems.append("%s: unknown table %s" % (p["id"], t))
    problems += disclosure_problems(paras, wtables, thresholds)
    problems += route_problems(paras)
    return problems
