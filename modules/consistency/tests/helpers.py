"""Shared test helpers. Responses are synthetic."""
import copy
import json

from consistency.extract import ITEMS_PATH, OVERLAPS_PATH
from consistency.registry import Registry

with open(ITEMS_PATH, encoding="utf-8") as f:
    ITEMS = json.load(f)
with open(OVERLAPS_PATH, encoding="utf-8") as f:
    OVERLAPS = json.load(f)


def registry(decisions=None, overlaps=None, items=None):
    reg = Registry(items=copy.deepcopy(items or ITEMS),
                   overlaps=copy.deepcopy({"overlaps": overlaps} if overlaps is not None else OVERLAPS))
    if decisions:
        reg.apply_decisions(decisions)
    return reg


def group(gid):
    return copy.deepcopy(next(o for o in OVERLAPS["overlaps"] if o["id"] == gid))


NOW = "2026-12-05T00:00:00+00:00"
