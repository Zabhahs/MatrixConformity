"""Export a profile snapshot (modules/visualizer/schema/profile.schema.json) from the store.

As of a date: per module, the latest take observed on or before that date is the module's
`observation` and `values`; earlier takes are `history`, oldest first; the latest key observation
of a key (an observer rating) gives that key's value and its `key_meta`; the dated values it overrides
stay in the main observation's `superseded_values` (SUPERSEDED below). A pinned snapshot
(`--snapshot UID`) is rebuilt from exactly the observations it was saved with.

The export is the store side of the descent (docs/audit/architecture-council/resolution.md 2):
the Tiferet relay and the Yesod gather are pure functions over this snapshot and are not built
here. Malkhut namespaces (insights) are never exported as sources.
"""
try:
    import mclog
except ImportError:  # run from outside modules/ (mclog.py lives there)
    import os as _os, sys as _sys
    _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
    import mclog
import json
import re
from datetime import datetime, timezone

from .db import SCHEMA
from .ingest import BABYLONIAN_CONFIDENCE, SUPERSEDED, join_responses, join_windows, save_snapshot
from .registry import Registry

OBS_ORDER = ("observation_id", "instrument", "instrument_version", "observed_at", "confidence", "retake_count",
             "rater", "source", "items_answered", "items_total")
CONFIDENCE_BASIS = "module default, docs/visualizer/clarity-and-scene.md 2.5"
# SUPERSEDED (ingest.py), a field of a block's main observation: the dated values of a key that the merged
# `values` override: the main take's own value when a key observation replaces it ("take", dated by the
# block's observation), and every other key observation of the key ("key"). With them the descent restores
# a key's value at any earlier as-of, and a re-ingest stores them as the observations they came from.


class ExportError(Exception):
    pass


def load_schema(path=SCHEMA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def schema_modules(schema):
    return list(schema["properties"]["modules"]["properties"])


def schema_allows(schema, module, key):
    """True if the schema accepts key under modules.<module>.values; None if the module itself is not in it."""
    mods = schema["properties"]["modules"]["properties"]
    if module not in mods:
        return None
    vals = (mods[module].get("properties") or {}).get("values")
    if vals is None:
        return True
    if key in (vals.get("properties") or {}):
        return True
    if any(re.search(p, key) for p in (vals.get("patternProperties") or {})):
        return True
    return vals.get("additionalProperties", True) is not False


def validate(snapshot, schema=None):
    """List of schema errors (empty when valid). Raises ImportError without jsonschema."""
    import jsonschema
    schema = schema or load_schema()
    v = jsonschema.Draft202012Validator(schema)
    return ["%s: %s" % ("/".join(map(str, e.absolute_path)) or "(root)", e.message)
            for e in sorted(v.iter_errors(snapshot), key=lambda e: list(map(str, e.absolute_path)))]


def _today():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _default_confidence(module, meta, modules):
    if module == "jyotish" and meta.get("birth_time_uncertainty_min") is not None:
        u = float(meta["birth_time_uncertainty_min"])
        return round(1 - 0.6 * min(1.0, u / 120), 4)
    if module == "babylonian" and meta.get("input_level") in BABYLONIAN_CONFIDENCE:
        return BABYLONIAN_CONFIDENCE[meta["input_level"]]
    q = (modules.get(module) or {}).get("default_confidence")
    return q


def build(conn, subject, as_of=None, snapshot=None, strict=True, schema=None, reg=None, pre_ruling_names=False):
    """-> (snapshot dict, report dict, observation ids used)."""
    reg = reg or Registry(conn)
    schema = schema or load_schema()
    srow = conn.execute("SELECT * FROM subject WHERE uid = ?", (subject,)).fetchone() if subject else None
    pinned = None
    if snapshot:
        pinned = conn.execute("SELECT * FROM snapshot WHERE uid = ?", (snapshot,)).fetchone()
        if pinned is None:
            raise ExportError("no snapshot %s" % snapshot)
        srow = conn.execute("SELECT * FROM subject WHERE id = ?", (pinned["subject_id"],)).fetchone()
        as_of = pinned["as_of"]
    if srow is None:
        raise ExportError("no subject %s" % subject)
    as_of = as_of or _today()
    sel = ("SELECT o.*, i.name AS instrument, i.version AS instrument_version FROM observation o "
           "LEFT JOIN instrument i ON i.id = o.instrument_id WHERE ")
    if pinned:
        rows = conn.execute(sel + "o.id IN (SELECT observation_id FROM snapshot_member WHERE snapshot_id = ?) "
                            "AND o.role IN ('take', 'key') ORDER BY o.observed_at, o.id", (pinned["id"],)).fetchall()
    else:
        rows = conn.execute(sel + "o.subject_id = ? AND o.role IN ('take', 'key') AND substr(o.observed_at, 1, 10) <= ? "
                            "ORDER BY o.observed_at, o.id", (srow["id"], as_of)).fetchall()
    malkhut = {m for m, info in reg.modules.items() if info["station"] == "malkhut"}
    rows = [r for r in rows if r["module"] not in malkhut]
    ids = [r["id"] for r in rows]
    values, windows, responses = {}, {}, {}
    if ids:
        q = ",".join("?" * len(ids))
        for v in conn.execute("SELECT * FROM value WHERE observation_id IN (%s) ORDER BY observation_id, axis_id" % q, ids):
            a = reg.by_id[v["axis_id"]]
            values.setdefault(v["observation_id"], {})[a.key] = a.decode(v["num"], v["txt"], v["jsn"])
        for w in conn.execute("SELECT * FROM time_window WHERE observation_id IN (%s)" % q, ids):
            windows.setdefault(w["observation_id"], []).append((w["kind"], w["seq"], w["label"], w["start_date"], w["end_date"]))
        for x in conn.execute("SELECT r.observation_id, i.instrument, i.code, r.num, r.txt FROM response r "
                              "JOIN item i ON i.id = r.item_id WHERE r.observation_id IN (%s)" % q, ids):
            responses.setdefault(x[0], []).append(tuple(x)[1:])
    takes, keyobs = {}, {}
    for r in rows:
        if r["role"] == "take":
            takes.setdefault(r["module"], []).append(r)
        else:
            for k in values.get(r["id"], {}):
                keyobs.setdefault(r["module"], {}).setdefault(k, []).append(r)
    # retake counts when not supplied: earlier takes of the module (all stored takes, not only selected)
    report = {"omitted_modules": {}, "outside_schema": {}, "defaults": []}
    blocks = {}
    for module in sorted(set(takes) | set(keyobs), key=_module_sort(schema)):
        mt = takes.get(module, [])
        kobs = keyobs.get(module, {})
        main = mt[-1] if mt else max((o for lst in kobs.values() for o in lst), key=lambda o: (o["observed_at"], o["id"]))
        block = {"observation": _obs(conn, main, reg, report)}
        vals = dict(values.get(main["id"], {})) if mt else {}
        key_meta, superseded = {}, {}
        for k, lst in kobs.items():
            ko = lst[-1]
            if k in vals and mt and main["observed_at"] > ko["observed_at"]:
                ko = None  # the take is later: its own value stands
            sup = []
            if ko is not None and k in vals and mt:
                sup.append({"role": "take", "value": vals[k]})  # the take's own value, dated by observation
            sup += [{"role": "key", "observation": _obs(conn, o, reg, report, key=k), "value": values[o["id"]][k]}
                    for o in lst if o is not ko and o["id"] != main["id"]]
            if sup:
                superseded[k] = sup
            if ko is None:
                continue
            vals[k] = values[ko["id"]][k]
            if ko["id"] != main["id"]:
                key_meta[k] = _obs(conn, ko, reg, report, key=k)
        if superseded:
            block["observation"][SUPERSEDED] = superseded
        if module == "subject":  # subject.* keys are absent when unknown: a stored null clears the key
            for k in [k for k, v in vals.items() if v is None]:
                del vals[k]
                key_meta.pop(k, None)
        block["values"] = vals
        if key_meta:
            block["key_meta"] = key_meta
        if len(mt) > 1:
            block["history"] = [{"observation": _obs(conn, t, reg, report), "values": values.get(t["id"], {})}
                                for t in mt[:-1]]
        extra = join_windows(json.loads(main["extra"]) if main["extra"] else None, windows.get(main["id"], []))
        extra = join_responses(extra, responses.get(main["id"], []))
        if extra is not None:
            block["extra"] = extra
        blocks[module] = block
    if pre_ruling_names and reg.pre_ruling:
        for block in blocks.values():
            for part in ([block["values"], block.get("key_meta") or {}, block["observation"].get(SUPERSEDED) or {}]
                         + [t["values"] for t in block.get("history") or []]):
                for k in [k for k in part if k in reg.pre_ruling]:
                    part[reg.pre_ruling[k]] = part.pop(k)
    if strict:
        for module in list(blocks):
            block = blocks[module]
            ok = {k: schema_allows(schema, module, k) for k in block["values"]}
            if any(v is None for v in ok.values()) or (not ok and schema_allows(schema, module, module + ".x") is None):
                report["omitted_modules"][module] = sorted(block["values"])
                del blocks[module]
                continue
            out = {k: v for k, v in block["values"].items() if not ok[k]}
            if out:
                report["outside_schema"][module] = sorted(out)
                block["values"] = {k: v for k, v in block["values"].items() if ok[k]}
                block.setdefault("extra", {})["values_outside_schema"] = out
                sup = block["observation"].get(SUPERSEDED)
                if sup:
                    sup = {k: v for k, v in sup.items() if k not in out}
                    if sup:
                        block["observation"][SUPERSEDED] = sup
                    else:
                        del block["observation"][SUPERSEDED]
    meta = json.loads(pinned["meta"]) if pinned and pinned["meta"] else {}
    for module, note in (meta.get("module_notes") or {}).items():
        if module in blocks:
            blocks[module]["note"] = note
    if pinned:
        uid, prev = pinned["uid"], pinned["previous_uid"]
    else:
        uid = "snap-%s-%s" % (srow["uid"], as_of)
        p = conn.execute("SELECT uid FROM snapshot WHERE subject_id = ? AND as_of < ? ORDER BY as_of DESC, id DESC LIMIT 1",
                         (srow["id"], as_of)).fetchone()
        prev = p["uid"] if p else None
    snap = {"schema_version": "1", "snapshot_id": uid, "previous_snapshot_id": prev, "subject_id": srow["uid"],
            "as_of": as_of}
    if "synthetic" in meta:
        snap["synthetic"] = meta["synthetic"]
    elif srow["synthetic"]:
        snap["synthetic"] = True
    if meta.get("note"):
        snap["note"] = meta["note"]
    snap["modules"] = blocks
    return snap, report, ids


def _module_sort(schema):
    order = schema_modules(schema)
    return lambda m: (order.index(m) if m in order else len(order), m)


def _obs(conn, r, reg, report, key=None):
    meta = json.loads(r["meta"]) if r["meta"] else {}
    d = {}
    if not r["uid"].startswith("h-"):
        d["observation_id"] = r["uid"]
    d["instrument"] = r["instrument"]
    d["instrument_version"] = r["instrument_version"] or None
    d["observed_at"] = r["observed_at"]
    conf = r["confidence"]
    if conf is None:
        conf = _default_confidence(r["module"], meta, reg.modules)
        if conf is None:
            conf = 1.0
            meta["confidence_basis"] = "no default defined for this module; 1.0 (proposed)"
        else:
            meta["confidence_basis"] = CONFIDENCE_BASIS
        report["defaults"].append("%s %s: confidence %s" % (r["module"], key or r["uid"], conf))
    d["confidence"] = conf
    rc = r["retake_count"]
    if rc is None:
        if key:
            rc = conn.execute("SELECT count(*) FROM observation o JOIN value v ON v.observation_id = o.id "
                              "JOIN axis a ON a.id = v.axis_id WHERE o.subject_id = ? AND o.role = 'key' AND a.key = ? "
                              "AND (o.observed_at < ? OR (o.observed_at = ? AND o.id < ?))",
                              (r["subject_id"], key, r["observed_at"], r["observed_at"], r["id"])).fetchone()[0]
        else:
            rc = conn.execute("SELECT count(*) FROM observation WHERE subject_id = ? AND module = ? AND role = 'take' "
                              "AND (observed_at < ? OR (observed_at = ? AND id < ?))",
                              (r["subject_id"], r["module"], r["observed_at"], r["observed_at"], r["id"])).fetchone()[0]
    d["retake_count"] = rc
    for c in ("rater", "source", "items_answered", "items_total"):
        d[c] = r[c]
    d = {k: v for k, v in d.items() if v is not None}
    d.update(meta)
    return d


@mclog.traced("profile.export", arg=None)
def export(conn, subject=None, as_of=None, snapshot=None, strict=True, save=False, validate_output=True,
           pre_ruling_names=False):
    """build() plus optional save and schema validation. -> (snapshot, report)."""
    schema = load_schema()
    snap, report, ids = build(conn, subject, as_of, snapshot, strict, schema, pre_ruling_names=pre_ruling_names)
    if validate_output:
        try:
            report["schema_errors"] = validate(snap, schema)
        except ImportError:
            report["schema_errors"] = None
            report["note"] = "jsonschema not installed; output not validated"
    if save and not snapshot:
        meta = {k: snap[k] for k in ("synthetic", "note") if k in snap}
        save_snapshot(conn, snap["snapshot_id"], snap["subject_id"], snap["as_of"], snap["previous_snapshot_id"],
                      meta, ids)
        conn.commit()
    return snap, report
