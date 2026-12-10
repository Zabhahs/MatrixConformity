"""Loads exam definitions from modules/exams/defs/."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFS_DIR = os.path.join(HERE, "defs")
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
