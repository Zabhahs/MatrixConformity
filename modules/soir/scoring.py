"""SOI-R scoring (docs/modules/soi-r.md, "Scoring (from the Short Manual)" and "5-point version").

Pure functions, no I/O. Configuration is two choices:

- aggregation: "sum" or "average" of the item codes in a facet;
- form: "9-point" or "5-point" (the version administered).

Profile keys produced (the ones the insights rules and visualizer maps read):
soir.behavior, soir.attitude, soir.desire, soir.global, soir.desire_behavior_gap.
"""

AGGREGATIONS = ("sum", "average")
FORMS = ("9-point", "5-point")
TOP = {"9-point": 9, "5-point": 5}

FACETS = {
    "soir.behavior": (1, 2, 3),
    "soir.attitude": (4, 5, 6),
    "soir.desire": (7, 8, 9),
    "soir.global": (1, 2, 3, 4, 5, 6, 7, 8, 9),
}
REVERSED = (6,)
BEHAVIOR_ITEMS = (1, 2, 3)

# Items 1-3: response labels and partner-count bins, coded 1..top (soi-r.md).
BEHAVIOR_LABELS = {
    "9-point": ["0", "1", "2", "3", "4", "5-6", "7-9", "10-19", "20 or more"],
    "5-point": ["0", "1", "2-3", "4-7", "8 or more"],
}
# Lowest partner count of each code; the last bin is open-ended ("20 to max").
BEHAVIOR_BIN_FLOORS = {
    "9-point": [0, 1, 2, 3, 4, 5, 7, 10, 20],
    "5-point": [0, 1, 2, 4, 8],
}


class ScoringError(ValueError):
    pass


def _norm_label(s):
    s = str(s).strip().lower().replace("–", "-").replace("—", "-").replace(" ", "")
    return s.replace("ormore", "+").replace("+", "ormore")


def count_to_code(count, form):
    """Recode an open-format partner count to the rating scale (soi-r.md: 0 = 1, 1 = 2, ...)."""
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ScoringError("partner count must be a non-negative integer, got %r" % (count,))
    code = 0
    for i, floor in enumerate(BEHAVIOR_BIN_FLOORS[form]):
        if count >= floor:
            code = i + 1
    return code


def label_to_code(label, form):
    want = _norm_label(label)
    for i, lab in enumerate(BEHAVIOR_LABELS[form]):
        if _norm_label(lab) == want:
            return i + 1
    raise ScoringError("%r is not a %s behaviour response (%s)"
                       % (label, form, ", ".join(BEHAVIOR_LABELS[form])))


def item_code(item, response, form, behavior_format="coded"):
    """Code one response to 1..top. Items 1-3 accept a code, a response label, or (with
    behavior_format="count") an open-format partner count."""
    top = TOP[form]
    if item in BEHAVIOR_ITEMS:
        if isinstance(response, str):
            return label_to_code(response, form)
        if behavior_format == "count":
            return count_to_code(response, form)
    if isinstance(response, bool) or not isinstance(response, (int, float)) or response != int(response):
        raise ScoringError("item %d: response must be an integer code, got %r" % (item, response))
    response = int(response)
    if not 1 <= response <= top:
        raise ScoringError("item %d: code %d is outside 1..%d for the %s form" % (item, response, top, form))
    return response


def code_responses(responses, form, behavior_format="coded"):
    """Map item number -> keyed code (item 6 reversed). Missing or null items are left out."""
    if form not in FORMS:
        raise ScoringError("form must be one of %s, got %r" % (FORMS, form))
    if behavior_format not in ("coded", "count"):
        raise ScoringError("behavior_format must be 'coded' or 'count', got %r" % (behavior_format,))
    top = TOP[form]
    codes = {}
    for raw_key, resp in responses.items():
        key = str(raw_key)
        if key.startswith("soir."):
            key = key[5:]
        if not key.isdigit() or not 1 <= int(key) <= 9:
            raise ScoringError("unknown SOI-R item %r (items are 1-9)" % (raw_key,))
        item = int(key)
        if item in codes:
            raise ScoringError("item %d given twice" % item)
        if resp is None:
            continue
        c = item_code(item, resp, form, behavior_format)
        codes[item] = top + 1 - c if item in REVERSED else c
    return codes


def aggregate(codes, items, aggregation):
    vals = [codes[i] for i in items]
    total = sum(vals)
    return float(total) if aggregation == "sum" else round(total / float(len(vals)), 4)


def score(responses, aggregation, form, behavior_format="coded"):
    """Score one administration.

    Returns {"values": {...}, "codes": {...}, "missing": [...], "readings": {...}}.
    A facet is scored only when all its items are answered (a partial sum would not be on
    the facet's scale); soir.global needs all nine.
    """
    if aggregation not in AGGREGATIONS:
        raise ScoringError("aggregation must be one of %s, got %r" % (AGGREGATIONS, aggregation))
    codes = code_responses(responses, form, behavior_format)
    values = {}
    for key, items in FACETS.items():
        if all(i in codes for i in items):
            values[key] = aggregate(codes, items, aggregation)
    readings = {}
    if "soir.behavior" in values and "soir.desire" in values:
        gap = round(values["soir.behavior"] - values["soir.desire"], 4)
        values["soir.desire_behavior_gap"] = gap
        readings = gap_readings(gap, aggregation, form)
    return {
        "values": values,
        "codes": {str(k): codes[k] for k in sorted(codes)},
        "missing": [i for i in range(1, 10) if i not in codes],
        "readings": readings,
    }


def facet_range(key, aggregation, form):
    """Range of a facet or global score under the configuration."""
    n, top = len(FACETS[key]), TOP[form]
    return [1, top] if aggregation == "average" else [n, n * top]


def gap_range(aggregation, form):
    span = TOP[form] - 1
    if aggregation == "sum":
        span *= 3
    return [-span, span]


def gap_readings(gap, aggregation, form):
    """The two directions docs/modules/borderline.md section 7 reads from the gap
    (behaviour minus desire). Both magnitudes are fractions of the widest possible gap
    (0..1). The fraction is proposed; the module documents give no normalisation."""
    span = float(gap_range(aggregation, form)[1])
    if gap > 0:
        direction = "behavior_above_desire"
    elif gap < 0:
        direction = "desire_above_behavior"
    else:
        direction = "equal"
    return {
        "direction": direction,
        "gap_range": gap_range(aggregation, form),
        "behavior_above_desire": round(max(0.0, gap) / span, 4),
        "sexual_avoidance": round(max(0.0, -gap) / span, 4),
        "status": "proposed",
        "basis": "docs/modules/borderline.md section 7, feed soir.desire_behavior_gap: behaviour "
                 "above desire (DSM criterion 4, sex area); behaviour below desire, i.e. desire "
                 "above behaviour (avoidance of sex, stored by Borderline as "
                 "borderline.sexual_avoidance). Normalisation to 0-1 is proposed.",
    }
