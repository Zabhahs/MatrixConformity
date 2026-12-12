"""After a session: consistency check, the scorers, and ingest into the Universal Profile store.

Each scorer is called through its Python entry point with the input format its document gives; the
adapters below only reshape the runner's answers. Every observation gets the id
`<module>-<exam session>` so a retake is a new observation (the store is append-only), and its
retake count is left to the store, which counts the earlier takes.
"""
import contextlib
import io
import json
import os
import tempfile
import threading
import uuid

import mclog
from consistency import check as ccheck
from consistency.registry import Registry
from uprofile.store import Store

from .runner import load_decisions, now_iso

WECHSLER_FORMS = {"WAIS": "WAIS", "WAIS-R": "WAIS-R", "WB": "Wechsler-Bellevue", "WB/G": "WB/G"}
BORDERLINE_BLOCKS = ("dcs", "icd11bp", "bollas")
# The modules whose readings descend to Tiferet and feed the Borderline coordinate (modules/borderline/feeds.py):
# a new take of one of them re-scores an existing Borderline take; SOI-R and Anima / Animus do not.
BORDERLINE_SOURCES = ("pas", "qcae", "raadsr", "jyotish")
# subject.birth.<key> -> the birth record's field
BIRTH_KEY_FIELDS = {"subject.birth." + k: f for k, f in (
    ("date", "date"), ("time", "time"), ("time_uncertainty_min", "time_uncertainty_min"), ("place", "place_name"),
    ("lat", "lat"), ("lon", "lon"), ("tz", "tz"), ("geonameid", "geonameid"), ("utc", "utc"), ("utc_offset", "utc_offset"),
    ("offset_source", "offset_source"), ("time_check", "time_check"))}
PAS_SUPPLEMENT_BLOCKS = ("pasqbs", "pasqc")  # scored by modules/pas (supplement.py)
# Answers a scorer reads from the account's earlier finished sessions when this session has none of them
# (runner.earlier_answers; each group from its own latest complete set): ptarousal (scored with QCAE), the
# PAI-BOR items and each Borderline item block (scored with Borderline, which every session may re-score).
EARLIER_GROUPS = (("borderline_pas", ("ptarousal.",)), ("paibor", ("",))) + tuple(
    ("borderline_pas", (b + ".",)) for b in BORDERLINE_BLOCKS)


class NotScored(Exception):
    """A scorer had too little to compute a reading from; the earlier reading stays current."""


def _plain(block):
    return {i: a["answer"] for i, a in block.items()}


def _rows(seq, exam):
    """The session's frozen sequence rows of `exam`, {item id: row}; None when there is no sequence."""
    if seq is None:
        return None
    return {q["item"]: q for q in seq if q["exam"] == exam}


class ProfileStore:
    """The Universal Profile store, opened per call (SQLite; one writer at a time)."""

    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()

    @contextlib.contextmanager
    def open(self):
        with self.lock:
            s = Store(self.path)
            try:
                yield s
            finally:
                s.close()

    def append(self, subject, module, doc):
        with self.open() as s:
            return s.append(subject, module, doc)

    def ingest(self, doc, **kw):
        with self.open() as s:
            return s.ingest(doc, **kw)

    def append_keys(self, subject, module, items):
        """Store [(key, value, observation meta)] as key observations only, with no new take, so the
        module's current take keeps its values (profile export: the latest key observation of a key
        gives its value unless a later take reads the key). One transaction."""
        with self.open() as s:
            return s.append_keys(subject, module, items, origin="examrunner.pipeline")

    @contextlib.contextmanager
    def batch(self):
        """One pipeline stage as one transaction: yields a Store whose append / append_keys calls are
        committed together at the end of the block, or not at all."""
        with self.open() as s, s.transaction():
            yield s

    def snapshot(self, subject, as_of=None, strict=False):
        """strict=False keeps keys the schema does not yet admit (the Borderline flags) in `values`,
        so the gather sees them; the JSON export uses strict=True."""
        with self.open() as s:
            if s.conn.execute("SELECT 1 FROM subject WHERE uid = ?", (subject,)).fetchone() is None:
                return None
            return s.snapshot(subject, as_of, strict=strict)

    def stored(self, subject, module, oid):
        """Whether an observation of `module` with id `oid` or `oid-<suffix>` is stored for subject."""
        with self.open() as s:
            return s.conn.execute(
                "SELECT 1 FROM observation o JOIN subject s ON s.id = o.subject_id WHERE s.uid = ? AND o.module = ? "
                "AND (o.uid = ? OR substr(o.uid, 1, ?) = ?) LIMIT 1",
                (subject, module, oid, len(oid) + 1, oid + "-")).fetchone() is not None

    def has_subject(self, subject):
        with self.open() as s:
            return s.conn.execute("SELECT 1 FROM subject WHERE uid = ?", (subject,)).fetchone() is not None


def _finish(entry, module, sid, observed_at):
    obs = entry.setdefault("observation", {})
    obs["observation_id"] = "%s-%s" % (module, sid)
    obs.pop("retake_count", None)
    obs.setdefault("observed_at", observed_at)
    entry.pop("history", None)
    return entry


# ---- adapters: runner answers -> each scorer's input -------------------------------------------
def _ptarousal(ans):
    return {i.split(".", 1)[1]: a["answer"] for i, a in (ans.get("borderline_pas") or {}).items() if i.startswith("ptarousal.")}


def score_qcae(ans, filled, at, earlier=None):
    """earlier: answers from the account's earlier sessions ({exam: {item: {answer}}}); their
    ptarousal answers are read when this session has none (the block is scored with QCAE)."""
    from qcae import scoring
    block = dict(filled.get("qcae") or {}, _at=at)
    resp = {"qcae": block}
    pta = _ptarousal(ans) or _ptarousal(earlier or {})
    if pta:
        resp["ptarousal"] = pta
    return scoring.score(resp, observed_at=at, source="in_app")


def score_raadsr(check_result, at):
    from raadsr import scorer
    return scorer.score(check_result, Registry(), now=at, source="in_app")


def score_soir(filled, at, profile_values=None):
    """profile_values: the profile's current values (subject.* keys), read for the norm position that the
    take carries as its soir.norm.* keys."""
    from soir import observe
    return observe.build({"responses": {i: (a["answer"] if isinstance(a, dict) else a) for i, a in filled["soir"].items()},
                          "observed_at": at, "source": "in_app", "profile_values": profile_values or {}})


def score_aacs(ans, at):
    """The AACS take. Raises NotScored when aacs.continuum cannot be computed (fewer than 5 of 6
    answered): no take is stored, so the earlier reading stays current, and the finish reports it."""
    from aacs import scoring
    entry = scoring.score({"aacs": dict(_plain(ans["aacs"]), _at=at)}, observed_at=at, source="in_app")
    if not entry["values"]:
        raise NotScored("fewer than %d of the 6 items answered; the earlier reading stays current" % scoring.MIN_ITEMS)
    return entry


def pas_supplement_answers(ans):
    """pasqbs / pasqc answers from the borderline_pas exam: {block: {item id: answer}}."""
    out = {}
    for i, a in (ans.get("borderline_pas") or {}).items():
        b = i.split(".", 1)[0]
        if b in PAS_SUPPLEMENT_BLOCKS:
            out.setdefault(b, {})[i] = a["answer"]
    return out


def _met(cond, values):
    """Whether an item's show_if holds for the answers {item: value} of its exam."""
    if not cond:
        return True
    v = values.get(cond["item"])
    return v == cond["equals"] if "equals" in cond else v in cond["in"]


def pasqbs_poles(ans, prior=None):
    """The primitive pole each pasqbs dimension was worded from: the pole stored with the answers when they
    were given (runner `shown`), else (answers stored before that was kept) the profile's current pole."""
    poles = {}
    for i, a in (ans.get("borderline_pas") or {}).items():
        sh = a.get("shown") if i.startswith("pasqbs.") else None
        if sh and sh.get("pole") and str(sh.get("by", "")).startswith("pas."):
            poles.setdefault(sh["by"].split(".")[1], sh["pole"])
    pv = (prior or {}).get("values") or {}
    for d in ("ei", "rf", "au"):
        if d not in poles and pv.get("pas.%s.primitive" % d):
            poles[d] = pv["pas.%s.primitive" % d]
    return poles


def score_pas(ans, filled, at, prior=None, seq=None):
    """-> list of modules.pas entries. prior: the profile's current modules.pas block; seq: the session's
    frozen sequence (item order and show_if are read from it, so a session is scored by the definition it
    was asked with). pasqbs and pasqc (docs/modules/pas-scorer.md, PASQ supplements) are folded into the
    last entry, which becomes the current take; with no PAS take in the session they come back as one entry
    marked `_keys_only`, to be stored as key observations so the current take keeps its values."""
    from pas import observe
    sup = pas_supplement_answers(ans)
    inps = []
    inp = {"kind": "pasq", "source": "in_app", "observed_at": at}
    if filled.get("pasq"):
        inp["primitive"] = {"answers": {i: (a["answer"] if isinstance(a, dict) else a) for i, a in filled["pasq"].items()}}
    if "pasqb" in ans:
        rows = _rows(seq, "pasqb")
        if not rows or any(r.get("order") is None for r in rows.values()):  # a session from before rows had order
            from exams import load
            rows = {i["id"]: i for i in load("pasqb")["items"]}
        order = {i: r["order"] for i, r in rows.items()}
        b = _plain(ans["pasqb"])
        shown = {i for i, r in rows.items() if _met(r.get("show_if"), b)}  # a variant of another pole is not scored
        b = {i: v for i, v in b.items() if i in shown}
        poles = {d: b[k] for d, k in (("ei", "primd1"), ("rf", "primd2"), ("au", "primd3")) if b.get(k)}
        inp["basic"] = {"answers": {str(order[i]): v for i, v in b.items() if not i.startswith("primd")},
                        "primitive_poles": poles}
    if "primitive" in inp or "basic" in inp:
        inps.append(inp)
    # A Wechsler take in the same session is stored last, so it is the current take: it carries
    # pas.digit_symbol, pas.normal_level and the test form, and outranks a PASQ reading
    # (docs/modules/pas-scorer.md, "PASQ-derived, below a Wechsler reading").
    if "pas_wechsler" in ans:
        w = _plain(ans["pas_wechsler"])
        form = WECHSLER_FORMS.get(w.pop("form", "WAIS"), "WAIS")
        inps.append({"kind": "wechsler", "test_form": form, "scores": w, "source": "in_app", "observed_at": at})
    keys_only = not inps
    if keys_only:
        if not sup:
            return []
        inps.append({"kind": "pasq", "source": "in_app", "observed_at": at})
    last = inps[-1]
    if prior:
        last["prior"] = prior
    if "pasqc" in sup:
        last["pasqc"] = {"answers": sup["pasqc"]}
    if "pasqbs" in sup:
        # the items were worded from the primitive poles the subject saw (runner `fills`, kept as `shown`)
        last["pasqbs"] = {"answers": sup["pasqbs"], "primitive_poles": pasqbs_poles(ans, prior)}
    out = [observe.score(i) for i in inps]
    if keys_only:
        if out[0] is None:
            return []
        out[0]["_keys_only"] = True
    return [e for e in out if e is not None]  # observe.score gives None for an input with nothing to score


def score_anima_animus(ans, at, seq=None):
    """seq: the session's frozen sequence; the routing block's membership is read from it."""
    from anima_animus.scorer import score
    rows = _rows(seq, "anima_animus")
    if not rows:  # no sequence given, or no anima_animus exam in it (type_modes alone)
        from exams import load
        rows = {i["id"]: i for i in load("anima_animus")["items"]}
    routing = {i for i, r in rows.items() if r["block"] == "routing"}
    raw = {"anima_animus": {"_at": at}, "jungian": {"_at": at}}
    for exam in ("anima_animus", "type_modes"):
        for i, a in (ans.get(exam) or {}).items():
            raw["anima_animus" if i in routing else "jungian"][i] = a["answer"]
    if len(raw["jungian"]) == 1:
        del raw["jungian"]
    block = score(raw)
    return block


def paibor_answers(ans):
    """The paibor exam's answers as the scorer's `paibor` input (docs/modules/borderline-scorer.md section 2):
    raw 0-3 answers keyed "1".."24", RS items not yet reversed (the scorer reverses them). Skipped items are
    left out; the total and a subscale are computed only when all their items are answered."""
    raw = {i: a["answer"] for i, a in (ans.get("paibor") or {}).items()}
    return {"items": raw, "reverse_applied": False} if raw else None


def borderline_items(ans, earlier=None):
    """The dcs, icd11bp and bollas answers for the scorer: each block from this session when it answered
    it, else from the account's earlier finished sessions (`earlier`), so a re-score from a session without
    these blocks computes the DSM, ICD-11 and Bollas parts from the same answers as before, not from none."""
    def block(src, b):
        return {i: a["answer"] for i, a in ((src or {}).get("borderline_pas") or {}).items() if i.split(".", 1)[0] == b}
    items = {}
    for b in BORDERLINE_BLOCKS:
        items.update(block(ans, b) or block(earlier, b))
    return items


def score_borderline(ans, snapshot, at, earlier=None):
    """earlier: as for score_qcae; the earlier PAI-BOR answers and Borderline item blocks are read when this
    session has none, so a re-score keeps the features and the item-derived parts."""
    from borderline import scorer
    # The scorer reads the dcs, icd11bp and bollas blocks; ptarousal goes to QCAE; pasqbs and pasqc go
    # to the PAS scorer (score_pas), which runs first, so the feeds see their keys.
    items = borderline_items(ans, earlier)
    inp = {"items": items, "observed_at": at} if items else {}
    pai = paibor_answers(ans) or paibor_answers(earlier or {})
    if pai:
        inp["paibor"] = pai
    mod = scorer.score(inp, snapshot, observed_at=at)
    ex = mod.get("extra") or {}
    # Keys the profile schema does not admit yet stay in extra; the store's registry has them, so
    # they are stored as values (docs/modules/borderline-scorer.md 6-7). The flag is a value already.
    for k, v in list((ex.get("keys_outside_schema") or {}).items()):
        if v is not None:
            mod["values"].setdefault(k, v)
    return mod


# ---- the run ------------------------------------------------------------------------------------
class Pipeline:
    def __init__(self, store, cfg):
        self.store = store
        self.cfg = cfg
        self.decisions = load_decisions(cfg.consistency_decisions)

    def registry(self):
        r = Registry()
        if self.decisions:
            r.apply_decisions(self.decisions)
        return r

    def consistency(self, responses, at):
        return ccheck.run(self.registry(), responses, at)

    def run(self, subject, sid, ans, responses, at=None, earlier=None, seq=None, prior_checks=None):
        """ans: {exam: {item: {answer, ...}}} (runner ids); responses: consistency format; earlier:
        answers from the account's earlier finished sessions that a scorer reads when this session lacks
        them; seq: the session's frozen sequence; prior_checks: the consistency results of the account's
        earlier finished sessions, oldest first (the subject's current consistency combines them with this
        session's: consistency.check.combine).
        -> {"consistency": this session's result or None, "scored": [modules], "errors": {module: message}}
        Idempotent per session for a given `at`: a stage whose observations are already stored (a
        finish that was interrupted and is retried) is not scored again."""
        with mclog.run(sid), mclog.stage("pipeline.run", inp=ans, subject=subject) as st:
            res = self._run(subject, sid, ans, responses, at, earlier, seq, prior_checks)
            st.set(out={"scored": res["scored"], "not_scored": sorted(res["errors"])})
            for m, e in sorted(res["errors"].items()):
                st.warn("%s: %s" % (m, e))
            return res

    def store_consistency(self, subject, checks, oid_tail, at):
        """Append the subject's current consistency: the combination of the session checks `checks` (oldest
        first) as one take with id consistency-<oid_tail>. Never a copy of one session's take, so neither a
        later session nor an explanation of an earlier one hides what another session compared."""
        doc = ccheck.combine(json.loads(json.dumps(checks)), self.registry())
        doc["observation"]["observed_at"] = at
        self.store.append(subject, "consistency", _finish(doc, "consistency", oid_tail, at))
        return doc

    def _run(self, subject, sid, ans, responses, at=None, earlier=None, seq=None, prior_checks=None):
        at = at or now_iso()
        scored, errors, check = [], {}, None
        filled = {}
        if responses:
            try:
                check = mclog.call("pipeline.consistency", self.consistency, responses, at)
                check["observation"]["observation_id"] = "consistency-%s" % sid
                filled = check.get("extra", {}).get("filled_responses", {})
            except Exception as e:  # the scorers still run, on the session's own answers
                errors["consistency"] = "%s: %s" % (type(e).__name__, e)
                check, filled = None, json.loads(json.dumps(responses))
            if check is not None:
                try:
                    if not self.store.stored(subject, "consistency", "consistency-%s" % sid):
                        self.store_consistency(subject, list(prior_checks or []) + [check], sid, at)
                except Exception as e:
                    errors["consistency"] = "%s: %s" % (type(e).__name__, e)
        raadsr_in = check or {"extra": {"filled_responses": filled}}
        jobs = []
        if filled.get("qcae"):
            jobs.append(("qcae", lambda: [score_qcae(ans, filled, at, earlier)]))
        if filled.get("raadsr") and any(k.isdigit() for k in filled["raadsr"]):
            jobs.append(("raadsr", lambda: [score_raadsr(raadsr_in, at)]))
        if filled.get("soir"):
            jobs.append(("soir", lambda: [score_soir(filled, at, self._values(subject))]))
        if filled.get("pasq") or "pasqb" in ans or "pas_wechsler" in ans or pas_supplement_answers(ans):
            jobs.append(("pas", lambda: score_pas(ans, filled, at, self._block(subject, "pas"), seq)))
        if "anima_animus" in ans or "type_modes" in ans:
            jobs.append(("anima_animus", lambda: [score_anima_animus(ans, at, seq)]))
        if "aacs" in ans:
            jobs.append(("aacs", lambda: [score_aacs(ans, at)]))
        for module, job in jobs:
            if self.store.stored(subject, module, "%s-%s" % (module, sid)):
                scored.append(module)  # stored by an earlier, interrupted finish of this session
                continue
            try:
                entries = [e for e in mclog.call("pipeline.score." + module, job) if e is not None]
            except NotScored as e:
                errors[module] = "not scored: %s" % e
                continue
            except Exception as e:  # one scorer's refusal does not lose the others
                errors[module] = "%s: %s" % (type(e).__name__, e)
                continue
            if not entries:
                errors[module] = "not scored: nothing in this session's answers to compute a reading from"
                continue
            try:  # a scorer's takes are stored together or not at all
                with self.store.batch() as b:
                    for n, entry in enumerate(entries):
                        if entry.pop("_keys_only", False):
                            self._append_keys(subject, module, sid, entry, at, store=b)
                        else:
                            b.append(subject, module, _finish(entry, module, sid + ("" if n == 0 else "-%d" % n), at))
            except Exception as e:
                errors[module] = "%s: %s" % (type(e).__name__, e)
                continue
            if entries:
                scored.append(module)
        bl_taken = "borderline_pas" in ans or "paibor" in ans
        # Re-scored only when a module that descends to Tiferet changed (docs/VISION.md, seventeenth statement):
        # never because of SOI-R or Anima / Animus, which lie below it.
        descended = [m for m in scored if m in BORDERLINE_SOURCES]
        if self.store.stored(subject, "borderline", "borderline-%s" % sid):
            scored.append("borderline")
        elif bl_taken or (self.cfg.borderline_auto and descended and self._has(subject, "borderline")):
            try:
                snap = self.store.snapshot(subject, None, strict=False) or {"as_of": at[:10], "modules": {}}
                mod = mclog.call("pipeline.score.borderline", score_borderline, ans, snap, at, earlier)
                self.store.append(subject, "borderline", _finish(mod, "borderline", sid, at))
                scored.append("borderline")
            except Exception as e:
                errors["borderline"] = "%s: %s" % (type(e).__name__, e)
        return {"consistency": check, "scored": scored, "errors": errors}

    def _block(self, subject, module):
        snap = self.store.snapshot(subject, None, strict=False)
        return ((snap or {}).get("modules") or {}).get(module)

    def _append_keys(self, subject, module, sid, entry, at, store=None):
        from pas.supplement import key_observations
        items = []
        for k, v, meta in key_observations(entry):
            meta = dict(meta, observation_id="%s-%s-%s" % (module, sid, k))
            meta.pop("retake_count", None)
            meta.setdefault("observed_at", at)
            items.append((k, v, meta))
        return (store or self.store).append_keys(subject, module, items)

    def _values(self, subject):
        """Every current profile value of the subject, {key: value}."""
        snap = self.store.snapshot(subject, None, strict=False)
        out = {}
        for b in ((snap or {}).get("modules") or {}).values():
            out.update(b.get("values") or {})
        return out

    def _has(self, subject, module):
        snap = self.store.snapshot(subject, None, strict=False)
        return bool(snap and module in snap.get("modules", {}))

    @mclog.traced("pipeline.explain", arg=None, inp=lambda a, k: {"divergence": a[4] if len(a) > 4 else None})
    def explain(self, subject, sid, check, div_id, text, n, before=(), after=()):
        """The explanation goes into the session's own result (returned, for the runner to keep); the
        subject's current consistency is then combined again from every finished session's result in their
        order (before: the earlier sessions', after: the later ones'), so the session keeps its place and a
        later session's comparisons stay current."""
        res = ccheck.explain(check, div_id, text)
        at = now_iso()
        # a random tag: a divergence explained again is a new observation, not the n-th one again
        xid = "%s-x%d-%s" % (sid, n, uuid.uuid4().hex[:8])
        self.store_consistency(subject, list(before) + [res] + list(after), xid, at)
        return res

    # ---- birth data -> subject.*, then the Babylonian reading and, with time and place, Jyotish ---
    @mclog.traced("pipeline.birth", arg=None,
                  inp=lambda a, k: {"time_known": bool(a[2].get("time")), "place_known": a[2].get("lat") is not None}
                  if len(a) > 2 else None,
                  out=lambda r: {"chart": r["chart"].split(":", 1)[0], "chart_level": r["chart_level"]})
    def birth_subject(self, subject, b):
        """Store the birth record b as the subject.birth.* take, the one store of the birth data (the runner's
        `birth` table is a record of the request, read by nothing downstream). The take carries every
        subject.birth.* key the record has, so it replaces earlier birth data; a key the record lacks that an
        earlier version stored as a key observation gets a null key observation over it, in the same
        transaction. Raises when the store refuses; then nothing is written. -> the time of the take."""
        at = now_iso()
        vals = {k: b[f] for k, f in BIRTH_KEY_FIELDS.items() if b.get(f) not in (None, "")}
        tag = uuid.uuid4().hex[:8]
        meta = {"rater": "self", "source": "in_app", "instrument": "birth data"}
        with self.store.batch() as s:
            s.append(subject, "subject", {"observation": dict(meta, observation_id="subject-birth-%s-%s" % (at, tag),
                                                               observed_at=at), "values": vals})
            # read inside the transaction: the key observations that still outlive the new take
            block = ((s.snapshot(subject, None, strict=False) or {}).get("modules") or {}).get("subject") or {}
            stale = [k for k in (block.get("key_meta") or {})
                     if k.startswith("subject.birth.") and block["values"].get(k) is not None and k not in vals]
            if stale:
                s.append_keys(subject, "subject", [
                    (k, None, dict(meta, observation_id="subject-birth-%s-%s-%s" % (k.rsplit(".", 1)[1], at, tag),
                                   observed_at=at)) for k in stale])
        return at

    def birth(self, subject, b, engine_tz=None, at=None):
        """Computes the readings of the birth record b (stored first with birth_subject): the Babylonian
        reading from whatever is given (date; date and zone; date and place; date, time and place), and
        Jyotish as well when the time and the place are known. The two complement each other
        (implementation_plan.md D7). -> {"chart": the leading reading, "jyotish" when computed, else
                  "babylonian", else the status of the one that was due ("not run: ..." | "failed: ..."),
                 "chart_level": "full" | "date" | "date_place" | None (the leading reading's input level),
                 "charts": the readings computed, leading first (e.g. ["jyotish", "babylonian"]),
                 "jyotish": "computed" | "not run: ...", "babylonian": "computed" | "not run: ..." | "failed: ..."}
        A Jyotish failure is returned in `jyotish` (the Babylonian take is stored before it), a Babylonian
        failure in `babylonian`. engine_tz: the --tz for the engines when it differs
        from the IANA zone (birthtime.engine_tz). at: the time of the subject take."""
        at = at or now_iso()
        place = b.get("lat") is not None and b.get("lon") is not None
        bab, level = self._babylonian(subject, b, at, engine_tz)
        bab_ok = bab == "babylonian"
        bab_status = "computed" if bab_ok else bab
        if b.get("time") and place:
            try:
                jy = self._jyotish(subject, b, at, engine_tz)
            except Exception as e:  # reported; the Babylonian take of this entry is stored already
                jy = "failed: %s: %s" % (type(e).__name__, e)
            except SystemExit as e:  # the engine's argument checks exit
                jy = "failed: %s" % e
            ok = jy == "computed"
            charts = (["jyotish"] if ok else []) + (["babylonian"] if bab_ok else [])
            chart = charts[0] if charts else jy
            return {"chart": chart, "chart_level": "full" if charts else None, "charts": charts,
                    "jyotish": jy, "babylonian": bab_status}
        why = ("birth time and place unknown" if not (b.get("time") or place)
               else "birth time unknown" if not b.get("time") else "birth place unknown")
        jy = "not run: %s" % why + ("; Babylonian reading computed" if bab_ok else "")
        return {"chart": bab, "chart_level": level, "charts": ["babylonian"] if bab_ok else [], "jyotish": jy,
                "babylonian": bab_status}

    def _jyotish(self, subject, b, at, engine_tz=None):
        if not (self.cfg.jyotish_drv and self.cfg.jyotish_ephe):
            return "not run: MC_JYOTISH_DRV and MC_JYOTISH_EPHE are not set"
        from jyotish.jyotish import main as jmain
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "jyotish.json")
            args = ["--ephe", self.cfg.jyotish_ephe, "--drv", self.cfg.jyotish_drv, "--name", subject,
                    "--local", "%s %s" % (b["date"], b["time"]), "--tz", engine_tz or b["tz"], "--lat", str(b["lat"]),
                    "--lon", str(b["lon"]), "--asof", at[:10], "--out", out]
            with contextlib.redirect_stdout(io.StringIO()):
                jmain(args)
            with open(out, encoding="utf-8") as f:
                doc = json.load(f)
        opts = {"observed_at": at}
        if b.get("time_uncertainty_min") is not None:
            opts["uncertainty_min"] = b["time_uncertainty_min"]
        self.store.ingest(doc, kind="jyotish", subject_id=subject, **opts)
        return "computed"

    def _babylonian(self, subject, b, at, engine_tz=None):
        """The Babylonian engine (docs/modules/babylonian.md) on what is given: --date, --tz when a zone
        is known, --lat/--lon with a place, --time with a zone or a place (with a place the full level;
        with a zone and no place the date level read at that instant). Ingested as kind "babylonian".
        -> (chart status, input level or None)."""
        if not self.cfg.babylonian_drv:
            return "not run: MC_BABYLONIAN_DRV is not set", None
        from babylonian.cli import main as bmain
        err = io.StringIO()
        try:
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, "babylonian.json")
                args = ["chart", "--name", subject, "--date", b["date"], "--drv", self.cfg.babylonian_drv, "--out", out]
                if self.cfg.babylonian_ephe:
                    args += ["--ephe", self.cfg.babylonian_ephe]
                if engine_tz or b.get("tz"):
                    args += ["--tz", engine_tz or b["tz"]]
                place = b.get("lat") is not None and b.get("lon") is not None
                if place:
                    args += ["--lat", str(b["lat"]), "--lon", str(b["lon"])]
                if b.get("time") and (place or engine_tz or b.get("tz")):
                    args += ["--time", b["time"]]
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                    bmain(args)
                with open(out, encoding="utf-8") as f:
                    doc = json.load(f)
            self.store.ingest(doc, kind="babylonian", subject_id=subject, observed_at=at)
        except Exception as e:
            return "failed: %s: %s" % (type(e).__name__, e), None
        except SystemExit as e:  # the engine's argument checks exit (argparse writes the reason to stderr)
            lines = err.getvalue().strip().splitlines()
            return "failed: %s" % (lines[-1] if lines else e), None
        return "babylonian", doc.get("input_level")

    def clear_chart(self, subject, module, reason):
        """Birth data entered without a chart of `module` (jyotish or babylonian) computed for it (input
        missing, engine not set up or failed): a take with no values becomes the current take, so the
        reading of the earlier birth data is not shown as this one's. Nothing when there is none."""
        cur = self._block(subject, module)
        if not (cur and cur.get("values")):
            return False
        at = now_iso()
        self.store.append(subject, module, {
            "observation": {"observation_id": "%s-cleared-%s-%s" % (module, at, uuid.uuid4().hex[:8]), "observed_at": at,
                            "rater": "computed", "source": "in_app", "instrument": "birth data",
                            "%s_status" % module: reason[:200]},
            "values": {}})
        return True

    def clear_jyotish(self, subject, reason):
        return self.clear_chart(subject, "jyotish", reason)
