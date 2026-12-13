"""Scores one administration into the `modules.anima_animus` block of a profile snapshot
(modules/visualizer/schema/profile.schema.json)."""
import mclog
import datetime as dt

from . import routing, scoring
from .config import Config
from .scoring import FIGURES, MODES, OBS, TMF

NS = "anima_animus."
OTHER_MODULES = ("aacs",)  # exams scored by another module (modules/aacs), skipped in the exam form
INSTRUMENT = "anima_animus (TMF self, TMF observer form, Jungian stage bank, Jungian type modes)"
ROUND = 6
EXAM = "anima_animus"      # the exam that asks the routing answers, the self form and the observer form
TYPE_EXAM = "type_modes"   # the exam that asks the type-mode items


def _given(v):
    return v not in (None, "", "skip")


def answers_as_given(data, bank):
    """{exam: {item: answer}} of the input document's routing answers and self-form answers, as given (no
    answer rows for unanswered items); filed as modules/profile/uprofile/registry/items.json files them."""
    types = {i for ids in bank.mode.values() for i in ids}
    out = {}
    for k, v in (data.get("inputs") or {}).items():
        if k in routing.INPUTS and _given(v):
            out.setdefault(EXAM, {})[k] = v
    for k, v in (data.get("responses") or {}).items():
        if _given(v) and not str(k).startswith("_"):
            out.setdefault(TYPE_EXAM if k in types else EXAM, {})[k] = v
    return out


def _r(x):
    return None if x is None else round(x, ROUND)


def _now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _previous_block(prev):
    if prev is None:
        return None
    if "modules" in prev:
        return prev["modules"].get("anima_animus")
    return prev


def _answer(v):
    return v.get("answer") if isinstance(v, dict) else v


def from_exam_form(raw):
    """The responses format of modules/consistency (exam -> item -> answer) to this module's
    input document. Exams: `anima_animus` (routing inputs), any exam whose items are Jungian
    item ids (self form: tmf_1..6, the stage and type items), and observer exams whose items are
    aa_pol_obs_1..6 (one per exam). The AACS is its own module (modules/aacs).
    Exam-level `_at` / `_meta.at` give the timestamps."""
    doc = {"inputs": {}, "responses": {}, "observers": []}
    for exam, block in raw.items():
        if exam.startswith("_") or not isinstance(block, dict) or exam in OTHER_MODULES:
            continue
        meta = block.get("_meta", {})
        at = block.get("_at") or meta.get("at") or meta.get("observed_at")
        items = {k: _answer(v) for k, v in block.items() if not k.startswith("_")}
        if exam == "anima_animus":
            doc["inputs"].update(items)
            doc.setdefault("observed_at", at)
        elif items and all(k.startswith("aa_pol_obs_") for k in items):
            doc["observers"].append({"observer_id": meta.get("observer_id", exam), "observed_at": at,
                                     "answers": items})
        else:
            for k, v in items.items():
                doc["responses"][k] = v
            if at and not doc.get("observed_at"):
                doc["observed_at"] = at
        for k in ("source", "retake_count", "observation_id", "subject_id"):
            if k in meta:
                doc[k] = meta[k]
    if not doc.get("observed_at"):
        doc.pop("observed_at", None)
    return doc


def as_document(raw):
    """The input document; a file in the exam form is converted, its top-level scalars kept."""
    if any(k in raw for k in ("inputs", "responses", "observers")):
        return raw
    doc = from_exam_form(raw)
    doc.update({k: v for k, v in raw.items() if not isinstance(v, dict)})
    return doc


@mclog.traced("anima_animus.score")
def score(data, cfg=None, bank=None, previous=None):
    """data: the input document (docs/modules/anima-animus-scorer.md, section 3).
    previous: an earlier output block or profile snapshot, carried into `history`."""
    cfg = cfg or Config()
    bank = bank or scoring.ItemBank()
    data = as_document(data)
    inp = routing.normalise_inputs(data.get("inputs"))
    pts = cfg["polarity_points"]

    self_allowed = set(bank.self_items())
    ans = scoring.clean_answers(data.get("responses"), bank, self_allowed, pts)
    observers = []
    for i, o in enumerate(data.get("observers") or []):
        observers.append({
            "id": o.get("observer_id") or o.get("id") or "observer_%d" % (i + 1),
            "observed_at": o.get("observed_at"),
            "answers": scoring.clean_answers(o.get("answers"), bank, set(OBS), pts),
        })

    v, pol = values_of(inp, ans, observers, cfg, bank, data.get("integration_anchors"))

    observed_at = data.get("observed_at") or _now()
    source = data.get("source", "in_app")
    self_ids = [i for i in self_allowed if bank.items[i]["profile_key"] != NS + "polarity.observer"]
    answered = sum(1 for i in self_ids if i in ans)
    prev = _previous_block(previous)
    history = []
    if prev:
        history = list(prev.get("history") or []) + [
            {"observation": prev["observation"], "values": prev["values"]}]
    obs = {
        "observation_id": data.get("observation_id") or "aa-" + observed_at,
        "instrument": INSTRUMENT,
        "instrument_version": str(bank.version),
        "observed_at": observed_at,
        # Proposed: the share of the self form answered.
        "confidence": _r(answered / float(len(self_ids))),
        "retake_count": int(data.get("retake_count", len(history))),
        "rater": "self",
        "source": source,
        "items_answered": answered,
        "items_total": len(self_ids),
        "polarity_range": [0, 1],
        "polarity_feminine_high": bool(cfg["polarity_feminine_high"]),
        "type_range": [0, 1],
    }
    from . import readings  # the version of the reading functions this take is scored under (TC3-18)
    obs["readings_version"] = readings.VERSION
    block = {"observation": obs, "values": v}
    if pol["observer"] is not None:
        stamps = [o["observed_at"] for o in observers if o["observed_at"]]
        n_obs = [o for o in observers if len([i for i in OBS if i in o["answers"]]) >= cfg["polarity_min_items"]]
        block["key_meta"] = {
            NS + "polarity.observer": {
                "observed_at": max(stamps) if stamps else observed_at,
                "confidence": _r(sum(len([i for i in OBS if i in o["answers"]]) for o in n_obs)
                                 / float(len(OBS) * len(n_obs))),
                "retake_count": 0,
                "rater": "observer",
                "source": source,
                "instrument": "TMF observer form (aa_pol_obs_1..6)",
                "items_answered": sum(len(o["answers"]) for o in n_obs),
                "items_total": len(OBS) * len(n_obs),
            }
        }
    if history:
        block["history"] = history
    # The answers as given, the take's own essence (docs/design/essence.md section 1.3): the routing answers and
    # the self form under the exam that asks them, and each observer's six on an answer set whose rater is the
    # observer (TC3-22). The store files them as answer rows; the readings are worked out from them.
    answers = answers_as_given(data, bank)
    if answers:
        block["answers"] = answers
    sets = []
    for o in data.get("observers") or []:
        given = {k: v for k, v in (o.get("answers") or {}).items() if _given(v)}
        if not given:
            continue
        n = len([i for i in OBS if i in given])
        sobs = {"observed_at": o.get("observed_at") or observed_at, "confidence": _r(n / float(len(OBS))),
                "retake_count": 0, "rater": "observer", "source": source,
                "instrument": "TMF observer form (aa_pol_obs_1..6)", "items_answered": n, "items_total": len(OBS)}
        if o.get("observer_id") or o.get("id"):
            sobs["observer_id"] = o.get("observer_id") or o.get("id")
        sets.append({"observation": sobs, "answers": {EXAM: given}})
    if sets:
        block["answer_sets"] = sets
    # Provenance only: the item bank's status, the routing rules' order and notes, how many observers rated,
    # and the configuration. Every direct reading is a key; the integration value, the routing summaries and
    # the type ties are made from other Anima / Animus values and are not stored (nineteenth statement).
    rt = pol["_routing"]
    block["extra"] = {
        "item_status": "draft (docs/instruments/jungian.md section 5)",
        "routing": {
            "step_order": rt["order"],
            "step_notes": {str(k): n for k, n in rt["step_notes"].items()},
        },
        "polarity": {"observers": len(observers)},
        "config": cfg.report(),
    }
    return block


def values_of(inp, ans, observers, cfg, bank, anchors=None):
    """The take's keys from the routing inputs, the self-form answers and each observer's answers (the one
    computation; anima_animus.readings calls it). -> (values, polarity result with the routing under
    "_routing")."""
    pol = scoring.polarity(ans, observers, cfg)
    rt = routing.route(inp, cfg, polarity=pol)
    stages = {f: scoring.stage_spread(ans, bank, f) for f in FIGURES}
    types = scoring.type_modes(ans, bank)
    integ = scoring.integration(rt, stages, pol, anchors, cfg)

    v = {}
    for k in routing.INPUTS:
        v[NS + "input." + k] = inp[k]
    for k in range(1, 7):
        v[NS + "figure.step.%d" % k] = rt["steps"][k]
    v[NS + "figure.operative"] = rt["operative"]
    v[NS + "figure.basis"] = rt["basis"]
    v[NS + "figure.divergent"] = rt["divergent"]
    v[NS + "figure.divergent_steps"] = rt["divergent_steps"]
    for f in FIGURES:
        sp = stages[f]["spread"]
        if sp:
            for k in range(1, 5):
                v[NS + "%s.stage.%d" % (f, k)] = _r(sp[k])
        if stages[f]["face"]:
            v[NS + f + ".face"] = stages[f]["face"]
    for k in ("self", "observer", "gap"):
        if pol[k] is not None:
            v[NS + "polarity." + k] = _r(pol[k])
    for m in MODES:
        if m in types["scores"]:
            v[NS + "type." + m] = _r(types["scores"][m])
    if types["ranks"]:
        for rank, modes in types["ranks"].items():
            if modes:
                v[NS + "type." + rank] = modes[0]
    v.update(reading_keys(rt, stages, pol, types, integ))
    return v, dict(pol, _routing=rt)


# (min, max, items) of the readings defined here, as the insights engine reads ranges: raw stage means on the
# 1-5 items, face scores -4..4.
RANGES = {NS + "%s.stage_mean.%d" % (f, k): (1.0, 5.0, None) for f in FIGURES for k in range(1, 5)}
RANGES.update({NS + f + ".face_score": (-4.0, 4.0, None) for f in FIGURES})


def reading_keys(rt, stages, pol, types, integ):
    """The direct readings of the answers that were kept in extra until they became keys (docs/VISION.md,
    fifteenth statement): each stage's raw mean, each figure's face score, each observer's polarity. Values
    made inside the module from other values (the routing summaries, type ties, the integration value and its
    components) are not stored (nineteenth statement)."""
    v = {}
    for f in FIGURES:
        for k, x in (stages[f]["raw_means"] or {}).items():
            if x is not None:
                v[NS + "%s.stage_mean.%s" % (f, k)] = _r(x)
        if stages[f]["face_score"] is not None:
            v[NS + f + ".face_score"] = _r(stages[f]["face_score"])
    if pol.get("observer_scores"):
        v[NS + "polarity.observer_scores"] = [_r(x) for x in pol["observer_scores"]]
    return v


def snapshot(block, data):
    """Wrap a module block in a profile snapshot."""
    stamps = [block["observation"]["observed_at"]] + [
        m["observed_at"] for m in block.get("key_meta", {}).values()]
    as_of = max(t[:10] for t in stamps)
    return {
        "schema_version": "1",
        "snapshot_id": "aa-" + block["observation"]["observed_at"],
        "subject_id": data.get("subject_id", "unknown"),
        "as_of": as_of,
        "synthetic": bool(data.get("synthetic", block["observation"]["source"] == "synthetic")),
        "modules": {"anima_animus": block},
    }
