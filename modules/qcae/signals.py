"""QCAE reading on a 0-1 footing, computed at Chesed from QCAE's own values (docs/modules/qcae.md, Profile
dimensions). `qcae.contagion_vs_perspective` is high when emotion contagion is high and perspective taking
is weak; Borderline (Tiferet) reads it from the profile as its QCAE signature (docs/modules/borderline.md
section 7; docs/VISION.md, sixteenth statement)."""
from .scoring import PTAROUSAL_KEY, PTAROUSAL_KEYED
from .scoring import RANGES as SCORE_RANGES

KEY = "qcae.contagion_vs_perspective"
# (min, max, items) of the 0-1 readings, as the insights engine reads ranges
RANGES = {KEY: (0.0, 1.0, None), PTAROUSAL_KEY: (0.0, 1.0, len(PTAROUSAL_KEYED))}


def _clamp(x):
    return max(0.0, min(1.0, x))


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def contagion_vs_perspective(v):
    """v: {"emotion_contagion", "perspective_taking", "perspective_taking_stability"} (any may be missing).
    The mean of emotion contagion on its range and perspective-taking weakness (1 - stability when the
    stability was read, else 1 - perspective taking on its range)."""
    if not isinstance(v, dict):
        return None
    lo, hi = SCORE_RANGES["qcae.emotion_contagion"]
    ec = v.get("emotion_contagion")
    ecf = _clamp((ec - lo) / (hi - lo)) if _num(ec) else None
    if _num(v.get("perspective_taking_stability")):
        ptw = _clamp(1.0 - v["perspective_taking_stability"])
    elif _num(v.get("perspective_taking")):
        lo, hi = SCORE_RANGES["qcae.perspective_taking"]
        ptw = 1.0 - _clamp((v["perspective_taking"] - lo) / (hi - lo))
    else:
        ptw = None
    parts = [x for x in (ecf, ptw) if x is not None]
    return sum(parts) / len(parts) if parts else None


def feed_value(vals):
    """The QCAE values the reading is made from, {name: value}, or None."""
    v = {n: vals["qcae." + n] for n in ("emotion_contagion", "perspective_taking", "perspective_taking_stability")
         if "qcae." + n in vals}
    return v or None


def readings(vals):
    s = contagion_vs_perspective(feed_value(vals))
    return {} if s is None else {KEY: round(s, 4)}
