"""What the decisions council has ruled for the Borderline composite, if anything.

The council writes docs/audit/decisions-council/rulings.json. Its format was not fixed when this
was written, so the reader is tolerant (the same approach as modules/soir/config.py). It looks
for three things anywhere in the file:

1. The coordinate. An object that names the Borderline coordinate (in its key, or in an "id",
   "topic", "question", "subject", "module", "key", "title" or "name" field, e.g.
   "borderline_coordinate" or "Borderline coordinate: formula, weights and range") and carries
   one of: a "formula" object in the format of modules/borderline/data/coordinate.default.json;
   a "components" table {name: {"w": weight, "s": text}} (the council's format of 2026-12-10,
   read through data/ruling_adapter.json); or a "formula_file" path (relative to the repository
   root). A "range" beside the components table is kept.
2. Key members. Under a "borderline" object, entries "borderline.<group>.*" carrying "members"
   (and optionally "replaces") fix which sub-keys are written for that group.
3. Key renames. An object under a key or name containing "rename" whose string-to-string
   entries have keys starting "borderline." (old key -> new key).
4. The self-harm flag. An object named "safety", or naming "self_harm" or "dcs.5", that carries
   "items" (item ids) and/or a threshold ("positive_at", "threshold", or a parameter whose name
   ends in "threshold"). Only what counts as positive is read here; the response itself belongs
   to the exam runner.

Anything else in the file is ignored. A coordinate ruling that is present but cannot be read
as a formula is reported (status "unreadable") and the default is used.
"""
import json
import os
import re

from . import formula as formula_mod

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RULINGS_PATH = os.path.join(REPO_ROOT, "docs", "audit", "decisions-council", "rulings.json")

_NAME_FIELDS = ("id", "topic", "question", "subject", "module", "key", "title", "name")
_COORD = re.compile(r"borderline[\s._-]*(status[\s._-]*)?coordinate", re.I)
_SELF_HARM = re.compile(r"self[\s._-]*harm|dcs\.5|^safety\b", re.I)
_GROUP = re.compile(r"^borderline\.([a-z0-9_]+)\.\*$")
ADAPTER_PATH = os.path.join(HERE, "data", "ruling_adapter.json")
_RENAME = re.compile(r"rename", re.I)


def _names(node, key):
    out = [str(key)] if key is not None else []
    out += [node[f] for f in _NAME_FIELDS if isinstance(node.get(f), str)]
    return " | ".join(out)


def _walk(node, key, visit):
    if isinstance(node, dict):
        visit(node, key)
        for k, v in node.items():
            _walk(v, k, visit)
    elif isinstance(node, list):
        for v in node:
            _walk(v, key, visit)


def read(path=RULINGS_PATH):
    """Return {"file", "coordinate", "renames", "self_harm"}; absent parts are None / {}."""
    out = {"file": None, "coordinate": None, "renames": {}, "self_harm": None, "keys": {}}
    if not path or not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out["file"] = path

    def visit(node, key):
        names = _names(node, key)
        if out["coordinate"] is None and _COORD.search(names):
            spec = node.get("formula") if isinstance(node.get("formula"), dict) else None
            ref = names
            if spec is None and isinstance(node.get("formula_file"), str):
                fp = node["formula_file"]
                fp = fp if os.path.isabs(fp) else os.path.join(REPO_ROOT, fp)
                try:
                    with open(fp, encoding="utf-8") as fh:
                        spec = json.load(fh)
                except (OSError, ValueError) as e:
                    out["coordinate"] = {"status": "unreadable", "ref": ref, "error": str(e)}
                    return
            if spec is None and isinstance(node.get("components"), dict):
                try:
                    spec = adapt_components(node)
                except formula_mod.FormulaError as e:
                    out["coordinate"] = {"status": "unreadable", "ref": ref, "error": str(e)}
                    return
            if spec is not None:
                try:
                    out["coordinate"] = {"status": "ruled", "ref": ref, "formula": formula_mod.validate(spec)}
                except (formula_mod.FormulaError, SyntaxError) as e:
                    out["coordinate"] = {"status": "unreadable", "ref": ref, "error": str(e)}
            elif any(isinstance(node.get(f), (str, dict)) for f in ("ruling", "decision", "verdict")):
                out["coordinate"] = {"status": "unreadable", "ref": ref,
                                     "error": "ruling found without a machine-readable formula"}
        if _RENAME.search(names):
            for k, v in node.items():
                if isinstance(k, str) and k.startswith("borderline.") and isinstance(v, str):
                    out["renames"].setdefault(k, v)
        if key == "borderline":
            for k, v in node.items():
                m = _GROUP.match(str(k))
                if m and isinstance(v, dict) and v.get("members") is not None:
                    out["keys"][m.group(1)] = {"members": v["members"], "replaces": v.get("replaces") or {}}
        if out["self_harm"] is None and _SELF_HARM.search(names):
            sh = {}
            if isinstance(node.get("items"), list) and all(isinstance(i, str) for i in node["items"]):
                sh["items"] = node["items"]
            th = node.get("positive_at", node.get("threshold"))
            if not isinstance(th, (int, float)) and isinstance(node.get("parameters"), dict):
                th = next((v for k, v in node["parameters"].items()
                           if str(k).endswith("threshold") and isinstance(v, (int, float))), None)
            if isinstance(th, (int, float)) and not isinstance(th, bool):
                sh["positive_at"] = th
            if sh:
                sh["ref"] = names
                out["self_harm"] = sh

    _walk(data, None, visit)
    return out


def adapt_components(node, adapter_path=ADAPTER_PATH):
    """Build a weighted_mean formula from a council components table {name: {"w", "s"}}."""
    with open(adapter_path, encoding="utf-8") as fh:
        ad = json.load(fh)
    terms, unmapped, texts = [], [], {}
    for name, c in node["components"].items():
        w = c.get("w", c.get("weight")) if isinstance(c, dict) else c
        if not isinstance(w, (int, float)):
            raise formula_mod.FormulaError("component %r has no numeric weight" % name)
        if name not in ad["components"]:
            unmapped.append(name)
            continue
        terms.append({"component": ad["components"][name], "weight": w})
        if isinstance(c, dict) and isinstance(c.get("s"), str):
            texts[name] = c["s"]
    spec = {"id": "rulings.json:borderline_coordinate", "status": node.get("status", "ruled"),
            "kind": "weighted_mean", "range": node.get("range", [0, 1]), "missing": "renormalise",
            "terms": terms, "adjustments": [], "unmapped": unmapped,
            "feeds_mean": {k: v for k, v in ad["feeds_mean"].items() if k != "note"}}
    ft = texts.get("features", "")
    m = re.search(ad["central_features_pattern"], ft)
    if m:
        spec["central_features"] = [int(x) for x in re.findall(r"[0-9]+", m.group(1))]
        mw = re.search(ad["central_weight_pattern"], ft)
        if mw:
            spec["central_weight"] = float(mw.group(1))
    return formula_mod.validate(spec)


def rename_key(key, renames):
    """Apply renames: exact key first, then the longest matching prefix ending at a dot."""
    if key in renames:
        return renames[key]
    best = None
    for old in renames:
        if key.startswith(old + ".") and (best is None or len(old) > len(best)):
            best = old
    return renames[best] + key[len(best):] if best else key
