"""The declared cross-module feeds of docs/modules/borderline.md section 7.

Each feed reads its source module's profile keys. Per scoring run a feed is `on` (the source
value), `fixed` (a stated value) or `off` (not applied). The value is recorded in the source's
own units; signals (0-1) are derived from it here. Signal rules are proposed
(data/params.json "feeds").
"""
from pas.pasq import DIMS
from soir import config as soir_config
from soir import scoring as soir_scoring

FEED_IDS = (
    "pas.contact", "pas.compensation", "pas.digit_symbol", "pas.regression",
    "soir.behavior", "soir.desire_behavior_gap",
    "raadsr.social_relatedness", "raadsr.sensory_motor",
    "qcae.contagion_vs_perspective",
    "anima_animus.projection", "anima_animus.stage",
    "jyotish.dasha", "jyotish.sade_sati",
)

# Feeds recorded on every observation but not applied to any score: the module documents
# name what they inform (projection, stage, timing windows) without a score to blend into.
RECORDED_ONLY = ("anima_animus.projection", "anima_animus.stage", "jyotish.dasha", "jyotish.sade_sati")

STATES = ("on", "fixed", "off")


class FeedError(ValueError):
    pass


def flatten(snapshot):
    """Return (flat values {key: value}, observations {module: observation}).

    Accepts a visualizer profile snapshot ({"modules": {m: {"observation", "values"}}}) or a flat
    object of profile keys."""
    if not snapshot:
        return {}, {}
    if "modules" not in snapshot:
        return dict(snapshot), {}
    vals, obs = {}, {}
    for m, block in snapshot["modules"].items():
        if isinstance(block, dict):
            vals.update(block.get("values") or {})
            if isinstance(block.get("observation"), dict):
                obs[m] = block["observation"]
    return vals, obs


def _pick(vals, mapping):
    out = {k: vals[src] for k, src in mapping.items() if src in vals}
    return out or None


def source_value(feed_id, vals, params):
    """The feed's value from its source module, in source units, or None."""
    if feed_id == "pas.contact":
        v = _pick(vals, {d: "pas.%s.modification" % d for d in DIMS})
        if "pas.contact_stability" in vals:
            v = dict(v or {}, contact_stability=vals["pas.contact_stability"])
        return v
    if feed_id == "pas.compensation":
        v = _pick(vals, {d: "pas.%s.compensation" % d for d in DIMS})
        st = _pick(vals, {d: "pas.%s.compensation_state" % d for d in DIMS})
        if v is not None and st:
            v["state"] = st
        if v is not None:
            prim = _pick(vals, {d: "pas.%s.primitive" % d for d in DIMS})
            if prim:
                v["primitive"] = prim
        return v
    if feed_id == "pas.digit_symbol":
        return vals.get("pas.digit_symbol")
    if feed_id == "pas.regression":
        ps, ls = params["feeds"]["primitive_strength"], params["feeds"]["level_strength"]
        parts = []
        for d in DIMS:
            p, m = vals.get("pas.%s.primitive" % d), vals.get("pas.%s.modification" % d)
            if p in ps and m in ls:
                parts.append(ps[p] * (1.0 - ls[m]))
        return round(sum(parts) / len(parts), 4) if parts else None
    if feed_id == "soir.behavior":
        return vals.get("soir.behavior")
    if feed_id == "soir.desire_behavior_gap":
        b, d = vals.get("soir.behavior"), vals.get("soir.desire")
        return round(b - d, 4) if isinstance(b, (int, float)) and isinstance(d, (int, float)) else None
    if feed_id in ("raadsr.social_relatedness", "raadsr.sensory_motor"):
        return vals.get(feed_id)
    if feed_id == "qcae.contagion_vs_perspective":
        v = _pick(vals, {"emotion_contagion": "qcae.emotion_contagion",
                         "perspective_taking": "qcae.perspective_taking"})
        if "qcae.perspective_taking_stability" in vals:
            v = dict(v or {}, perspective_taking_stability=vals["qcae.perspective_taking_stability"])
        return v
    if feed_id == "anima_animus.projection":
        return _pick(vals, {"operative": "anima_animus.figure.operative",
                            "anima.face": "anima_animus.anima.face",
                            "animus.face": "anima_animus.animus.face"})
    if feed_id == "anima_animus.stage":
        out = {}
        for fig in ("anima", "animus"):
            st = [vals.get("anima_animus.%s.stage.%d" % (fig, i)) for i in range(1, 5)]
            if any(x is not None for x in st):
                out[fig] = st
        return out or None
    if feed_id == "jyotish.dasha":
        return _pick(vals, {k: "jyotish." + k for k in ("mahadasha", "antardasha", "pratyantardasha")})
    if feed_id == "jyotish.sade_sati":
        return vals.get("jyotish.sade_sati_phase")
    raise FeedError("unknown feed %r" % feed_id)


def resolve(snapshot, overrides, params):
    """Return {feed_id: {"state", "value"}} and the source observations."""
    vals, obs = flatten(snapshot)
    overrides = overrides or {}
    for fid in overrides:
        if fid not in FEED_IDS:
            raise FeedError("unknown feed %r (known: %s)" % (fid, ", ".join(FEED_IDS)))
    out = {}
    for fid in FEED_IDS:
        o = overrides.get(fid, {})
        if isinstance(o, str):
            o = {"state": o}
        state = o.get("state", "on")
        if state not in STATES:
            raise FeedError("feed %s: state must be one of %s" % (fid, STATES))
        if state == "on":
            value = source_value(fid, vals, params)
        elif state == "fixed":
            if "value" not in o:
                raise FeedError("feed %s is fixed but has no value" % fid)
            value = o["value"]
        else:
            value = None
        out[fid] = {"state": state, "value": value}
    return out, obs


# ---- signals (0-1) ---------------------------------------------------------------------------

def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _clamp(x):
    return max(0.0, min(1.0, x))


def soir_span(obs, params):
    """(low, high) of the SOI-R facet scale from the SOI-R observation, else the default."""
    scale = dict(soir_config.PROPOSED)
    if obs:
        scale.update({k: obs[k] for k in ("aggregation", "form") if k in obs})
    lo, hi = soir_scoring.facet_range("soir.behavior", scale["aggregation"], scale["form"])
    return float(lo), float(hi), scale


def _cut_scaled(x, cut, mx):
    """0.5 at the published cut point, linear on each side."""
    if x is None:
        return None
    if x < cut:
        return _clamp(0.5 * x / cut)
    return _clamp(0.5 + 0.5 * (x - cut) / (mx - cut))


def signals(feeds, obs, params):
    """Return {signal name: 0-1 or None} from the feed values (state on or fixed)."""
    fp = params["feeds"]
    ps, ls, cs = fp["primitive_strength"], fp["level_strength"], fp["compensation_state"]
    val = {fid: (f["value"] if f["state"] != "off" else None) for fid, f in feeds.items()}
    s = {}

    v = val["pas.contact"]
    if isinstance(v, dict):
        if isinstance(v.get("contact_stability"), (int, float)):
            s["pas_contact_instability"] = _clamp(1.0 - v["contact_stability"])
        else:
            s["pas_contact_instability"] = _mean([ls.get(v.get(d)) for d in DIMS])
    v = val["pas.compensation"]
    if isinstance(v, dict):
        st, prim = v.get("state") or {}, v.get("primitive") or {}
        parts = []
        for d in DIMS:
            if st.get(d) in cs:
                parts.append(cs[st[d]])
            elif v.get(d) in ls and prim.get(d) in ps:
                parts.append(ps[prim[d]] * ls[v[d]])
        s["pas_repression"] = _mean(parts)
    v = val["pas.digit_symbol"]
    if isinstance(v, str):
        s["pas_episodic"] = fp["digit_symbol_episodic"].get(v)
    v = val["pas.regression"]
    if isinstance(v, (int, float)):
        s["pas_regression"] = _clamp(float(v))
    pas = [s.get(k) for k in ("pas_contact_instability", "pas_repression", "pas_episodic", "pas_regression")]
    s["pas_stress"] = _mean(pas)

    lo, hi, scale = soir_span(obs.get("soir"), params)
    b, g = val["soir.behavior"], val["soir.desire_behavior_gap"]
    s["soir_scale"] = scale
    if isinstance(b, (int, float)):
        s["soir_behavior"] = _clamp((b - lo) / (hi - lo))
    if isinstance(g, (int, float)):
        gn = max(-1.0, min(1.0, g / (hi - lo)))
        s["soir_gap"] = gn
        s["soir_gap_abs"] = abs(gn)
        s["soir_sex_area"] = max(0.0, gn)
        s["sexual_avoidance"] = max(0.0, -gn)
    elif "soir_behavior" in s:
        s["soir_sex_area"] = s["soir_behavior"]

    r = fp["raadsr"]
    sr = _cut_scaled(val["raadsr.social_relatedness"] if isinstance(val["raadsr.social_relatedness"], (int, float)) else None,
                     r["social_relatedness"]["cut"], r["social_relatedness"]["max"])
    sm = _cut_scaled(val["raadsr.sensory_motor"] if isinstance(val["raadsr.sensory_motor"], (int, float)) else None,
                     r["sensory_motor"]["cut"], r["sensory_motor"]["max"])
    s["autistic_overlap"] = _mean([sr, sm])

    v = val["qcae.contagion_vs_perspective"]
    if isinstance(v, dict):
        q = fp["qcae"]
        ec = v.get("emotion_contagion")
        ecf = _clamp((ec - q["emotion_contagion"][0]) / (q["emotion_contagion"][1] - q["emotion_contagion"][0])) \
            if isinstance(ec, (int, float)) else None
        if isinstance(v.get("perspective_taking_stability"), (int, float)):
            ptw = _clamp(1.0 - v["perspective_taking_stability"])
        elif isinstance(v.get("perspective_taking"), (int, float)):
            pt = v["perspective_taking"]
            ptw = 1.0 - _clamp((pt - q["perspective_taking"][0]) / (q["perspective_taking"][1] - q["perspective_taking"][0]))
        else:
            ptw = None
        s["qcae_signature"] = _mean([ecf, ptw])
    return {k: (round(x, 4) if isinstance(x, float) else x) for k, x in s.items()}
