"""Which aggregation and form to score with, and where that choice came from.

Order, first match wins, for each of the two settings separately:

1. explicit: the caller's choice (CLI flag or the input file's "aggregation" / "form");
2. council: docs/audit/decisions-council/rulings.json, when it exists and holds a SOI-R ruling;
3. proposed: Penke & Asendorpf's published scoring, the 9-point version with facet scores as
   item means (marked "proposed" until the council rules).

The council file's format was not fixed when this was written. read_council() accepts any JSON
in which a SOI-R ruling is an object that names SOI-R (in its key or in an "id", "topic",
"question", "subject" or "module" field) and either carries "aggregation" / "form" fields or
states them in a "ruling" / "decision" / "verdict" text ("average", "mean", "sum"; "9-point",
"5-point").
"""
import json
import os
import re

from .scoring import AGGREGATIONS, FORMS

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RULINGS_PATH = os.path.join(REPO_ROOT, "docs", "audit", "decisions-council", "rulings.json")

PROPOSED = {"aggregation": "average", "form": "9-point"}
PROPOSED_BASIS = ("Penke & Asendorpf (2008) score each facet on the 9-point version as the mean "
                  "of its items; the Short Manual allows sum or average (docs/modules/soi-r.md). "
                  "Proposed until the decisions council rules.")

_SOI = re.compile(r"\bsoi[-_ .]?r\b|\bsoir\b", re.I)
_NAME_FIELDS = ("id", "topic", "question", "subject", "module", "key", "title", "name")
_TEXT_FIELDS = ("ruling", "decision", "verdict", "resolution", "outcome", "value")


def _from_text(text):
    out = {}
    t = text.lower()
    sums = bool(re.search(r"\bsum(med|s)?\b", t))
    avgs = bool(re.search(r"\b(average[ds]?|mean)\b", t))
    if sums != avgs:
        out["aggregation"] = "sum" if sums else "average"
    nine = bool(re.search(r"\b9[- ]?point\b", t))
    five = bool(re.search(r"\b5[- ]?point\b", t))
    if nine != five:
        out["form"] = "9-point" if nine else "5-point"
    return out


def _extract(node):
    out = {}
    if node.get("aggregation") in AGGREGATIONS:
        out["aggregation"] = node["aggregation"]
    if node.get("form") in FORMS:
        out["form"] = node["form"]
    for f in _TEXT_FIELDS:
        v = node.get(f)
        if isinstance(v, str):
            for k, val in _from_text(v).items():
                out.setdefault(k, val)
        elif isinstance(v, dict):
            for k, val in _extract(v).items():
                out.setdefault(k, val)
    return out


def _walk(node, named, found):
    if isinstance(node, dict):
        here = named or any(isinstance(node.get(f), str) and _SOI.search(node[f]) for f in _NAME_FIELDS)
        if here:
            for k, v in _extract(node).items():
                found.setdefault(k, v)
        for k, v in node.items():
            _walk(v, here or bool(_SOI.search(str(k))), found)
    elif isinstance(node, list):
        for v in node:
            _walk(v, named, found)


def read_council(path=RULINGS_PATH):
    """Return ({"aggregation"?, "form"?}, path) from the council file, or ({}, None)."""
    if not path or not os.path.isfile(path):
        return {}, None
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    found = {}
    _walk(data, False, found)
    return found, (path if found else None)


def resolve(aggregation=None, form=None, rulings_path=RULINGS_PATH):
    """Return {"aggregation", "form", "aggregation_basis", "form_basis", "status", "council_file"}.

    Each basis is "explicit", "council" or "proposed"; status is "proposed" if either setting
    is, "council" if both came from the council, otherwise "explicit"."""
    council, council_file = read_council(rulings_path)
    out = {"council_file": os.path.relpath(council_file, REPO_ROOT) if council_file else None}
    for name, explicit in (("aggregation", aggregation), ("form", form)):
        if explicit is not None:
            allowed = AGGREGATIONS if name == "aggregation" else FORMS
            if explicit not in allowed:
                raise ValueError("%s must be one of %s, got %r" % (name, allowed, explicit))
            out[name], out[name + "_basis"] = explicit, "explicit"
        elif name in council:
            out[name], out[name + "_basis"] = council[name], "council"
        else:
            out[name], out[name + "_basis"] = PROPOSED[name], "proposed"
    bases = (out["aggregation_basis"], out["form_basis"])
    out["status"] = "proposed" if "proposed" in bases else ("council" if bases == ("council", "council") else "explicit")
    return out
