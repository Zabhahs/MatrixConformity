"""Borderline composite scorer (docs/modules/borderline.md; docs/modules/borderline-scorer.md).

score(answers, snapshot, feed_overrides) -> the `borderline` module object of a profile snapshot
({"observation", "values", "extra"}), in the format of
modules/visualizer/schema/profile.schema.json. Every value is 0-1 unless the coordinate ruling
sets another range (then observation.value_range says which).
"""
import mclog
import copy
import datetime as _dt
import json
import os
import re

from . import formula as formula_mod
from . import rulings as rulings_mod

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.abspath(os.path.join(HERE, ".."))
PARAMS_PATH = os.path.join(HERE, "data", "params.json")
SCHEMA_PATH = os.path.join(MODULES, "visualizer", "schema", "profile.schema.json")
VERSION = "1"
DRAFT_BLOCKS = ("dcs", "icd11bp", "bollas")

AMPD_A = ("identity", "self_direction", "empathy", "intimacy")
AMPD_B = ("negative_affectivity", "antagonism", "disinhibition")
STATES = ("anxiety", "narcissistic", "ptsd", "cptsd", "depressive", "dissociative")
# Keys a ruling may still name that now belong to their home module (docs/VISION.md, seventeenth statement).
MOVED_HOME = {"borderline.states.autistic_overlap": "raadsr.autistic_overlap",
              "borderline.sexual_avoidance": "not stored (SOI-R lies below Tiferet; the insights compute it "
                                             "from soir.behavior and soir.desire)"}


class InputError(ValueError):
    pass


def load_params(path=PARAMS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_items(params):
    path = os.path.join(MODULES, params["instrument_file"])
    with open(path, encoding="utf-8") as f:
        inst = json.load(f)
    items = {i["id"]: i for i in inst["items"] if i["block"] in DRAFT_BLOCKS}
    return items, inst["response_scales"]


def _r(x):
    return None if x is None else round(float(x), 4)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _wmean(pairs):
    pairs = [(v, w) for v, w in pairs if v is not None and w]
    den = sum(w for _, w in pairs)
    return sum(v * w for v, w in pairs) / den if den else None


def _seq(x, n, name):
    """List of n answers, or a dict keyed "1".."n", -> {1: value, ...} (missing left out)."""
    if x is None:
        return {}
    if isinstance(x, list):
        if len(x) != n:
            raise InputError("%s: expected %d answers, got %d" % (name, n, len(x)))
        return {i + 1: v for i, v in enumerate(x) if v is not None}
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            try:
                i = int(str(k).split(".")[-1])
            except ValueError:
                raise InputError("%s: item key %r is not a number" % (name, k))
            if not 1 <= i <= n:
                raise InputError("%s: item %d out of 1-%d" % (name, i, n))
            if v is not None:
                out[i] = v
        return out
    raise InputError("%s: expected a list or an object" % name)


def _check_range(name, vals, lo, hi):
    for i, v in vals.items():
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not lo <= v <= hi:
            raise InputError("%s item %s: %r is not in %s-%s" % (name, i, v, lo, hi))


# ---- blocks ----------------------------------------------------------------------------------

def _draft_items(answers, items, scales):
    given = answers.get("items") or {}
    out = {}
    for iid, v in given.items():
        if iid not in items:
            raise InputError("unknown item %r (known blocks: %s)" % (iid, ", ".join(DRAFT_BLOCKS)))
        if v is None:
            continue
        allowed = scales[items[iid]["response_scale"]]["values"]
        if v not in allowed or isinstance(v, bool):
            raise InputError("item %s: %r is not one of %s" % (iid, v, allowed))
        out[iid] = v
    return out


def _freq01(v):
    return v / 4.0


def _agree01(v, keyed):
    x = 6 - v if keyed == "-" else v
    return (x - 1) / 4.0


def score_dsm(ans):
    """borderline.dsm.k from dcs: (ka + kb) / 8; with one item answered, that item / 4."""
    out = {}
    for k in range(1, 10):
        out[k] = _mean([_freq01(ans[i]) for i in ("dcs.%da" % k, "dcs.%db" % k) if i in ans])
    return out


def score_bollas(ans, items, params):
    by = {}
    for iid, it in items.items():
        if it["block"] == "bollas" and iid in ans:
            by.setdefault(it["subscale"], []).append(_agree01(ans[iid], it["keyed"]))
    return {slug: _mean(by.get(slug, [])) for slug in params["bollas_slugs"]}


def score_icd11(ans, dsm_raw, params):
    p = params["icd11"]
    pat = {k: dsm_raw.get(k) for k in p["pattern_from_dsm"]}
    pat[4] = _mean([_freq01(ans[i]) for i in p["pattern_4_items"] if i in ans]) \
        if any(i in ans for i in p["pattern_4_items"]) else None
    pat[9] = _mean([_freq01(ans[i]) for i in p["pattern_9_items"] if i in ans]) \
        if any(i in ans for i in p["pattern_9_items"]) else None
    return dict(sorted(pat.items()))


def score_msi(x, params):
    vals = _seq(x, 10, "msi_bpd")
    if not vals:
        return None
    for i, v in vals.items():
        if v not in (0, 1, True, False):
            raise InputError("msi_bpd item %d: %r is not yes/no (1/0)" % (i, v))
    crit = params["msi_bpd"]["criteria"]
    by = {}
    for i, v in vals.items():
        by.setdefault(str(crit[i - 1]), []).append(bool(v))
    return {"count": sum(1 for v in vals.values() if v), "items_answered": len(vals),
            "by_criterion": {k: any(v) for k, v in sorted(by.items(), key=lambda kv: int(kv[0]))}}


def score_lpfs(x, params):
    p = params["lpfs_bf"]
    vals = _seq(x, 12, "lpfs_bf")
    _check_range("lpfs_bf", vals, p["item_min"], p["item_max"])
    span = p["item_max"] - p["item_min"]
    return {el: _mean([(vals[i] - p["item_min"]) / span for i in idx if i in vals])
            for el, idx in p["elements"].items()}


def score_pid(x, params):
    p = params["pid5bf"]
    vals = _seq(x, 25, "pid5bf")
    _check_range("pid5bf", vals, p["item_min"], p["item_max"])
    span = p["item_max"] - p["item_min"]
    return {d: _mean([(vals[i] - p["item_min"]) / span for i in idx if i in vals])
            for d, idx in p["domains"].items()}


def score_itq(x, params):
    if not x:
        return None
    p = params["itq"]
    if not isinstance(x, dict):
        raise InputError("itq: expected an object keyed P1-P9, C1-C9")
    labels = ["P%d" % i for i in range(1, 10)] + ["C%d" % i for i in range(1, 10)]
    vals = {}
    for k, v in x.items():
        k2 = str(k).upper().replace("ITQ.", "")
        if k2 not in labels:
            raise InputError("itq: unknown item %r" % k)
        if v is not None:
            vals[k2] = v
    _check_range("itq", vals, 0, p["item_max"])
    mx = p["item_max"]

    def frac(ids):
        got = [vals[i] for i in ids if i in vals]
        return sum(got) / (mx * len(got)) if got else None

    e = p["endorsed_at"]

    def met(clusters, impairment):
        if not all(i in vals for c in clusters for i in c) or not all(i in vals for i in impairment):
            return None
        return all(any(vals[i] >= e for i in c) for c in clusters) and any(vals[i] >= e for i in impairment)

    ptsd_met = met(p["ptsd_clusters"], p["ptsd_impairment"])
    dso_met = met(p["dso_clusters"], p["dso_impairment"])
    ptsd_items = ["P%d" % i for i in range(1, 7)]
    dso_items = ["C%d" % i for i in range(1, 7)]
    return {
        "dso": {k: frac(ids) for k, ids in p["dso"].items()},
        "ptsd": frac(ptsd_items),
        "cptsd": frac(ptsd_items + dso_items) if any(i in vals for i in ptsd_items) and
        any(i in vals for i in dso_items) else None,
        "impairment": frac(p["ptsd_impairment"] + p["dso_impairment"]),
        "ptsd_met": None if ptsd_met is None or dso_met is None else (ptsd_met and not dso_met),
        "cptsd_met": None if ptsd_met is None or dso_met is None else (ptsd_met and dso_met),
        "items_answered": len(vals),
    }


def score_scaled_total(name, x, spec):
    """A screener given as items (list or dict) or {"total": t} or {"score", "min", "max"} -> 0-1."""
    if x is None:
        return None
    lo, hi, n = spec.get("item_min", 0), spec.get("item_max"), spec.get("items")
    if isinstance(x, dict) and ("total" in x or "score" in x):
        t = x.get("total", x.get("score"))
        tmin = x.get("min", lo * n if n else None)
        tmax = x.get("max", hi * n if n else None)
        if tmin is None or tmax is None:
            raise InputError("%s: give min and max with the score" % name)
        if not isinstance(t, (int, float)) or not tmin <= t <= tmax:
            raise InputError("%s: score %r not in %s-%s" % (name, t, tmin, tmax))
        return (t - tmin) / (tmax - tmin)
    vals = _seq(x, n, name)
    _check_range(name, vals, lo, hi)
    return _mean([(v - lo) / (hi - lo) for v in vals.values()])


def score_paibor(x, params):
    if not x:
        return None
    p = params["paibor"]
    raw = x.get("items") if isinstance(x, dict) and "items" in x else x
    vals = _seq(raw, p["items"], "paibor")
    _check_range("paibor", vals, p["item_min"], p["item_max"])
    applied = x.get("reverse_applied", True) if isinstance(x, dict) else True
    if not applied:
        vals = {i: (p["item_max"] + p["item_min"] - v) if i in p["reverse_scored"] else v for i, v in vals.items()}
    span = p["item_max"] - p["item_min"]
    total = sum(vals.values()) if len(vals) == p["items"] else None
    if isinstance(x, dict) and isinstance(x.get("total"), (int, float)):
        total = x["total"]
    # Subscale sums (codebook scoring rows), each only when all its items are answered.
    subscales = {name: (sum(vals[i] for i in idx) if all(i in vals for i in idx) else None)
                 for name, idx in p.get("subscales", {}).items()}
    return {"features": {i: (v - p["item_min"]) / span for i, v in vals.items()}, "total": total,
            "subscales": subscales,
            "group": None if total is None else ("high" if total >= p["high_group_total"] else "low")}


def _central_weighted(feats, central, cw, ow):
    return _wmean([(v, cw if i in central else ow) for i, v in feats.items()])


def score_features(ans, items, pai, params):
    fp = params["features"]
    out, source = {}, {}
    if pai:
        for i, v in pai["features"].items():
            out[i], source[i] = v, "paibor"
    for fid, srcs in fp["mapped_from_free_items"].items():
        if fid == "note" or int(fid) in out:
            continue
        vals = []
        for iid in srcs:
            if iid in ans:
                it = items[iid]
                vals.append(_freq01(ans[iid]) if it["response_scale"] == "freq5_2y"
                            else _agree01(ans[iid], it["keyed"]))
        if vals:
            out[int(fid)], source[int(fid)] = _mean(vals), "mapped"
    group = (pai or {}).get("group") or "full"
    c = fp["centrality"]
    central = set(c[group])
    weighted = _central_weighted(out, central, c["central_weight"], c["other_weight"])
    return dict(sorted(out.items())), source, weighted, group


# ---- schema placement --------------------------------------------------------------------------

def _adapter_feeds_mean():
    with open(rulings_mod.ADAPTER_PATH, encoding="utf-8") as f:
        return json.load(f)["feeds_mean"]


def _member_values(icd_sev, pattern, have_pat, cptsd, itq, bollas, params, th):
    """Every sub-key the scorer can write, by group and member name (aliases included)."""
    pmean = _mean(have_pat)
    icd = {"severity": icd_sev, "borderline_pattern": pmean, "pattern.score": pmean,
           "pattern.count": sum(1 for v in have_pat if v >= th) if have_pat else None}
    icd.update({"pattern.%d" % k: v for k, v in pattern.items()})
    cp = {"affect_regulation": cptsd.get("affect_regulation"),
          "affect_dysregulation": cptsd.get("affect_regulation"),
          "negative_self_concept": cptsd.get("negative_self_concept"),
          "relationship_difficulty": cptsd.get("relationship_difficulty"),
          "disturbed_relationships": cptsd.get("relationship_difficulty"),
          "ptsd": (itq or {}).get("ptsd"), "impairment": (itq or {}).get("impairment")}
    bo = {}
    for short, long_ in params["bollas_slugs"].items():
        bo[short] = bo[long_] = bollas[short]
    bo["total"] = _mean(list(bollas.values()))
    return {"icd11": icd, "cptsd": cp, "bollas": bo}


def _schema_matchers(path=SCHEMA_PATH):
    try:
        with open(path, encoding="utf-8") as f:
            s = json.load(f)
        v = s["properties"]["modules"]["properties"]["borderline"]["properties"]["values"]
    except (OSError, KeyError, ValueError):
        return None
    names = set(v.get("properties", {}))
    pats = [re.compile(p) for p in v.get("patternProperties", {})]
    return lambda k: k in names or any(p.search(k) for p in pats)


# ---- main --------------------------------------------------------------------------------------

@mclog.traced("borderline.score")
def score(*args, **kw):
    """The Borderline take for the profile (see _score)."""
    return _score(*args, **kw)[0]


def components(*args, **kw):
    """The coordinate's components for the same arguments as score(): {name: 0-1 or None}. Computed, not
    stored (docs/VISION.md, nineteenth statement); extra.formula records which were used."""
    return _score(*args, **kw)[1]


def prepared(params=None, rulings_path=None):
    """(params, items, scales, rulings) as a run reads them: the parameters with the council's self-harm ruling
    applied, the draft blocks' items and answer scales, the rulings file read."""
    params = copy.deepcopy(params or load_params())
    items, scales = load_items(params)
    rulings = rulings_mod.read(rulings_path if rulings_path is not None else rulings_mod.RULINGS_PATH)
    if rulings["self_harm"]:
        params["flags"]["self_harm_positive"].update(
            {k: v for k, v in rulings["self_harm"].items() if k in ("items", "positive_at")})
        params["flags"]["self_harm_positive"]["basis"] = "ruling"
    return params, items, scales, rulings


def own_parts(answers, params, items, scales):
    """Every Borderline reading made from its own answers, before it is placed on the value range: DSM-5-TR,
    ICD-11, AMPD, CPTSD and the states, Bollas, PAI-BOR, the features and core deficits, the self-harm flag.
    No other module's value alters one (docs/VISION.md, seventeenth statement). The one computation: the scorer
    and borderline.readings both call it."""
    ans = _draft_items(answers, items, scales)
    p = {"ans": ans}
    # DSM-5-TR.
    p["dsm_raw"] = score_dsm(ans)
    p["dsm"] = dict(p["dsm_raw"])
    p["have_dsm"] = [v for v in p["dsm"].values() if v is not None]
    p["th"] = th = params["dsm"]["count_threshold"]
    p["dsm_count"] = sum(1 for v in p["have_dsm"] if v >= th) if p["have_dsm"] else None
    p["msi"] = score_msi(answers.get("msi_bpd"), params)
    # ICD-11.
    p["pattern"] = score_icd11(ans, p["dsm_raw"], params)
    p["have_pat"] = [v for v in p["pattern"].values() if v is not None]
    pds = answers.get("pds_icd11")
    p["icd_sev"] = score_scaled_total("pds_icd11", pds, {}) if pds is not None else None
    # AMPD (Section III).
    p["lpfs"] = score_lpfs(answers.get("lpfs_bf"), params) if answers.get("lpfs_bf") else {}
    p["pid"] = score_pid(answers.get("pid5bf"), params) if answers.get("pid5bf") else {}
    ampd = {k: p["lpfs"].get(k) for k in AMPD_A}
    ampd.update({k: p["pid"].get(k) for k in AMPD_B})
    p["ampd"] = ampd
    # CPTSD and related states.
    p["itq"] = itq = score_itq(answers.get("itq"), params)
    p["cptsd"] = (itq or {}).get("dso") or {}
    states = {s: None for s in STATES}
    for name, spec_ in params["screeners"].items():
        states[spec_["state"]] = score_scaled_total(name, answers.get(name), spec_)
    if itq:
        states["ptsd"], states["cptsd"] = itq["ptsd"], itq["cptsd"]
    p["states"] = states
    # Bollas.
    p["bollas"] = score_bollas(ans, items, params)
    # Features and core deficits.
    p["pai"] = score_paibor(answers.get("paibor"), params)
    p["feats"], p["feat_src"], p["feats_weighted"], p["group"] = score_features(ans, items, p["pai"], params)
    p["deficits"] = {d: _mean([p["feats"].get(i) for i in idx]) for d, idx in params["features"]["deficits"].items()}
    # Flag.
    fl = params["flags"]["self_harm_positive"]
    answered = [ans[i] for i in fl["items"] if i in ans]
    p["self_harm"] = any(v >= fl["positive_at"] for v in answered) if answered else None
    return p


def own_keys(p, params, rulings, lo, hi):
    """The keys of the own-answer readings, on the value range [lo, hi]: (head, tail, members record). head is
    DSM, the members of each group, the features and PAI-BOR; tail the two PID-5-BF domains, MSI-BPD, the ITQ
    flags and the self-harm flag. The take's keys are head, the feed switches, tail, in that order."""
    def scale(x):
        return None if x is None else lo + (hi - lo) * x

    head = {}
    for k in range(1, 10):
        head["borderline.dsm.%d" % k] = scale(p["dsm"][k])
    head["borderline.dsm.count"] = p["dsm_count"]
    pth = params["icd11"]["pattern_count_threshold"]
    lookup = _member_values(p["icd_sev"], p["pattern"], p["have_pat"], p["cptsd"], p["itq"], p["bollas"], params, pth)
    lookup["ampd"] = p["ampd"]
    lookup["states"] = p["states"]
    members = {g: params["key_members"][g] for g in ("ampd", "icd11", "cptsd", "bollas", "states")}
    member_basis = {g: "proposed" for g in members}
    for g, r in rulings["keys"].items():
        if g in members and isinstance(r["members"], list):
            members[g], member_basis[g] = r["members"], "ruling"
    unknown_members, moved = [], {}
    for g, names in members.items():
        for name in names:
            if "borderline.%s.%s" % (g, name) in MOVED_HOME:
                moved["borderline.%s.%s" % (g, name)] = MOVED_HOME["borderline.%s.%s" % (g, name)]
                continue
            if name not in lookup[g]:
                unknown_members.append("borderline.%s.%s" % (g, name))
                continue
            v = lookup[g][name]
            head["borderline.%s.%s" % (g, name)] = v if name == "pattern.count" else scale(v)
    for i, v in p["feats"].items():
        head["borderline.features.%d" % i] = scale(v)
    pai = p["pai"]
    if pai:  # raw sums in the instrument's own units (0-72 total, 0-18 per subscale); not mapped onto the range
        head["borderline.paibor.total"] = pai["total"]
        for name, v in pai["subscales"].items():
            head["borderline.paibor.%s" % name] = v
    tail = {}
    for d, v in (p["pid"] or {}).items():  # the three AMPD trait domains are borderline.ampd.*; the other two here
        if d not in AMPD_B:
            tail["borderline.pid5bf." + d] = scale(v)
    if p["msi"]:
        tail["borderline.msi_bpd.count"] = p["msi"]["count"]
        tail["borderline.msi_bpd.criteria"] = p["msi"]["by_criterion"]
    if p["itq"]:
        tail["borderline.itq.ptsd_met"] = p["itq"].get("ptsd_met")
        tail["borderline.itq.cptsd_met"] = p["itq"].get("cptsd_met")
    tail[params["flags"]["self_harm_positive"]["key"]] = p["self_harm"]
    return head, tail, {"basis": member_basis, "unknown": unknown_members, "moved": moved}


def tidy(keys, rulings):
    """Rounded, the empty readings left out (a feed switch is kept), the council's renames applied."""
    keys = {k: (_r(v) if isinstance(v, float) else v) for k, v in keys.items()
            if v is not None or k.startswith("borderline.feeds.")}
    renames = rulings["renames"]
    if renames:
        keys = {rulings_mod.rename_key(k, renames): v for k, v in keys.items()}
    return keys


def _score(answers=None, snapshot=None, feed_overrides=None, *, formula_path=None, rulings_path=None,
           params=None, schema_path=SCHEMA_PATH, observed_at=None, retake_count=0):
    answers = answers or {}
    params, items, scales, rulings = prepared(params, rulings_path)

    # Rulings and formula.
    formula_info = {"source": "default", "status": "proposed"}
    if formula_path:
        spec = formula_mod.load(formula_path)
        formula_info = {"source": "file", "path": formula_path, "status": spec.get("status", "explicit")}
    elif rulings["coordinate"] and rulings["coordinate"]["status"] == "ruled":
        spec = rulings["coordinate"]["formula"]
        formula_info = {"source": "ruling", "status": spec.get("status", "ruled"),
                        "ref": rulings["coordinate"]["ref"], "unmapped": spec.get("unmapped") or None}
    else:
        spec = formula_mod.load()
        if rulings["coordinate"]:
            formula_info["ruling_unreadable"] = rulings["coordinate"].get("error")
    formula_info["id"] = spec.get("id")

    # Feeds. Imported here, not with the module: feeds.py reads other spheres' signal code, and the own-answer
    # readings above (own_parts, own_keys), which borderline.readings calls, must not load it
    # (docs/design/essence.md section 3.1, C25).
    from . import feeds as feeds_mod
    feeds, obs = feeds_mod.resolve(snapshot, feed_overrides, params)
    sig = feeds_mod.signals(feeds, obs, params, feeds_mod.flatten(snapshot)[0])

    # Every Borderline reading is computed from its own answers only; no other module's value alters one
    # (docs/VISION.md, seventeenth statement). The coordinate is the one mixing point.
    p = own_parts(answers, params, items, scales)
    ans, th, group, feats, feat_src = p["ans"], p["th"], p["group"], p["feats"], p["feat_src"]
    ampd, cptsd, bollas, deficits = p["ampd"], p["cptsd"], p["bollas"], p["deficits"]
    have_dsm, have_pat, dsm_count = p["have_dsm"], p["have_pat"], p["dsm_count"]

    # Ruled extras: the council's central set and its feeds component.
    c = params["features"]["centrality"]
    central = set(spec.get("central_features") or c[group])
    cw = spec.get("central_weight", c["central_weight"])
    paibor_feats = {i: v for i, v in feats.items() if feat_src.get(i) == "paibor"}
    fm = spec.get("feeds_mean") or _adapter_feeds_mean()
    fm_parts = {fid: sig.get(sname) for fid, sname in fm["signals"].items()
                if fid in feeds and feeds[fid]["state"] != "off"}  # only the feeds that descend to Tiferet
    feeds_mean = _mean(list(fm_parts.values()))

    # Components and the coordinate.
    comps = {
        "ampd_mean": _mean(list(ampd.values())),
        "features_weighted_paibor": _central_weighted(paibor_feats, central, cw, c["other_weight"]),
        "feeds_mean": feeds_mean,
        "dsm_mean": _mean(have_dsm),
        "dsm_count_frac": None if dsm_count is None else dsm_count / 9.0,
        "icd11_pattern": _mean(have_pat),
        "icd11_severity": p["icd_sev"],
        "ampd_a": _mean([ampd[k] for k in AMPD_A]),
        "ampd_b": _mean([ampd[k] for k in AMPD_B]),
        "cptsd_dso": _mean(list(cptsd.values())),
        "bollas_mean": _mean(list(bollas.values())),
        "features_weighted": p["feats_weighted"],
        "deficit_emotion_dysregulation": deficits["emotion_dysregulation"],
        "deficit_interpersonal_problems": deficits["interpersonal_problems"],
        "deficit_self_identity": deficits["self_identity"],
        "pas_stress": sig.get("pas_stress"),
        "pas_contact_instability": sig.get("pas_contact_instability"),
        "pas_repression": sig.get("pas_repression"),
        "pas_episodic": sig.get("pas_episodic"),
        "pas_regression": sig.get("pas_regression"),
        "autistic_overlap": sig.get("autistic_overlap"),
        "qcae_signature": sig.get("qcae_signature"),
    }
    comps = {k: _r(v) for k, v in comps.items()}
    coordinate, fdetail = formula_mod.evaluate(spec, comps)
    lo, hi = spec.get("range", [0, 1])
    fl = params["flags"]["self_harm_positive"]

    # Assemble the keys (canonical names, docs/visualizer/clarity-and-scene.md 4.3).
    head, tail, mrec = own_keys(p, params, rulings, lo, hi)
    member_basis, unknown_members, moved = mrec["basis"], mrec["unknown"], mrec["moved"]
    keys = {"borderline.coordinate": coordinate}
    keys.update(head)
    # The run's feed switches (on / fixed / off) are its record of how it was configured. The feed values are
    # not stored here: each is its home module's key (docs/VISION.md, sixteenth statement, "drop copied feeds").
    for fid, f in feeds.items():
        keys["borderline.feeds.%s.state" % fid] = f["state"]
    # The coordinate's components and the core deficits are means of other Borderline values: not stored
    # (docs/VISION.md, nineteenth statement: reduce derivatives inside a sphere). The coordinate, the mixing
    # point at Tiferet, is stored; extra.formula records how it was made.
    keys.update(tail)
    renames = rulings["renames"]
    keys = tidy(keys, rulings)

    accepts = _schema_matchers(schema_path) if schema_path else None
    values, outside = {}, {}
    for k, v in keys.items():
        (values if accepts is None or accepts(k) else outside)[k] = v

    answered_draft = len(ans)
    when = observed_at or answers.get("observed_at") or \
        _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    obs_out = {
        "observation_id": "obs-bl-" + re.sub(r"[^0-9]", "", when)[:14],
        "instrument": "borderline composite",
        "instrument_version": "borderline-scorer %s; formula %s" % (VERSION, spec.get("id")),
        "observed_at": when,
        "confidence": round(fdetail.get("coverage", 0.0), 4),
        "retake_count": int(answers.get("retake_count", retake_count)),
        "rater": "computed",
        "source": "computed",
        "items_answered": answered_draft,
        "items_total": len(items),
        "value_range": [lo, hi],
    }
    feature_labels = params["features"]["labels"]
    # Provenance only: how this take was made (scorer, formula and its weights, the rules and switches
    # applied). Every reading is a key in `values` (docs/VISION.md, fifteenth statement).
    extra = {
        "scorer": {"version": VERSION, "status": "proposed", "doc": "docs/modules/borderline-scorer.md"},
        "formula": dict(formula_info, **fdetail),
        "keys_outside_schema": outside,
        "flag_rules": {"self_harm_positive": {k: fl[k] for k in ("items", "positive_at")} |
                       {"basis": fl.get("basis", "proposed")}},
        "dsm": {"count_threshold": th},
        "features": {"source": {str(i): feat_src[i] for i in sorted(feat_src)},
                     "labels": {str(i): feature_labels[str(i)] for i in sorted(feats)},
                     "centrality_group": group},
        "renames_applied": renames or None,
        "key_members": {"basis": member_basis, "unknown": unknown_members or None, "moved_home": moved or None},
        "feeds_mean": {"unnormalised": fm.get("unnormalised", [])},
        "rulings_file": os.path.relpath(rulings["file"], rulings_mod.REPO_ROOT) if rulings["file"] else None,
    }
    return {"observation": obs_out, "values": values, "extra": extra}, comps


def merge_into_snapshot(snapshot, module):
    """Put the module object into a profile snapshot; a previous borderline take goes to history."""
    snap = copy.deepcopy(snapshot)
    mods = snap.setdefault("modules", {})
    prev = mods.get("borderline")
    if prev:
        hist = list(prev.get("history") or [])
        hist.append({"observation": prev["observation"], "values": prev["values"]})
        module = dict(module, history=hist)
        module["observation"] = dict(module["observation"], retake_count=len(hist))
    mods["borderline"] = module
    return snap
