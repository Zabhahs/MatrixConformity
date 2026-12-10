"""Routing of the operative figure (docs/modules/anima-animus.md, Routing).

Each step gives anima, animus or None from one input. Every step's answer is stored. The
operative figure is the first answer in the configured step order (written order: 1..6);
step 7 (no step answered) gives "both".
"""

INPUTS = ("sex_at_birth", "sex_now", "gender_identity", "orientation", "presentation",
          "partner_presentation")
ENUMS = {
    "sex_at_birth": ("male", "female", "intersex", "unknown"),
    "sex_now": ("male", "female", "intersex", "unknown"),
    "gender_identity": ("man", "woman", "non-binary", "unknown"),
    "orientation": ("heterosexual", "homosexual", "bisexual", "asexual", "other", "unknown"),
}
EROS_STEPS = (1, 3)
COMP_STEPS = (2, 4)
OPPOSITE = {"anima": "animus", "animus": "anima"}


class InputError(ValueError):
    pass


def normalise_inputs(raw):
    """Inputs with every field present: enums lower-cased, scales as int 1..7 or "unknown"."""
    out = {}
    raw = raw or {}
    for k in INPUTS:
        v = raw.get(k)
        if v is None or v == "":
            v = "unknown"
        if k in ENUMS:
            v = str(v).strip().lower()
            if v == "nonbinary":
                v = "non-binary"
            if v not in ENUMS[k]:
                raise InputError("%s: %r is not one of %s" % (k, v, ENUMS[k]))
        else:
            if v != "unknown":
                try:
                    iv = int(v)
                except (TypeError, ValueError):
                    raise InputError("%s: %r is not 1..7 or unknown" % (k, v))
                if iv != v and not (isinstance(v, str) and v.strip().isdigit()):
                    raise InputError("%s: %r is not a whole number" % (k, v))
                if not 1 <= iv <= 7:
                    raise InputError("%s: %r is outside 1..7" % (k, v))
                v = iv
        out[k] = v
    return out


def _scale_figure(x, low, high):
    """1..3 -> low, 5..7 -> high, 4 or unknown -> None."""
    if x == "unknown":
        return None
    if x <= 3:
        return low
    if x >= 5:
        return high
    return None


def _polarity_figure(p, band, feminine_high):
    """Normalised polarity outside the neutral band -> the figure that compensates it."""
    if p is None:
        return None
    if not feminine_high:
        p = 1 - p
    if p < band[0]:
        return "anima"
    if p > band[1]:
        return "animus"
    return None


def steps(inp, cfg=None, polarity=None):
    """The answer of each step 1..6. `polarity` = {"self": x, "observer": y} on 0..1 as
    emitted (sign per cfg); used at step 2 only when cfg sets conscious_position to a polarity
    read. Returns ({step: figure or None}, {step: note})."""
    notes = {}
    s = {}
    # 1. Eros by partner presentation: masculine partner -> animus, feminine -> anima.
    s[1] = _scale_figure(inp["partner_presentation"], "animus", "anima")
    # 2. Compensatory by presentation (or by the polarity read, if configured).
    s[2] = _scale_figure(inp["presentation"], "anima", "animus")
    if cfg is not None and cfg["conscious_position"] != "presentation":
        which = "self" if cfg["conscious_position"] == "polarity_self" else "observer"
        p = (polarity or {}).get(which)
        if p is not None:
            s[2] = _polarity_figure(p, cfg["neutral_band"], cfg["polarity_feminine_high"])
            notes[2] = "conscious position from polarity.%s (proposed)" % which
        else:
            notes[2] = "polarity.%s missing; presentation used (proposed)" % which
    # 3. Eros by partner gender.
    gi, ori = inp["gender_identity"], inp["orientation"]
    s[3] = None
    if gi in ("man", "woman") and ori in ("heterosexual", "homosexual"):
        partners_are_men = (gi == "woman") == (ori == "heterosexual")
        s[3] = "animus" if partners_are_men else "anima"
    # 4. Compensatory by identity.
    s[4] = {"man": "anima", "woman": "animus"}.get(gi)
    # 5. By present sex. 6. Classical.
    s[5] = {"male": "anima", "female": "animus"}.get(inp["sex_now"])
    s[6] = {"male": "anima", "female": "animus"}.get(inp["sex_at_birth"])
    return s, notes


def _own_gender(inp):
    """man / woman from identity, else sex now, else sex at birth; None if none of them says."""
    gi = inp["gender_identity"]
    if gi in ("man", "woman"):
        return gi
    for k in ("sex_now", "sex_at_birth"):
        if inp[k] in ("male", "female"):
            return "man" if inp[k] == "male" else "woman"
    return None


def route(inp, cfg, polarity=None):
    """Routing result: step answers, operative figure, basis, divergence, and the extra
    determinations (eros, compensatory, classical, same-sex flag)."""
    s, notes = steps(inp, cfg, polarity)
    order = cfg.step_order()
    first = next((k for k in order if s[k] is not None), None)
    if first is None:
        operative, basis = "both", 7
    else:
        operative, basis = s[first], first

    def first_of(group):
        return next((k for k in order if k in group and s[k] is not None), None)

    eros_k, comp_k = first_of(EROS_STEPS), first_of(COMP_STEPS)
    eros = s[eros_k] if eros_k else None
    comp = s[comp_k] if comp_k else None
    plural = False
    if cfg["c2"] == "plural" and eros and comp and eros != comp:
        operative, plural = "both", True
        basis = min(eros_k, comp_k)

    if operative == "both":
        ref = s[first] if first is not None else None
        divergent_steps = [k for k in range(1, 7) if s[k] is not None and ref and s[k] != ref]
    else:
        divergent_steps = [k for k in range(1, 7) if s[k] is not None and s[k] != operative]

    own = _own_gender(inp)
    same_sex = None
    if operative in ("anima", "animus") and own:
        same_sex = (operative == "animus") == (own == "man")
    return {
        "steps": s,
        "step_notes": notes,
        "order": order,
        "operative": operative,
        "basis": basis,
        "divergent": bool(divergent_steps),
        "divergent_steps": divergent_steps,
        "plural_both": plural,
        "eros": eros, "eros_step": eros_k,
        "compensatory": comp, "compensatory_step": comp_k,
        "classical": s[6],
        "own_gender": own,
        "same_sex_figure": same_sex,
    }
