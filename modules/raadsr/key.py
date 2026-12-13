"""The RAADS-R scoring key, as docs/modules/raads-r.md states it (Ritvo et al. 2011, Appendix 2).

tests/test_key.py checks every value here against the document, the consistency item registry,
the insights thresholds and the profile schema.
"""

ITEM_COUNT = 80

# Options in the consistency module's order (modules/consistency/scales.py, scale "raadsr4").
OPTIONS = ("now_and_young", "only_now", "only_young", "never")

# Points per option: symptom items 3/2/1/0, normative (*) items 0/1/2/3.
SYMPTOM_SCORE = {"now_and_young": 3, "only_now": 2, "only_young": 1, "never": 0}
NORMATIVE_SCORE = {"now_and_young": 0, "only_now": 1, "only_young": 2, "never": 3}

# The 17 items the published sheet marks with an asterisk (raads-r.md, Normative items).
NORMATIVE = frozenset({1, 6, 11, 18, 23, 26, 33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77})

# Subscale -> items, in the document's order (raads-r.md, Subscales).
SUBSCALES = {
    "social_relatedness": (1, 6, 8, 11, 14, 17, 18, 25, 37, 38, 3, 5, 12, 28, 39, 44, 45, 76, 79, 80, 20, 21,
                           22, 23, 26, 31, 43, 47, 48, 53, 54, 55, 60, 61, 64, 68, 69, 72, 77),
    "circumscribed_interests": (9, 13, 24, 30, 32, 40, 41, 50, 52, 56, 63, 70, 75, 78),
    "language": (2, 7, 27, 35, 58, 66, 15),
    "sensory_motor": (10, 19, 4, 33, 34, 36, 46, 71, 16, 29, 42, 49, 51, 57, 59, 62, 65, 67, 73, 74),
}

# Cut points (raads-r.md, Subscales and Published statistics). A score at or above the cut
# point has crossed it ("A total of 65 or greater ...").
CUT = {
    "raadsr.social_relatedness": 31,
    "raadsr.circumscribed_interests": 15,
    "raadsr.language": 4,
    "raadsr.sensory_motor": 16,
    "raadsr.total": 65,
}

# Profile keys (raads-r.md, Profile dimensions) and their maxima.
KEYS = ("raadsr.social_relatedness", "raadsr.circumscribed_interests", "raadsr.language",
        "raadsr.sensory_motor", "raadsr.total")
ITEMS_IN = {"raadsr." + s: len(items) for s, items in SUBSCALES.items()}
ITEMS_IN["raadsr.total"] = ITEM_COUNT
MAX = {k: 3 * n for k, n in ITEMS_IN.items()}


def score_range(key):
    """(min, max, items) of a profile key: the one definition the insights engine and the resolver's
    clarity tables read (docs/audit/data-chain/review.md 12)."""
    return (0, MAX[key], ITEMS_IN[key])

SUBSCALE_OF = {i: s for s, items in SUBSCALES.items() for i in items}


def item_score(item, option):
    """Points for one item and one option key."""
    return (NORMATIVE_SCORE if int(item) in NORMATIVE else SYMPTOM_SCORE)[option]


def option_of(answer):
    """An answer's option key: the key itself, or its index in OPTIONS; None for anything else."""
    if isinstance(answer, int) and not isinstance(answer, bool) and 0 <= answer < len(OPTIONS):
        return OPTIONS[answer]
    return answer if answer in OPTIONS else None


def values(points):
    """The scale scores from item points {item number: points}: a subscale only when all its items are
    scored, the total only when all 80 are (the one computation; raadsr.scorer and raadsr.readings call it)."""
    out = {}
    for sub, its in SUBSCALES.items():
        if all(i in points for i in its):
            out["raadsr." + sub] = sum(points[i] for i in its)
    if len(points) == ITEM_COUNT:
        out["raadsr.total"] = sum(points.values())
    return {k: out[k] for k in KEYS if k in out}
