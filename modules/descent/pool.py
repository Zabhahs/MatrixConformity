"""POOL: the Yesod gather's one step that makes a value (resolutions T1 and T5 of docs/OPEN-ITEMS.md; docs/design/essence.md section 8).

Each of the 15 polar lines that draw on several spheres is the sum of the shares that reached the gather: a position, its band,
the placement test, coverage and confidence, all made by modules/polar score.line_numbers through polar/home.py (no formula is
written here). The lines, their shares and the namespace come from the registry (`pooled` rows) and tree.json; nothing is
stored. A share a closed gate withheld, or that no sphere sent, is not added, and the record names the sphere that is missing.
"""
import functools

from polar import home


@functools.lru_cache(maxsize=None)
def rows():
    """The registry's pooled rows with their shares, read once (tests that swap the registry call rows.cache_clear())."""
    from . import passage
    return tuple(passage._uregistry().pooled())


def pool(values):
    """{pooled key: record} from `values`, {key: value} of the keys that reached the gather. A line none of whose shares arrived
    has no record. The record is home.pooled's line record, plus `pooled_from` (the share keys added) and `missing_sphere`
    (the modules that ask on the line and sent no share, sorted)."""
    out = {}
    for row in rows():
        got = {s["key"]: values[s["key"]] for s in row["shares"] if values.get(s["key"]) is not None}
        if got:
            rec = home.pooled(list(got.values()), row["line"])
            rec["pooled_from"] = sorted(got)
            rec["missing_sphere"] = sorted({s["home"] for s in row["shares"] if s["key"] not in got})
            out[row["key"]] = rec
    return out


def of_modules(modules):
    """The same, from an opened document's modules ({m: {"values": ...}}): the opened view has no gates, so every share is there."""
    return pool({k: v for b in modules.values() for k, v in (b.get("values") or {}).items()})
