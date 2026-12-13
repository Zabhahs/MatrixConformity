"""The readings of the SOI-R answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1). They leave by the first channel of the station's route (modules/structure/tree.json `ruling`;
the registry's passages rows record it).

The answers are the item codes the take keeps (item 6 already reversed, as the scorer stores them). The norm
position itself (`soir.norm.z.*`, the row's sex, group and whether the age was outside the table) is made where
SOI-R's answers meet the subject's givens and stays stored at the take, until the owner's choice 8 (C4); the
published mean of the row it read is a value of the table and is worked out here from that row."""
from . import norms, scoring

HOME = "soir"
VERSION = "1"
INSTRUMENT = "SOI-R"
# Answers a take keeps in its side block (the store's export joins its answer rows back under this field).
SIDE_BLOCK_ANSWERS = {"item_codes": INSTRUMENT}
MEAN_SCALES = ("behavior", "attitude", "desire")

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "soir.behavior": (INSTRUMENT, "1-3"),
    "soir.attitude": (INSTRUMENT, "4-6"),
    "soir.desire": (INSTRUMENT, "7-9"),
    "soir.global": (INSTRUMENT, "1-9"),
    "soir.desire_behavior_gap": ("soir.behavior", "soir.desire"),
}
READINGS.update({"soir.norm.mean." + s: ("soir.norm.sex", "soir.norm.group", "modules/soir/norms.json")
                 for s in MEAN_SCALES})


def codes(rows):
    """{item number: code} from answer rows {item: code}; unreadable rows left out."""
    out = {}
    for k, v in (rows or {}).items():
        try:
            i = int(str(k))
        except ValueError:
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v == int(v):
            out[i] = int(v)
    return out


def work_out(essence, as_of=None):
    """{key: value} of every SOI-R reading its essence allows: the facets (each only when all its items are
    coded), the gap, and the published mean of the norm row the take recorded for each facet it scores."""
    take = essence.take or {}
    agg, form = take.get("aggregation"), take.get("form")
    out = {}
    c = codes((essence.answers or {}).get(INSTRUMENT))
    if c and agg in scoring.AGGREGATIONS:
        out.update({k: v for k, v in scoring.facet_values(c, agg).items() if k in READINGS})
    v = dict(out)
    v.update(essence.values or {})  # a stored reading wins (section 6)
    sex, group = v.get("soir.norm.sex"), v.get("soir.norm.group")
    if sex and group and form in scoring.FORMS:
        for s in MEAN_SCALES:
            if v.get("soir." + s) is None:
                continue
            try:
                out["soir.norm.mean." + s] = round(norms.group_cell(form, sex, group, "soir." + s)["m"], 4)
            except norms.NormError:
                pass
    return out
