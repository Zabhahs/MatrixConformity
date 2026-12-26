"""Read-forward of takes stored before every reading was a profile key.

The owner's fifteenth statement (docs/VISION.md): "should be no values outside" the registry. Each scorer and
engine now writes its readings as keys of its take. A take stored earlier still holds some of them only in its
`extra` block, and some readings that moved to their home module (sixteenth and seventeenth statements) were not
written at all. `lift()` turns such a take into the current form at read time, when the as-of view is built: it
adds the keys the take lacks, from its own extra or from its own values, and drops what is no longer a key of
the namespace. Nothing stored is rewritten, and a key the take already holds is never replaced.
"""
import re

# Keys of earlier Borderline takes that are not Borderline readings any more: the copied feed values, the
# switches of the feeds that rise to Tiferet, and the two readings that moved to their home module.
_DROPPED = (re.compile(r"^borderline\.feeds\..+\.value$"),
            re.compile(r"^borderline\.feeds\.(soir\.behavior|soir\.desire_behavior_gap|anima_animus\.projection|"
                       r"anima_animus\.stage)\.state$"),
            re.compile(r"^borderline\.(sexual_avoidance|states\.autistic_overlap)$"))


def dropped(key):
    return any(p.match(key) for p in _DROPPED)


def _add(values, new):
    for k, v in new.items():
        if k not in values and v is not None:
            values[k] = v


def _soir(values, extra, obs):
    from soir import observe
    nr = extra.get("norm")
    if isinstance(nr, dict) and nr.get("row"):
        _add(values, observe.norm_keys(nr))
    if extra.get("norm_refused") and "soir.norm.refused" not in values:
        values["soir.norm.refused"] = extra["norm_refused"]


def _qcae(values, extra, obs):
    from qcae import scoring, signals
    pt = (extra.get("proposed") or {}).get("ptarousal") or {}
    if pt.get(scoring.PTAROUSAL_KEY) is not None:
        _add(values, {scoring.PTAROUSAL_KEY: pt[scoring.PTAROUSAL_KEY]})
    _add(values, signals.readings(values))


def _raadsr(values, extra, obs):
    from raadsr import signals
    _add(values, signals.readings(values))


def _pas(values, extra, obs):
    from pas import signals
    for part, field, name in (("primitive", "share_first_pole", "first_pole_share"),
                              ("basic", "scaled", "compensation_scaled")):
        for d, c in ((extra.get(part) or {}).get("counts") or {}).items():
            if isinstance(c, dict) and c.get(field) is not None:
                _add(values, {"pas.%s.%s" % (d, name): c[field]})
    sup = extra.get("supplement") or {}
    for d, m in ((sup.get("pasqc") or {}).get("modification") or {}).items():
        if isinstance(m, dict) and m.get("m") is not None:
            _add(values, {"pas.%s.modification_score" % d: m["m"]})
    qbs = sup.get("pasqbs") or {}
    for d, s in list((qbs.get("state") or {}).items()) + list((qbs.get("unplaced") or {}).items()):
        if isinstance(s, dict):
            _add(values, {"pas.%s.%s" % (d, f): s.get(f) for f in ("awareness", "defended_tension")})
    _add(values, signals.readings(values))


def _anima_animus(values, extra, obs):
    ns = "anima_animus."
    for fig, st in (extra.get("stage") or {}).items():
        if not isinstance(st, dict):
            continue
        _add(values, {ns + "%s.stage_mean.%s" % (fig, k): v for k, v in (st.get("raw_means") or {}).items()})
        _add(values, {ns + fig + ".face_score": st.get("face_score")})
    scores = (extra.get("polarity") or {}).get("observer_scores")
    if scores:
        _add(values, {ns + "polarity.observer_scores": scores})


def _borderline(values, extra, obs):
    # every key filled here is a removed key since group 6; the opening drops it again (passage.DROP_REMOVED), and a take
    # stored before keeps what it held
    lo, hi = (obs or {}).get("value_range") or (0, 1)
    scale = lambda x: None if x is None else lo + (hi - lo) * x  # noqa: E731
    _add(values, {"borderline.pid5bf." + k: scale(v) for k, v in (extra.get("pid5bf_domains") or {}).items()
                  if k in ("detachment", "psychoticism")})  # the other three are borderline.ampd.*
    msi = (extra.get("dsm") or {}).get("msi_bpd") or {}
    if msi:
        _add(values, {"borderline.msi_bpd.count": msi.get("count"), "borderline.msi_bpd.criteria": msi.get("by_criterion")})
    itq = extra.get("cptsd") or {}
    _add(values, {"borderline.itq.ptsd_met": itq.get("ptsd_met"), "borderline.itq.cptsd_met": itq.get("cptsd_met")})


def _consistency(values, extra, obs):
    if extra.get("comparisons") is not None:
        _add(values, {"consistency.comparisons": extra["comparisons"]})


def _jyotish(values, extra, obs):
    from jyotish.jyotish import profile_keys
    new = profile_keys(extra)
    for k, v in new.items():  # an older position lacks its ecliptic latitude: add it to the stored position
        if k.startswith("jyotish.positions.") and isinstance(values.get(k), dict) and "lat" in v and "lat" not in values[k]:
            values[k] = dict(values[k], lat=v["lat"])
    stored = ("jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha", "jyotish.sade_sati_phase",
              "jyotish.dhaiya", "jyotish.lagna", "jyotish.moon_sign", "jyotish.janma_nakshatra")  # keys before too
    _add(values, {k: v for k, v in new.items() if not k.startswith("jyotish.positions.") and k not in stored})


def _babylonian(values, extra, obs):
    from babylonian.engine import profile_keys
    for k, v in profile_keys(extra).items():
        if k.startswith("babylonian.positions.") and isinstance(values.get(k), dict):
            values[k] = dict(v, **values[k])  # the stored fields stand; the detail is added
        else:
            _add(values, {k: v})


LIFTS = {"soir": _soir, "qcae": _qcae, "raadsr": _raadsr, "pas": _pas, "anima_animus": _anima_animus,
         "borderline": _borderline, "consistency": _consistency, "jyotish": _jyotish, "babylonian": _babylonian}


def lift(module, values, extra=None, observation=None):
    """The take's values in the current form: missing keys added from extra or from the take's own values,
    keys that are no longer readings of the namespace dropped. -> a new dict."""
    out = {k: v for k, v in (values or {}).items() if not dropped(k)}
    fn = LIFTS.get(module)
    if fn is not None and (out or extra):
        fn(out, extra or {}, observation or {})
    return out
