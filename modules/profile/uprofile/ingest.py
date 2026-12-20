"""Ingest into the Universal Profile store.

Accepted documents (detected, or named with kind=):

- observation  scorer output {"observation", "values", ["key_meta", "history", "extra", "responses"]},
               which is also the shape of `python3 -m consistency check` output and of one module
               block of a profile snapshot;
- snapshot     a profile snapshot (modules/visualizer/schema/profile.schema.json); recorded as a
               pinned snapshot when it carries snapshot_id;
- jyotish      modules/jyotish/jyotish.py --out JSON (the engine's full result with its "profile" key);
- babylonian   `python -m babylonian chart ... --out` JSON (tradition "babylonian"; implementation_plan.md 4.2);
- journal      `python3 -m intake stats --journal` JSON ({"namespace": "journal", "profiles": [...]});
- intake       chat intake export manifest.json (docs/modules/intake.md 3.5);
- responses    item answers in the consistency format: exam -> item -> answer | {"answer", "at", ...}.
- a JSON list of any of these.
"""
try:
    import mclog
except ImportError:  # run from outside modules/ (mclog.py lives there)
    import os as _os, sys as _sys
    _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
    import mclog
import hashlib
import json
from datetime import date, datetime, timezone

from .adapter import begin_write
from .db import now_iso
from .registry import RegistryError, item_modules

# A main observation's record of the dated values its block's merged `values` override (export.py writes
# it): {key: [{"role": "take", "value"} | {"role": "key", "observation", "value"}]}.
SUPERSEDED = "superseded_values"

OBS_COLUMNS = ("observation_id", "instrument", "instrument_version", "observed_at", "confidence", "retake_count",
               "rater", "source", "items_answered", "items_total")

# Dated lists in the Jyotish engine's output: list key -> (window kind, label field)
WINDOW_LISTS = {
    "mahadashas": ("mahadasha", "lord"),
    "antardashas_in_current_md": ("antardasha", "lord"),
    "pratyantardashas_in_current_ad": ("pratyantardasha", "lord"),
    "saturn_transits": ("saturn_transit", "phase"),
    "sade_sati_cycles": ("sade_sati_cycle", None),
}
# The Babylonian engine (implementation_plan.md 4.2-4.3): confidence by input level when the engine gives none
# (D3, ruled by the Babylonian council: docs/audit/babylonian-council/resolution.md 2.4).
BABYLONIAN_CONFIDENCE = {"date": 0.40, "date_place": 0.45, "full": 0.55}
BABYLONIAN_ITEMS = {"date": 1, "date_place": 2, "full": 3}
# Item answers that scorers put in extra as flat {item: answer} maps: module -> extra fields.
# The first field's items are filed under the instrument, the others under "<instrument>:<field>".
RESPONSE_MAPS = {"qcae": ("responses", "ptarousal_responses"), "soir": ("item_codes",), "aacs": ("responses",)}
RESPONSES_MARK = "$responses"
# A chart take's pointer to the subject.birth observation its engine ran on (an observation field; the take's
# readings that need the birth latitude read it through this pointer, docs/design/essence.md section 1.4, C3).
BIRTH_POINTER = "birth_observation"



class IngestError(Exception):
    pass


def norm_time(s):
    """ISO date or date-time -> YYYY-MM-DDTHH:MM:SSZ (UTC; a time without zone is read as UTC)."""
    if s is None:
        return None
    if isinstance(s, datetime):
        dt = s
    elif isinstance(s, date):
        dt = datetime(s.year, s.month, s.day)
    else:
        t = str(s).strip()
        if len(t) == 10:
            t += "T00:00:00"
        dt = datetime.fromisoformat(t.replace("Z", "+00:00").replace(" ", "T", 1))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canon(o):
    return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def _ins_id(conn, sql_sel, sql_ins, args):
    r = conn.execute(sql_sel, args).fetchone()
    if r:
        return r[0]
    return conn.execute(sql_ins, args).lastrowid


def ensure_subject(conn, uid, synthetic=None):
    r = conn.execute("SELECT id, synthetic FROM subject WHERE uid = ?", (uid,)).fetchone()
    if r:
        if synthetic and not r["synthetic"]:
            conn.execute("UPDATE subject SET synthetic = 1 WHERE id = ?", (r["id"],))
        return r["id"]
    return conn.execute("INSERT INTO subject (uid, synthetic, created_at) VALUES (?, ?, ?)",
                        (uid, 1 if synthetic else 0, now_iso())).lastrowid


def ensure_instrument(conn, name, version):
    if not name:
        return None
    return _ins_id(conn, "SELECT id FROM instrument WHERE name = ? AND version = ?",
                   "INSERT INTO instrument (name, version) VALUES (?, ?)", (name, version or ""))


def ensure_item(conn, instrument, code):
    r = conn.execute("SELECT id FROM item WHERE instrument = ? AND code = ?", (instrument, str(code))).fetchone()
    if r:
        return r[0]
    return conn.execute("INSERT INTO item (instrument, code, module) VALUES (?, ?, ?)",
                        (instrument, str(code), item_modules().get(instrument))).lastrowid


def split_windows(extra):
    """Move the dated lists out of an engine's extra block into window rows. A list whose rows do not
    have exactly the expected fields stays in extra, so nothing is lost."""
    if not extra:
        return extra, []
    rest, rows = {}, []
    for k, v in extra.items():
        spec = WINDOW_LISTS.get(k)
        want = None
        if spec and isinstance(v, list) and v:
            want = {"start", "end"} | ({spec[1]} if spec[1] else set())
        if want and all(isinstance(r, dict) and set(r) == want for r in v):
            for i, r in enumerate(v):
                rows.append((spec[0], i, r.get(spec[1]) if spec[1] else None, r["start"], r["end"]))
            rest[k] = None  # placeholder keeps the key's position; filled again on export
        else:
            rest[k] = v
    return rest, rows


def split_responses(module, instrument, extra):
    """Move flat item-answer maps out of a scorer's extra into response rows. Returns
    (extra with a {"$responses": item instrument} placeholder per moved field, [(item instrument, code, answer)])."""
    fields = RESPONSE_MAPS.get(module)
    if not fields or not isinstance(extra, dict):
        return extra, []
    extra, rows = dict(extra), []
    for i, f in enumerate(fields):
        v = extra.get(f)
        if isinstance(v, dict) and v and all(x is None or (isinstance(x, (int, float, str)) and not isinstance(x, bool))
                                             for x in v.values()):
            inst = instrument if i == 0 else "%s:%s" % (instrument, f)
            rows += [(inst, str(code), a) for code, a in v.items()]
            extra[f] = {RESPONSES_MARK: inst}
    return extra, rows


def join_responses(extra, rows):
    """Inverse of split_responses: rows (item instrument, code, num, txt) back into the placeholders."""
    if not isinstance(extra, dict):
        return extra
    for f, v in list(extra.items()):
        if isinstance(v, dict) and set(v) == {RESPONSES_MARK}:
            extra[f] = {code: (txt if txt is not None else (int(num) if isinstance(num, float) and num.is_integer() else num))
                        for inst, code, num, txt in rows if inst == v[RESPONSES_MARK]}
    return extra


def join_windows(extra, rows):
    """Inverse of split_windows: rows (kind, seq, label, start, end) back into the lists."""
    if extra is None and not rows:
        return None
    extra = dict(extra or {})
    by_kind = {}
    for kind, seq, label, start, end in sorted(rows, key=lambda r: (r[0], r[1])):
        by_kind.setdefault(kind, []).append((label, start, end))
    for k, (kind, field) in WINDOW_LISTS.items():
        if kind in by_kind:
            extra[k] = [dict(([(field, lb)] if field else []) + [("start", s), ("end", e)]) for lb, s, e in by_kind[kind]]
    return extra


class Ingestor:
    def __init__(self, conn, reg, origin=None):
        self.conn, self.reg, self.origin = conn, reg, origin
        self.log = []          # (status, uid, module, role)
        self.observation_ids = []

    # ---- core -------------------------------------------------------------------------------
    def store(self, subject_uid, module, obs, values, role="take", extra=None, responses=None, synthetic=None,
              answers=None, earlier=False):
        """Store one observation with its values (and optional responses). answers: {instrument: {item: answer}}
        (a snapshot's `answers`, schema_version 2): stored as response rows under their own instrument, except
        those the side block's answer maps or `responses` already give. earlier: the take is a `history` entry,
        which an export of format 1 gave with its values only. Returns the observation id."""
        if module not in self.reg.modules:
            raise IngestError("unknown module %r" % module)
        obs = dict(obs or {})
        if not obs.get("observed_at"):
            raise IngestError("%s observation without observed_at" % module)
        canon_values = {}
        for k, v in (values or {}).items():
            ck = self.reg.canonical(k)
            if ck.split(".", 1)[0] != module:
                raise IngestError("key %s is not in module %s's namespace (a module writes only its own)" % (k, module))
            canon_values[ck] = v
        extra_rest, windows = split_windows(extra) if module == "jyotish" else (extra, [])
        instrument = obs.get("instrument") or module
        extra_rest, extra_resp = split_responses(module, instrument, extra_rest)
        resp_rows = list(_responses(responses))
        given = {(inst, code) for inst, code, _ in extra_resp} | {(instrument, r[0]) for r in resp_rows}
        ans_rows = [(inst, str(code)) + _num_txt(a) for inst, rows in sorted((answers or {}).items())
                    if isinstance(rows, dict) for code, a in rows.items() if (inst, str(code)) not in given]
        subject_id = ensure_subject(self.conn, subject_uid, synthetic)
        # answers the side block does not already give are part of the content (none: the hash is as before)
        h = hashlib.sha256(_canon([subject_uid, module, role, obs, canon_values, extra, resp_rows]
                                  + ([ans_rows] if ans_rows else [])).encode()).hexdigest()
        uid = obs.get("observation_id") or "h-" + h[:20]
        meta = {k: v for k, v in obs.items() if k not in OBS_COLUMNS}
        inst = ensure_instrument(self.conn, obs.get("instrument"), obs.get("instrument_version"))
        row = (subject_id, module, role, inst, norm_time(obs["observed_at"]), obs.get("confidence"),
               obs.get("retake_count"), obs.get("rater"), obs.get("source"), obs.get("items_answered"),
               obs.get("items_total"), _canon_or_none(meta), _json_or_none(extra_rest), self.origin, h)
        old = self.conn.execute("SELECT id, content_hash FROM observation WHERE subject_id = ? AND uid = ?",
                                (subject_id, uid)).fetchone()
        if old and (old["content_hash"] == h or (earlier and old["content_hash"] == hashlib.sha256(
                _canon([subject_uid, module, role, obs, canon_values, None, []]).encode()).hexdigest())):
            # An earlier take first read from an export of format 1 was stored from its values alone. The same
            # take read again from a later export, now with its side block and answers, is the same observation:
            # the stored row is kept as it is (nothing stored is rewritten).
            self.log.append(("unchanged", uid, module, role))
            self.observation_ids.append(old["id"])
            return old["id"]
        if old:
            raise IngestError("observation %s of subject %s is already stored with other content; the store is "
                              "append-only, so a correction or retake needs a new observation_id" % (uid, subject_uid))
        oid = self.conn.execute("INSERT INTO observation (subject_id, module, role, instrument_id, observed_at, confidence, "
                                "retake_count, rater, source, items_answered, items_total, meta, extra, origin, "
                                "content_hash, ingested_at, uid) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                row + (now_iso(), uid)).lastrowid
        self.log.append(("added", uid, module, role))
        vrows = []
        for k, v in canon_values.items():
            a = self.reg.get(k, v)
            vrows.append((oid, a.id) + a.encode(v))
        self.conn.executemany("INSERT INTO value (observation_id, axis_id, num, txt, jsn) VALUES (?, ?, ?, ?, ?)", vrows)
        self.conn.executemany("INSERT INTO time_window (observation_id, kind, seq, label, start_date, end_date) "
                              "VALUES (?, ?, ?, ?, ?, ?)", [(oid,) + w for w in windows])
        rrows = [(oid, ensure_item(self.conn, instrument, code), num, txt, at) for code, num, txt, at in resp_rows]
        rrows += [(oid, ensure_item(self.conn, inst, code)) + _num_txt(a) + (None,) for inst, code, a in extra_resp]
        rrows += [(oid, ensure_item(self.conn, inst, code), num, txt, None) for inst, code, num, txt in ans_rows]
        self.conn.executemany("INSERT INTO response (observation_id, item_id, num, txt, answered_at) VALUES (?, ?, ?, ?, ?)",
                              rrows)
        self.observation_ids.append(oid)
        return oid

    # ---- documents --------------------------------------------------------------------------
    def module_block(self, subject_uid, module, block, default_time=None, synthetic=None):
        """One module block: history takes, the latest take, then key_meta keys as key observations."""
        ids = []
        if "observation" not in block and "values" not in block:  # open module carrying keys directly
            block = {"values": {k: v for k, v in block.items() if "." in k}}
        for take in block.get("history") or []:  # each earlier take with its own side block and answers
            ids.append(self.store(subject_uid, module, _with_time(take.get("observation"), default_time),
                                  take.get("values"), extra=take.get("extra"), synthetic=synthetic,
                                  answers=take.get("answers"), earlier=True))
        values = dict(block.get("values") or {})
        key_meta = block.get("key_meta") or {}
        own = {k: v for k, v in values.items() if k not in key_meta}
        obs = block.get("observation")
        superseded = {}
        if isinstance(obs, dict) and SUPERSEDED in obs:  # an export's overridden values: back to their observations
            obs = {k: v for k, v in obs.items() if k != SUPERSEDED}
            superseded = block["observation"][SUPERSEDED] or {}
            for k, entries in superseded.items():
                for e in entries:
                    if e.get("role") == "take":
                        own[k] = e.get("value")
        main_id = self.store(subject_uid, module, _with_time(obs, default_time), own,
                             extra=block.get("extra"), responses=block.get("responses") or block.get("items"),
                             synthetic=synthetic, answers=block.get("answers"))
        ids.append(main_id)
        main_uid = self.conn.execute("SELECT uid FROM observation WHERE id = ?", (main_id,)).fetchone()[0]
        for n, aset in enumerate(block.get("answer_sets") or [], 1):  # the sphere's answer sets (role 'responses')
            aobs = dict(aset.get("observation") or {})
            if not aobs.get("take") and not aobs.get("session"):
                # a set handed in with a take and linked to nothing else (a scorer's observers) belongs to that
                # take (docs/design/essence.md section 5, rule 5)
                aobs["take"] = main_uid
                aobs.setdefault("observation_id", "%s-set-%d" % (main_uid, n))
            ids.append(self.store(subject_uid, module, _with_time(aobs, default_time), {},
                                  role="responses", synthetic=synthetic, answers=aset.get("answers")))
        for k, entries in superseded.items():
            for e in entries:
                if e.get("role") == "key":
                    ids.append(self.store(subject_uid, module, e.get("observation") or {}, {k: e.get("value")},
                                          role="key", synthetic=synthetic))
        for k, meta in key_meta.items():
            if k in values:
                ids.append(self.store(subject_uid, module, meta, {k: values[k]}, role="key", synthetic=synthetic))
        return ids

    def snapshot(self, doc, subject_uid=None):
        subject_uid = subject_uid or doc.get("subject_id")
        if not subject_uid:
            raise IngestError("snapshot without subject_id; pass --subject")
        synthetic = bool(doc.get("synthetic"))
        ids, notes = [], {}
        for module, block in doc.get("modules", {}).items():
            if not isinstance(block, dict):
                continue
            if block.get("note"):
                notes[module] = block["note"]
            ids += self.module_block(subject_uid, module, block, default_time=doc.get("as_of"), synthetic=synthetic)
        if doc.get("snapshot_id"):
            meta = {k: doc[k] for k in ("synthetic", "note") if k in doc}
            if notes:
                meta["module_notes"] = notes
            save_snapshot(self.conn, doc["snapshot_id"], subject_uid, doc["as_of"], doc.get("previous_snapshot_id"),
                          meta, ids)
        return ids

    def scorer(self, doc, subject_uid, module=None):
        module = module or doc.get("module") or _module_of(doc.get("values") or {}, doc.get("key_meta") or {})
        if not module:
            raise IngestError("cannot tell the module: no values and no 'module' field")
        if not subject_uid:
            subject_uid = doc.get("subject_id")
        if not subject_uid:
            raise IngestError("observation without a subject; pass --subject")
        return self.module_block(subject_uid, module, doc)

    def jyotish(self, doc, subject_uid, observed_at=None, uncertainty_min=None, sources=None, version=None,
                birth_observation=None):
        """birth_observation: the id of the subject.birth observation the engine ran on, kept on the take as a
        pointer (observation field BIRTH_POINTER; docs/design/essence.md section 1.4, C3)."""
        subject_uid = subject_uid or doc.get("name")
        cur = doc.get("current") or {}
        obs = {"instrument": "jyotish.py", "instrument_version": version, "observed_at": observed_at or now_iso(),
               "rater": "computed", "source": "engine", "items_answered": 5, "items_total": 5}
        if uncertainty_min is not None:
            if float(uncertainty_min).is_integer():
                uncertainty_min = int(uncertainty_min)
            obs["confidence"] = round(1 - 0.6 * min(1.0, float(uncertainty_min) / 120), 4)
            obs["birth_time_uncertainty_min"] = uncertainty_min
        if sources is not None:
            obs["birth_time_sources"] = sources
        if cur.get("as_of"):
            obs["as_of"] = cur["as_of"]
        if doc.get("ayanamsa"):
            obs["ayanamsa"] = doc["ayanamsa"]
        if birth_observation:
            obs[BIRTH_POINTER] = birth_observation
        obs = {k: v for k, v in obs.items() if v is not None}
        # Every reading of the chart is a profile value (the engine's profile_keys: positions with their
        # ecliptic latitude, the frame, the period lists, Saturn's transits), also for an engine document
        # written before its profile block named them all; extra keeps only the birth input it ran on, and only
        # when the take has no pointer to the birth observation (X18 of docs/OPEN-ITEMS.md: the birth data are
        # Keter's answers, the chart take keeps the pointer; jyotish.BIRTH_INPUT names the fields).
        from jyotish.jyotish import BIRTH_INPUT, CONSUMED, profile_keys
        values = dict(profile_keys(doc), **(doc.get("profile") or {}))
        values.update({k: v for k, v in profile_keys(doc).items() if k.startswith("jyotish.positions.")})
        extra = {k: v for k, v in doc.items() if k not in CONSUMED}
        if obs.get(BIRTH_POINTER):
            extra = {k: v for k, v in extra.items() if k not in BIRTH_INPUT}
        values = self._chart_essence("jyotish", subject_uid, obs, values, extra)
        return [self.store(subject_uid, "jyotish", obs, values, extra=extra)]

    def babylonian(self, doc, subject_uid, observed_at=None, version=None, birth_observation=None):
        """The Babylonian engine's chart JSON. Confidence and items_answered / items_total come from the
        engine's top-level observation object (by input level when it has none); the profile keys from
        its profile; every position becomes babylonian.positions.<Body>; the rest of the document,
        positions included (lat, speed, signs, lon_range), is the module's extra. birth_observation: as for
        jyotish()."""
        subject_uid = subject_uid or doc.get("name")
        level = doc.get("input_level") or (doc.get("profile") or {}).get("babylonian.input_level")
        eo = dict(doc.get("observation") or {})
        obs = {"instrument": eo.get("instrument") or "babylonian",
               "instrument_version": version or eo.get("instrument_version"),
               "observed_at": observed_at or eo.get("observed_at") or now_iso(),
               "confidence": eo.get("confidence", BABYLONIAN_CONFIDENCE.get(level)),
               "rater": "computed", "source": eo.get("source") or "engine",
               "items_answered": eo.get("items_answered", BABYLONIAN_ITEMS.get(level)),
               "items_total": eo.get("items_total", 3)}
        if level:
            obs["input_level"] = level
        for k, v in eo.items():  # other observation fields the engine supplies
            if k not in obs and k not in ("observation_id", "retake_count"):
                obs[k] = v
        if birth_observation:
            obs[BIRTH_POINTER] = birth_observation
        obs = {k: v for k, v in obs.items() if v is not None}
        # Every reading of the sky is a profile value (the engine's profile_keys), also for an engine document
        # written before its profile block named them all; extra keeps the provenance (engine.CONSUMED), and the
        # birth input (engine.BIRTH_INPUT) only when the take has no pointer to the birth observation (X18, as for
        # jyotish()).
        from babylonian.engine import BIRTH_INPUT, CONSUMED, profile_keys
        values = dict(doc.get("profile") or {})
        values.update(profile_keys(doc))
        extra = {k: v for k, v in doc.items() if k not in CONSUMED}
        if obs.get(BIRTH_POINTER):
            extra = {k: v for k, v in extra.items() if k not in BIRTH_INPUT}
        cal = {k: v for k, v in (doc.get("calendar") or {}).items() if k in ("day_starts", "computed_at")}
        if cal:
            extra["calendar"] = cal
        zod = {k: v for k, v in (doc.get("zodiac") or {}).items() if k in ("sid_mode", "name")}
        if zod:
            extra["zodiac"] = zod
        values = self._chart_essence("babylonian", subject_uid, obs, values, extra)
        return [self.store(subject_uid, "babylonian", obs, values, extra=extra)]

    def _chart_essence(self, module, subject_uid, obs, values, extra):
        """The values a new chart take stores (group 2 of the Build plan): the take records the version of its
        module's reading functions (readings_version), and the readings they work out, equal, from the take's own
        essence are left out (descent.passage.stored_part). The pointer to the birth observation is followed in
        the store, so the readings made from the birth latitude are tested as the opening will make them; a reading
        the essence does not give back equal stays stored."""
        _versioned(module, obs)
        view = None
        if obs.get(BIRTH_POINTER):
            from .export import records
            view = {"modules": {"subject": {"history": records(self.conn, subject_uid, "subject", "take",
                                                                reg=self.reg)}}}
        return _essence_only(module, {"observation": obs, "values": values, "extra": extra}, view)

    def journal(self, doc, subject_uid=None, writer=None, observed_at=None):
        profiles = doc.get("profiles") or []
        if writer:
            profiles = [p for p in profiles if p.get("subject") == writer]
        if len(profiles) != 1:
            raise IngestError("journal stats hold %d writers%s; pick one with --writer (%s)" % (
                len(profiles), "" if not writer else " named " + writer,
                ", ".join(p.get("subject", "?") for p in doc.get("profiles") or [])))
        p = profiles[0]
        values = {k: v for k, v in p.items() if k.startswith("journal.")}
        obs = {"instrument": "intake stats --journal", "observed_at": observed_at or p.get("journal.last") or now_iso(),
               "rater": "computed", "source": "computed"}
        # The entries themselves are the journal's essence (T11 of docs/OPEN-ITEMS.md; `intake stats --journal
        # --entries`): kept as answer rows, and the counts are worked out from them when the vessel is opened. A
        # stats document without its entries keeps the counts that are read (descent.passage.stored_part).
        _versioned("journal", obs)
        take = {"observation": obs, "values": values}
        if p.get("entries"):
            from intake.readings import ENTRIES, entry_rows
            take["answers"] = {ENTRIES: entry_rows(p["entries"])}
        values = _essence_only("journal", take)
        return [self.store(subject_uid or p.get("subject"), "journal", obs, values, answers=take.get("answers"))]

    def intake_manifest(self, m, subject_uid, observed_at=None):
        chunks = m.get("chunks") or []
        days = sorted(d for c in chunks for d in (c.get("first_day"), c.get("last_day")) if d)
        vals = {"intake.messages": m.get("messages"), "intake.coverage": m.get("coverage"),
                "intake.chunks_total": m.get("chunks_total"), "intake.actors": m.get("actors")}
        if days:  # intake.span_days is worked out from these two when the vessel is opened (intake/readings.py)
            vals["intake.first_day"], vals["intake.last_day"] = days[0], days[-1]
        vals = {k: v for k, v in vals.items() if v is not None}
        obs = {"instrument": "chat intake manifest", "observed_at": observed_at or (days[-1] if days else now_iso()),
               "rater": "computed", "source": "computed"}
        _versioned("intake", obs)
        return [self.store(subject_uid, "intake", obs, _essence_only("intake", {"observation": obs, "values": vals}))]

    def responses(self, doc, subject_uid, observed_at=None):
        """Consistency-format answers: one 'responses' observation per exam."""
        ids = []
        exam_module = _exam_modules()
        for exam, items in doc.items():
            if exam.startswith("_") or not isinstance(items, dict):
                continue
            module = exam_module.get(exam, exam)
            at = items.get("_at") or doc.get("_at") or observed_at or now_iso()
            meta = items.get("_meta") or {}
            obs = dict({"instrument": exam, "observed_at": at, "rater": "self", "source": "in_app"}, **meta)
            resp = {k: v for k, v in items.items() if not k.startswith("_")}
            obs["items_answered"] = len(resp)
            ids.append(self.store(subject_uid, module, obs, {}, role="responses", responses=resp))
        return ids


def _with_time(obs, default_time):
    obs = dict(obs or {})
    if not obs.get("observed_at") and default_time:
        obs["observed_at"] = default_time
    return obs


def _module_of(values, key_meta):
    mods = {k.split(".", 1)[0] for k in list(values) + list(key_meta)}
    if len(mods) > 1:
        raise IngestError("values span several modules: %s" % ", ".join(sorted(mods)))
    return mods.pop() if mods else None


def _exam_modules():
    try:
        import os
        from .db import REPO
        with open(os.path.join(REPO, "modules", "consistency", "registry", "items.json"), encoding="utf-8") as f:
            return {e: v.get("module", e) for e, v in json.load(f)["exams"].items()}
    except (OSError, KeyError, ValueError):
        return {}


def _responses(responses):
    """-> (item code, num, txt, answered_at). Dict {item: answer | {answer, at, <part>}} or list of
    {item, answer, at}. A part other than answer/at (e.g. before_16) becomes item '<item>.<part>'."""
    if not responses:
        return
    if isinstance(responses, dict):
        it = responses.items()
    else:
        it = ((r.get("item") or r.get("id"), r) for r in responses)
    for code, a in it:
        at = None
        parts = {}
        if isinstance(a, dict):
            at = a.get("at")
            parts = {k: v for k, v in a.items() if k not in ("answer", "at", "item", "id")}
            a = a.get("answer")
        yield (str(code),) + _num_txt(a) + (norm_time(at) if at else None,)
        for p, v in parts.items():
            yield ("%s.%s" % (code, p),) + _num_txt(v) + (None,)


def _essence_only(module, take, view=None):
    """The values a new take of `module` stores: descent.passage.stored_part (the keys the registry holds `removed`
    left out, and the `passage` keys the home module's function works out equal from the take's own essence).
    view: where the take's pointers are followed (a chart take's birth observation)."""
    _modules_on_path()
    from descent import passage
    return passage.stored_part(module, take, view)


def _versioned(module, obs):
    """The take records the version of its home module's reading functions it was made under (descent.passage
    VERSION_FIELD, TC3-18), as the exam runner's takes do: a later version then cannot move its readings."""
    _modules_on_path()
    from descent import passage
    rm = passage.readings_module(module)
    if rm is not None:
        obs[passage.VERSION_FIELD] = str(rm.VERSION)
    return obs


def _modules_on_path():
    """modules/ on the import path (descent, intake), as uprofile/query.py does when run from outside it."""
    import importlib.util
    import os
    import sys
    if importlib.util.find_spec("descent") is None:
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def _num_txt(a):
    if isinstance(a, bool):
        return (None, json.dumps(a))
    if isinstance(a, (int, float)):
        return (a, None)
    if a is None:
        return (None, None)
    if isinstance(a, str):
        return (None, a)
    return (None, json.dumps(a, ensure_ascii=False))


def _json_or_none(v):
    return None if v is None else json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def _canon_or_none(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":")) if v else None


def detect(doc):
    if isinstance(doc, list):
        return "list"
    if not isinstance(doc, dict):
        raise IngestError("not a JSON object or list")
    if "modules" in doc and "as_of" in doc:
        return "snapshot"
    if doc.get("tradition") == "babylonian":  # before the Jyotish test: its shape is alike
        return "babylonian"
    if "profile" in doc and ("positions" in doc or "mahadashas" in doc):
        return "jyotish"
    if doc.get("namespace") == "journal" and "profiles" in doc:
        return "journal"
    if doc.get("format") == "analysis-reader" or ("chunks" in doc and "messages" in doc):
        return "intake"
    if "observation" in doc or "values" in doc:
        return "observation"
    raise IngestError("unrecognised document; name it with --kind")


def save_snapshot(conn, uid, subject_uid, as_of, previous_uid, meta, observation_ids):
    sid = ensure_subject(conn, subject_uid)
    r = conn.execute("SELECT id FROM snapshot WHERE uid = ?", (uid,)).fetchone()
    if r:
        conn.execute("UPDATE snapshot SET subject_id = ?, as_of = ?, previous_uid = ?, meta = ? WHERE id = ?",
                     (sid, as_of, previous_uid, _canon_or_none(meta), r["id"]))
        conn.execute("DELETE FROM snapshot_member WHERE snapshot_id = ?", (r["id"],))
        snap = r["id"]
    else:
        snap = conn.execute("INSERT INTO snapshot (uid, subject_id, as_of, previous_uid, meta, created_at) "
                            "VALUES (?, ?, ?, ?, ?, ?)", (uid, sid, as_of, previous_uid, _canon_or_none(meta),
                                                         now_iso())).lastrowid
    conn.executemany("INSERT INTO snapshot_member (snapshot_id, observation_id) VALUES (?, ?)",
                     [(snap, o) for o in sorted(set(observation_ids))])
    return snap


@mclog.traced("profile.ingest", arg=2, inp=lambda a, k: {"kind": k.get("kind", a[3] if len(a) > 3 else "auto"), "doc": mclog.summarise(a[2] if len(a) > 2 else k.get("doc"))})
def ingest(conn, reg, doc, kind="auto", subject=None, origin=None, commit=True, **opts):
    """Ingest one parsed document. Returns the Ingestor (its log and observation_ids). The document goes
    in whole or not at all: commits on success, rolls back on any error. commit=False leaves the
    transaction open for the caller (Store.transaction), which commits or rolls back the whole batch."""
    ing = Ingestor(conn, reg, origin)
    try:
        begin_write(conn)
        _dispatch(ing, doc, kind, subject, opts)
    except BaseException:
        if commit:
            conn.rollback()
        raise
    if commit:
        conn.commit()
    return ing


def _dispatch(ing, doc, kind, subject, opts):
    k = detect(doc) if kind == "auto" else kind
    if k == "list":
        for d in doc:
            _dispatch(ing, d, "auto" if kind in ("auto", "list") else kind, subject, opts)
    elif k == "snapshot":
        ing.snapshot(doc, subject)
    elif k == "observation":
        ing.scorer(doc, subject, opts.get("module"))
    elif k == "jyotish":
        ing.jyotish(doc, subject, opts.get("observed_at"), opts.get("uncertainty_min"), opts.get("sources"),
                    opts.get("version"), opts.get("birth_observation"))
    elif k == "babylonian":
        ing.babylonian(doc, subject, opts.get("observed_at"), opts.get("version"), opts.get("birth_observation"))
    elif k == "journal":
        ing.journal(doc, subject, opts.get("writer"), opts.get("observed_at"))
    elif k == "intake":
        if not subject:
            raise IngestError("intake manifest: pass --subject")
        ing.intake_manifest(doc, subject, opts.get("observed_at"))
    elif k == "responses":
        if not subject:
            raise IngestError("responses: pass --subject")
        ing.responses(doc, subject, opts.get("observed_at"))
    else:
        raise IngestError("unknown kind %r" % k)
