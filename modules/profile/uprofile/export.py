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
import os
import re
from datetime import datetime, timezone

from .db import SCHEMA
from .ingest import BABYLONIAN_CONFIDENCE, SUPERSEDED, join_responses, join_windows, save_snapshot
from .registry import Registry

CONFIDENCE_BASIS = "module default, docs/visualizer/clarity-and-scene.md 2.5"
# The snapshot format. "2" (docs/design/essence.md section 9): each take, the earlier ones too, carries its
# `answers` ({instrument: {item: answer}}) and its `extra`; a block carries its sphere's `answer_sets` (role
# 'responses' observations). Readers accept "1" and "2".
SCHEMA_VERSION = "2"
SCHEMA_VERSIONS = ("1", "2")
# The observation roles a snapshot shows: takes, key observations and answer sets. Da'at's session records
# (role 'record') are read through records().
SNAPSHOT_ROLES = "('take', 'key', 'responses')"
# SUPERSEDED (ingest.py), a field of a block's main observation: the dated values of a key that the merged
# `values` override: the main take's own value when a key observation replaces it ("take", dated by the
# block's observation), and every other key observation of the key ("key"). With them the descent restores
# a key's value at any earlier as-of, and a re-ingest stores them as the observations they came from.


class ExportError(Exception):
    pass


_SCHEMAS = {}


def load_schema(path=SCHEMA):
    """The profile schema. Read once per change of the file; callers do not change what they are given."""
    st = os.stat(path)
    key = (st.st_mtime_ns, st.st_size)
    got = _SCHEMAS.get(path)
    if got is None or got[0] != key:
        with open(path, encoding="utf-8") as f:
            got = _SCHEMAS[path] = (key, json.load(f))
    return got[1]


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
    """-> (snapshot dict, report dict, observation ids used). as_of: a date, or an instant
    YYYY-MM-DDTHH:MM:SSZ: only what was observed up to then (the snapshot's as_of is its date)."""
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
    until = as_of
    as_of = as_of[:10]
    sel = ("SELECT o.*, i.name AS instrument, i.version AS instrument_version FROM observation o "
           "LEFT JOIN instrument i ON i.id = o.instrument_id WHERE ")
    if pinned:
        rows = conn.execute(sel + "o.id IN (SELECT observation_id FROM snapshot_member WHERE snapshot_id = ?) "
                            "AND o.role IN %s ORDER BY o.observed_at, o.id" % SNAPSHOT_ROLES, (pinned["id"],)).fetchall()
    else:
        when = "o.observed_at" if len(until) > 10 else "substr(o.observed_at, 1, 10)"  # stored as norm_time gives it
        rows = conn.execute(sel + "o.subject_id = ? AND o.role IN %s AND %s <= ? "
                            "ORDER BY o.observed_at, o.id" % (SNAPSHOT_ROLES, when), (srow["id"], until)).fetchall()
    malkhut = {m for m, info in reg.modules.items() if info["station"] == "malkhut"}
    rows = [r for r in rows if r["module"] not in malkhut]
    sets = [r for r in rows if r["role"] == "responses"]
    rows = [r for r in rows if r["role"] != "responses"]
    ids = [r["id"] for r in rows]
    values, windows, responses = {}, {}, {}
    if ids:
        q = ",".join("?" * len(ids))
        for v in conn.execute("SELECT * FROM value WHERE observation_id IN (%s) ORDER BY observation_id, axis_id" % q, ids):
            a = reg.by_id[v["axis_id"]]
            values.setdefault(v["observation_id"], {})[a.key] = a.decode(v["num"], v["txt"], v["jsn"])
        for w in conn.execute("SELECT * FROM time_window WHERE observation_id IN (%s)" % q, ids):
            windows.setdefault(w["observation_id"], []).append((w["kind"], w["seq"], w["label"], w["start_date"], w["end_date"]))
    rids = ids + [r["id"] for r in sets]
    if rids:
        q = ",".join("?" * len(rids))
        for x in conn.execute("SELECT r.observation_id, i.instrument, i.code, r.num, r.txt FROM response r "
                              "JOIN item i ON i.id = r.item_id WHERE r.observation_id IN (%s) "
                              "ORDER BY r.observation_id, i.id" % q, rids):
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
        if len(mt) > 1:  # each earlier take with its own side block and answers (essence.md section 6)
            block["history"] = []
            for t in mt[:-1]:
                h = {"observation": _obs(conn, t, reg, report), "values": values.get(t["id"], {})}
                h_extra = _extra(t, windows, responses)
                if h_extra is not None:
                    h["extra"] = h_extra
                if responses.get(t["id"]):
                    h["answers"] = answers_of(responses[t["id"]])
                block["history"].append(h)
        extra = _extra(main, windows, responses)
        if extra is not None:
            block["extra"] = extra
        if mt and responses.get(main["id"]):
            block["answers"] = answers_of(responses[main["id"]])
        own_sets = [r for r in sets if r["module"] == module]
        if own_sets:  # the sphere's answer sets: answers given without a take of it, an observer's answers
            block["answer_sets"] = [{"observation": _obs(conn, r, reg, report), "answers": answers_of(responses.get(r["id"], []))}
                                    for r in own_sets]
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
    snap = {"schema_version": SCHEMA_VERSION, "snapshot_id": uid, "previous_snapshot_id": prev, "subject_id": srow["uid"],
            "as_of": as_of}
    if "synthetic" in meta:
        snap["synthetic"] = meta["synthetic"]
    elif srow["synthetic"]:
        snap["synthetic"] = True
    if meta.get("note"):
        snap["note"] = meta["note"]
    snap["modules"] = blocks
    return snap, report, ids


def answers_of(rows):
    """Response rows [(instrument, code, num, txt)] as a take's answers {instrument: {code: answer}}, each answer
    read back as join_responses reads it."""
    out = {}
    for inst, code, num, txt in rows:
        out.setdefault(inst, {})[code] = _pointer_or(txt) if txt is not None else (
            int(num) if isinstance(num, float) and num.is_integer() else num)
    return out


def _pointer_or(txt):
    """An answer held by pointer ({"pointer": {"observation_id", "item", ...}}, docs/design/essence.md section
    1.2) is stored as its JSON text; it is read back as the object. Any other text is the answer."""
    if txt.startswith('{"pointer"'):
        try:
            v = json.loads(txt)
        except ValueError:
            return txt
        if isinstance(v, dict) and set(v) == {"pointer"} and isinstance(v["pointer"], dict):
            return v
    return txt


def _extra(row, windows, responses):
    """An observation's side block as stored, with its time windows and its answer maps joined back."""
    extra = join_windows(json.loads(row["extra"]) if row["extra"] else None, windows.get(row["id"], []))
    return join_responses(extra, responses.get(row["id"], []))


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


def records(conn, subject, module, role, as_of=None, reg=None):
    """The subject's observations of one role of a module, oldest first, as stored: [{"observation" (its id,
    the provenance columns that are set, and its own fields), "values", "extra", and "answers" when it has answer
    rows}]. For observations that are neither takes nor key observations (Da'at's session records), which the
    snapshot does not show, and for every take and answer set of a module whether or not it has a block (the
    carry-over of section 5, rule 4, at a finish). as_of: only those observed on or before that date."""
    reg = reg or Registry(conn)
    sql = ("SELECT o.*, i.name AS instrument, i.version AS instrument_version FROM observation o "
           "JOIN subject s ON s.id = o.subject_id LEFT JOIN instrument i ON i.id = o.instrument_id "
           "WHERE s.uid = ? AND o.module = ? AND o.role = ?")
    args = [subject, module, role]
    if as_of:
        sql += " AND substr(o.observed_at, 1, 10) <= ?"
        args.append(str(as_of)[:10])
    out = []
    for r in conn.execute(sql + " ORDER BY o.observed_at, o.id", args).fetchall():
        obs = {"observation_id": r["uid"], "instrument": r["instrument"], "instrument_version": r["instrument_version"] or None}
        for c in ("observed_at", "confidence", "retake_count", "rater", "source", "items_answered", "items_total"):
            obs[c] = r[c]
        obs = {k: v for k, v in obs.items() if v is not None}
        obs.update(json.loads(r["meta"]) if r["meta"] else {})
        vals = {}
        for v in conn.execute("SELECT axis_id, num, txt, jsn FROM value WHERE observation_id = ? ORDER BY axis_id",
                              (r["id"],)):
            a = reg.by_id[v["axis_id"]]
            vals[a.key] = a.decode(v["num"], v["txt"], v["jsn"])
        rec = {"observation": obs, "values": vals, "extra": json.loads(r["extra"]) if r["extra"] else {}}
        rows = conn.execute("SELECT i.instrument, i.code, r.num, r.txt FROM response r JOIN item i ON i.id = r.item_id "
                            "WHERE r.observation_id = ? ORDER BY i.id", (r["id"],)).fetchall()
        if rows:  # its answer rows, as a snapshot gives a take's (answers_of)
            rec["answers"] = answers_of([tuple(x) for x in rows])
        out.append(rec)
    return out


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
