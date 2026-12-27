"""After a session: consistency check, the scorers, and ingest into the Universal Profile store.

Each scorer is called through its Python entry point with the input format its document gives; the
adapters below only reshape the runner's answers. Every observation gets the id
`<module>-<exam session>` so a retake is a new observation (the store is append-only), and its
retake count is left to the store, which counts the earlier takes.
"""
import contextlib
import io
import json
import logging
import os
import sqlite3
import tempfile
import threading
import uuid

import mclog
from consistency import check as ccheck
from borderline.scorer import DRAFT_BLOCKS as BORDERLINE_BLOCKS
from consistency import readings as creadings
from consistency.registry import Registry
from descent import passage
from pas.supplement import BLOCKS as PAS_SUPPLEMENT_BLOCKS
from uprofile import adapter
from uprofile import readings as preadings
from uprofile import registry as preg
from uprofile.store import Store

from .runner import load_decisions, now_iso

WECHSLER_FORMS = {"WAIS": "WAIS", "WAIS-R": "WAIS-R", "WB": "Wechsler-Bellevue", "WB/G": "WB/G"}
# subject.birth.<key> -> the birth record's field
BIRTH_KEY_FIELDS = {"subject.birth." + k: f for k, f in (
    ("date", "date"), ("time", "time"), ("time_uncertainty_min", "time_uncertainty_min"), ("place", "place_name"),
    ("lat", "lat"), ("lon", "lon"), ("tz", "tz"), ("geonameid", "geonameid"), ("utc", "utc"), ("utc_offset", "utc_offset"),
    ("offset_source", "offset_source"), ("time_check", "time_check"))}
# Answers a scorer reads from the account's earlier finished sessions when this session has none of them
# (runner.earlier_answers; each group from its own latest complete set): ptarousal (scored with QCAE), the
# PAI-BOR items and each Borderline item block (scored with Borderline, which every session may re-score).
EARLIER_GROUPS = (("borderline_pas", ("ptarousal.",)), ("paibor", ("",))) + tuple(
    ("borderline_pas", (b + ".",)) for b in BORDERLINE_BLOCKS)
# Each take and answer set records the version of its home module's reading functions it was scored under
# (TC3-18; descent.passage.VERSION_FIELD), and with it that it keeps its answers as answer rows (step 0b).
VERSION_FIELD = passage.VERSION_FIELD
ABOUT_YOU = "About you"


# ---- the answers each observation keeps (docs/design/essence.md sections 1.2, 1.3 and 5; Build plan, step 0b) --
def group_key(exam, prefixes):
    """The name of one carry-over group of EARLIER_GROUPS, e.g. "borderline_pas:dcs.", "paibor:"."""
    return "%s:%s" % (exam, ",".join(prefixes))


def group_rows(exam, prefixes):
    """(module, instrument, code prefix, {code: exam item}) of a carry-over group, as the profile registry's item
    list files its items; None when the list files none of them."""
    rows = [r for (e, i), r in preg.item_rows().items() if e == exam and i.startswith(tuple(prefixes)) and r["stored"]]
    if not rows:
        return None
    mods, insts = {r["module"] for r in rows}, {r["instrument"] for r in rows}
    if len(mods) != 1 or len(insts) != 1:
        raise ValueError("carry-over group %s is filed under more than one instrument" % group_key(exam, prefixes))
    codes = {r["code"]: r["item"] for r in rows}
    pre = prefixes[0] if len(prefixes) == 1 and all(c.startswith(prefixes[0]) for c in codes) else ""
    return mods.pop(), insts.pop(), pre, codes


def about_you_pointer(key, subject_block):
    """A pointer to the "About you" answer (or birth record) that holds the profile key `key`: the key observation
    that gave it, else the subject take whose values hold it; None when the profile does not hold it."""
    b = subject_block or {}
    meta = (b.get("key_meta") or {}).get(key)
    oid = (meta or {}).get("observation_id")
    if oid is None and key in (b.get("values") or {}):
        oid = (b.get("observation") or {}).get("observation_id")
    if oid is None:
        return None
    return {passage.POINTER: {"observation_id": oid, "item": key, "via": ABOUT_YOU}}


def pas_home(exam, ans, sid):
    """The id of the PAS observation of session `sid` whose answer rows hold `exam`'s answers (score_pas: the
    PASQ take first, then the Wechsler take; the supplements on the last, or on an answer set when the session
    has no PAS take)."""
    first = bool(ans.get("pasq") or ans.get("pasqb"))
    takes = int(first) + int(bool(ans.get("pas_wechsler")))
    if takes == 0:
        return "pas-%s-set" % sid
    if exam in ("pasq", "pasqb") or takes == 1:
        return "pas-%s" % sid
    return "pas-%s-1" % sid


def file_answers(ans, sid, subject_block=None):
    """The session's answers as answer rows, {module: {instrument: {code: answer}}}, each filed under the sphere
    whose readings use it, with its instrument and code (registry/items.json; an item the list marks `stored:
    false` is not an answer row). An answer filled from "About you" is a pointer to the observation that holds it,
    and an answer filled from another item of the session (a merged item, `via`) a pointer to that item's row: never
    a copy (TC3-11)."""
    items = preg.item_rows()
    out = {}
    for exam, block in (ans or {}).items():
        for item, a in (block or {}).items():
            row = items.get((exam, item))
            if row is None or not row.get("stored") or a.get("skipped"):
                continue
            via = a.get("via")
            val = a.get("answer")
            if via and str(via).startswith("profile:"):
                val = about_you_pointer(str(via)[len("profile:"):], subject_block) or val
            elif via:
                se, si = str(via).split(".", 1)
                src = items.get((se, si))
                if src is not None:
                    oid = pas_home(se, ans, sid) if src["module"] == "pas" else "%s-%s" % (src["module"], sid)
                    val = {passage.POINTER: {"observation_id": oid, "instrument": src["instrument"],
                                             "item": src["code"], "via": via}}
            if val is None:
                continue
            out.setdefault(row["module"], {}).setdefault(row["instrument"], {})[row["code"]] = val
    return out


def unanswered(seq, ans, groups):
    """{instrument: [codes]} of the carry-over groups' items the session showed and left unanswered (section 5,
    rule 4: a later session carries a group over from a complete set first). seq: the session's frozen sequence;
    these groups have no show_if, so an asked item of the subject is on the path."""
    out = {}
    if not seq:
        return out
    for exam, prefixes in groups:
        g = group_rows(exam, prefixes)
        if g is None:
            continue
        _, inst, _, codes = g
        by_item = {i: c for c, i in codes.items()}
        shown = [q["item"] for q in seq if q["exam"] == exam and q.get("asked") and q.get("respondent") == "subject"
                 and q["item"] in by_item]
        missing = [by_item[i] for i in shown if i not in (ans.get(exam) or {})]
        if missing:
            out.setdefault(inst, []).extend(missing)
    return out


def carried(groups, ans, earlier):
    """[{"instrument", "items", "from"}] for each group the session lacks and the earlier sessions gave (the
    scorer read it from them): the observation it came from, None for a session finished before its answers were
    kept in the profile (descent.passage.CARRIED_OVER)."""
    out = []
    sources = (earlier or {}).get("_sources") or {}
    for exam, prefixes in groups:
        def has(src):
            return any(i.startswith(prefixes) for i in ((src or {}).get(exam) or {}))
        if has(ans) or not has(earlier):
            continue
        g = group_rows(exam, prefixes)
        if g is None:
            continue
        out.append({"instrument": g[1], "items": g[2], "from": sources.get(group_key(exam, prefixes))})
    return out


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
    """The Universal Profile store, opened per call (SQLite; one writer at a time).

    On PostgreSQL the connection is opened once and kept for the life of the process: each new connection
    across a network costs a handshake (TLS included), and a finish opens the store a dozen times. The server
    is one process and `self.lock` lets one request use the store at a time, so one connection is enough;
    PGConnection reopens it when the database drops it while idle. Every use ends with a rollback, as closing
    a connection did: what a use did not commit is discarded, and no transaction stays open between requests.
    A use that starts while another is open on the same thread (a read inside `batch()`) gets a connection of
    its own, as every use did before. SQLite is unchanged: a connection per use."""

    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()
        self._shared = None   # the one Store on PostgreSQL
        self._pid = None
        self._depth = 0
        self.connections_opened = 0   # connections this object made, and uses it served (the tests count them)
        self.opens = 0
        self._synced = None  # the store file last migrated and synced: done once per file, not per connection

    def _ident(self):
        try:
            return (os.stat(self.path).st_ino,)
        except (OSError, ValueError):
            return ()  # no file yet, or a database URL

    def _new_store(self):
        self.connections_opened += 1
        s = Store(self.path, sync=self._ident() != self._synced)
        self._synced = self._ident()
        return s

    @contextlib.contextmanager
    def open(self):
        with self.lock:
            self.opens += 1
            if adapter.dialect_of(self.path) != "postgres" or self._depth:
                s = self._new_store()
                try:
                    yield s
                finally:
                    s.close()
                return
            if self._shared is not None and self._pid != os.getpid():
                self._shared = None   # a forked copy: the connection belongs to the parent, do not use or close it
            if self._shared is None:
                self._shared = self._new_store()
                self._pid = os.getpid()
            s = self._shared
            self._depth += 1
            try:
                s._tx = False
                s.reg = preg.Registry(s.conn)   # the axis table as stored now: axes a rolled-back use registered are gone
                yield s
            except BaseException:
                s._tx = False
                self._end(s)
                raise
            else:
                self._end(s)
            finally:
                self._depth -= 1

    @staticmethod
    def _end(s):
        try:
            s.conn.rollback()
        except Exception:
            try:
                s.conn.reconnect()
            except Exception:
                pass

    def close(self):
        with self.lock:
            if self._shared is not None and self._pid == os.getpid():
                self._shared.close()
            self._shared = None

    def append(self, subject, module, doc):
        with self.open() as s:
            return s.append(subject, module, doc)

    def ingest(self, doc, **kw):
        with self.open() as s:
            return s.ingest(doc, **kw)

    def refresh_readings(self, subject):
        """Work the subject's readings out again into the readings table (uprofile/readings.py, docs/modules/profile.md,
        "Queries across profiles"), after a write that can change a reading. The readings table is a rebuildable copy that
        the app never reads, so a failure here never fails the request: the subject is marked stale in the table's own
        per-subject record (a rebuild picks it up) and the failure is logged. -> True when the rows were refreshed or the table is not there."""
        note = None
        try:
            with self.open() as s:
                note = preadings.refresh_or_mark(s.conn, subject, reg=s.reg)
        except Exception as e:  # the store could not even be opened
            note = "%s: %s" % (type(e).__name__, e)
            try:
                with self.open() as s:
                    preadings.mark_stale(s.conn, subject, note)
            except Exception:
                pass
        if note:
            with mclog.stage("profile.refresh_readings", subject=subject) as st:
                st.warn("readings table not refreshed, subject marked stale: %s" % note)
        return note is None

    def records(self, subject, module="consistency", role="record"):
        """The subject's observations of one role of `module`, oldest first: [{"observation", "values", "extra",
        "answers"}]; [] for an unknown subject. Role "record": Da'at's session records (one per finished session,
        and one more per explanation); "take" and "responses": a sphere's takes and answer sets."""
        with self.open() as s:
            return s.records(subject, module, role)

    def append_record(self, subject, module, doc, role="responses"):
        with self.open() as s:
            return s.append_record(subject, module, doc, role=role)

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

    def values(self, subject):
        """Every current profile value of the subject, {key: value}."""
        return self.values_of(self.snapshot(subject, None, strict=False))

    @staticmethod
    def values_of(snap):
        """Every current value of a snapshot (or None), {key: value}."""
        out = {}
        for b in ((snap or {}).get("modules") or {}).values():
            out.update(b.get("values") or {})
        return out

    def snapshot(self, subject, as_of=None, strict=False):
        """strict=False keeps keys the schema does not yet admit (the Borderline flags) in `values`,
        so the gather sees them; the JSON export uses strict=True."""
        if self._no_such_subject(subject):
            return None
        with self.open() as s:
            if s.conn.execute("SELECT 1 FROM subject WHERE uid = ?", (subject,)).fetchone() is None:
                return None
            return s.snapshot(subject, as_of, strict=strict)

    def _no_such_subject(self, subject):
        """True when a SQLite store is there and has no such subject, asked of the file with a read-only connection: opening
        the store (migrations, registry sync, views) to find nothing is most of the cost of a person's first answers. Any doubt
        (no file yet, no table yet, a busy file) is False: the store is opened as before. PostgreSQL always is."""
        if adapter.dialect_of(self.path) != "sqlite":
            return False
        try:
            conn = adapter.connect(self.path, readonly=True)
            try:
                return conn.execute("SELECT 1 FROM subject WHERE uid = ?", (subject,)).fetchone() is None
            finally:
                conn.close()
        except sqlite3.Error:
            return False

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
    rm = passage.readings_module(module)
    if rm is not None:  # the version of the reading functions it is scored under (TC3-18)
        obs.setdefault(VERSION_FIELD, rm.VERSION)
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
    from aacs import readings, scoring
    entry = scoring.score({"aacs": dict(_plain(ans["aacs"]), _at=at)}, observed_at=at, source="in_app")
    # the guard asks whether the reading function yields aacs.continuum from the take's answers (essence.md
    # section 9), not whether the take's values are empty: a take that keeps only its answers is still a take
    ess = passage.Essence(module="aacs", take=entry["observation"],
                          answers=passage.take_answers("aacs", entry))
    if scoring.KEY not in readings.work_out(ess):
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


def without_polar(snapshot):
    """The opened profile without the polar readings (group 7): they are readings of the opened profile, not what a scorer
    is handed (the scorer reads the keys it is mapped to, and is given what it was given before group 7)."""
    polar = passage.polar_keys()
    return dict(snapshot, modules={m: dict(b, values={k: v for k, v in (b.get("values") or {}).items() if k not in polar})
                                   if isinstance(b, dict) and b.get("values") else b
                                   for m, b in (snapshot.get("modules") or {}).items()})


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
        them; seq: the session's frozen sequence; prior_checks: Da'at's session records of the account's
        earlier finished sessions, oldest first (the subject's current consistency combines them with this
        session's record: consistency.readings.combined).
        -> {"consistency": this session's result or None, "scored": [modules], "errors": {module: message}}
        Idempotent per session for a given `at`: a stage whose observations are already stored (a
        finish that was interrupted and is retried) is not scored again."""
        with mclog.run(sid), mclog.stage("pipeline.run", inp=ans, subject=subject) as st:
            res = self._run(subject, sid, ans, responses, at, earlier, seq, prior_checks)
            st.set(out={"scored": res["scored"], "not_scored": sorted(res["errors"])})
            for m, e in sorted(res["errors"].items()):
                st.warn("%s: %s" % (m, e))
            return res

    def store_consistency(self, subject, checks, oid_tail, at, store=None):
        """Append the subject's current consistency: the combination of the session records `checks` (oldest
        first, in the order their sessions finished; consistency.readings.combined) as one take with id
        consistency-<oid_tail>. Never a copy of one session's take, so neither a later session nor an
        explanation of an earlier one hides what another session compared. The take keeps no copy of the
        answers (TC3-12), and only what is not worked out when the vessel is opened (group 1 of the Build plan):
        the combined comparisons, divergences and ask-once record, which the owner's question Q4 keeps stored, with
        the check's observation and side block. The counts and scores are worked out from them on opening
        (consistency.readings.work_out); the keys nothing reads are not stored (descent.passage.stored_part reads
        both sets from the registry). store: the batch to write in (default: a transaction of its own).
        -> the combined result, every value included."""
        doc = creadings.combined(json.loads(json.dumps(checks)), self.registry())
        doc["observation"]["observed_at"] = at
        (doc.get("extra") or {}).pop("filled_responses", None)
        doc = _finish(doc, "consistency", oid_tail, at)
        take = json.loads(json.dumps(doc))
        take["values"] = passage.stored_part("consistency", take)
        (store or self.store).append(subject, "consistency", take)
        return doc

    def store_session_record(self, subject, record, ordered, oid_tail, at):
        """Store Da'at's session record `record` (consistency.readings.make_record) and, in the same
        transaction, the current consistency combined from `ordered`: every session's record, oldest first,
        `record` in its session's place. -> the combined result."""
        with self.store.batch() as b:
            b.append_record(subject, "consistency", record)
            return self.store_consistency(subject, list(ordered), oid_tail, at, store=b)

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
                        # Da'at's session record (no copy of the answers, TC3-12) and the combined consistency
                        rec = creadings.make_record(check, sid, at)
                        self.store_session_record(subject, rec, list(prior_checks or []) + [rec], sid, at)
                except Exception as e:
                    errors["consistency"] = "%s: %s" % (type(e).__name__, e)
        raadsr_in = check or {"extra": {"filled_responses": filled}}
        jobs = []
        if filled.get("qcae"):
            jobs.append(("qcae", lambda: [score_qcae(ans, filled, at, earlier)]))
        if filled.get("raadsr") and any(k.isdigit() for k in filled["raadsr"]):
            jobs.append(("raadsr", lambda: [score_raadsr(raadsr_in, at)]))
        if filled.get("soir"):
            jobs.append(("soir", lambda: [score_soir(filled, at, self.store.values(subject))]))
        if filled.get("pasq") or "pasqb" in ans or "pas_wechsler" in ans or pas_supplement_answers(ans):
            jobs.append(("pas", lambda: score_pas(ans, filled, at, self._pas_prior(subject), seq)))
        if "anima_animus" in ans or "type_modes" in ans:
            jobs.append(("anima_animus", lambda: [score_anima_animus(ans, at, seq)]))
        if "aacs" in ans:
            jobs.append(("aacs", lambda: [score_aacs(ans, at)]))
        # the session's answers as answer rows, each filed under its sphere; fills from "About you" as pointers
        subj = self._block(subject, "subject")
        filed = file_answers(ans, sid, subj)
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
                # the profile as stored: the pointers of a finished group's takes are followed in it (stored_part)
                view = self._view(subject, module) if module in passage.DROP_REMOVED else None
                with self.store.batch() as b:
                    sets = self._keep_answers(module, entries, filed, ans, seq, earlier, check, sid, at, subj)
                    # a module that replays its takes (PAS) stores no reading only when the replay over the stored takes
                    # and this session's answers gives what its scorer made (descent.passage.session_exact)
                    done = []
                    for n, entry in enumerate(entries):
                        keys_only = entry.pop("_keys_only", False)
                        done.append((entry if keys_only else _finish(entry, module, sid + ("" if n == 0 else "-%d" % n), at),
                                     keys_only))
                    differ = []
                    try:
                        exact = passage.session_exact(module, view, done, sets, differ) if module in passage.DROP_REMOVED else True
                    except Exception as e:  # the replay reads files outside the take (a definition): not shown, so not left out
                        exact, differ = False, ["%s: %s" % (type(e).__name__, e)]
                    if not exact:
                        mclog.emit("pipeline.not_exact", level=logging.WARNING, module=module, session=sid, keys=differ)
                    for entry, keys_only in done:
                        if keys_only:
                            self._append_keys(subject, module, sid, entry, at, store=b, exact=exact)
                        else:
                            b.append(subject, module, self.essence_only(module, entry, view, subj, exact))
                    for doc in sets:  # answers given where the sphere has no take in this session (C23)
                        b.append_record(subject, module, doc, role="responses")
            except Exception as e:
                errors[module] = "%s: %s" % (type(e).__name__, e)
                continue
            if entries:
                scored.append(module)
        self._ptarousal_set(subject, sid, filled, filed, ans, seq, at, errors)
        bl_taken = "borderline_pas" in ans or "paibor" in ans
        # Re-scored only when a module that descends to Tiferet changed (docs/VISION.md, seventeenth statement):
        # never because of SOI-R or Anima / Animus, which lie below it.
        reach = passage.reaching("borderline")  # read from tree.json and the registry, Tiferet's own module among them
        descended = [m for m in scored if m in reach and m != "borderline"]
        if self.store.stored(subject, "borderline", "borderline-%s" % sid):
            scored.append("borderline")
        elif bl_taken or (self.cfg.borderline_auto and descended and self._has(subject, "borderline")):
            try:
                snap = self.store.snapshot(subject, None, strict=False) or {"as_of": at[:10], "modules": {}}
                # Tiferet takes in what descends to it (essence.md section 2.2, M2; X24 of docs/OPEN-ITEMS.md): the profile
                # opened at the finish date for the spheres that reach it (Chokhmah, Binah, Chesed, Gevurah and itself), the
                # readings each worked out by its home function. SOI-R and Anima / Animus lie below Tiferet and are not in it.
                snap = without_polar(passage.open_snapshot(dict(snap, as_of=at[:10]), at[:10], reach))
                mod = mclog.call("pipeline.score.borderline", score_borderline, ans, snap, at, earlier)
                self._keep_answers("borderline", [mod], filed, ans, seq, earlier, check, sid, at, subj)
                mod = _finish(mod, "borderline", sid, at)
                # a take stores its answers, the feed switches and the coordinate, and no reading its own answers give
                # back (Build plan group 6); the profile as stored is given, for the groups it carried over from an earlier take
                mod = self.essence_only("borderline", mod, self._view(subject, "borderline"), subj)
                self.store.append(subject, "borderline", mod)
                scored.append("borderline")
            except Exception as e:
                errors["borderline"] = "%s: %s" % (type(e).__name__, e)
        return {"consistency": check, "scored": scored, "errors": errors}

    def _keep_answers(self, module, entries, filed, ans, seq, earlier, check, sid, at, subj=None):
        """Give each of a module's entries (its takes, in the order they are stored) the answers it keeps as its
        essence, and the bookkeeping that goes with them (Build plan, step 0b): answer rows (`answers`), the groups
        its session lacked and carried over from an earlier observation (descent.passage.CARRIED_OVER) and the
        carry-over items it left unanswered (UNANSWERED). The readings are still stored beside them, so each group
        of the Build plan can prove its readings equal the stored values first. -> the answer sets to store
        ([doc]): PAS supplements given without a PAS take. QCAE, SOI-R and AACS keep their answers in their side
        block, which the store files as answer rows (uprofile.ingest.RESPONSE_MAPS)."""
        rows = filed.get(module) or {}
        sets = []

        def mark(entry, groups):
            obs = entry.setdefault("observation", {})
            c = carried(groups, ans, earlier)
            if c:
                obs[passage.CARRIED_OVER] = c
            u = unanswered(seq, ans, groups)
            if u:
                obs[passage.UNANSWERED] = u
        if module == "qcae":
            mark(entries[0], EARLIER_GROUPS[:1])
        elif module == "raadsr":
            own = dict(rows.get("RAADS-R") or {})
            own.update(self._cover_pointers(entries[0], ans, sid, check, subj))
            if own:
                entries[0]["answers"] = {"RAADS-R": own}
        elif module == "anima_animus":
            if rows:  # the session's answers, the "About you" fills as pointers (the scorer's own are as given)
                entries[0]["answers"] = dict(rows)
        elif module == "borderline":
            if rows:
                entries[0]["answers"] = dict(rows)
            mark(entries[0], EARLIER_GROUPS[1:])
        elif module == "pas":
            first = {i: rows[i] for i in ("pasq", "pasqb") if rows.get(i)}
            wech = {i: rows[i] for i in ("pas_wechsler",) if rows.get(i)}
            sup = {i: rows[i] for i in PAS_SUPPLEMENT_BLOCKS if rows.get(i)}
            takes = [e for e in entries if not e.get("_keys_only")]
            for e in takes:
                own = dict(wech if (e.get("observation") or {}).get("test_form") else first)
                if e is takes[-1]:
                    own.update(sup)  # the supplements are folded into the last take
                if own:
                    e["answers"] = own
            if sup and not takes:
                obs = {"observation_id": "pas-%s-set" % sid, "observed_at": at, "rater": "self", "source": "in_app",
                       "instrument": "PASQ supplements (pasqbs, pasqc draft)", "session": sid,
                       VERSION_FIELD: passage.readings_module("pas").VERSION}
                for e in entries:
                    poles = (((e.get("extra") or {}).get("supplement") or {}).get("pasqbs") or {}).get("primitive_poles")
                    if poles:  # the pole each pasqbs dimension was worded from
                        obs["pasqbs_poles"] = dict(poles)
                sets.append({"observation": obs, "answers": sup})
        return sets

    def _view(self, subject, module):
        """The profile as stored, for following pointers when a take of `module` is stored: the snapshot, with the
        module's answer sets (role "responses") where its block lacks them. A module with answers but no take yet
        (QCAE's perspective under arousal, given in a session of another exam) has no block in the snapshot, and the
        take that carries the group over points to that set."""
        snap = self.store.snapshot(subject, None, strict=False) or {"modules": {}}
        sets = self.store.records(subject, module, "responses")
        if sets:
            snap = dict(snap, modules=dict(snap.get("modules") or {}))
            block = dict(snap["modules"].get(module) or {})
            block["answer_sets"] = block.get("answer_sets") or sets
            snap["modules"][module] = block
        return snap

    def essence_only(self, module, entry, view=None, subj=None, exact=True):
        """The take a finished group of the Build plan stores (the module is in descent.passage.DROP_REMOVED): its
        answers, essence, bookkeeping and pointers, and no reading its home function works out equal from them
        (descent.passage.stored_part, which reads the keys from the registry). A module whose group is not done keeps
        its take as it is. The take has been through `_finish`, so it records the version of its functions (the
        readings come back in the form the store reads them in only for a take that records it). view: the profile as
        stored, where the take's pointers are followed; subj: the subject's block, for the pointers to "About you".
        A side block's second copy of an answer held elsewhere (the module's SECOND_COPIES in readings.py) is not
        written when the opening gets the same answers without it (X21, statement 28). A module that replays its takes
        (PAS) leaves out its removed keys, every reading its function works out (the key observations a take would give
        some of them go with them, and their key metadata: X22 (ii), group 5b) and the side-block fields that repeat a
        value the take holds (SIDE_BLOCK_COPIES), when the replay gives what its scorer made for the whole session
        (`exact`, descent.passage.session_exact); else it keeps the take as the scorer made it. -> entry."""
        if module not in passage.DROP_REMOVED:
            return entry
        obs = entry.setdefault("observation", {})
        facts = self._about_you_facts(module, entry, subj)
        if facts:
            obs[passage.FACTS_FROM] = facts
        self._drop_copies(module, entry, view)
        if getattr(passage.readings_module(module), "EARLIER_TAKES", False):
            if exact:
                passage.drop_side_copies(module, entry)
                km = entry.get("key_meta") or {}
                # a reading its function works out leaves the take, and with it the key metadata a key observation of it
                # would carry (X22 (ii)); a removed key is never stored. A reading the registry marks not_made stays
                # (a session with no take stores its supplements' key observations: _append_keys)
                entry["values"] = {k: v for k, v in (entry.get("values") or {}).items()
                                   if not passage.removed_key(module, k) and not passage.worked_out_key(module, k)}
                if km:
                    entry["key_meta"] = {k: v for k, v in km.items() if k in entry["values"]}
        else:
            entry["values"] = passage.stored_part(module, entry, view)
        return entry

    @staticmethod
    def _drop_copies(module, entry, view=None):
        """Leave out of a new take's side block each field the module names in SECOND_COPIES (readings.py) that is a
        second copy of answers held in the take's answer rows or in the observation it carried them over from: only
        when the answers the opening reads without the field are the same as the field's (the module's
        `same_answers(field, copy, rows, take)`, else equal rows). A field that cannot be shown the same stays.
        The side block of a take stored before this is read as it always was (passage._own_answers)."""
        rm = passage.readings_module(module)
        extra = entry.get("extra") or {}
        for f in getattr(rm, "SECOND_COPIES", ()):
            if f not in extra:
                continue
            trial = dict(entry, extra={k: v for k, v in extra.items() if k != f})
            inst = rm.SIDE_BLOCK_ANSWERS.get(f) or rm.INSTRUMENT
            rows = passage.take_answers(module, trial, view).get(inst) or {}
            same = getattr(rm, "same_answers", None)
            if same is not None:
                ok = same(f, extra[f], rows, trial)
            else:
                ok = isinstance(extra[f], dict) and bool(extra[f]) and \
                    {str(k): passage._answer(v) for k, v in extra[f].items()} == {str(k): v for k, v in rows.items()}
            if ok:
                extra.pop(f)

    @staticmethod
    def _about_you_facts(module, entry, subj):
        """{profile key: observation id} of the "About you" answers a take's readings are made with, for a module whose
        reading function names them (readings.FACT_KEYS): each is the observation that holds the answer now (a pointer,
        never a copy). None when the take was made without the first of them (no birth date, so no norm position)."""
        rm = passage.readings_module(module)
        keys = getattr(rm, "FACT_KEYS", None)
        if not keys:
            return None
        out = {}
        for k in keys:
            p = about_you_pointer(k, subj)
            if p:
                out[k] = p[passage.POINTER]["observation_id"]
        return out if keys[0] in out else None

    @staticmethod
    def _cover_pointers(entry, ans, sid, check, subj):
        """Pointers for the RAADS-R cover fields filled from another record (TC3-11): the gender from the Anima /
        Animus gender identity (that take's row, which may itself point to "About you"), the age from the birth
        date. The cover's own values stay in the side block as now."""
        cover = (entry.get("extra") or {}).get("cover") or {}
        via = {(r.get("exam"), r.get("item")): r.get("overlap")
               for r in (((check or {}).get("values") or {}).get("consistency.asked_once") or [])}
        out = {}
        if cover.get("gender_from") == "anima_animus.gender_identity":
            v = via.get(("raadsr", "cover.gender")) or "ask-once"
            if "gender_identity" in (ans.get("anima_animus") or {}):
                out["cover.gender"] = {passage.POINTER: {"observation_id": "anima_animus-%s" % sid,
                                                         "instrument": "anima_animus", "item": "gender_identity",
                                                         "via": v}}
            else:
                p = about_you_pointer("subject.gender_identity", subj)
                if p:
                    p[passage.POINTER]["via"] = v
                    out["cover.gender"] = p
        if cover.get("age_from") == "jyotish.birth_date":
            p = about_you_pointer("subject.birth.date", subj)
            if p:
                p[passage.POINTER]["via"] = via.get(("raadsr", "cover.age")) or "ask-once"
                out["cover.age"] = p
        return out

    def _ptarousal_set(self, subject, sid, filled, filed, ans, seq, at, errors):
        """Perspective under arousal answered in a session with no QCAE take: an answer set of QCAE (role
        "responses", C23), from which a later QCAE take carries the group over (section 5, rule 4)."""
        group = EARLIER_GROUPS[0]
        g = group_rows(*group)
        rows = ((filed.get("qcae") or {}).get(g[1]) or {}) if g else {}
        oid = "qcae-%s-set" % sid
        if filled.get("qcae") or not rows or self.store.stored(subject, "qcae", oid):
            return
        obs = {"observation_id": oid, "observed_at": at, "rater": "self", "source": "in_app",
               "instrument": "QCAE perspective under arousal", "session": sid,
               VERSION_FIELD: passage.readings_module("qcae").VERSION}
        u = unanswered(seq, ans, [group])
        if u:
            obs[passage.UNANSWERED] = u
        try:
            with self.store.batch() as b:
                b.append_record(subject, "qcae", {"observation": obs, "answers": {g[1]: rows}}, role="responses")
        except Exception as e:
            errors["qcae"] = "%s: %s" % (type(e).__name__, e)

    def _block(self, subject, module):
        snap = self.store.snapshot(subject, None, strict=False)
        return ((snap or {}).get("modules") or {}).get(module)

    def _pas_prior(self, subject):
        """The PAS block the scorer is handed: the profile's current block, as the profile shows it (the opened block, which is
        the stored block with the readings a new take no longer stores worked out and a key observation a later take covers left
        out: descent.gather.as_of_view), with every key of the stored block the opened one lacks (a removed key of an old take),
        and the readings a take no longer stores that the opened block lacks, made again from the stored takes and answers
        (descent.passage.shown_block). The key metadata of the keys a key observation of an earlier take would have given is
        taken from that replay too, where its value is the one the block holds: the scorer reads which keys outlive a take
        (pas.supplement._after). The opened values win over the stored ones; a key only the stored block holds is added, so that a profile whose replay
        differs from what it stored (a session stored in full after pipeline.not_exact, an old take followed by a PASQB-only
        session) hands the scorer what it was handed before group 5. A replay that cannot run (a definition the readings read is missing)
        leaves the stored block."""
        block = self._block(subject, "pas")
        try:
            view = self._view(subject, "pas")
            shown = passage.shown_block("pas", view)
            pas = (view.get("modules") or {}).get("pas")
            opened = None
            if pas:  # the profile as it is shown, for the one module (its answers hold no pointer)
                opened = passage.open_snapshot(dict(view, modules={"pas": pas}), None, {"pas"})["modules"].get("pas")
        except Exception as e:
            mclog.emit("pipeline.prior_not_replayed", level=logging.WARNING, module="pas",
                       error="%s: %s" % (type(e).__name__, e))
            return block
        if shown is None:  # no take or answer set records readings_version: every take holds its readings, as stored
            return block
        if opened is None:  # no block and no answer set to open: the replay has nothing either
            return block
        values = dict((block or {}).get("values") or {})
        polar = passage.polar_keys()  # the polar shares are readings of the opened profile (group 7), not PAS scoring: not handed over
        values.update({k: v for k, v in opened["values"].items() if k not in polar})
        meta = dict(opened.get("key_meta") or {})
        for k, v in (shown.get("values") or {}).items():
            if k not in values:
                values[k] = v
            if k not in meta and k in (shown.get("key_meta") or {}) and values[k] == v:
                meta[k] = shown["key_meta"][k]
        return dict(block or {}, values=values, key_meta=meta)

    def _append_keys(self, subject, module, sid, entry, at, store=None, exact=True):
        """Store the readings of a take-less entry (a session that gave the supplements alone) as key observations: none that
        is removed, and, when the session is exact (the replay gives them back, the answer set holding the answers), none
        the module's function works out unless the registry marks it kept_stored (`passage.key_observation_kept`): those
        key observations give the profile its block for the module when no take does, and are stored as the scorer made them."""
        from pas.supplement import key_observations
        items = []
        for k, v, meta in key_observations(entry):
            if passage.removed_key(module, k):  # a removed key is never stored
                continue
            if exact and passage.worked_out_key(module, k) and not passage.key_observation_kept(module, k):
                continue
            meta = dict(meta, observation_id="%s-%s-%s" % (module, sid, k))
            meta.pop("retake_count", None)
            meta.setdefault("observed_at", at)
            items.append((k, v, meta))
        return (store or self.store).append_keys(subject, module, items)

    def _has(self, subject, module):
        snap = self.store.snapshot(subject, None, strict=False)
        return bool(snap and module in snap.get("modules", {}))

    @mclog.traced("pipeline.explain", arg=None, inp=lambda a, k: {"divergence": a[4] if len(a) > 4 else None})
    def explain(self, subject, sid, check, div_id, text, n, before=(), after=(), finished_at=None):
        """The explanation goes into the session's own record (`check`: its latest session record, or for a
        session finished before session records were kept, the runner's copy of its check). It is stored as a
        new session record of that session; the subject's current consistency is then combined again from every
        finished session's record in their order (before: the earlier sessions', after: the later ones'), so
        the session keeps its place and a later session's comparisons stay current. -> the new record."""
        res = ccheck.explain(check, div_id, text)
        at = now_iso()
        # a random tag: a divergence explained again is a new observation, not the n-th one again
        tail = "x%d-%s" % (n, uuid.uuid4().hex[:8])
        xid = "%s-%s" % (sid, tail)
        fin = finished_at or (check.get("observation") or {}).get(creadings.FINISHED) \
            or (check.get("observation") or {}).get("observed_at")
        rec = creadings.make_record(res, sid, fin, oid=creadings.record_id(sid, tail), observed_at=at)
        self.store_session_record(subject, rec, list(before) + [rec] + list(after), xid, at)
        return rec

    # ---- birth data -> subject.*, then the Babylonian reading and, with time and place, Jyotish ---
    @mclog.traced("pipeline.birth", arg=None,
                  inp=lambda a, k: {"time_known": bool(a[2].get("time")), "place_known": a[2].get("lat") is not None}
                  if len(a) > 2 else None,
                  out=lambda r: {"chart": r["chart"].split(":", 1)[0], "chart_level": r["chart_level"]})
    def birth_subject(self, subject, b, at=None):
        """Store the birth record b as the subject.birth.* take, the one store of the birth data (the runner's
        `birth` table is a record of the request, read by nothing downstream). The take carries every
        subject.birth.* key the record has, so it replaces earlier birth data; a key the record lacks that an
        earlier version stored as a key observation gets a null key observation over it, in the same
        transaction. Raises when the store refuses; then nothing is written. at: the time of the take (default
        now). -> the take's observation id, which the chart takes point to (essence.md section 1.4, C3)."""
        at = at or now_iso()
        vals = {k: b[f] for k, f in BIRTH_KEY_FIELDS.items() if b.get(f) not in (None, "")}
        tag = uuid.uuid4().hex[:8]
        meta = {"rater": "self", "source": "in_app", "instrument": "birth data"}
        oid = "subject-birth-%s-%s" % (at, tag)
        with self.store.batch() as s:
            s.append(subject, "subject", {"observation": dict(meta, observation_id=oid, observed_at=at), "values": vals})
            # read inside the transaction: the key observations that still outlive the new take
            block = ((s.snapshot(subject, None, strict=False) or {}).get("modules") or {}).get("subject") or {}
            stale = [k for k in (block.get("key_meta") or {})
                     if k.startswith("subject.birth.") and block["values"].get(k) is not None and k not in vals]
            if stale:
                s.append_keys(subject, "subject", [
                    (k, None, dict(meta, observation_id="subject-birth-%s-%s-%s" % (k.rsplit(".", 1)[1], at, tag),
                                   observed_at=at)) for k in stale])
        return oid

    def birth(self, subject, b, engine_tz=None, at=None, birth_observation=None, sources=None):
        """Computes the readings of the birth record b (stored first with birth_subject): the Babylonian
        reading from whatever is given (date; date and zone; date and place; date, time and place), and
        Jyotish as well when the time and the place are known. The two complement each other
        (implementation_plan.md D7). -> {"chart": the leading reading, "jyotish" when computed, else
                  "babylonian", else the status of the one that was due ("not run: ..." | "failed: ..."),
                 "chart_level": "full" | "date" | "date_place" | None (the leading reading's input level),
                 "charts": the readings computed, leading first (e.g. ["jyotish", "babylonian"]),
                 "jyotish": "computed" | "not run: ...", "babylonian": "computed" | "not run: ..." | "failed: ...",
                 "watch": the Babylonian engine's watch of the birth ({part, watch}) or None}
        A Jyotish failure is returned in `jyotish` (the Babylonian take is stored before it), a Babylonian
        failure in `babylonian`. engine_tz: the --tz for the engines when it differs
        from the IANA zone (birthtime.engine_tz). at: the time of the subject take. birth_observation: the
        subject.birth observation the engines run on (birth_subject's id); each chart take keeps it as a pointer
        (its observation field `birth_observation`, essence.md section 1.4, C3). sources: how many sources agree on
        the birth time, kept on the Jyotish take."""
        at = at or now_iso()
        place = b.get("lat") is not None and b.get("lon") is not None
        bab, level, watch = self._babylonian(subject, b, at, engine_tz, birth_observation)
        bab_ok = bab == "babylonian"
        bab_status = "computed" if bab_ok else bab
        if b.get("time") and place:
            try:
                jy = self._jyotish(subject, b, at, engine_tz, birth_observation, sources)
            except Exception as e:  # reported; the Babylonian take of this entry is stored already
                jy = "failed: %s: %s" % (type(e).__name__, e)
            except SystemExit as e:  # the engine's argument checks exit
                jy = "failed: %s" % e
            ok = jy == "computed"
            charts = (["jyotish"] if ok else []) + (["babylonian"] if bab_ok else [])
            chart = charts[0] if charts else jy
            return {"chart": chart, "chart_level": "full" if charts else None, "charts": charts,
                    "jyotish": jy, "babylonian": bab_status, "watch": watch}
        why = ("birth time and place unknown" if not (b.get("time") or place)
               else "birth time unknown" if not b.get("time") else "birth place unknown")
        jy = "not run: %s" % why + ("; Babylonian reading computed" if bab_ok else "")
        return {"chart": bab, "chart_level": level, "charts": ["babylonian"] if bab_ok else [], "jyotish": jy,
                "babylonian": bab_status, "watch": watch}

    def _jyotish(self, subject, b, at, engine_tz=None, birth_observation=None, sources=None):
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
        if birth_observation:
            opts["birth_observation"] = birth_observation
        if b.get("time_uncertainty_min") is not None:
            opts["uncertainty_min"] = b["time_uncertainty_min"]
        if sources is not None:
            opts["sources"] = sources
        self.store.ingest(doc, kind="jyotish", subject_id=subject, **opts)
        return "computed"

    def _babylonian(self, subject, b, at, engine_tz=None, birth_observation=None):
        """The Babylonian engine (docs/modules/babylonian.md) on what is given: --date, --tz when a zone
        is known, --lat/--lon with a place, --time with a zone or a place (with a place the full level;
        with a zone and no place the date level read at that instant). Ingested as kind "babylonian".
        -> (chart status, input level or None, the watch or None)."""
        if not self.cfg.babylonian_drv:
            return "not run: MC_BABYLONIAN_DRV is not set", None, None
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
            self.store.ingest(doc, kind="babylonian", subject_id=subject, observed_at=at,
                              **({"birth_observation": birth_observation} if birth_observation else {}))
        except Exception as e:
            return "failed: %s: %s" % (type(e).__name__, e), None, None
        except SystemExit as e:  # the engine's argument checks exit (argparse writes the reason to stderr)
            lines = err.getvalue().strip().splitlines()
            return "failed: %s" % (lines[-1] if lines else e), None, None
        return "babylonian", doc.get("input_level"), doc.get("watch")

    def clear_chart(self, subject, module, reason):
        """Birth data entered without a chart of `module` (jyotish or babylonian) computed for it (input
        missing, engine not set up or failed): a take with no values becomes the current take, so the
        reading of the earlier birth data is not shown as this one's. Nothing when there is none."""
        cur = self._block(subject, module)
        # the current chart take holds a reading when it keeps its essence (its values) or answers: a cleared take
        # holds neither (essence.md section 9: a guard tests what the take keeps, not only its values)
        if not (cur and (cur.get("values") or cur.get("answers"))):
            return False
        at = now_iso()
        self.store.append(subject, module, {
            "observation": {"observation_id": "%s-cleared-%s-%s" % (module, at, uuid.uuid4().hex[:8]), "observed_at": at,
                            "rater": "computed", "source": "in_app", "instrument": "birth data",
                            "%s_status" % module: reason[:200]},
            "values": {}})
        return True

