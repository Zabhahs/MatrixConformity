"""Build observations in the shape of modules/visualizer/schema/profile.schema.json (modules.pas)."""
import mclog
import datetime
import json
import os

from . import pasq, wechsler

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = os.path.join(os.path.dirname(HERE), "visualizer", "schema", "profile.schema.json")
SCORER = "modules/pas"
LEVELS = ("primitive", "compensation", "modification")


_ENUMS = {}


def _enums():
    """Allowed symbols per pas.* key, read from the profile schema at run time (once per change of the file; _place only reads it)."""
    try:
        st = os.stat(SCHEMA)
        stamp = (st.st_mtime_ns, st.st_size)
        if _ENUMS.get("stamp") != stamp:
            with open(SCHEMA, encoding="utf-8") as f:
                s = json.load(f)
            props = s["properties"]["modules"]["properties"]["pas"]["properties"]["values"]["properties"]
            _ENUMS.update(stamp=stamp, enums={k: v["enum"] for k, v in props.items() if "enum" in v})
    except (OSError, KeyError, json.JSONDecodeError):
        return {}
    return _ENUMS["enums"]


def _place(values, extra):
    """Keep a value the schema does not (yet) list, such as 'o' or 'X', out of `values` and in
    extra.pending_symbols, so the observation stays valid; the formula string still carries it."""
    enums = _enums()
    for k in list(values):
        if k in enums and values[k] not in enums[k]:
            extra.setdefault("pending_symbols", {})[k] = values.pop(k)


RULINGS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "audit", "decisions-council", "rulings.json")


def params():
    """Parameters the decisions council names for PAS (e.g. pas.normal_level_rounding = 'half_up')."""
    out = {}
    try:
        with open(RULINGS, encoding="utf-8") as f:
            r = json.load(f)
        for spec in r.get("keys", {}).get("pas", {}).values():
            p = spec.get("parameter") if isinstance(spec, dict) else None
            if isinstance(p, str) and "=" in p:
                name, val = (x.strip() for x in p.split("=", 1))
                out[name] = val.strip("'\"")
    except (OSError, json.JSONDecodeError, AttributeError):
        pass
    return out


def _now():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _meta(inp, **kw):
    obs = {"observed_at": inp.get("observed_at") or _now(),
           "retake_count": int(inp.get("retake_count", 0))}
    for f in ("observation_id", "rater"):
        if inp.get(f):
            obs[f] = inp[f]
    obs.update(kw)
    return obs


def from_wechsler(inp):
    if not isinstance(inp.get("scores"), dict):
        raise ValueError("a Wechsler input needs 'scores': {subtest: weighted score}")
    form = inp.get("test_form", "WAIS")
    rounding = inp.get("nl_rounding") or params().get("pas.normal_level_rounding", wechsler.DEFAULT_ROUNDING)
    r = wechsler.read(inp["scores"], form, inp.get("norms"), inp.get("chart"), rounding)
    source = inp.get("source", "transcribed")
    conf = inp.get("confidence")
    if conf is None:
        conf = wechsler.default_confidence(form, source)
    obs = _meta(inp, instrument=form, instrument_version=f"NL29; {r['chart']}",
                confidence=conf, source=source, items_answered=10, items_total=10,
                test_form=form, chart=r["chart"], scorer=SCORER)
    values = {}
    for d, lv in r["symbols"].items():
        for l in LEVELS:
            values[f"pas.{d}.{l}"] = lv[l]
    values["pas.digit_symbol"] = r["digit_symbol"]
    values["pas.normal_level"] = round(r["nl"]["unrounded"], 1)
    values["pas.formula"] = wechsler.formula(values["pas.normal_level"], r["symbols"])
    # The NL formula's working (ranked scores, rounded NL) and each subtest's deviation from the rounded NL are
    # steps from the subtest scores to the symbols, made inside the module and read by nothing downstream: not
    # stored (docs/VISION.md, nineteenth statement). extra keeps the rules applied (provenance).
    extra = {
        "chart": r["chart"],
        "notes_applied": r["notes_applied"], "vocabulary_omitted": r["vocabulary_omitted"],
        "nl_rounding": rounding,
        "rulings": "pas.normal_level unrounded to one decimal, deviations against the rounded NL; "
                   "pas.formula '<NL>(...)' with plus marks (docs/audit/decisions-council/rulings.json)",
    }
    _place(values, extra)
    return {"observation": obs, "values": values, "extra": extra}


def from_pasq(inp, key_path=None):
    key = pasq.load_key(key_path)
    parts = key["meta"]["parts"]
    symbols = {d: {} for d in pasq.DIMS}
    extra = {"key": key["meta"]}
    key_meta = {}
    source = inp.get("source", "in_app")
    observed_at = inp.get("observed_at") or _now()
    answered = total = 0
    confs = []
    versions = []

    def km(part, d, c, conf):
        return {"observed_at": observed_at, "confidence": conf, "retake_count": int(inp.get("retake_count", 0)),
                "rater": "self", "source": source, "instrument": f"PASQ {part.capitalize()}",
                "items_answered": c["answered"], "items_total": c["total"],
                "derived_from": "PASQ", "key_status": parts[part]["status"],
                "key_provisional": parts[part]["provisional"]}

    prim = None
    if inp.get("primitive") is not None:
        prim = pasq.score_primitive(inp["primitive"].get("answers"), key)
        base = parts["primitive"]["confidence_base"]
        for d, s in prim["symbols"].items():
            symbols[d]["primitive"] = s
            c = prim["counts"][d]
            key_meta[f"pas.{d}.primitive"] = km("primitive", d, c, round(base * c["answered"] / c["total"], 4))
        answered += prim["answered"]; total += prim["total"]
        confs.append(base * prim["answered"] / prim["total"])
        versions.append(f"Primitive ({parts['primitive']['status']} key {parts['primitive']['key_id']})")
        extra["primitive"] = prim
    if inp.get("basic") is not None:
        poles = dict(inp["basic"].get("primitive_poles") or {})
        for d in pasq.DIMS:
            if d not in poles and symbols[d].get("primitive"):
                poles[d] = symbols[d]["primitive"]
        bas = pasq.score_basic(inp["basic"].get("answers"), key, poles)
        base = parts["basic"]["confidence_base"]
        for d, s in bas["symbols"].items():
            symbols[d]["compensation"] = s
            c = bas["counts"][d]
            key_meta[f"pas.{d}.compensation"] = km("basic", d, c, round(base * c["answered"] / c["total"], 4))
            if d in poles and not symbols[d].get("primitive"):
                symbols[d]["primitive_given"] = poles[d]
        answered += bas["answered"]; total += bas["total"]
        confs.append(base * bas["answered"] / bas["total"])
        versions.append(f"Basic ({parts['basic']['status']} key {parts['basic']['key_id']})")
        extra["basic"] = bas
        extra["basic_primitive_poles"] = poles
    if not versions:
        raise ValueError("a PASQ input needs 'primitive' and/or 'basic'")

    statuses = sorted({parts[p]["status"] for p, v in (("primitive", prim), ("basic", extra.get("basic"))) if v})
    conf = inp.get("confidence")
    if conf is None:
        conf = round(sum(confs) / len(confs), 4)
    obs = {"observed_at": observed_at, "retake_count": int(inp.get("retake_count", 0)),
           "confidence": conf, "rater": "self", "source": source, "instrument": "PASQ",
           "instrument_version": "; ".join(versions), "items_answered": answered, "items_total": total,
           "derived_from": "PASQ", "key_status": "/".join(statuses),
           "key_provisional": any(parts[p]["provisional"] for p in parts if (p == "primitive" and prim) or (p == "basic" and "basic" in extra)),
           "scorer": SCORER}
    if inp.get("observation_id"):
        obs["observation_id"] = inp["observation_id"]

    values = {}
    for d in pasq.DIMS:
        for l in ("primitive", "compensation"):
            if symbols[d].get(l):
                values[f"pas.{d}.{l}"] = symbols[d][l]
    # The share of answers on each dimension's first pole, and the scaled compensation count, are readings,
    # so keys with the observation of the part they come from (docs/VISION.md, fifteenth statement). The
    # counts in extra keep only how many items were answered (provenance).
    for part, field, name in (("primitive", "share_first_pole", "first_pole_share"),
                              ("basic", "scaled", "compensation_scaled")):
        res = extra.get(part)
        if not res:
            continue
        for d, c in res["counts"].items():
            if c.get(field) is not None:
                k = f"pas.{d}.{name}"
                values[k] = c[field]
                if c.get("total"):
                    conf = round(parts[part]["confidence_base"] * c["answered"] / c["total"], 4)
                    key_meta[k] = km(part, d, c, conf)
        res = dict(res, counts={d: {f: v for f, v in c.items() if f not in (field, "pasf_strength")}
                                for d, c in res["counts"].items()})
        extra[part] = res
    fsyms = {d: {"primitive": symbols[d].get("primitive") or symbols[d].get("primitive_given"),
                 "compensation": symbols[d].get("compensation")} for d in pasq.DIMS}
    values["pas.formula"] = wechsler.formula(None, fsyms)
    extra["proposed"] = ["PASQ formula has no Normal Level prefix; '?' marks a level the PASQ did not read",
                         "confidence = key confidence_base x items answered / items total"]
    _place(values, extra)
    out = {"observation": obs, "values": values, "extra": extra}
    km_kept = {k: v for k, v in key_meta.items() if k in values}
    if km_kept:
        out["key_meta"] = km_kept
    return out


@mclog.traced("pas.score")
def score(inp, key_path=None):
    kind = inp.get("kind") or ("wechsler" if "scores" in inp else "pasq")
    if kind not in ("wechsler", "pasq"):
        raise ValueError(f"kind must be 'wechsler' or 'pasq', got {kind!r}")
    from . import supplement  # pasqbs / pasqc (docs/modules/pas-scorer.md, PASQ supplements)
    if kind == "pasq" and inp.get("primitive") is None and inp.get("basic") is None \
            and any(inp.get(b) is not None for b in supplement.BLOCKS):
        entry = None
    else:
        entry = from_wechsler(inp) if kind == "wechsler" else from_pasq(inp, key_path)
    if supplement.wanted(inp):
        entry = supplement.apply(entry, inp, inp.get("prior"))
    if entry is not None:
        add_readings(entry, inp.get("prior"))
    return entry


def add_readings(entry, prior=None):
    """The 0-1 PAS readings (pas.signals: contact instability, repression, episodic, regression, stress) from
    the values the profile will show once the entry is stored. They are keys of PAS at Binah, which
    Borderline reads as its PAS feeds (docs/VISION.md, sixteenth statement). An entry made of key
    observations gives them the entry's observation, so they are stored with it."""
    from . import signals, supplement
    new = signals.readings(supplement._after(entry, prior))
    entry["values"].update(new)
    if entry.get("key_meta"):
        o = entry["observation"]
        meta = {f: o[f] for f in ("observed_at", "confidence", "retake_count", "rater", "source", "instrument",
                                  "items_answered", "items_total") if f in o}
        for k in new:
            entry["key_meta"].setdefault(k, dict(meta, derived_from="pas.signals"))


def snapshot(entry, subject_id=None, snapshot_id=None, synthetic=None):
    as_of = entry["observation"]["observed_at"][:10]
    snap = {"schema_version": "1", "snapshot_id": snapshot_id or f"pas-{as_of}",
            "as_of": as_of, "modules": {"pas": entry}}
    if subject_id:
        snap["subject_id"] = subject_id
    if synthetic is not None:
        snap["synthetic"] = synthetic
    return snap
