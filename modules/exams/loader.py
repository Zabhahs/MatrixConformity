"""Loads exam definitions from modules/exams/defs/."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFS_DIR = os.path.join(HERE, "defs")
GROUPS_PATH = os.path.join(HERE, "groups.json")
SCHEMA_PATH = os.path.join(HERE, "schema", "exam.schema.json")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_schema():
    return _read(SCHEMA_PATH)


def exam_ids(defs_dir=DEFS_DIR):
    return sorted(f[:-5] for f in os.listdir(defs_dir) if f.endswith(".json"))


def load(exam_id, defs_dir=DEFS_DIR):
    """The definition of one exam, by id (the file name without .json)."""
    path = os.path.join(defs_dir, exam_id + ".json")
    if not os.path.exists(path):
        raise KeyError(f"no exam definition {exam_id!r}; known: {exam_ids(defs_dir)}")
    return _read(path)


def load_all(defs_dir=DEFS_DIR):
    """{exam id: definition} for every file in defs/."""
    return {i: load(i, defs_dir) for i in exam_ids(defs_dir)}


def items_in_order(exam):
    """The exam's items in administration order: blocks by block order, items by item order."""
    blocks = sorted(exam["blocks"], key=lambda b: b["order"])
    by_id = {i["id"]: i for i in exam["items"]}
    return [by_id[i] for b in blocks for i in sorted(b["items"], key=lambda x: (by_id[x]["order"], x))]


def read_groups():
    """The thematic groups as groups.json lists them (docs/modules/exams.md, The groups)."""
    return _read(GROUPS_PATH)["groups"]


def groups():
    """{group id: group}, in the order of groups.json."""
    return {g["id"]: g for g in read_groups()}


def givens():
    """{(exam id, block id): reason} of the blocks whose items are not cards."""
    return {(g["exam"], g["block"]): g["reason"] for g in _read(GROUPS_PATH)["givens"]}


def cards(defs=None):
    """{exam id: [item]} of every item that is a card: all but the givens. The two variants of a PASQ Basic
    position are two cards here, of which a person is dealt one (card_counts)."""
    given = givens()
    out = {e: [i for i in items_in_order(d) if (e, i["block"]) not in given] for e, d in (defs or load_all()).items()}
    return {e: its for e, its in out.items() if its}


def card_counts(defs=None):
    """{exam id: {"dealt", "forced_choice"}}: the cards one person is dealt, worked out from the definitions
    (variants of one position share its block and order and count once)."""
    defs = defs or load_all()
    out = {}
    for e, its in cards(defs).items():
        fmts = defs[e]["response_formats"]
        forced = {(i["block"], i["order"]) for i in its if fmts[i["response_format"]]["type"] == "forced_choice"}
        out[e] = {"dealt": len({(i["block"], i["order"]) for i in its}), "forced_choice": len(forced)}
    return out
