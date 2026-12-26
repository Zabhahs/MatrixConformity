"""PAS readings on a 0-1 footing, computed at Binah from PAS's own values (docs/modules/pas.md, Profile
dimensions; docs/modules/borderline.md section 7 reads them as its PAS feeds).

Each reading is a key of the PAS take (`pas.contact_instability`, `pas.repression`, `pas.episodic`,
`pas.regression`, `pas.stress`). Borderline (Tiferet) reads the keys from the profile; when a feed is fixed to
a stated value it applies the same functions to that value. The weights are proposed; they were Borderline's
`feeds` parameters until the readings moved to their home module (docs/VISION.md, sixteenth statement).
"""

DIMS = ("ei", "rf", "au")
# Strength of a primitive reading (a plus mark is the stronger pole) and of a level reading (u+ ... c+).
PRIMITIVE_STRENGTH = {"E+": 1.0, "I+": 1.0, "R+": 1.0, "F+": 1.0, "A+": 1.0, "U+": 1.0,
                      "E": 0.5, "I": 0.5, "R": 0.5, "F": 0.5, "A": 0.5, "U": 0.5}
LEVEL_STRENGTH = {"u+": 0.0, "u": 0.3333, "o": 0.5, "c": 0.6667, "c+": 1.0}
COMPENSATION_STATE = {"none": 0.0, "suppressed": 0.5, "repressed": 1.0}
DIGIT_SYMBOL_EPISODIC = {"l+": 1.0, "h+": 1.0, "l": 0.0, "m": 0.0, "h": 0.0}
KEYS = ("pas.contact_instability", "pas.repression", "pas.episodic", "pas.regression", "pas.stress")
RANGES = {k: (0.0, 1.0, None) for k in KEYS}  # (min, max, items) as the insights engine reads ranges


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _clamp(x):
    return max(0.0, min(1.0, x))


def _pick(vals, mapping):
    out = {k: vals[src] for k, src in mapping.items() if src in vals}
    return out or None


# ---- the PAS values each reading is made from (Borderline's feed values, in PAS units) --------------
def contact_value(vals):
    v = _pick(vals, {d: "pas.%s.modification" % d for d in DIMS})
    if "pas.contact_stability" in vals:
        v = dict(v or {}, contact_stability=vals["pas.contact_stability"])
    return v


def compensation_value(vals):
    v = _pick(vals, {d: "pas.%s.compensation" % d for d in DIMS})
    st = _pick(vals, {d: "pas.%s.compensation_state" % d for d in DIMS})
    if v is not None and st:
        v["state"] = st
    if v is not None:
        prim = _pick(vals, {d: "pas.%s.primitive" % d for d in DIMS})
        if prim:
            v["primitive"] = prim
    return v


def regression_value(vals):
    parts = []
    for d in DIMS:
        p, m = vals.get("pas.%s.primitive" % d), vals.get("pas.%s.modification" % d)
        if p in PRIMITIVE_STRENGTH and m in LEVEL_STRENGTH:
            parts.append(PRIMITIVE_STRENGTH[p] * (1.0 - LEVEL_STRENGTH[m]))
    return round(sum(parts) / len(parts), 4) if parts else None


# ---- the readings, from those values ----------------------------------------------------------------
def contact_instability(v):
    if not isinstance(v, dict):
        return None
    if isinstance(v.get("contact_stability"), (int, float)):
        return _clamp(1.0 - v["contact_stability"])
    return _mean([LEVEL_STRENGTH.get(v.get(d)) for d in DIMS])


def repression(v):
    if not isinstance(v, dict):
        return None
    st, prim = v.get("state") or {}, v.get("primitive") or {}
    parts = []
    for d in DIMS:
        if st.get(d) in COMPENSATION_STATE:
            parts.append(COMPENSATION_STATE[st[d]])
        elif v.get(d) in LEVEL_STRENGTH and prim.get(d) in PRIMITIVE_STRENGTH:
            parts.append(PRIMITIVE_STRENGTH[prim[d]] * LEVEL_STRENGTH[v[d]])
    return _mean(parts)


def episodic(v):
    return DIGIT_SYMBOL_EPISODIC.get(v) if isinstance(v, str) else None


def regression(v):
    return _clamp(float(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def stress(parts):
    """The mean of the four readings present (contact instability, repression, episodic, regression)."""
    return _mean(parts)


def from_feed_values(contact, compensation, digit_symbol, regr):
    """{reading name: value} from the four feed values (each in PAS units, or None), unrounded."""
    s = {"contact_instability": contact_instability(contact), "repression": repression(compensation),
         "episodic": episodic(digit_symbol), "regression": regression(regr)}
    s["stress"] = stress(list(s.values()))
    return s


def readings(vals):
    """The PAS take's readings, {pas.* key: 0-1}, from its own values; a reading with no input is left out."""
    s = from_feed_values(contact_value(vals), compensation_value(vals), vals.get("pas.digit_symbol"),
                         regression_value(vals))
    return {"pas." + k: round(v, 4) for k, v in s.items() if v is not None}
