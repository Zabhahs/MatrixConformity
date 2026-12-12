"""AACS self form scoring (docs/modules/aacs.md; items in modules/instruments/aacs.json).

Six items, each 0-10: 0 extremely masculine, 5 equally masculine and feminine, 10 extremely
feminine. aacs.continuum = mean of the answered items / 10 (0-1, feminine high), computed when at
least 5 of the 6 are answered.
"""
import json
import os
from datetime import datetime, timezone

import mclog

HERE = os.path.dirname(os.path.abspath(__file__))
FORM_PATH = os.path.join(HERE, "..", "instruments", "aacs.json")
INSTRUMENT = "AACS"
INSTRUMENT_VERSION = "AACS self form, project wording v1 (modules/instruments/aacs.json)"
ITEMS = ("1", "2", "3", "4", "5", "6")
LO, HI = 0, 10
MIN_ITEMS = 5
KEY = "aacs.continuum"
DECIMALS = 4
SOURCE_FACTOR = {"in_app": 1.0, "transcribed": 0.95, "engine": 1.0, "computed": 1.0, "synthetic": 1.0}


class ScoringError(ValueError):
    pass


def load_form(path=FORM_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _answer(v):
    if isinstance(v, dict):
        v = v.get("answer")
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or not LO <= v <= HI:
        raise ScoringError("answer %r is not a whole number from %d to %d" % (v, LO, HI))
    return int(v)


def answers_of(block):
    """item ("1".."6") -> 0..10; unanswered items left out; keys starting with "_" ignored."""
    out = {}
    for k, v in (block or {}).items():
        k = str(k)
        if k.startswith("_"):
            continue
        if k not in ITEMS:
            raise ScoringError("aacs: no item %r" % k)
        try:
            a = _answer(v)
        except ScoringError as e:
            raise ScoringError("aacs.%s: %s" % (k, e))
        if a is not None:
            out[k] = a
    return out


def continuum(answers):
    """mean / 10 with at least MIN_ITEMS answered, else None."""
    if len(answers) < MIN_ITEMS:
        return None
    return round(sum(answers.values()) / float(len(answers)) / HI, DECIMALS)


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@mclog.traced("aacs.score")
def score(responses, previous=None, observed_at=None, source=None, observation_id=None):
    """responses: {"aacs": {"1": 4, ... | {"answer": 4}}} (exam -> item -> answer; exam-level "_at" and
    "_meta" are read). -> the modules.aacs entry (modules/visualizer/schema/profile.schema.json)."""
    if not isinstance(responses, dict) or not isinstance(responses.get("aacs"), dict):
        raise ScoringError('responses need an "aacs" object of item -> answer')
    block = responses["aacs"]
    meta = dict(block.get("_meta") or {})
    answers = answers_of(block)
    history = []
    if previous:
        history = list(previous.get("history") or []) + [
            {"observation": previous["observation"], "values": previous["values"]}]
    src = source or meta.get("source") or "in_app"
    if src not in SOURCE_FACTOR:
        raise ScoringError("source %r is not one of %s" % (src, sorted(SOURCE_FACTOR)))
    observation = {
        "observation_id": observation_id or meta.get("observation_id") or "obs-aacs-%d" % (len(history) + 1),
        "instrument": INSTRUMENT,
        "instrument_version": INSTRUMENT_VERSION,
        "observed_at": observed_at or meta.get("observed_at") or block.get("_at") or meta.get("at") or _now(),
        # the share of the form answered, times the source factor
        "confidence": round(len(answers) / float(len(ITEMS)) * SOURCE_FACTOR[src], DECIMALS),
        "retake_count": meta.get("retake_count", len(history)),
        "rater": "self",
        "source": src,
        "items_answered": len(answers),
        "items_total": len(ITEMS),
        "continuum_range": [0, 1],
        "feminine_high": True,
    }
    values = {}
    c = continuum(answers)
    if c is not None:
        values[KEY] = c
    entry = {"observation": observation, "values": values}
    if history:
        entry["history"] = history
    entry["extra"] = {
        "form": "self",
        "responses": {k: answers[k] for k in ITEMS if k in answers},
        "missing_items": [k for k in ITEMS if k not in answers],
        "scale": "0 extremely masculine, 5 equally masculine and feminine, 10 extremely feminine",
        "continuum_definition": "mean of the answered items / 10, with at least %d of %d answered" % (MIN_ITEMS, len(ITEMS)),
    }
    return entry


def snapshot(entry, snapshot_id=None, as_of=None, subject_id=None):
    """Wrap a modules.aacs entry in a minimal profile snapshot (schema_version 1)."""
    as_of = as_of or entry["observation"]["observed_at"][:10]
    snap = {"schema_version": "1", "snapshot_id": snapshot_id or "aacs-%s" % as_of, "as_of": as_of,
            "modules": {"aacs": entry}}
    if subject_id:
        snap["subject_id"] = subject_id
    return snap
