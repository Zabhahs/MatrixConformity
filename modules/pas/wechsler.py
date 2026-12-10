"""Wechsler subtest scores to the PAS formula (docs/modules/pas.md, Scoring rules, Normal Level).

1. NL29 = round_half_up((R3 + 6*R4 + 2*R5 + I + S - DSy - 2) / 10), Vocabulary omitted.
2. Deviation = weighted subtest score - rounded NL.
3. Symbol read from Table 2 (WAIS; Wechsler-Bellevue, WB/G, and a WAIS-R rescored on WAIS
   norms) or Table 1 (WAIS-R on WAIS-R norms). Columns -6 ("-6 or lower") to +3 ("+3 or higher").
"""
import decimal

SUBTESTS = ("digit_span", "arithmetic", "information", "block_design", "similarities",
            "comprehension", "picture_arrangement", "picture_completion", "object_assembly",
            "digit_symbol")

ALIASES = {
    "ds": "digit_span", "d": "digit_span", "a": "arithmetic", "i": "information",
    "bd": "block_design", "s": "similarities", "c": "comprehension",
    "pa": "picture_arrangement", "pc": "picture_completion", "oa": "object_assembly",
    "dsy": "digit_symbol", "v": "vocabulary",
}

FORMS = ("Wechsler-Bellevue", "WAIS", "WB/G", "WAIS-R", "later")
TABLE_1 = "Table 1 (WAIS-R)"
TABLE_2 = "Table 2 (WAIS)"

# Columns: <=-6, -5, -4, -3, -2, -1, 0, +1, +2, >=+3
_T2 = {
    "digit_span":           "E+ E E E I I I I+ I+ I+",
    "arithmetic":           "u+ u u u c c c c+ c+ c+",
    "information":          "u+ u+ u+ u u u c c c c+",
    "block_design":         "F+ F+ F+ F F F R R R R+",
    "similarities_R":       "u+ u+ u+ u u u c c c c+",
    "similarities_F":       "c+ c+ c+ c c c u u u u+",
    "comprehension":        "u+ u+ u+ u u u c c c c+",
    "picture_arrangement":  "U+ U U U A A A A+ A+ A+",
    "picture_completion_A": "c+ c c c u u u u+ u+ u+",
    "picture_completion_U": "u+ u u u c c c c+ c+ c+",
    "object_assembly":      "c+ c+ c c c u u u u+ u+",
    "digit_symbol":         "l+ l+ l l m m m h h h+",
}
# Table 1 differs from Table 2 only in S, I, C and OA (Krauskopf).
_T1_DIFF = {
    "information":    "u+ u+ u+ u u c c c c c+",
    "similarities_R": "u+ u+ u+ u c c c c c c+",
    "similarities_F": "c+ c+ c+ c u u u u u u+",
    "comprehension":  "u+ u+ u+ u u c c c c c+",
    "object_assembly": "c+ c+ c c c c u u u+ u+",
}

CHARTS = {
    TABLE_2: {k: v.split() for k, v in _T2.items()},
    TABLE_1: {k: v.split() for k, v in {**_T2, **_T1_DIFF}.items()},
}

# Chart note b: "Regardless of NL, a weighted score on A >= 12 is never u" (WAIS); WAIS-R ">= 11".
NOTE_B_FLOOR = {TABLE_2: 12, TABLE_1: 11}

# Default confidence (docs/visualizer/clarity-and-scene.md 2.5): 0.80 x form factor x source factor.
FORM_FACTOR = {"Wechsler-Bellevue": 1.0, "WAIS": 1.0, "WB/G": 1.0, "WAIS-R": 0.95, "later": 0.0}
SOURCE_FACTOR = {"in_app": 1.0, "transcribed": 0.95, "engine": 1.0, "computed": 1.0, "synthetic": 1.0}
BASE_CONFIDENCE = 0.80


class ScoreError(ValueError):
    pass


def normalise_scores(scores):
    out = {}
    for k, v in scores.items():
        key = k.strip().lower().replace(" ", "_").replace("-", "_")
        key = ALIASES.get(key, key)
        if key not in SUBTESTS and key != "vocabulary":
            raise ScoreError(f"unknown subtest {k!r}")
        if isinstance(v, bool) or not isinstance(v, int):
            raise ScoreError(f"{k}: weighted scores are whole numbers, got {v!r}")
        out[key] = v
    missing = [s for s in SUBTESTS if s not in out]
    if missing:
        raise ScoreError("NL29 needs all ten subtests (Vocabulary omitted); missing: " + ", ".join(missing))
    return out


ROUNDING = {"half_up": decimal.ROUND_HALF_UP, "half_even": decimal.ROUND_HALF_EVEN,
            "half_down": decimal.ROUND_HALF_DOWN, "floor": decimal.ROUND_FLOOR, "ceiling": decimal.ROUND_CEILING}
DEFAULT_ROUNDING = "half_up"


def nl29(scores, rounding=DEFAULT_ROUNDING):
    """NL29 from normalised scores (Vocabulary ignored). `rounding` is the decisions-council
    parameter pas.normal_level_rounding (default half_up, which the worked cases need)."""
    if rounding not in ROUNDING:
        raise ScoreError(f"rounding must be one of {sorted(ROUNDING)}")
    ranked = sorted((scores[s] for s in SUBTESTS), reverse=True)
    r3, r4, r5 = ranked[2], ranked[3], ranked[4]
    total = (r3 + 6 * r4 + 2 * r5 + scores["information"] + scores["similarities"]
             - scores["digit_symbol"] - 2)
    rounded = int((decimal.Decimal(total) / 10).quantize(decimal.Decimal(1), rounding=ROUNDING[rounding]))
    return {"ranked": ranked, "r3": r3, "r4": r4, "r5": r5, "sum": total,
            "unrounded": total / 10, "rounded": rounded}


def chart_for(test_form, norms=None):
    """Table 1 only for a WAIS-R scored on WAIS-R norms; Table 2 otherwise.

    `later` forms: docs/modules/pas.md says they are not suitable; Table 1 is used (proposed)
    and the default confidence is 0 (form factor 0, clarity-and-scene.md 2.5)."""
    if test_form not in FORMS:
        raise ScoreError(f"test_form must be one of {FORMS}, got {test_form!r}")
    if test_form == "WAIS-R":
        return TABLE_2 if (norms or "WAIS-R") == "WAIS" else TABLE_1
    if test_form == "later":
        return TABLE_2 if norms == "WAIS" else TABLE_1
    return TABLE_2


def _col(dev):
    return max(-6, min(3, dev)) + 6


def read(scores, test_form="WAIS", norms=None, chart=None, rounding=DEFAULT_ROUNDING):
    """Score a Wechsler profile. Returns a dict with symbols, deviations, NL and notes applied."""
    sc = normalise_scores(scores)
    chart = chart or chart_for(test_form, norms)
    if chart not in CHARTS:
        raise ScoreError(f"chart must be {TABLE_2!r} or {TABLE_1!r}")
    t = CHARTS[chart]
    nl = nl29(sc, rounding)
    n = nl["rounded"]
    dev = {s: sc[s] - n for s in SUBTESTS}

    def look(row, s):
        return t[row][_col(dev[s])]

    notes = []
    ei_p = look("digit_span", "digit_span")
    ei_c = look("arithmetic", "arithmetic")
    ei_m = look("information", "information")
    rf_p = look("block_design", "block_design")
    rf_c = look("similarities_" + rf_p[0], "similarities")        # note c
    rf_m = look("comprehension", "comprehension")
    au_p = look("picture_arrangement", "picture_arrangement")
    au_c = look("picture_completion_" + au_p[0], "picture_completion")  # note d
    au_m = look("object_assembly", "object_assembly")
    dsy = look("digit_symbol", "digit_symbol")

    # Note a: "If D is 3 points below NL and A is 3 or more points below D, the formulation is
    # Iu (or Iu+, if Arithmetic is u+)." Read as D deviation exactly -3.
    if dev["digit_span"] == -3 and sc["arithmetic"] - sc["digit_span"] <= -3:
        ei_p = "I"
        ei_c = "u+" if ei_c == "u+" else "u"
        notes.append({"note": "a", "effect": f"E-I read as I{ei_c}"})

    # Note b: A at or above the floor is never u. The note names no replacement; c is used
    # (proposed: the nearest symbol that is not u).
    floor = NOTE_B_FLOOR[chart]
    if sc["arithmetic"] >= floor and ei_c in ("u", "u+"):
        notes.append({"note": "b", "effect": f"Arithmetic {sc['arithmetic']} >= {floor}: {ei_c} read as c (proposed)"})
        ei_c = "c"

    symbols = {
        "ei": {"primitive": ei_p, "compensation": ei_c, "modification": ei_m},
        "rf": {"primitive": rf_p, "compensation": rf_c, "modification": rf_m},
        "au": {"primitive": au_p, "compensation": au_c, "modification": au_m},
    }
    return {"chart": chart, "test_form": test_form, "nl": nl, "deviations": dev,
            "symbols": symbols, "digit_symbol": dsy, "notes_applied": notes,
            "vocabulary_omitted": "vocabulary" in sc}


def format_nl(x):
    """Decisions council: NL printed to one decimal, a trailing '.0' dropped (15.1, 8.9, 15)."""
    t = f"{float(x):.1f}"
    return t[:-2] if t.endswith(".0") else t


def formula(nl_value, symbols, plus=True):
    """e.g. 15.1(EccF+ucAcc+). nl_value None -> no prefix. Unknown symbols -> '?' (proposed)."""
    parts = []
    for dim in ("ei", "rf", "au"):
        for lvl in ("primitive", "compensation", "modification"):
            s = symbols.get(dim, {}).get(lvl) or "?"
            parts.append(s if plus else s.replace("+", ""))
    prefix = "" if nl_value is None else format_nl(nl_value)
    return f"{prefix}({''.join(parts)})"


def default_confidence(test_form, source="transcribed"):
    return round(BASE_CONFIDENCE * FORM_FACTOR[test_form] * SOURCE_FACTOR.get(source, 1.0), 4)
