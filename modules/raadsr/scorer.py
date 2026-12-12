"""Score one RAADS-R administration into a `raadsr` profile observation.

Input is a responses file in the consistency module's format (docs/modules/consistency.md,
section 5), or the result of `python3 -m consistency check` (its `extra.filled_responses`).
Answers the consistency module derives under `ask_once` (including a split response's Part B
`before_16`) are scored like answered items and listed in `extra.derived`.

Output is one module entry of modules/visualizer/schema/profile.schema.json:
`{"observation", "values", "extra"}`. Design: docs/modules/raadsr-scorer.md.
"""
import mclog
import datetime as dt
import json
import os

from consistency import check as ccheck
from consistency import scales as cscales
from consistency.registry import SPLIT_PART_B, Registry, is_split

from . import key, signals

VERSION = "1"
INSTRUMENT = "RAADS-R"
EXAM = "raadsr"
GENDER_OVERLAP = "raadsr_cover_gender-anima_gender_identity"
HERE = os.path.dirname(os.path.abspath(__file__))
CLARITY_MAP = os.path.join(HERE, "..", "visualizer", "maps", "clarity.json")
SCALE = cscales.SCALES["raadsr4"]


def _clarity_tables():
    with open(CLARITY_MAP, encoding="utf-8") as f:
        return json.load(f)["tables"]


def _now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def filled_responses(data, registry=None, derive=True, now=None):
    """Return exam -> item -> record with ask_once answers filled in.

    `data` is a responses object, or a consistency check result (which carries
    extra.filled_responses). With derive=False the responses are read as given."""
    if isinstance(data.get("extra"), dict) and "filled_responses" in data["extra"]:
        return data["extra"]["filled_responses"]
    if not derive:
        answers, _ = ccheck.load_responses(data)
        return ccheck.dump_responses(answers)
    registry = registry or Registry()
    return ccheck.run(registry, data, now)["extra"]["filled_responses"]


def _rec(block, item):
    v = block.get(item)
    if v is None:
        return None
    if isinstance(v, dict) and "answer" in v:
        return v if v["answer"] is not None else None
    return {"answer": v}


def _source(filled, ref):
    """The source of a derived answer: exam, item, its answer and, for a split response, Part B."""
    if not ref:
        return ref
    out = dict(ref)
    r = _rec(filled.get(ref.get("exam"), {}), str(ref.get("item")))
    if r is not None:
        out["answer"] = r["answer"]
        if SPLIT_PART_B["key"] in r:
            out[SPLIT_PART_B["key"]] = r[SPLIT_PART_B["key"]]
    return out


def _gender(filled, registry):
    """Cover-page gender = the gender the subject identifies with: the merged Anima / Animus field
    through the overlap's value_map; a cover answer is used only when that field is absent."""
    vmap = registry.by_id[GENDER_OVERLAP].get("value_map", {})
    r = _rec(filled.get("anima_animus", {}), "gender_identity")
    if r is not None:
        src = r.get("derived_from") if r.get("derived") else None
        frm = "%s.%s" % (src["exam"], src["item"]) if src else "anima_animus.gender_identity"
        return vmap.get(str(r["answer"]).strip().lower()), frm
    r = _rec(filled.get(EXAM, {}), "cover.gender")
    if r is not None:
        a = str(r["answer"]).strip().lower()
        return vmap.get(a, a), "raadsr.cover.gender"
    return None, None


def _age(filled, observed_at):
    """Whole years from jyotish.birth_date to the cover date (else the birth date's answer time,
    else the observation time). A directly answered cover age is used only without a birth date."""
    r = _rec(filled.get("jyotish", {}), "birth_date")
    if r is not None:
        cd = _rec(filled.get(EXAM, {}), "cover.date")
        ref = cd["answer"] if cd and not cd.get("derived") else (r.get("at") or observed_at)
        return ccheck.age_on(r["answer"], ref), "jyotish.birth_date"
    r = _rec(filled.get(EXAM, {}), "cover.age")
    if r is not None and not r.get("derived"):
        return int(r["answer"]), "raadsr.cover.age"
    return None, None


def _pending_part_b(filled, registry):
    """Split-response items that could not be derived because Part B (`before_16`) is missing."""
    out = []
    for o in registry.overlaps:
        if o.get("decision") != "ask_once" or o.get("status") == "dropped" or not is_split(o):
            continue
        for m in o["members"]:
            if m["exam"] != EXAM or _rec(filled.get(EXAM, {}), m["item"]) is not None:
                continue
            for s in o["members"]:
                if s["exam"] == EXAM:
                    continue
                sr = _rec(filled.get(s["exam"], {}), s["item"])
                if sr is not None and SPLIT_PART_B["key"] not in sr:
                    out.append({"item": m["item"], "overlap": o["id"], "source": "%s.%s" % (s["exam"], s["item"])})
    return out


@mclog.traced("raadsr.score")
def score(data, registry=None, derive=True, now=None, retake_count=0, source="in_app"):
    """Score a responses object (or consistency result). Returns the profile module entry."""
    registry = registry or Registry()
    filled = filled_responses(data, registry, derive, now)
    block = filled.get(EXAM, {})

    items, derived, ats = {}, [], []
    for i in range(1, key.ITEM_COUNT + 1):
        r = _rec(block, str(i))
        if r is None:
            continue
        opt = SCALE.key(r["answer"])
        pts = key.item_score(i, opt)
        entry = {"answer": opt, "score": pts, "subscale": key.SUBSCALE_OF[i], "normative": i in key.NORMATIVE,
                 "derived": bool(r.get("derived"))}
        if r.get("derived"):
            src = _source(filled, r.get("derived_from"))
            entry["derived_from"] = src
            entry["overlap"] = r.get("overlap")
            derived.append({"item": str(i), "answer": opt, "score": pts, "derived_from": src,
                            "overlap": r.get("overlap")})
        items[str(i)] = entry
        if r.get("at"):
            ats.append(ccheck.parse_time(r["at"]))

    values, missing = {}, {}
    for sub, its in key.SUBSCALES.items():
        gap = [str(i) for i in its if str(i) not in items]
        if gap:
            missing[sub] = gap
        else:
            values["raadsr." + sub] = sum(items[str(i)]["score"] for i in its)
    if len(items) == key.ITEM_COUNT:
        values["raadsr.total"] = sum(e["score"] for e in items.values())
    values = {k: values[k] for k in key.KEYS if k in values}
    # raadsr.autistic_overlap, which Borderline's coordinate reads, is a key of the take (raadsr.signals;
    # docs/VISION.md, sixteenth statement). The cut flags that were in extra.thresholds are a banding of the
    # scale's own value and are not stored (nineteenth statement).
    values.update(signals.readings(values))

    observed_at = max(ats).isoformat(timespec="seconds") if ats else (now or _now())
    tables = _clarity_tables()
    confidence = round(tables["reliability"][EXAM] * tables["source_factor"].get(source, 1.0), 4)

    gender, gender_from = _gender(filled, registry)
    age, age_from = _age(filled, observed_at)
    cover = {}
    for k, v in block.items():
        if k.startswith("cover."):
            r = _rec(block, k)
            if r is not None:
                cover[k[len("cover."):]] = r["answer"]
    cover.pop("gender", None)
    cover.pop("age", None)
    cover["gender"], cover["gender_from"] = gender, gender_from
    cover["age"], cover["age_from"] = age, age_from

    observation = {
        "instrument": INSTRUMENT, "instrument_version": VERSION, "observed_at": observed_at,
        "confidence": confidence, "retake_count": int(retake_count), "rater": "self", "source": source,
        "items_answered": len(items), "items_total": key.ITEM_COUNT, "items_derived": len(derived),
    }
    extra = {"cover": cover, "items": items, "derived": derived,
             "missing": missing, "pending_part_b": _pending_part_b(filled, registry)}
    return {"observation": observation, "values": values, "extra": extra}


def snapshot(entry, as_of=None, snapshot_id="raadsr-score", subject_id=None):
    """Wrap a module entry in a profile snapshot (profile.schema.json) holding only `raadsr`."""
    snap = {"schema_version": "1", "snapshot_id": snapshot_id,
            "as_of": as_of or entry["observation"]["observed_at"][:10], "modules": {EXAM: entry}}
    if subject_id:
        snap["subject_id"] = subject_id
    return snap
