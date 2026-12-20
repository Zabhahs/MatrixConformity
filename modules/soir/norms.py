"""The author's published SOI-R norms (modules/soir/norms.json; sources in
docs/research/soir-norms/source.md) and the reading of a score against them.

The norm tables give, per sex and age group, the mean (M) and standard deviation (SD) of each
facet and of the global score, as item averages on the 9-point or the 5-point version. A score
is read as its distance from M in units of SD:

    z = (item average - M) / SD

A score stored as a sum is first divided by its item count (to_item_mean); nothing else is
converted. Which table and age bounds are used is recorded in norms.json under "use" (proposed).

The reading is a position with no cut-off (docs/VISION.md, eleventh statement; resolution in
docs/audit/instrument-council/resolution.md). The row: the subject's gender identity (man -> male,
woman -> female), else the sex at birth if male or female, else the pooled row of both sexes for the
age group, computed exactly from the published N, M and SD (pooled_row). An age outside a table's
groups takes the nearest group and is marked age_outside_table.
"""
import json
import math
import os

from .scoring import AGGREGATIONS, FACETS, FORMS, TOP

NORMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "norms.json")
SEXES = ("male", "female")
ROWS = SEXES + ("pooled",)
# Where the norm row's sex is read, in order (profile keys): subject.*, the one store of both answers.
SUBJECT_KEYS = ("subject.gender_identity", "subject.sex_at_birth")
IDENTITY_ROW = {"man": "male", "woman": "female", "male": "male", "female": "female"}
SCALES = ("soir.behavior", "soir.attitude", "soir.desire", "soir.global")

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


def nearest_group(form, age, norms=None):
    """(label, outside): the age group holding this age, or, outside the table, the nearest group
    (under the first group: the first; over the last: the last) with outside = True."""
    n = norms or load()
    if age < 0:
        raise NormError("age %s is negative (birth date after the take)" % (age,))
    try:
        return age_group(form, age, n), False
    except NormError:
        if form not in FORMS:
            raise
    bounds = list(n["use"]["age_bounds"][form].items())
    first, last = bounds[0], bounds[-1]
    return (first[0] if age < first[1][0] else last[0]), True


def _published(n, form, label, sex, scale):
    want = n["use"]["table"][form]
    for sec in n["forms"][form]["sections"]:
        if sec["heading"] != want:
            continue
        for g in sec["groups"]:
            if g["label"] != label:
                continue
            for r in g["rows"]:
                if r["scale"] == scale and r["sex"] == sex:
                    return dict(r, group=label, page=g["page"], table=want, file=n["forms"][form]["file"])
    raise NormError("no %s %s %s row in the %s norms" % (label, sex, scale, form))


def pooled_row(male, female):
    """The row of both sexes together, exact from the two published rows:
    M = (n1 M1 + n2 M2) / N;  SD^2 = [(n1 - 1) SD1^2 + (n2 - 1) SD2^2 + n1 n2 / N (M1 - M2)^2] / (N - 1)."""
    n1, n2 = male["n"], female["n"]
    N = n1 + n2
    m = (n1 * male["m"] + n2 * female["m"]) / N
    var = ((n1 - 1) * male["sd"] ** 2 + (n2 - 1) * female["sd"] ** 2
           + n1 * n2 / N * (male["m"] - female["m"]) ** 2) / (N - 1)
    return {"scale": male["scale"], "sex": "pooled", "n": N, "m": m, "sd": math.sqrt(var)}


def cell(form, sex, age, key, norms=None):
    """The row (n, m, sd; alpha for a published row) for this form, row sex (male, female or pooled),
    age and scale. An age outside the table reads the nearest group (age_outside_table)."""
    n = norms or load()
    if sex not in ROWS:
        raise NormError("the SOI-R norm row is male, female or pooled, not %r" % (sex,))
    label, outside = nearest_group(form, age, n)
    r = group_cell(form, sex, label, key, n)
    r["age_outside_table"] = outside
    return r


def group_cell(form, sex, label, key, norms=None):
    """The row (n, m, sd; alpha for a published row) of an age group named by its label, for this form, row
    sex and scale: the take records the group it read, so its mean is read again from the table
    (soir.readings)."""
    n = norms or load()
    if sex not in ROWS:
        raise NormError("the SOI-R norm row is male, female or pooled, not %r" % (sex,))
    scale = scale_of(key)
    if sex == "pooled":
        mr, fr = _published(n, form, label, "male", scale), _published(n, form, label, "female", scale)
        r = dict(pooled_row(mr, fr), group=label, page=mr["page"], table=mr["table"], file=mr["file"])
    else:
        r = _published(n, form, label, sex, scale)
    return r


def z(value, aggregation, form, sex, age, key, norms=None):
    """Distance of a score from its group's mean, in SDs."""
    r = cell(form, sex, age, key, norms)
    return (to_item_mean(value, aggregation, key) - r["m"]) / r["sd"]


def mean_frac(form, sex, age, key, norms=None):
    """The group's mean as a fraction of the form's item range: (M - 1) / (top - 1)."""
    return (cell(form, sex, age, key, norms)["m"] - 1) / float(TOP[form] - 1)


def row_sex(values):
    """(row, key that chose it or None) from profile values {key: value}: subject.gender_identity
    (man -> male, woman -> female), else subject.sex_at_birth if male or female, else pooled. Only the
    subject.* keys are read: they are the one store of both answers (docs/audit/data-chain/review.md 7)."""
    for k in SUBJECT_KEYS:
        r = IDENTITY_ROW.get(values.get(k))
        if r:
            return r, k
    return "pooled", None


def age_at(birth, when):
    """Whole years from a birth date to a date (dates or ISO strings). The one age helper the scorers
    share, consistency.check.age_on (the RAADS-R cover age uses it too; docs/audit/data-chain/review.md 12)."""
    from consistency.check import age_on
    return age_on(birth, when)


def reading(scores, aggregation, form, values, when, norms=None):
    """The SOI-R take's norm block (observe.norm_keys makes its soir.norm.* keys; soir/readings.py works them out when the
    vessel is opened, from the facts the take points to): the row used and z per scale, or None when no
    birth date is recorded. scores: {soir.* key: value}; values: profile values (the subject.* keys);
    when: the date of the take."""
    import datetime as dt
    birth = values.get("subject.birth.date")
    if not birth:
        return None
    b = dt.date.fromisoformat(str(birth)[:10])
    w = when if isinstance(when, dt.date) else dt.date.fromisoformat(str(when)[:10])
    age = age_at(b, w)
    sex, src = row_sex(values)
    out = {"row": None, "z": {}}
    for k in SCALES:
        if scores.get(k) is None:
            continue
        r = cell(form, sex, age, k, norms)
        out["z"][k] = round((to_item_mean(scores[k], aggregation, k) - r["m"]) / r["sd"], 4)
        if out["row"] is None:
            out["row"] = {"sex": sex, "sex_from": src, "age": age, "group": r["group"],
                          "age_outside_table": r["age_outside_table"], "table": r["table"], "page": r["page"],
                          "file": r["file"], "form": form}
        out.setdefault("m", {})[k] = round(r["m"], 4)
        out.setdefault("sd", {})[k] = round(r["sd"], 4)
    return out if out["row"] else None
