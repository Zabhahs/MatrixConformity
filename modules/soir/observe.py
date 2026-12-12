"""Build the `modules.soir` block of a profile snapshot
(modules/visualizer/schema/profile.schema.json): observation, values, extra."""
import mclog
import json
import os
from datetime import datetime, timezone

from . import config, scoring

SCHEMA_PATH = os.path.join(config.REPO_ROOT, "modules", "visualizer", "schema", "profile.schema.json")

# docs/visualizer/clarity-and-scene.md section 2.5: SOI-R q = .83 (global alpha, both forms in
# docs/modules/soi-r.md) times the source factor.
RELIABILITY = 0.83
SOURCE_FACTOR = {"in_app": 1.0, "transcribed": 0.95, "engine": 1.0, "computed": 1.0, "synthetic": 1.0}

PROFILE_KEYS = ("soir.behavior", "soir.attitude", "soir.desire", "soir.global", "soir.desire_behavior_gap")


def schema_value_keys(path=SCHEMA_PATH):
    """The soir.* keys the profile schema admits under modules.soir.values (None if unreadable)."""
    try:
        with open(path, encoding="utf-8") as fh:
            schema = json.load(fh)
        props = schema["properties"]["modules"]["properties"]["soir"]["properties"]["values"]
    except (OSError, ValueError, KeyError):
        return None
    if props.get("additionalProperties", True) is not False:
        return None  # open: any key is admitted
    return set(props.get("properties", {}))


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@mclog.traced("soir.score")
def build(inp, aggregation=None, form=None, rulings_path=config.RULINGS_PATH, schema_path=SCHEMA_PATH):
    """Score one input document (format: docs/modules/soir-scorer.md) into a module block."""
    if not isinstance(inp, dict) or not isinstance(inp.get("responses"), dict):
        raise scoring.ScoringError('input must be an object with a "responses" object')
    in_form, in_agg = inp.get("form"), inp.get("aggregation")
    if form and in_form and form != in_form:
        raise scoring.ScoringError("form %r was requested but the input was administered as %r" % (form, in_form))
    if aggregation and in_agg and aggregation != in_agg:
        raise scoring.ScoringError("aggregation %r was requested but the input asks for %r" % (aggregation, in_agg))
    cfg = config.resolve(aggregation or in_agg, form or in_form, rulings_path)
    res = scoring.score(inp["responses"], cfg["aggregation"], cfg["form"], inp.get("behavior_format", "coded"))

    source = inp.get("source", "in_app")
    obs = {
        "instrument": "SOI-R",
        "instrument_version": "SOI-R %s (Penke & Asendorpf 2008)" % cfg["form"],
        "observed_at": inp.get("observed_at") or _now(),
        "confidence": round(RELIABILITY * SOURCE_FACTOR.get(source, 1.0), 4),
        "retake_count": int(inp.get("retake_count", 0)),
        "rater": "self",
        "source": source,
        "items_answered": len(scoring.FACETS["soir.global"]) - len(res["missing"]),
        "items_total": len(scoring.FACETS["soir.global"]),
        "aggregation": cfg["aggregation"],
        "form": cfg["form"],
        "scoring": {
            "aggregation_basis": cfg["aggregation_basis"],
            "form_basis": cfg["form_basis"],
            "status": cfg["status"],
            "council_file": cfg["council_file"],
            "proposed_basis": config.PROPOSED_BASIS if cfg["status"] == "proposed" else None,
        },
    }
    if inp.get("observation_id"):
        obs["observation_id"] = str(inp["observation_id"])

    admitted = schema_value_keys(schema_path)
    values, held = {}, {}
    for k in PROFILE_KEYS:
        if k not in res["values"]:
            continue
        if admitted is None or k in admitted:
            values[k] = res["values"][k]
        else:
            held[k] = res["values"][k]

    extra = {
        "item_codes": res["codes"],
        "missing_items": res["missing"],
        "ranges": {k: scoring.facet_range(k, cfg["aggregation"], cfg["form"]) for k in scoring.FACETS},
    }
    extra["ranges"]["soir.desire_behavior_gap"] = scoring.gap_range(cfg["aggregation"], cfg["form"])
    if res["readings"]:
        extra["desire_behavior_gap"] = res["readings"]
    # The norm position (docs/modules/soi-r.md, Norms): the row used and z per scale, from the profile
    # values the caller passes in inp["profile_values"] (subject.* keys); stored here, not as profile keys.
    # This is the one computation of it: the gather carries extra.norm with the SOI-R measure and the
    # insights read it from there (docs/audit/data-chain/review.md 6). A refusal (for example a birth
    # date after the take) is kept as extra.norm_refused, so the outputs can say why there is none.
    pv = inp.get("profile_values")
    if isinstance(pv, dict):
        from . import norms
        try:
            nr = norms.reading(res["values"], cfg["aggregation"], cfg["form"], pv, obs["observed_at"])
        except (norms.NormError, ValueError) as e:
            nr = None
            extra["norm_refused"] = str(e)
        if nr:
            extra["norm"] = nr
    if held:
        extra["held_values"] = held
        extra["held_values_reason"] = ("The profile schema does not yet admit these keys under "
                                       "modules.soir.values; they move there once it does.")
    return {"observation": obs, "values": values, "extra": extra}


def snapshot(block, as_of=None, snapshot_id="soir-score", subject_id=None):
    """Wrap a module block in a minimal profile snapshot."""
    as_of = as_of or block["observation"]["observed_at"][:10]
    snap = {"schema_version": "1", "snapshot_id": snapshot_id, "as_of": as_of, "modules": {"soir": block}}
    if subject_id:
        snap["subject_id"] = subject_id
    return snap
