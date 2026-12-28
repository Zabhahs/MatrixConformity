"""Validates exam definitions: the JSON schema, then the cross-references the schema cannot express."""
import os
import re
from collections import Counter

import jsonschema

from .loader import HERE, cards, givens, read_groups, load_all, load_schema


class ValidationError(Exception):
    def __init__(self, exam_id, problems):
        self.exam_id, self.problems = exam_id, problems
        super().__init__(f"{exam_id}: " + "; ".join(problems))


def _registry():
    from consistency.registry import Registry
    return Registry()


def problems(exam, schema=None, registry=None):
    """Every problem found in one definition, as a list of strings (empty = valid)."""
    schema = schema or load_schema()
    out = [f"schema: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}"
           for e in jsonschema.Draft202012Validator(schema).iter_errors(exam)]
    if out:
        return out
    items = {}
    for it in exam["items"]:
        if it["id"] in items:
            out.append(f"duplicate item id {it['id']}")
        items[it["id"]] = it
    blocks = {}
    for b in exam["blocks"]:
        if b["id"] in blocks:
            out.append(f"duplicate block id {b['id']}")
        blocks[b["id"]] = b
    if sorted(b["order"] for b in exam["blocks"]) != list(range(1, len(blocks) + 1)):
        out.append("block orders must be 1..n without gaps")
    listed = {}
    for b in exam["blocks"]:
        for i in b["items"]:
            if i not in items:
                out.append(f"block {b['id']}: unknown item {i}")
            elif items[i]["block"] != b["id"]:
                out.append(f"block {b['id']} lists {i}, whose block is {items[i]['block']}")
            if i in listed:
                out.append(f"item {i} listed in blocks {listed[i]} and {b['id']}")
            listed[i] = b["id"]
        orders = [items[i]["order"] for i in b["items"] if i in items]
        if sorted(set(orders)) != list(range(1, len(set(orders)) + 1)):
            out.append(f"block {b['id']}: item orders must run 1..n (variants of one position may share an order)")
    for i, it in items.items():
        if i not in listed:
            out.append(f"item {i} is in no block")
        fmt = exam["response_formats"].get(it["response_format"])
        if fmt is None:
            out.append(f"item {i}: unknown response format {it['response_format']}")
            continue
        if fmt["type"] == "forced_choice" and "options" not in it:
            out.append(f"item {i}: a forced-choice item needs its own options")
        if "options" in it and fmt.get("options"):
            fv = {o["value"] for o in fmt["options"]}
            iv = {o["value"] for o in it["options"]}
            if iv != fv:
                out.append(f"item {i}: option values {sorted(iv)} differ from its format's {sorted(fv)}")
        if b := blocks.get(it["block"]):
            if b["status"] == "adopted" and it["status"] != "adopted":
                out.append(f"item {i}: draft item in adopted block {b['id']}")
        si = it.get("show_if")
        if si:
            dep = items.get(si["item"])
            if dep is None:
                out.append(f"item {i}: show_if refers to unknown item {si['item']}")
            else:
                dfmt = exam["response_formats"].get(dep["response_format"], {})
                allowed = {o["value"] for o in dfmt.get("options") or []}
                for v in [si["equals"]] if "equals" in si else si["in"]:
                    if allowed and v not in allowed:
                        out.append(f"item {i}: show_if value {v!r} is not an option of {si['item']}")
    st = {it["status"] for it in items.values()}
    want = st.pop() if len(st) == 1 else "mixed"
    if exam["status"] != want:
        out.append(f"exam status {exam['status']!r} should be {want!r} from its items")
    out += registry_problems(exam, registry)
    return out


def registry_problems(exam, registry=None):
    """Items that name a consistency registry item must match it: same id, wording, reverse key, options."""
    out = []
    refs = [it for it in exam["items"] if it["registry"]]
    if exam["registry_exam"] is None:
        return [f"item {it['id']}: registry reference without registry_exam" for it in refs]
    reg = registry or _registry()
    if exam["registry_exam"] not in reg.exams:
        return [f"registry_exam {exam['registry_exam']!r} is not in the consistency registry"]
    for it in refs:
        key = (it["registry"]["exam"], it["registry"]["item"])
        if key[0] != exam["registry_exam"]:
            out.append(f"item {it['id']}: registry exam {key[0]} differs from registry_exam {exam['registry_exam']}")
        if key not in reg.items:
            out.append(f"item {it['id']}: {key[0]}.{key[1]} is not in the consistency registry")
            continue
        ri = reg.items[key]
        if it["id"] != ri["item"]:
            out.append(f"item {it['id']}: id differs from the registry item {ri['item']}")
        if it["text"] != ri["text"]:
            out.append(f"item {it['id']}: wording differs from the registry ({ri['source']}); rebuild with python -m exams build")
        if it["reverse_keyed"] != ri["reverse_keyed"]:
            out.append(f"item {it['id']}: reverse_keyed {it['reverse_keyed']} differs from the registry's {ri['reverse_keyed']}")
        if ri.get("options") and {o["value"]: o["label"] for o in it.get("options", [])} != ri["options"]:
            out.append(f"item {it['id']}: options differ from the registry")
        fmt = exam["response_formats"].get(it["response_format"])
        if fmt and fmt["consistency_scale"] != ri["response_scale"]["id"]:
            out.append(f"item {it['id']}: response format scale {fmt['consistency_scale']} differs from the registry's "
                       f"{ri['response_scale']['id']}")
    in_def = {it["registry"]["item"] for it in refs}
    missing = [i for (e, i) in reg.order if e == exam["registry_exam"] and i not in in_def]
    if missing:
        out.append(f"registry items of {exam['registry_exam']} missing from the exam: {missing[:10]}"
                   + (" ..." if len(missing) > 10 else ""))
    return out


def validate(exam, schema=None, registry=None):
    p = problems(exam, schema, registry)
    if p:
        raise ValidationError(exam.get("id", "?"), p)
    return True


def validate_all(defs=None):
    """{exam id: [problems]} for every definition (empty lists when all are valid)."""
    defs = defs or load_all()
    schema, reg = load_schema(), _registry()
    res = {i: problems(d, schema, reg) for i, d in defs.items()}
    ids = {}
    for i, d in defs.items():
        if d["id"] != i:
            res[i].append(f"file name {i}.json does not match id {d['id']}")
        for it in d["items"]:
            if it["registry"]:
                k = (it["registry"]["exam"], it["registry"]["item"])
                if k in ids:
                    res[i].append(f"registry item {k[0]}.{k[1]} is also carried by {ids[k]}")
                ids[k] = i
    return res


def groups_problems(defs=None, groups=None):
    """Every problem of the thematic groups (groups.json) against the definitions (empty = valid)."""
    defs = defs or load_all()
    groups = read_groups() if groups is None else groups
    out = [f"givens: {e} has no block {b}" for e, b in givens() if b not in {x["id"] for x in defs[e]["blocks"]}]
    deck = {(e, i["id"]): i for e, its in cards(defs).items() for i in its}
    seen = Counter((g["exam"], i) for g in groups for i in g["items"])
    out += [f"card {e}.{i} is in {seen[(e, i)]} groups, not one" for e, i in deck if seen[(e, i)] != 1]
    out += [f"group {i} is listed twice" for i, n in Counter(g["id"] for g in groups).items() if n > 1]
    for g in groups:
        gid, its = g["id"], [deck.get((g["exam"], i)) for i in g["items"]]
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", gid):
            out.append(f"group {gid}: an id is lowercase words joined by hyphens")
        if None in its:
            out.append(f"group {gid}: holds an item that is not a card of {g['exam']}")
            continue
        for i in its:
            if (i["block"], i.get("subscale") or i.get("dimension")) != (g["block"], g["subscale"]):
                out.append(f"group {gid}: item {i['id']} is outside {g['block']} / {g['subscale']}")
        if any(i.get("show_if") != its[0].get("show_if") for i in its):
            out.append(f"group {gid}: its cards are not all shown to the same person")
        if len(its) > 7:
            out.append(f"group {gid}: {len(its)} cards do not pack into a hand of 7")
        unread = g.get("unread", [])
        if not set(unread) <= set(g["items"]):
            out.append(f"group {gid}: unread names an item that is not in the group")
        if not 1 <= g["minimum"] <= len(its) - len(unread):
            out.append(f"group {gid}: minimum {g['minimum']} of {len(its) - len(unread)}")
        out += [f"group {gid}: no {k}" for k in ("module", "idea", "high", "low", "insight") if not g.get(k)]
        if g["basis"] == "sourced":
            path, _, heading = g.get("source", "").partition(", ")
            path = os.path.join(HERE, "..", "..", path)
            if not heading or not os.path.isfile(path):
                out.append(f"group {gid}: source must name a document and its section")
            else:
                with open(path, encoding="utf-8") as f:
                    if not any(ln.startswith("#") and ln.lstrip("# ").strip() == heading for ln in f):
                        out.append(f"group {gid}: {g['source']}: no such section")
        elif g["basis"] != "proposed" or not g.get("why"):
            out.append(f"group {gid}: basis is sourced (with source) or proposed (with why)")
    return out
