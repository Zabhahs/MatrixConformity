"""The two drafted PASQ supplement blocks of docs/instruments/borderline-and-pas.md (sections 3.4, 4):

  pasqbs  12 items, agree5: whether each compensation is held suppressed or repressed
          -> pas.<dim>.compensation_state (none | suppressed | repressed)
  pasqc   15 items, agree5: the Contact level
          -> pas.<dim>.modification (u+ u o c c+, PASQ-derived) and pas.contact_stability (0-1)

Item keys (keyed direction, subscale) are read from modules/instruments/borderline_pas.json. Every
formula, band, minimum and confidence below is proposed (docs/modules/pas-scorer.md, "PASQ
supplements"). `apply` folds the readings into a modules.pas entry; `observe.score` calls it.
"""
import mclog
import json
import os
from fractions import Fraction

from . import wechsler

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS_FILE = os.path.join(os.path.dirname(HERE), "instruments", "borderline_pas.json")

DIMS = ("ei", "rf", "au")
POLES = {"ei": ("E", "I"), "rf": ("R", "F"), "au": ("A", "U")}
BLOCKS = ("pasqbs", "pasqc")
SCALE_MIN, SCALE_MAX = 1, 5          # agree5

# ---- proposed parameters -------------------------------------------------------------------------
CONFIDENCE_BASE = 0.25               # draft block, no validation; Wechsler 0.80, PASQ (inferred key) 0.30
MIN_ANSWERED = {"pasqc.dim": 3,      # of 4 items per dimension
                "pasqc.stability": 2,  # of 3
                "pasqbs.subscale": 1}  # of 2, for each of awareness and defended tension
STATE_CUT = 0.5                      # repressed: awareness < 0.5 and tension >= 0.5 (instrument doc 3.4)
INSTRUMENT = {"pasqc": "PASQ Contact (pasqc draft)", "pasqbs": "PASQ Basic supplement (pasqbs draft)"}
PROPOSED = [
    "pasqc: reverse '-' items (6 - x); M = (mean of the answered items of the dimension - 1) / 4; "
    "u+ M < 0.25, u 0.25 <= M < 0.5, o M = 0.5 exactly, c 0.5 < M < 0.75, c+ M >= 0.75",
    "pasqc: a dimension needs 3 of its 4 items, contact stability 2 of its 3",
    "pas.contact_stability = 1 - (mean of pasqc.13-15 after reversal - 1) / 4",
    "pasqbs: awareness and defended tension = (mean of the answered items - 1) / 4, each needs 1 of its 2 items; "
    "none if compensation is u or u+, else repressed if awareness < 0.5 and tension >= 0.5, else suppressed",
    "pasqbs: the primitive pole is the one the items were shown with (the profile's pas.<dim>.primitive, from "
    "the PASQ Primitive or the Wechsler, whichever is current); compensation is the profile's current reading",
    "confidence = 0.25 x items answered / items total, per key",
    "a Wechsler take that will be the current one keeps its own modification and formula; pasqc's reading "
    "is then kept in extra only",
]


def _bands(m):
    """M (a Fraction in 0..1) -> modification symbol (proposed bands)."""
    if m < Fraction(1, 4):
        return "u+"
    if m < Fraction(1, 2):
        return "u"
    if m == Fraction(1, 2):
        return "o"
    if m < Fraction(3, 4):
        return "c"
    return "c+"


_ITEMS = None


def items():
    """{block: {item id: {"keyed", "subscale", "profile_key"}}} from the instruments file."""
    global _ITEMS
    if _ITEMS is None:
        with open(ITEMS_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        out = {b: {} for b in BLOCKS}
        for it in raw["items"]:
            if it.get("block") in out:
                out[it["block"]][it["id"]] = {"keyed": it["keyed"], "subscale": it["subscale"],
                                              "profile_key": it["profile_key"]}
        _ITEMS = out
    return _ITEMS


def parse_answers(block, answers):
    """{'pasqc.4': 2} or {'4': 2} (values 1-5, numbers or digit strings) -> {'pasqc.4': 2}; blanks dropped."""
    known = items()[block]
    out = {}
    for k, v in (answers or {}).items():
        if v is None or v == "":
            continue
        iid = str(k) if str(k).startswith(block + ".") else "%s.%s" % (block, k)
        if iid not in known:
            raise ValueError("%s: item %s is not in the block" % (block, k))
        try:
            x = int(str(v).strip()) if not isinstance(v, (int, float)) or isinstance(v, bool) else v
        except ValueError:
            raise ValueError("%s: answer must be %d-%d, got %r" % (iid, SCALE_MIN, SCALE_MAX, v))
        if isinstance(x, bool) or x != int(x) or not SCALE_MIN <= x <= SCALE_MAX:
            raise ValueError("%s: answer must be %d-%d, got %r" % (iid, SCALE_MIN, SCALE_MAX, v))
        out[iid] = int(x)
    return out


def _scored(block, ans, subscale):
    """(scored answers of the subscale, item total), '-' items reversed."""
    vals, total = [], 0
    for iid, it in items()[block].items():
        if it["subscale"] != subscale:
            continue
        total += 1
        if iid in ans:
            x = ans[iid]
            vals.append(SCALE_MIN + SCALE_MAX - x if it["keyed"] == "-" else x)
    return vals, total


def _unit(vals):
    """(mean - 1) / 4 as an exact Fraction."""
    return (Fraction(sum(vals), len(vals)) - SCALE_MIN) / (SCALE_MAX - SCALE_MIN)


def score_pasqc(answers):
    ans = parse_answers("pasqc", answers)
    out = {"modification": {}, "contact_stability": None, "skipped": {}, "answered": len(ans),
           "total": len(items()["pasqc"])}
    for d in DIMS:
        vals, total = _scored("pasqc", ans, d)
        if len(vals) < MIN_ANSWERED["pasqc.dim"]:
            if vals:
                out["skipped"][d] = "%d of %d items answered; %d needed" % (len(vals), total, MIN_ANSWERED["pasqc.dim"])
            continue
        m = _unit(vals)
        out["modification"][d] = {"symbol": _bands(m), "m": round(float(m), 4), "answered": len(vals), "total": total}
    vals, total = _scored("pasqc", ans, "stability")
    if len(vals) >= MIN_ANSWERED["pasqc.stability"]:
        out["contact_stability"] = {"value": round(float(1 - _unit(vals)), 4), "answered": len(vals), "total": total}
    elif vals:
        out["skipped"]["stability"] = "%d of %d items answered; %d needed" % (len(vals), total,
                                                                             MIN_ANSWERED["pasqc.stability"])
    return out


def score_pasqbs(answers, poles, compensation):
    """poles: {dim: pole letter the items were shown with}; compensation: {dim: u+|u|o|c|c+}."""
    ans = parse_answers("pasqbs", answers)
    out = {"state": {}, "skipped": {}, "answered": len(ans), "total": len(items()["pasqbs"])}
    for d in DIMS:
        aw, n_aw = _scored("pasqbs", ans, d + ".awareness")
        te, n_te = _scored("pasqbs", ans, d + ".defended_tension")
        if not aw and not te:
            continue
        pole = str(poles.get(d) or "").rstrip("+")
        if pole not in POLES[d]:
            out["skipped"][d] = "no primitive pole for this dimension (the item wording depends on it)"
            continue
        need = MIN_ANSWERED["pasqbs.subscale"]
        if len(aw) < need or len(te) < need:
            out["skipped"][d] = "awareness and defended tension each need %d answered item" % need
            continue
        a, t = _unit(aw), _unit(te)
        r = {"pole": pole, "awareness": round(float(a), 4), "defended_tension": round(float(t), 4),
             "answered": len(aw) + len(te), "total": n_aw + n_te}
        comp = compensation.get(d)
        r["compensation"] = comp
        if comp is None:
            out["skipped"][d] = "no pas.%s.compensation reading (the state is read only against one)" % d
            out.setdefault("unplaced", {})[d] = r
            continue
        if comp in ("u", "u+"):
            r["state"] = "none"
        elif a < STATE_CUT and t >= STATE_CUT:
            r["state"] = "repressed"
        else:
            r["state"] = "suppressed"
        out["state"][d] = r
    return out


# ---- folding into a modules.pas entry ------------------------------------------------------------
def wanted(inp):
    return any(inp.get(b) is not None for b in BLOCKS) or bool(inp.get("prior"))


def _is_pasqc(meta):
    return isinstance(meta, dict) and meta.get("block") == "pasqc"


def _after(entry, prior):
    """The PAS values the profile will show once `entry` (the new take, or None) is stored: the new
    take's values (or the current take's), plus the current key observations the take does not cover."""
    prior = prior or {}
    pv = dict(prior.get("values") or {})
    if entry is None:
        return pv
    out = dict(entry.get("values") or {})
    for k in (prior.get("key_meta") or {}):
        if k not in out and k in pv:
            out[k] = pv[k]
    return out


def _key_meta(inp, block, answered, total):
    conf = round(CONFIDENCE_BASE * answered / total, 4) if total else 0.0
    return {"observed_at": inp["observed_at"], "confidence": conf, "retake_count": int(inp.get("retake_count", 0)),
            "rater": "self", "source": inp.get("source", "in_app"), "instrument": INSTRUMENT[block],
            "instrument_version": "modules/instruments/borderline_pas.json (draft); scoring proposed",
            "items_answered": answered, "items_total": total, "derived_from": "PASQ", "block": block,
            "scoring_status": "proposed"}


@mclog.traced("pas.supplement", arg=1)
def apply(entry, inp, prior=None):
    """Fold inp['pasqc'] / inp['pasqbs'] into entry (the modules.pas entry that will be the current take)
    or, entry None, build a supplement-only entry. prior: the profile's current modules.pas block.
    Also recomposes pas.formula from what the profile will show when no Wechsler take is current, so a
    PASQ-only profile carries its Contact level."""
    from .observe import _now
    inp = dict(inp)
    inp.setdefault("observed_at", (entry or {}).get("observation", {}).get("observed_at") or _now())
    after = _after(entry, prior)
    wechsler_current = "pas.normal_level" in after
    new, key_meta, sup = {}, {}, {"proposed": PROPOSED}
    counts = [0, 0]

    if inp.get("pasqc") is not None:
        r = score_pasqc((inp["pasqc"] or {}).get("answers"))
        sup["pasqc"] = r
        counts[0] += r["answered"]; counts[1] += r["total"]
        for d, m in r["modification"].items():
            k = "pas.%s.modification" % d
            # the 0-1 level the band is read from: a reading of the pasqc answers, so a key (fifteenth statement)
            new["pas.%s.modification_score" % d] = m.pop("m")
            key_meta["pas.%s.modification_score" % d] = _key_meta(inp, "pasqc", m["answered"], m["total"])
            if wechsler_current:
                r.setdefault("held_back", {})[d] = "a Wechsler take is current and reads modification itself"
                continue
            new[k] = m["symbol"]
            key_meta[k] = _key_meta(inp, "pasqc", m["answered"], m["total"])
        cs = r["contact_stability"]
        if cs:
            new["pas.contact_stability"] = cs["value"]
            key_meta["pas.contact_stability"] = _key_meta(inp, "pasqc", cs["answered"], cs["total"])

    if inp.get("pasqbs") is not None:
        b = inp["pasqbs"] or {}
        poles = {d: after.get("pas.%s.primitive" % d) for d in DIMS}
        poles.update({d: p for d, p in (b.get("primitive_poles") or {}).items() if p})
        comp = {d: after["pas.%s.compensation" % d] for d in DIMS if after.get("pas.%s.compensation" % d)}
        r = score_pasqbs(b.get("answers"), poles, comp)
        r["primitive_poles"] = {d: p for d, p in poles.items() if p}
        sup["pasqbs"] = r
        counts[0] += r["answered"]; counts[1] += r["total"]
        for d, s in r["state"].items():
            k = "pas.%s.compensation_state" % d
            new[k] = s["state"]
            key_meta[k] = _key_meta(inp, "pasqbs", s["answered"], s["total"])
        # awareness and defended tension (0-1) are readings of the pasqbs answers, placed or not (fifteenth statement)
        for d, s in list(r["state"].items()) + list((r.get("unplaced") or {}).items()):
            for f in ("awareness", "defended_tension"):
                new["pas.%s.%s" % (d, f)] = s.pop(f)
                key_meta["pas.%s.%s" % (d, f)] = _key_meta(inp, "pasqbs", s["answered"], s["total"])

    final = dict(after, **new)
    formula = None
    if not wechsler_current:
        syms = {d: {lvl: final.get("pas.%s.%s" % (d, lvl)) for lvl in ("primitive", "compensation", "modification")}
                for d in DIMS}
        if any(syms[d]["modification"] for d in DIMS):
            formula = wechsler.formula(None, syms)
    if not new and (formula is None or formula == after.get("pas.formula")):
        return entry
    if formula is not None and formula != after.get("pas.formula"):
        new["pas.formula"] = formula

    if entry is None:
        conf = round(CONFIDENCE_BASE * counts[0] / counts[1], 4) if counts[1] else 0.0
        obs = {"observed_at": inp["observed_at"], "retake_count": int(inp.get("retake_count", 0)),
               "confidence": conf, "rater": "self", "source": inp.get("source", "in_app"),
               "instrument": "PASQ supplements (pasqbs, pasqc draft)",
               "instrument_version": "modules/instruments/borderline_pas.json (draft); scoring proposed",
               "items_answered": counts[0], "items_total": counts[1], "derived_from": "PASQ",
               "scorer": "modules/pas"}
        if inp.get("observation_id"):
            obs["observation_id"] = inp["observation_id"]
        if "pas.formula" in new:
            key_meta["pas.formula"] = dict(_key_meta(inp, "pasqc", counts[0], counts[1]),
                                           instrument="PAS formula (PASQ readings)")
        entry = {"observation": obs, "values": {}, "extra": {}}
    entry["values"].update(new)
    if key_meta:
        entry.setdefault("key_meta", {}).update(key_meta)
    entry.setdefault("extra", {})["supplement"] = sup
    if "pas.formula" in new:
        entry["extra"].setdefault("proposed", [])
        note = "pas.formula without a Wechsler take: PASQ primitive, compensation and the pasqc modification; '?' unread"
        if note not in entry["extra"]["proposed"]:
            entry["extra"]["proposed"].append(note)
    return entry


def key_observations(entry):
    """[(key, value, key_meta)] for a supplement-only entry stored as key observations (no new take),
    so the module's current take keeps its values."""
    km = entry.get("key_meta") or {}
    return [(k, v, km[k]) for k, v in entry["values"].items() if k in km]
