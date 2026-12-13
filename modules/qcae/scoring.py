"""QCAE scoring per docs/modules/qcae.md, plus the proposed `ptarousal` supplement.

Item numbers are EMERGE's (items grouped by subscale, numbered 1-31 in that order), not the
published form's order.
"""
import mclog
from datetime import datetime, timezone

INSTRUMENT = "QCAE"
INSTRUMENT_VERSION = "Reniers et al. 2011; EMERGE item order (docs/modules/qcae.md)"
RESPONSE_VALUES = (1, 2, 3, 4)

# docs/modules/qcae.md, Scoring. Items marked * reversed: 17; 24, 25, 27.
SUBSCALES = {
    "qcae.perspective_taking": tuple(range(1, 11)),
    "qcae.online_simulation": tuple(range(11, 20)),
    "qcae.emotion_contagion": tuple(range(20, 24)),
    "qcae.peripheral_responsivity": tuple(range(24, 28)),
    "qcae.proximal_responsivity": tuple(range(28, 32)),
}
REVERSED = frozenset({17, 24, 25, 27})
SCALES = {
    "qcae.cognitive": ("qcae.perspective_taking", "qcae.online_simulation"),
    "qcae.affective": ("qcae.emotion_contagion", "qcae.peripheral_responsivity",
                       "qcae.proximal_responsivity"),
}
ITEMS = tuple(range(1, 32))

# Range of each summed score (min, max): items x 1 .. items x 4.
def _range(n):
    return (n, 4 * n)


# Items per summed score, from the item lists above: the one place the counts and ranges are defined
# (the insights engine and the resolver's clarity tables read them from here).
ITEM_COUNT = {k: len(v) for k, v in SUBSCALES.items()}
ITEM_COUNT.update({s: sum(ITEM_COUNT[p] for p in parts) for s, parts in SCALES.items()})
ITEM_COUNT["qcae.total"] = len(ITEMS)
RANGES = {k: _range(n) for k, n in ITEM_COUNT.items()}
RANGES["qcae.split"] = (-1.0, 1.0)


def score_range(key):
    """(min, max, items) of a summed score (docs/audit/data-chain/review.md 12)."""
    lo, hi = RANGES[key]
    return (lo, hi, ITEM_COUNT[key])

# Order of the values object (docs/modules/qcae.md, Profile dimensions).
VALUE_KEYS = (
    "qcae.perspective_taking", "qcae.online_simulation", "qcae.cognitive",
    "qcae.emotion_contagion", "qcae.peripheral_responsivity", "qcae.proximal_responsivity",
    "qcae.affective", "qcae.total", "qcae.split",
)
SPLIT_DECIMALS = 4  # proposed: matches modules/visualizer/samples/sample_full.json

# Proposed supplement: modules/instruments/borderline_pas.json block `ptarousal`;
# docs/instruments/borderline-and-pas.md section 5.1. Items keyed "-" are reversed (5 - x).
PTAROUSAL_KEYED = {1: "+", 2: "-", 3: "+", 4: "+", 5: "-", 6: "+"}
PTAROUSAL_KEY = "qcae.perspective_taking_stability"
PT_SPREAD_KEY = "qcae.perspective_taking_spread"  # proposed name

# docs/visualizer/clarity-and-scene.md section 2.5: QCAE default q 0.80 x source factor.
DEFAULT_Q = 0.80
SOURCE_FACTOR = {"in_app": 1.0, "transcribed": 0.95, "engine": 1.0, "computed": 1.0, "synthetic": 1.0}


class ScoringError(ValueError):
    pass


def reverse(x):
    """1 <-> 4, 2 <-> 3 on the 4-point scale."""
    return 5 - x


def _answer(v):
    if isinstance(v, dict):
        v = v.get("answer")
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or int(v) not in RESPONSE_VALUES:
        raise ScoringError(f"answer {v!r} is not one of {RESPONSE_VALUES}")
    return int(v)


def _block_answers(block, valid_items, name):
    """item number -> answer (1-4); unanswered items left out. Keys starting with "_" ignored."""
    out = {}
    for k, v in (block or {}).items():
        if str(k).startswith("_"):
            continue
        try:
            n = int(k)
        except (TypeError, ValueError):
            raise ScoringError(f"{name}: item id {k!r} is not a number")
        if n not in valid_items:
            raise ScoringError(f"{name}: no item {n}")
        try:
            a = _answer(v)
        except ScoringError as e:
            raise ScoringError(f"{name}.{n}: {e}")
        if a is not None:
            out[n] = a
    return out


def scored_item(n, answer):
    return reverse(answer) if n in REVERSED else answer


def split(cognitive, affective):
    """qcae.split: cognitive and affective each as a fraction of its own range, cognitive minus
    affective (sign direction proposed; the resolver reads cognitive minus affective)."""
    clo, chi = RANGES["qcae.cognitive"]
    alo, ahi = RANGES["qcae.affective"]
    return round((cognitive - clo) / (chi - clo) - (affective - alo) / (ahi - alo), SPLIT_DECIMALS)


def score_qcae(answers):
    """answers: item number (1-31) -> 1..4. Returns (values, missing). A subscale is scored only
    when all its items are answered; a scale only when all its subscales are; the total and split
    only when both scales are (proposed: no prorating)."""
    values = {}
    for key, items in SUBSCALES.items():
        if all(n in answers for n in items):
            values[key] = sum(scored_item(n, answers[n]) for n in items)
    for key, parts in SCALES.items():
        if all(p in values for p in parts):
            values[key] = sum(values[p] for p in parts)
    if "qcae.cognitive" in values and "qcae.affective" in values:
        values["qcae.total"] = values["qcae.cognitive"] + values["qcae.affective"]
        values["qcae.split"] = split(values["qcae.cognitive"], values["qcae.affective"])
    missing = [n for n in ITEMS if n not in answers]
    return {k: values[k] for k in VALUE_KEYS if k in values}, missing


def score_ptarousal(answers):
    """Proposed. Instability = (mean of six keyed items - 1) / 3; stability = 1 - instability.
    Scored only when all six items are answered."""
    if not all(n in answers for n in PTAROUSAL_KEYED):
        return None
    keyed = [reverse(a) if PTAROUSAL_KEYED[n] == "-" else a for n, a in sorted(answers.items())]
    instability = (sum(keyed) / len(keyed) - 1) / 3
    return {
        "status": "proposed",
        "basis": "modules/instruments/borderline_pas.json block ptarousal; "
                 "docs/instruments/borderline-and-pas.md section 5.1",
        "instability": round(instability, SPLIT_DECIMALS),
        PTAROUSAL_KEY: round(1 - instability, SPLIT_DECIMALS),
        "items_answered": len(answers),
        "items_total": len(PTAROUSAL_KEYED),
    }


def pt_spread(pt_values):
    """Proposed item-free reading: spread of qcae.perspective_taking across takes,
    (max - min) / (range width), 0-1. None with fewer than two takes."""
    pts = [v for v in pt_values if v is not None]
    if len(pts) < 2:
        return None
    lo, hi = RANGES["qcae.perspective_taking"]
    return round((max(pts) - min(pts)) / (hi - lo), SPLIT_DECIMALS)


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


from . import signals  # noqa: E402  (signals reads RANGES from this module)


@mclog.traced("qcae.score")
def score(responses, previous=None, observed_at=None, source=None, observation_id=None):
    """Score a responses object and return a module entry in the format of
    modules/visualizer/schema/profile.schema.json (modules.qcae).

    responses: {"qcae": {"1": 3, ... | {"answer": 3, ...}}, "ptarousal": {...}} as read by
    modules/consistency (exam -> item -> answer); exam-level "_at" and "_meta" are read.
    previous: an earlier modules.qcae entry from this scorer; it and its history become this
    observation's history (retakes append).
    """
    if not isinstance(responses, dict) or not isinstance(responses.get("qcae"), dict):
        raise ScoringError('responses need a "qcae" object of item -> answer')
    block = responses["qcae"]
    meta = dict(block.get("_meta") or {})
    answers = _block_answers(block, ITEMS, "qcae")
    values, missing = score_qcae(answers)

    history = []
    if previous:
        history = list(previous.get("history") or []) + [
            {"observation": previous["observation"], "values": previous["values"]}]

    src = source or meta.get("source") or "in_app"
    if src not in SOURCE_FACTOR:
        raise ScoringError(f"source {src!r} is not one of {sorted(SOURCE_FACTOR)}")
    observation = {
        "observation_id": observation_id or meta.get("observation_id") or f"obs-qcae-{len(history) + 1}",
        "instrument": INSTRUMENT,
        "instrument_version": INSTRUMENT_VERSION,
        "observed_at": observed_at or meta.get("observed_at") or block.get("_at") or meta.get("at") or _now(),
        "confidence": meta.get("confidence", round(DEFAULT_Q * SOURCE_FACTOR[src], 4)),
        "retake_count": meta.get("retake_count", len(history)),
        "rater": "self",
        "source": src,
        "items_answered": len(answers),
        "items_total": len(ITEMS),
    }

    extra = {
        "item_order": "EMERGE (docs/modules/qcae.md)",
        "responses": {str(n): answers[n] for n in sorted(answers)},
        "missing_items": missing,
        "reversed_items": sorted(REVERSED),
        "split_definition": "frac(cognitive) - frac(affective), each (score - min) / (max - min); "
                            "sign direction proposed (TODO.md: qcae.split sign direction)",
    }
    # Proposed readings are profile keys like the others (docs/VISION.md, fifteenth statement); extra keeps
    # only how they were made.
    proposed = {}
    if isinstance(responses.get("ptarousal"), dict):
        pa = _block_answers(responses["ptarousal"], set(PTAROUSAL_KEYED), "ptarousal")
        extra["ptarousal_responses"] = {str(n): pa[n] for n in sorted(pa)}
        pr = score_ptarousal(pa)
        if pr is not None:
            values[PTAROUSAL_KEY] = pr[PTAROUSAL_KEY]
            proposed["ptarousal"] = {k: pr[k] for k in ("status", "basis", "items_answered", "items_total")}
    # The spread of perspective taking across takes (pt_spread) is made from this module's own earlier values;
    # it is not stored (docs/VISION.md, nineteenth statement): a reader computes it from the history.
    values.update(signals.readings(values))
    if proposed:
        extra["proposed"] = proposed

    entry = {"observation": observation, "values": values}
    if history:
        entry["history"] = history
    entry["extra"] = extra
    return entry


def snapshot(entry, snapshot_id=None, as_of=None, subject_id=None):
    """Wrap a modules.qcae entry in a minimal profile snapshot (schema_version 1)."""
    as_of = as_of or entry["observation"]["observed_at"][:10]
    snap = {"schema_version": "1", "snapshot_id": snapshot_id or f"qcae-{as_of}", "as_of": as_of,
            "modules": {"qcae": entry}}
    if subject_id:
        snap["subject_id"] = subject_id
    return snap
