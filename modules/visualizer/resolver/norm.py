"""Range normalisation of profile values (clarity-and-scene.md section 4.3, `norm(key)`).

`measure` is the module's scale fields: the observation (Da'at) or the gather's `measure[ns]`
(every map after it).
"""
import fnmatch


def key_range(key, measure, key_ranges):
    measure = measure or {}
    ns = key.split(".", 1)[0]
    if ns == "soir":
        # item counts and scale tops from the scorer (soir/scoring.py FACETS, TOP; review.md 12)
        from soir.scoring import FACETS, facet_range
        agg = measure.get("aggregation") or "average"
        form = "5-point" if str(measure.get("form") or "9-point").startswith("5") else "9-point"
        lo, hi = facet_range(key if key in FACETS else "soir.behavior", agg, form)
        return (lo, hi)
    if key in ("anima_animus.polarity.self", "anima_animus.polarity.observer"):
        r = measure.get("polarity_range") or [1, 7]
        return (r[0], r[1])
    if key.startswith("anima_animus.type.") and key.split(".")[-1] not in ("dominant", "auxiliary", "inferior"):
        r = measure.get("type_range") or [0, 1]
        return (r[0], r[1])
    if key in key_ranges and not key.startswith("_"):
        r = key_ranges[key]
        return (r[0], r[1])
    if ns == "borderline" and measure.get("value_range") and key != "borderline.dsm.count":
        r = measure["value_range"]
        return (r[0], r[1])
    for pat, r in key_ranges.items():
        if "*" in pat and fnmatch.fnmatchcase(key, pat):
            return (r[0], r[1])
    return None


def normalise(key, value, measure, key_ranges):
    """0-1 by the key's range; anima_animus.polarity.gap as gap / span (signed, -1..1); None if unknown."""
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    measure = measure or {}
    if key == "anima_animus.polarity.gap":
        r = measure.get("polarity_range") or [1, 7]
        span = float(r[1] - r[0]) or 1.0
        return max(-1.0, min(1.0, value / span))
    r = key_range(key, measure, key_ranges)
    if r is None:
        return None
    lo, hi = r
    if hi == lo:
        return None
    n = (float(value) - lo) / (hi - lo)
    if key in ("anima_animus.polarity.self", "anima_animus.polarity.observer") \
            and measure.get("polarity_feminine_high") is False:
        n = 1 - n
    return max(0.0, min(1.0, n))
