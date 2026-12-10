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
PAS_SUPPLEMENT_BLOCKS = ("pasqbs", "pasqc")  # scored by modules/pas (supplement.py)


def _plain(block):
    return {i: a["answer"] for i, a in block.items()}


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


def score_soir(filled, at):
    from soir import observe
    return observe.build({"responses": {i: (a["answer"] if isinstance(a, dict) else a) for i, a in filled["soir"].items()},
                          "observed_at": at, "source": "in_app"})


def pas_supplement_answers(ans):
    """pasqbs / pasqc answers from the borderline_pas exam: {block: {item id: answer}}."""
    out = {}
    for i, a in (ans.get("borderline_pas") or {}).items():
        b = i.split(".", 1)[0]
        if b in PAS_SUPPLEMENT_BLOCKS:
            out.setdefault(b, {})[i] = a["answer"]
    return out


def score_pas(ans, filled, at, prior=None):
    """-> list of modules.pas entries. prior: the profile's current modules.pas block. pasqbs and pasqc
    (docs/modules/pas-scorer.md, PASQ supplements) are folded into the last entry, which becomes the
    current take; with no PAS take in the session they come back as one entry marked `_keys_only`,
    to be stored as key observations so the current take keeps its values."""
    from pas import observe
    sup = pas_supplement_answers(ans)
    inps = []
    inp = {"kind": "pasq", "source": "in_app", "observed_at": at}
    if filled.get("pasq"):
        inp["primitive"] = {"answers": {i: (a["answer"] if isinstance(a, dict) else a) for i, a in filled["pasq"].items()}}
    if "pasqb" in ans:
        from exams import load
        x = load("pasqb")
        order = {i["id"]: i["order"] for i in x["items"]}
        b = _plain(ans["pasqb"])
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
        # the items were worded from the profile's primitive poles when they were shown (runner `fills`)
        pv = (prior or {}).get("values") or {}
        last["pasqbs"] = {"answers": sup["pasqbs"],
                          "primitive_poles": {d: pv["pas.%s.primitive" % d] for d in ("ei", "rf", "au")
                                              if pv.get("pas.%s.primitive" % d)}}
    out = [observe.score(i) for i in inps]
    if keys_only:
        if out[0] is None:
            return []
        out[0]["_keys_only"] = True
    return [e for e in out if e is not None]  # observe.score gives None for an input with nothing to score


def score_anima_animus(ans, at):
    from anima_animus.scorer import score
    from exams import load
    routing = {i["id"] for i in load("anima_animus")["items"] if i["block"] == "routing"}
    raw = {"anima_animus": {"_at": at}, "jungian": {"_at": at}}
    for exam in ("anima_animus", "type_modes"):
        for i, a in (ans.get(exam) or {}).items():
            raw["anima_animus" if i in routing else "jungian"][i] = a["answer"]
    if len(raw["jungian"]) == 1:
        del raw["jungian"]
    block = score(raw)
    return block


def score_borderline(ans, snapshot, at):
    from borderline import scorer
    # The scorer reads the dcs, icd11bp and bollas blocks; ptarousal goes to QCAE; pasqbs and pasqc go
    # to the PAS scorer (score_pas), which runs first, so the feeds see their keys.
    items = {i: a["answer"] for i, a in (ans.get("borderline_pas") or {}).items()
             if i.split(".", 1)[0] in BORDERLINE_BLOCKS}
    mod = scorer.score({"items": items, "observed_at": at} if items else {}, snapshot, observed_at=at)
    ex = mod.get("extra") or {}
    # Keys the profile schema does not admit yet stay in extra; the store's registry has them, so
    # they are stored as values (docs/modules/borderline-scorer.md 6-7).
    for k, v in list((ex.get("flags") or {}).items()) + list((ex.get("keys_outside_schema") or {}).items()):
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

    def run(self, subject, sid, ans, responses, at=None, earlier=None):
        """ans: {exam: {item: {answer, ...}}} (runner ids); responses: consistency format; earlier:
        answers from the account's earlier sessions that a scorer reads when this session lacks them.
        -> {"consistency": result or None, "scored": [modules], "errors": {module: message}}
        Idempotent per session for a given `at`: a stage whose observations are already stored (a
        finish that was interrupted and is retried) is not scored again."""
        with mclog.run(sid), mclog.stage("pipeline.run", inp=ans, subject=subject) as st:
            res = self._run(subject, sid, ans, responses, at, earlier)
            st.set(out={"scored": res["scored"], "not_scored": sorted(res["errors"])})
            for m, e in sorted(res["errors"].items()):
                st.warn("%s: %s" % (m, e))
            return res

    def _run(self, subject, sid, ans, responses, at=None, earlier=None):
        at = at or now_iso()
        scored, errors, check = [], {}, None
        if responses:
            check = mclog.call("pipeline.consistency", self.consistency, responses, at)
            check["observation"]["observation_id"] = "consistency-%s" % sid
            try:
                if not self.store.stored(subject, "consistency", "consistency-%s" % sid):
                    self.store.append(subject, "consistency", _finish(json.loads(json.dumps(check)), "consistency", sid, at))
            except Exception as e:
                errors["consistency"] = "%s: %s" % (type(e).__name__, e)
        filled = (check or {}).get("extra", {}).get("filled_responses", {})
        jobs = []
        if filled.get("qcae"):
            jobs.append(("qcae", lambda: [score_qcae(ans, filled, at, earlier)]))
        if filled.get("raadsr") and any(k.isdigit() for k in filled["raadsr"]):
            jobs.append(("raadsr", lambda: [score_raadsr(check, at)]))
        if filled.get("soir"):
            jobs.append(("soir", lambda: [score_soir(filled, at)]))
        if filled.get("pasq") or "pasqb" in ans or "pas_wechsler" in ans or pas_supplement_answers(ans):
            jobs.append(("pas", lambda: score_pas(ans, filled, at, self._block(subject, "pas"))))
        if "anima_animus" in ans or "type_modes" in ans:
            jobs.append(("anima_animus", lambda: [score_anima_animus(ans, at)]))
        for module, job in jobs:
            if self.store.stored(subject, module, "%s-%s" % (module, sid)):
                scored.append(module)  # stored by an earlier, interrupted finish of this session
                continue
            try:
                entries = [e for e in mclog.call("pipeline.score." + module, job) if e is not None]
            except Exception as e:  # one scorer's refusal does not lose the others
                errors[module] = "%s: %s" % (type(e).__name__, e)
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
        bl_taken = "borderline_pas" in ans
        if self.store.stored(subject, "borderline", "borderline-%s" % sid):
            scored.append("borderline")
        elif bl_taken or (self.cfg.borderline_auto and scored and self._has(subject, "borderline")):
            try:
                snap = self.store.snapshot(subject, None, strict=False) or {"as_of": at[:10], "modules": {}}
                mod = mclog.call("pipeline.score.borderline", score_borderline, ans, snap, at)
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

    def _has(self, subject, module):
        snap = self.store.snapshot(subject, None, strict=False)
        return bool(snap and module in snap.get("modules", {}))

    @mclog.traced("pipeline.explain", arg=None, inp=lambda a, k: {"divergence": a[4] if len(a) > 4 else None})
    def explain(self, subject, sid, check, div_id, text, n):
        res = ccheck.explain(check, div_id, text)
        doc = json.loads(json.dumps(res))
        doc["observation"]["observed_at"] = now_iso()
        # a random tag: a divergence explained again is a new observation, not the n-th one again
        xid = "%s-x%d-%s" % (sid, n, uuid.uuid4().hex[:8])
        self.store.append(subject, "consistency", _finish(doc, "consistency", xid, doc["observation"]["observed_at"]))
        return res

    # ---- birth data -> subject.* and Jyotish -------------------------------------------------------
    @mclog.traced("pipeline.birth", arg=None, inp=lambda a, k: {"time_known": bool(a[2].get("time")) if len(a) > 2 else None})
    def birth(self, subject, b, engine_tz=None):
        """b: the birth record (server/examrunner/app.py put_birth). One subject take with every
        subject.birth.* key the record has (a key the record lacks is absent, so the take replaces
        earlier birth data), then the Jyotish chart when the time is known. engine_tz: the --tz for
        the engine when it differs from the IANA zone (birthtime.engine_tz)."""
        at = now_iso()
        vals = {"subject.birth.date": b["date"], "subject.birth.place": b["place_name"],
                "subject.birth.lat": b["lat"], "subject.birth.lon": b["lon"], "subject.birth.tz": b["tz"]}
        if b.get("time"):
            vals["subject.birth.time"] = b["time"]
        for k in ("time_uncertainty_min", "geonameid", "utc", "utc_offset", "offset_source", "time_check"):
            if b.get(k) is not None:
                vals["subject.birth." + k] = b[k]
        self.store.append(subject, "subject", {"observation": {"observation_id": "subject-birth-%s-%s" % (at, uuid.uuid4().hex[:8]), "observed_at": at,
                                                               "rater": "self", "source": "in_app", "instrument": "birth data"},
                                               "values": vals})
        if not b.get("time"):
            return "not run: birth time unknown"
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

    def clear_jyotish(self, subject, reason):
        """Birth data entered without a chart computed for it (time unknown, engine not set up or
        failed): a Jyotish take with no values becomes the current take, so the chart of the earlier
        birth data is not shown as this one's. Nothing when there is no chart to replace."""
        cur = self._block(subject, "jyotish")
        if not (cur and cur.get("values")):
            return False
        at = now_iso()
        self.store.append(subject, "jyotish", {
            "observation": {"observation_id": "jyotish-cleared-%s-%s" % (at, uuid.uuid4().hex[:8]), "observed_at": at,
                            "rater": "computed", "source": "in_app", "instrument": "birth data",
                            "jyotish_status": reason[:200]},
            "values": {}})
        return True
