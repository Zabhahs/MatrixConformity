"""The author's published SOI-R norms (modules/soir/norms.json; sources in
docs/research/soir-norms/source.md) and the reading of a score against them.

The norm tables give, per sex and age group, the mean (M) and standard deviation (SD) of each
facet and of the global score, as item averages on the 9-point or the 5-point version. A score
is read as its distance from M in units of SD:

    z = (item average - M) / SD

A score stored as a sum is first divided by its item count (to_item_mean); nothing else is
converted. Which table and age bounds are used is recorded in norms.json under "use" (proposed).
"""
import json
import os

from .scoring import AGGREGATIONS, FACETS, FORMS

NORMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "norms.json")
SEXES = ("male", "female")

_cache = {}


class NormError(ValueError):
    """No norm cell applies (sex, age or form outside the published tables)."""


def load(path=NORMS_PATH):
    if path not in _cache:
        with open(path, encoding="utf-8") as f:
            _cache[path] = json.load(f)
    return _cache[path]


def scale_of(key):
    """'soir.behavior' -> 'behavior'; the four norm scales only."""
    name = key.split(".", 1)[1] if key.startswith("soir.") else key
    if name not in ("behavior", "attitude", "desire", "global"):
        raise NormError("no SOI-R norms for %s" % key)
    return name


def to_item_mean(value, aggregation, key):
    """A facet or global score on the norm tables' basis, the item average.

    average: unchanged. sum: divided by the scale's item count (3 per facet, 9 for the global).
    """
    if aggregation not in AGGREGATIONS:
        raise NormError("aggregation %r is not sum or average" % (aggregation,))
    if aggregation == "average":
        return float(value)
    return float(value) / len(FACETS["soir." + scale_of(key)])


def age_group(form, age, norms=None):
    """Label of the age group of the form's norm table that holds this age in whole years."""
    n = norms or load()
    if form not in FORMS:
        raise NormError("form %r is not 9-point or 5-point" % (form,))
    for label, (lo, hi) in n["use"]["age_bounds"][form].items():
        if age >= lo and (hi is None or age <= hi):
            return label
    raise NormError("age %s is outside the age groups of the %s SOI-R norms" % (age, form))


def cell(form, sex, age, key, norms=None):
    """The published row (alpha, n, m, sd) for this form, sex, age and scale."""
    n = norms or load()
    if sex not in SEXES:
        raise NormError("the SOI-R norm tables give male and female only, not %r" % (sex,))
    label = age_group(form, age, n)
    scale = scale_of(key)
    want = n["use"]["table"][form]
    for sec in n["forms"][form]["sections"]:
        if sec["heading"] != want:
            continue
        for g in sec["groups"]:
            if g["label"] != label:
                continue
            for r in g["rows"]:
                if r["scale"] == scale and r["sex"] == sex:
                    return dict(r, group=label, page=g["page"], table=want,
                                file=n["forms"][form]["file"])
    raise NormError("no %s %s %s row in the %s norms" % (label, sex, scale, form))


def z(value, aggregation, form, sex, age, key, norms=None):
    """Distance of a score from its sex and age group's published mean, in SDs."""
    r = cell(form, sex, age, key, norms)
    return (to_item_mean(value, aggregation, key) - r["m"]) / r["sd"]
