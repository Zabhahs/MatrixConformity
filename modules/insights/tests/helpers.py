import json
import os

from insights import engine, profile

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
MODULES = os.path.abspath(os.path.join(HERE, "..", ".."))
SAMPLES = os.path.join(MODULES, "visualizer", "samples")

CROSS = os.path.join(FIX, "profile_cross.json")
INTAKE = os.path.join(FIX, "intake_observation.json")
MANIFEST = INTAKE  # the intake.* observation that replaced the export manifest
SAMPLE_FULL = os.path.join(SAMPLES, "sample_full.json")
SAMPLE_JYOTISH = os.path.join(SAMPLES, "sample_jyotish_only.json")

_RULES = None


def rules():
    global _RULES
    if _RULES is None:
        _RULES = engine.load_rules()
    return _RULES


def ctx_for(snap):
    rs, tables, thresholds = rules()
    return engine.Context(snap, tables, thresholds, engine.unlock_map(rs, snap, thresholds))


def with_intake(path, intake=INTAKE):
    """The snapshot at path with the intake.* observation added as its `intake` vessel."""
    data = load_json(path)
    data["modules"]["intake"] = load_json(intake)
    return data


def run(path, asof=None, top=None, manifest=None):
    snap = profile.Snapshot(with_intake(path, manifest), asof) if manifest else profile.load(path, asof)
    rs, tables, thresholds = rules()
    return engine.run(snap, rs, tables, thresholds, top=top)


def fired(result):
    return {a["id"]: a for g in engine.GROUPS for a in result["groups"][g]}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
