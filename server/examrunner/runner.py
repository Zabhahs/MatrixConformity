"""Exam sessions: the administration sequence (modules/exams, with ask-once and split responses from
modules/consistency), the next question, answer checks and the answers in the consistency format.

What a screen gets for a question: wording, response options, block instructions and progress.
Never a score.
"""
import contextlib
import datetime as dt
import functools
import json
import re
import secrets
import threading

import mcobs
from exams import administration, load, load_all
from exams.groups import _position
from exams.loader import exam_ids, read_groups

from .db import dumps, loads

TEXT_MAX = 4000
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{2}:\d{2}$")
# Scale-level prompts (modules/consistency/check.py) place the subject as a percentage of a scale's
# range; a screen gets the place in words (scores are never shown on screen).
PCT_RE = re.compile(r"your answers place you at (\d+)% of that scale's range")


def given(v):
    """A profile answer that counts as given: present and not "unknown" (prefer not to say)."""
    return v is not None and v != "unknown"


def _pct_words(m):
    p = int(m.group(1))
    where = "toward the low end" if p < 34 else "toward the high end" if p > 66 else "in the middle"
    return "your answers place you %s of that scale's range" % where


class RunnerError(Exception):
    status = 400


class NotFound(RunnerError):
    status = 404


class ItemNotFound(NotFound):
    """The session exists; the item is not one the subject is asked in it."""


class Conflict(RunnerError):
    """The session is not open any more (409). `extra` is added to the error body."""
    status = 409

    def __init__(self, message, **extra):
        super().__init__(message)
        self.extra = extra


class Locked(RunnerError):
    """An answer of a course that has gone into a score. Not a Conflict: the rest of a batch is still applied."""
    status = 409


now_iso = mcobs.now_iso


@functools.lru_cache(maxsize=1)
def card_groups():
    """{(exam, item): the thematic group the card is in}."""
    return {(g["exam"], i): g for g in read_groups() for i in g["items"]}


@functools.lru_cache(maxsize=64)
def _sequence(raw):
    """A session's frozen sequence, parsed once per stored text. Read only: Runner.sequence() gives a copy."""
    return loads(raw)


def load_decisions(path):
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def catalogue():
    """The exams a subject can take, for the exam list screen."""
    out = []
    for eid, x in sorted(load_all().items()):
        subj = [b for b in x["blocks"] if b["respondent"] == "subject"]
        n = sum(len(b["items"]) for b in subj)
        out.append({"id": eid, "title": x["title"], "short_title": x.get("short_title"), "module": x["module"],
                    "kind": x["kind"], "status": x["status"], "items": n, "instructions": x.get("instructions"),
                    "observer_blocks": [b["id"] for b in x["blocks"] if b["respondent"] != "subject"]})
    return out


def _client_at(body):
    """The client's time of the write, as stored text; the server's time when none is given."""
    v = body.get("client_at")
    if v is None:
        return now_iso()
    if isinstance(v, bool) or not isinstance(v, (str, int, float)) or not str(v).strip() or len(str(v)) > 64:
        raise RunnerError("client_at must be a time (ISO text or a number)")
    return str(v).strip()


def _later(a, b):
    """True when time a is strictly later than time b (numbers compare as numbers, else as text)."""
    try:
        return float(a) > float(b)
    except ValueError:
        return a > b


class Runner:
    def __init__(self, db, decisions=None, profile_values=None, session_record=None, local_date=None):
        self.db = db
        self.local_date = local_date or (lambda account_id: None)  # the person's date, kept with a course's answers
        self.decisions = decisions
        self._read_profile = profile_values or (lambda account_id: {})  # for `fills` and `prefill`
        self._memo = threading.local()  # the profile values read once inside one `_profile_once` call, for that thread only
        # the session's consistency check as Da'at's session record in the profile (the app's
        # _session_record); without a profile, the session's own stored copy
        self.session_record = session_record or (lambda account_id, row: loads(row["consistency"]))

    def profile_values(self, account_id):
        memo = getattr(self._memo, "values", None)
        if memo is None:
            return self._read_profile(account_id)
        if account_id not in memo:
            memo[account_id] = self._read_profile(account_id)
        return memo[account_id]

    @contextlib.contextmanager
    def _profile_once(self):
        """One read of the profile for a call that writes answers only (the profile cannot change inside it);
        nothing is kept after the call, and each thread and account has its own."""
        if getattr(self._memo, "values", None) is not None:
            yield
            return
        self._memo.values = {}
        try:
            yield
        finally:
            self._memo.values = None

    # ---- sessions ----------------------------------------------------------------------------
    def create(self, account_id, exams, course_no=None):
        """course_no: the session is that course of the account (course.py)."""
        if not exams or not isinstance(exams, list):
            raise RunnerError("give a list of exam ids")
        known = set(exam_ids())
        bad = [e for e in exams if e not in known]
        if bad or len(set(exams)) != len(exams):
            raise RunnerError("unknown or repeated exam ids: %s; known: %s" % (bad or exams, sorted(known)))
        adm = administration(exams, self.decisions)
        sid = "xs-" + secrets.token_urlsafe(12)
        at = now_iso()
        plan = adm["plan"] and {k: adm["plan"][k] for k in ("count_total", "count_asked", "count_saved")}
        self.db.x("INSERT INTO exam_session(id, account_id, exams, sequence, plan, status, created_at, updated_at, kind, course_no) "
                  "VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (sid, account_id, dumps(exams), dumps(adm["sequence"]), dumps(plan), "open", at, at,
                   "session" if course_no is None else "course", course_no))
        return self.state(account_id, sid)

    def session(self, account_id, sid):
        row = self.db.one("SELECT * FROM exam_session WHERE id = ? AND account_id = ?", (sid, account_id))
        if row is None:
            raise NotFound("no exam session %s" % sid)
        return row

    def answers(self, sid):
        out = {}
        for r in self.db.q("SELECT * FROM answer WHERE session_id = ?", (sid,)):
            out[(r["exam"], r["item"])] = {"answer": loads(r["answer"]), "before_16": loads(r["before_16"]),
                                          "skipped": bool(r["skipped"]), "via": r["via"], "at": r["answered_at"],
                                          "revision": r["revision"], "client_at": r["client_at"], "op_id": r["op_id"],
                                          "shown": loads(r["shown"])}
            if r["meta"]:
                out[(r["exam"], r["item"])]["meta"] = loads(r["meta"])
        return out

    @staticmethod
    def sequence(row):
        """The session's frozen sequence: every item as it was when the session was created."""
        return loads(row["sequence"])

    def values(self, account_id, row, ans=None):
        """The profile values the session's items are worded and chosen by. In a course the primitive poles are the
        ones its own PASQ gave (kept as answers to the items with `prefill`): the profile has them only later, when
        everything that feeds PAS is answered."""
        prof = self.profile_values(account_id)
        if row["kind"] != "course":
            return prof
        ans = self.answers(row["id"]) if ans is None else ans
        given_here = {q["prefill"]["profile_key"]: ans[(q["exam"], q["item"])]["answer"]
                      for q in _sequence(row["sequence"]) if q.get("prefill") and (q["exam"], q["item"]) in ans}
        return dict(prof, **{k: v for k, v in given_here.items() if v is not None})

    def _fills_ok(self, account_id, q, prof):
        pole = prof.get(q["fills"]["by"])
        return pole is not None and str(pole).rstrip("+") in q["fills"]["values"]

    @staticmethod
    def _profile_filled(q, prof):
        """An item with `profile_fill` whose profile key holds a given answer (not "unknown", prefer not to
        say), and one of the item's `values` when it names some: asked once elsewhere, not here."""
        pf = q.get("profile_fill")
        if not pf:
            return False
        v = prof.get(pf["key"])
        return given(v) and (not pf.get("values") or v in pf["values"])

    def _path(self, account_id, row, ans=None):
        """The items the subject sees in this session, in order: asked, for the subject, with `fills`
        resolvable and `show_if` met by the answers of items that are themselves on the path. Computed
        from the answers each time, never stored. An item that was answered keeps its place whatever
        the profile says now."""
        seq = _sequence(row["sequence"])
        ans = self.answers(row["id"]) if ans is None else ans
        prof = None
        shown = set()
        out = []
        for q in seq:
            key = (q["exam"], q["item"])
            if not q["asked"] or q["respondent"] != "subject":
                continue
            cond = q.get("show_if")
            if cond:
                ck = (q["exam"], cond["item"])
                a = ans.get(ck) if ck in shown else None
                v = a and a["answer"]
                if "equals" in cond and v != cond["equals"]:
                    continue
                if "in" in cond and v not in cond["in"]:
                    continue
            if q.get("fills") and key not in ans:
                if prof is None:
                    prof = self.values(account_id, row, ans)
                if not self._fills_ok(account_id, q, prof):
                    continue  # needs the subject's primitive PAS reading first
            if q.get("profile_fill") and key not in ans:
                if prof is None:
                    prof = self.values(account_id, row, ans)
                if self._profile_filled(q, prof):
                    continue  # answered once on the "About you" screen (or the birth data)
            shown.add(key)
            out.append(q)
        return out

    def _pending(self, account_id, row, ans=None, exam=None):
        """The questions still to ask, in order: the path items with no stored row (an answer or a skip); of one
        exam when it is given."""
        ans = self.answers(row["id"]) if ans is None else ans
        return [q for q in self._path(account_id, row, ans)
                if (q["exam"], q["item"]) not in ans and exam in (None, q["exam"])]

    def visible_answers(self, account_id, row, ans=None):
        """The stored answers whose item is on the path, with the rows they fill (`via`). Answers hidden by
        a changed branching answer stay in the store and are not here."""
        ans = self.answers(row["id"]) if ans is None else ans
        on = {(q["exam"], q["item"]) for q in self._path(account_id, row, ans)}
        out = {}
        for k, a in ans.items():
            if k in on or (a["via"] is not None and tuple(a["via"].split(".", 1)) in on):
                out[k] = a
        return out

    def _summary(self, account_id, row, ans=None):
        ans = self.answers(row["id"]) if ans is None else ans
        path = self._path(account_id, row, ans)
        pending = [q for q in path if (q["exam"], q["item"]) not in ans]
        given = sum(1 for q in path if (q["exam"], q["item"]) in ans)
        open_ = row["status"] == "open"
        return {"answered": given, "remaining": len(pending) if open_ else 0, "total": len(path)}, \
            ({"exam": pending[0]["exam"], "item": pending[0]["item"]} if pending and open_ else None)

    def remaining(self, account_id, sid):
        row = self.session(account_id, sid)
        return len(self._pending(account_id, row))

    def state(self, account_id, sid):
        row = self.session(account_id, sid)
        progress, _ = self._summary(account_id, row)
        return {"session_id": sid, "exams": loads(row["exams"]), "status": row["status"],
                "progress": progress,
                "plan": loads(row["plan"]), "created_at": row["created_at"], "finished_at": row["finished_at"],
                "updated_at": row["updated_at"] or row["created_at"], "cursor": loads(row["cursor"]),
                "follow_ups": self.follow_ups(row, account_id)}

    def open_sessions(self, account_id, status="open"):
        """The account's sessions with this status (None: all), newest `updated_at` first. A course is not one of
        them: it is reached through its hands."""
        sql = "SELECT * FROM exam_session WHERE account_id = ? AND kind <> 'course'"
        args = [account_id]
        if status:
            sql += " AND status = ?"
            args.append(status)
        rows = self.db.q(sql, args)
        out = []
        for row in rows:
            progress, _ = self._summary(account_id, row)
            exams = loads(row["exams"])
            out.append({"session_id": row["id"], "exams": exams,
                        "short_titles": [load(e).get("short_title") or load(e)["title"] for e in exams],
                        "status": row["status"], "progress": {"answered": progress["answered"], "total": progress["total"]},
                        "created_at": row["created_at"], "updated_at": row["updated_at"] or row["created_at"]})
        out.sort(key=lambda s: s["updated_at"], reverse=True)
        return {"sessions": out}

    def script(self, account_id, sid):
        """Every subject item of the session with its stored answer, for a client that navigates and
        branches on its own. Items hidden by `show_if` are included (with the condition)."""
        row = self.session(account_id, sid)
        self._not_whole(row)
        ans = self.answers(sid)
        prof = None
        items = []
        for q in _sequence(row["sequence"]):
            if not q["asked"] or q["respondent"] != "subject":
                continue
            key = (q["exam"], q["item"])
            if q.get("fills") and key not in ans:
                if prof is None:
                    prof = self.profile_values(account_id)
                if not self._fills_ok(account_id, q, prof):
                    continue
            if q.get("profile_fill") and key not in ans:
                if prof is None:
                    prof = self.profile_values(account_id)
                if self._profile_filled(q, prof):
                    continue
            it = self.present(account_id, q)
            if q.get("show_if"):
                it["show_if"] = q["show_if"]
            a = ans.get(key)
            it["state"] = {"answered": bool(a and not a["skipped"]), "skipped": bool(a and a["skipped"]),
                           "answer": a["answer"] if a else None, "before_16": a["before_16"] if a else None,
                           "revision": a["revision"] if a else 0}
            items.append(it)
        progress, frontier = self._summary(account_id, row, ans)
        return {"session_id": sid, "status": row["status"], "updated_at": row["updated_at"] or row["created_at"],
                "cursor": loads(row["cursor"]), "frontier": frontier, "items": items}

    def set_cursor(self, account_id, sid, body):
        """Remember the item on screen. A write older than the stored one is ignored; so is any write to a
        session that is no longer open."""
        row = self.session(account_id, sid)
        exam, item = body.get("exam"), str(body.get("item"))
        if not any(q["exam"] == exam and q["item"] == item and q["asked"] and q["respondent"] == "subject"
                   for q in _sequence(row["sequence"])):
            raise ItemNotFound("%s.%s is not an item of this session" % (exam, item))
        at = _client_at(body)
        with self.db.lock, self.db.conn.transaction():
            cur = self.db.conn.execute("SELECT status, cursor_at FROM exam_session WHERE id = ?", (sid,)).fetchone()
            if cur["status"] != "open" or (cur["cursor_at"] is not None and _later(cur["cursor_at"], at)):
                return
            self.db.conn.execute("UPDATE exam_session SET cursor = ?, cursor_at = ? WHERE id = ?",
                                 (dumps({"exam": exam, "item": item}), at, sid))

    def follow_ups(self, row, account_id=None):
        """The divergences of the session's consistency check that have a prompt ready, read from Da'at's
        session record of the session (session_record)."""
        c = self.session_record(account_id, row) if row["status"] == "scored" else None
        if not c:
            return []
        out = []
        for d in c["values"]["consistency.divergences"]:
            if d["prompt"].get("ready"):
                out.append({"id": d["id"], "text": PCT_RE.sub(_pct_words, d["prompt"]["text"]), "input": d["prompt"].get("input", "short_text"),
                            "explanation": d.get("explanation")})
        return out

    # ---- questions ---------------------------------------------------------------------------
    @staticmethod
    def _not_whole(row):
        if row["kind"] == "course":
            raise Conflict("this is a course: its cards come in hands", reason="course")

    def next_question(self, account_id, sid, ans=None, group=None):
        """group: only the questions of that thematic group. A course gives no question without one."""
        row = self.session(account_id, sid)
        if group is None:
            self._not_whole(row)
        if row["status"] != "open":
            return {"done": True, "status": row["status"]}
        pending = self._pending(account_id, row, ans)
        if group is not None:
            pending = [q for q in pending if card_groups().get((q["exam"], q["item"]), {}).get("id") == group]
        if not pending:
            return {"done": True, "status": row["status"]}
        q = pending[0]
        return {"done": False, "question": self.present(account_id, q, self.values(account_id, row, ans)
                                                        if q.get("fills") else None), "remaining": len(pending)}

    @staticmethod
    def _frame(q):
        """Exam title, block title, instructions, display and prefill of a sequence row: frozen in the row
        (exams.sequence), or read from the current definition for a session created before rows carried
        them."""
        if "exam_title" in q:
            return q
        x = load(q["exam"])
        block = next(b for b in x["blocks"] if b["id"] == q["block"])
        it = next((i for i in x["items"] if i["id"] == q["item"]), {})
        return {"exam_title": x["title"], "block_title": block.get("title"),
                "instructions": block.get("instructions") or x.get("instructions"), "display": block.get("display"),
                "prefill": it.get("prefill")}

    def present(self, account_id, q, prof=None):
        """prof: the values an item with `fills` is worded from; the profile's when not given."""
        f = self._frame(q)
        rf = q["response_format"]
        m = q.get("merged") or {}
        text = m.get("text") or (q.get("label") if q["text_kind"] in ("field description", "field label") else None) or q["text"]
        options = m.get("options") or q.get("options") or rf.get("options")
        if q.get("fills"):
            pole = str((self.profile_values(account_id) if prof is None else prof).get(q["fills"]["by"])).rstrip("+")
            vals = q["fills"]["values"][pole]
            text = text.replace("{natural}", vals["natural"]).replace("{acquired}", vals["acquired"])
        resp = {"type": rf["type"], "options": options}
        for k in ("min", "max", "points", "stem", "time_frame", "direction"):
            if rf.get(k) is not None:
                resp[k] = rf[k]
        if q.get("allow_unknown"):
            resp["allow_unknown"] = True
        out = {"exam": q["exam"], "item": q["item"], "exam_title": f["exam_title"], "block": q["block"],
               "block_title": f.get("block_title"), "instructions": f.get("instructions"),
               "text": text, "response": resp, "display": f.get("display")}
        if m.get("part_b"):
            out["part_b"] = m["part_b"]
        if m.get("answers_for"):
            out["answers_for"] = m["answers_for"]
        if f.get("prefill"):
            v = self.profile_values(account_id).get(f["prefill"]["profile_key"])
            if v is not None:
                out["prefill"] = str(v).rstrip("+")[:1]
        return out

    # ---- answers -----------------------------------------------------------------------------
    def check_answer(self, q, value):
        rf = q["response_format"]
        m = q.get("merged") or {}
        options = m.get("options") or q.get("options") or rf.get("options")
        if value == "unknown" and q.get("allow_unknown"):
            return value
        t = rf["type"]
        if options:
            allowed = [o["value"] for o in options]
            if isinstance(value, bool):  # JSON true / false are not the options 1 / 0
                raise RunnerError("answer %r is not one of %s" % (value, allowed))
            for a in allowed:
                if value == a or (isinstance(a, (int, float)) and isinstance(value, str) and value.strip() == str(a)):
                    return a
            raise RunnerError("answer %r is not one of %s" % (value, allowed))
        if t in ("number", "integer", "unanchored"):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise RunnerError("answer must be a number")
            if t == "integer" and int(value) != value:
                raise RunnerError("answer must be a whole number")
            if rf.get("min") is not None and value < rf["min"] or rf.get("max") is not None and value > rf["max"]:
                raise RunnerError("answer must be between %s and %s" % (rf.get("min"), rf.get("max")))
            return int(value) if t == "integer" else value
        if t == "date":
            if not (isinstance(value, str) and DATE_RE.match(value)):
                raise RunnerError("answer must be a date YYYY-MM-DD")
            dt.date.fromisoformat(value)
            return value
        if t == "time":
            if not (isinstance(value, str) and TIME_RE.match(value)):
                raise RunnerError("answer must be a time HH:MM")
            return value
        if not isinstance(value, (str, int, float)) or isinstance(value, bool):
            raise RunnerError("answer must be text")
        value = str(value)
        if len(value) > TEXT_MAX:
            raise RunnerError("answer is longer than %d characters" % TEXT_MAX)
        return value

    def save_answer(self, account_id, sid, exam, item, body):
        return self._save_answer(account_id, sid, exam, item, body)[0]

    def _save_answer(self, account_id, sid, exam, item, body):
        """Record or change one answer, idempotently. body: {answer | skip: true, before_16?, op_id?,
        client_at?}. Any asked subject item of the session is accepted, on the path or not. A write whose
        op_id is the stored one is a replay and changes nothing; a write older (by client_at) than the stored
        one is not applied and comes back with superseded true.
        -> ({saved: {...}, superseded: bool, session: {status, updated_at, progress, frontier}}, the session's stored answers)"""
        row = self.session(account_id, sid)
        if row["status"] != "open":
            raise Conflict("this exam session is %s" % row["status"], status=row["status"])
        exam, item = exam, str(item)
        q = next((x for x in _sequence(row["sequence"]) if x["exam"] == exam and x["item"] == item
                  and x["asked"] and x["respondent"] == "subject"), None)
        if q is None:
            raise ItemNotFound("%s.%s is not a question of this session" % (exam, item))
        op_id = body.get("op_id")
        if op_id is not None and (not isinstance(op_id, str) or not op_id or len(op_id) > 128):
            raise RunnerError("op_id must be a short text")
        client_at = _client_at(body)
        if body.get("skip"):
            val, b16, skipped = None, None, 1
        else:
            if "answer" not in body:
                raise RunnerError("give answer, or skip: true")
            val, skipped = self.check_answer(q, body["answer"]), 0
            b16 = None
            pb = (q.get("merged") or {}).get("part_b")
            if pb:
                b16 = body.get(pb.get("key", "before_16"))
                okv = [o["value"] if isinstance(o, dict) else o for o in pb.get("options", [])] or ["yes", "no"]
                if b16 is not None and b16 not in okv:
                    raise RunnerError("%s must be one of %s" % (pb.get("key"), okv))
        shown = None
        if q.get("fills") and not skipped:
            # the pole the wording was filled from, kept with the answer: the scorer reads this one, not the
            # profile's pole at finish (which a later PAS take can change)
            shown = dumps({"by": q["fills"]["by"], "pole": self.values(account_id, row).get(q["fills"]["by"])})
        meta = dumps(self._meta(account_id, q, body, val, loads(shown))) if row["kind"] == "course" else None
        targets = [(exam, item, None)]
        for other in (q.get("merged") or {}).get("answers_for", []):
            oe, oi = other.split(".", 1)
            targets.append((oe, oi, "%s.%s" % (exam, item)))
        superseded = False
        with self.db.lock, self.db.conn.transaction():  # an answer and the answers it fills go in together
            st = self.db.conn.execute("SELECT status FROM exam_session WHERE id = ?", (sid,)).fetchone()["status"]
            if st != "open":
                raise Conflict("this exam session is %s" % st, status=st)
            old = self.db.conn.execute("SELECT * FROM answer WHERE session_id = ? AND exam = ? AND item = ?",
                                       (sid, exam, item)).fetchone()
            if old is not None and op_id is not None and old["op_id"] == op_id:
                pass  # a replay: the stored result stands
            elif old is not None and old["client_at"] is not None and _later(old["client_at"], client_at):
                superseded = True
            elif row["kind"] == "course" and self._locked(sid, exam, item):
                raise Locked("%s.%s has been read already: its answer is locked" % (exam, item))
            else:
                now = now_iso()
                for te, ti, via in targets:
                    prev = old if (te, ti) == (exam, item) else self.db.conn.execute(
                        "SELECT * FROM answer WHERE session_id = ? AND exam = ? AND item = ?", (sid, te, ti)).fetchone()
                    changed = (prev is None or prev["answer"] != dumps(val) or prev["before_16"] != dumps(b16)
                               or bool(prev["skipped"]) != bool(skipped))
                    rev = 1 if prev is None else prev["revision"] + (1 if changed else 0)
                    at = now if changed else prev["answered_at"]
                    self.db.conn.execute(
                        "INSERT INTO answer(session_id, exam, item, answer, before_16, skipped, via, answered_at, revision, "
                        "client_at, op_id, shown, meta) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT (session_id, exam, item) DO UPDATE SET "
                        "answer = excluded.answer, before_16 = excluded.before_16, skipped = excluded.skipped, "
                        "via = excluded.via, answered_at = excluded.answered_at, revision = excluded.revision, "
                        "client_at = excluded.client_at, op_id = excluded.op_id, shown = excluded.shown, "
                        "meta = excluded.meta",
                        (sid, te, ti, dumps(val), dumps(b16), skipped, via, at, rev, client_at, op_id,
                         shown if via is None else None, meta if via is None else None))
                self.db.conn.execute("UPDATE exam_session SET updated_at = ? WHERE id = ?", (now, sid))
            stored = self.db.conn.execute("SELECT * FROM answer WHERE session_id = ? AND exam = ? AND item = ?",
                                          (sid, exam, item)).fetchone()
        row = self.session(account_id, sid)
        ans = self.answers(sid)
        progress, frontier = self._summary(account_id, row, ans)
        return {"saved": {"exam": exam, "item": item, "answer": loads(stored["answer"]), "before_16": loads(stored["before_16"]),
                          "skipped": bool(stored["skipped"]), "revision": stored["revision"],
                          "answered_at": stored["answered_at"], "client_at": stored["client_at"]},
                "superseded": superseded,
                "session": {"status": row["status"], "updated_at": row["updated_at"] or row["created_at"],
                            "progress": progress, "frontier": frontier}}, ans

    def _locked(self, sid, exam, item):
        g = card_groups().get((exam, item))
        return g is not None and self.db.conn.execute(
            "SELECT 1 FROM group_state WHERE session_id = ? AND group_id = ? AND locked_at IS NOT NULL",
            (sid, g["id"])).fetchone() is not None

    def _meta(self, account_id, q, body, val, shown):
        """What is kept with an answer in a course: the client's `meta`, checked, and what the server adds."""
        m = body.get("meta") or {}
        if not isinstance(m, dict):
            raise RunnerError("meta must be an object")
        out = {"local_date": self.local_date(account_id)}
        for k in ("hand", "ms_on_card", "changes"):
            v = m.get(k)
            if v is None:
                continue
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v < 1e15:
                raise RunnerError("meta.%s must be a number, 0 or more" % k)
            out[k] = int(v)
        if m.get("presentation") is not None:
            if m["presentation"] not in ("cards", "list"):
                raise RunnerError('meta.presentation must be "cards" or "list"')
            out["presentation"] = m["presentation"]
        g = card_groups().get((q["exam"], q["item"]))
        if g:
            out.update(group=g["id"], subscale=g["subscale"])
            if val is not None:
                out["position"] = round(_position(dict(q, reverse_keyed=q.get("reverse_keyed")), q["response_format"], val), 4)
        if shown:
            out["shown_pole"] = shown["pole"]
        return out

    def save_batch(self, account_id, sid, body):
        """body: {ops: [{exam, item, answer | skip, before_16?, op_id, client_at}]}, applied in order, each on its
        own. A closed session stops the batch (409)."""
        ops = body.get("ops")
        if not isinstance(ops, list) or len(ops) > 500:
            raise RunnerError("give ops: a list of at most 500 operations")
        self.session(account_id, sid)
        results = []
        for op in ops:
            r = {"op_id": op.get("op_id") if isinstance(op, dict) else None}
            try:
                if not isinstance(op, dict):
                    raise RunnerError("each op must be an object")
                out = self.save_answer(account_id, sid, op.get("exam"), op.get("item"), op)
                r.update(ok=True, status=200, saved=out["saved"], superseded=out["superseded"])
            except Conflict:
                raise
            except RunnerError as e:
                r.update(ok=False, status=e.status, error=str(e))
            results.append(r)
        row = self.session(account_id, sid)
        progress, frontier = self._summary(account_id, row)
        return {"results": results, "session": {"status": row["status"], "updated_at": row["updated_at"] or row["created_at"],
                                                "progress": progress, "frontier": frontier}}

    def answer(self, account_id, sid, body):
        """The original route: record one answer (a revisit is allowed). -> the next question, plus `saved`."""
        with self._profile_once():
            try:
                out, ans = self._save_answer(account_id, sid, body.get("exam"), body.get("item"), body)
            except Conflict as e:
                raise RunnerError(str(e))  # as before: a closed session is 400 here
            except ItemNotFound as e:
                raise RunnerError(str(e))
            group = None
            if self.session(account_id, sid)["kind"] == "course":  # the rest of the card's own group, no further
                group = card_groups().get((body.get("exam"), str(body.get("item"))), {}).get("id", "")
            nxt = self.next_question(account_id, sid, ans, group=group)  # the answers just read, no second read
        nxt["saved"] = out["saved"]
        nxt["superseded"] = out["superseded"]
        return nxt

    # ---- answers in the formats downstream reads ---------------------------------------------
    def by_exam(self, account_id, sid):
        """{exam id: {item: answer}} of the visible answered (not skipped) items, by exam definition ids."""
        row = self.session(account_id, sid)
        ans = self.answers(sid)
        out = {}
        for (e, i), a in self.visible_answers(account_id, row, ans).items():
            if not a["skipped"]:
                out.setdefault(e, {})[i] = a
        # items filled from the profile (profile_fill with answer: true) and not answered in the session
        prof = None
        for q in _sequence(row["sequence"]):
            pf = q.get("profile_fill")
            a = ans.get((q["exam"], q["item"]))
            if not (pf and pf.get("answer")) or (a is not None and not a["skipped"]):
                continue  # answered in the session (a skipped row counts as not answered)
            if prof is None:
                prof = self.profile_values(account_id)
            v = prof.get(pf["key"])
            if self._profile_filled(q, prof):
                out.setdefault(q["exam"], {})[q["item"]] = {"answer": v, "before_16": None, "skipped": False,
                                                            "via": "profile:" + pf["key"], "at": row["finished_at"]}
        return out

    def earlier_answers(self, account_id, sid, groups, before=None, profile=None):
        """Answers of the account's earlier finished sessions that a scorer of this session reads when the
        session lacks them. groups: [(exam, prefixes)]; for each group, the visible answered (not skipped)
        `exam` items whose ids start with one of `prefixes` (a tuple), from the most recently finished
        session (status scored, finished up to `before`, an ISO time) whose set is complete: every such
        item on that session's path answered. When no finished session has a complete set, the most
        recent one with any answer of the group. Open, abandoned and unfinished sessions are never read,
        and a newer partial set does not hide a complete older one.
        profile: (session row, exam, prefixes) -> (answers {item: {answer}}, complete, observation id) as the
        profile keeps that session's answers of the group, or None when the profile does not keep them (a session
        finished before answers were stored there, docs/design/essence.md section 6): the profile is read first,
        and this store's copy only for such a session (as for Da'at's records, C20).
        -> {exam: {item: {answer}}, "_sources": {"<exam>:<prefixes>": the observation the group came from, None
        when it came from this store's copy}}"""
        def finished(row):
            """When its answers were last scored: for an open course, its latest completion run."""
            if row["status"] == "scored":
                return row["finished_at"]
            runs = (loads(row["scored"]) or {}).get("runs")
            return runs[-1]["at"] if runs else None
        rows = [r for r in self.db.q("SELECT * FROM exam_session WHERE account_id = ? AND (id <> ? AND status = 'scored' "
                                     "OR kind = 'course')", (account_id, sid))
                if finished(r) and (before is None or finished(r) <= before)]
        rows.sort(key=finished, reverse=True)
        seen = {}  # session id -> (path keys, visible answers)

        def of(row):
            if row["id"] not in seen:
                ans = self.answers(row["id"])
                seen[row["id"]] = ({(q["exam"], q["item"]) for q in self._path(account_id, row, ans)},
                                   self.visible_answers(account_id, row, ans))
            return seen[row["id"]]
        out, sources = {}, {}
        for exam, prefixes in groups:
            fallback = None
            for row in rows:
                if exam not in loads(row["exams"]):
                    continue
                kept = profile(row, exam, prefixes) if profile is not None else None
                if kept is not None:
                    got, complete, src = kept
                elif row["status"] != "scored":
                    continue  # an open course: only what its runs have scored
                else:
                    path, vis = of(row)
                    want = {i for e, i in path if e == exam and i.startswith(prefixes)}
                    got = {i: {"answer": a["answer"]} for (e, i), a in vis.items()
                           if e == exam and i.startswith(prefixes) and not a["skipped"]}
                    complete, src = want <= set(got), None
                if not got:
                    continue
                if complete:
                    out.setdefault(exam, {}).update(got)
                    sources["%s:%s" % (exam, ",".join(prefixes))] = src
                    break
                fallback = fallback or (got, src)
            else:
                if fallback:
                    out.setdefault(exam, {}).update(fallback[0])
                    sources["%s:%s" % (exam, ",".join(prefixes))] = fallback[1]
        if sources and profile is not None:
            out["_sources"] = sources
        return out

    def consistency_responses(self, account_id, sid):
        """exam -> item -> {answer, at, before_16} of the visible answers, under the consistency registry's ids."""
        row = self.session(account_id, sid)
        seq = _sequence(row["sequence"])
        reg = {(q["exam"], q["item"]): q["registry"] for q in seq if q.get("registry")}
        out = {}
        for (e, i), a in self.visible_answers(account_id, row).items():
            r = reg.get((e, i))
            if r is None or a["skipped"]:
                continue
            rec = {"answer": a["answer"], "at": a["at"]}
            if a["before_16"] is not None:
                rec["before_16"] = a["before_16"]
            out.setdefault(r["exam"], {})[r["item"]] = rec
        # the answers given once (profile), read from the session's own `profile_fill` rows: an `answer: true`
        # item unanswered here gets the profile value under its registry id (the Anima / Animus routing items);
        # an item whose answer is derived elsewhere gets it under the registry id it is derived from (`from`:
        # the RAADS-R cover, through the ask-once overlaps). Marked "profile", so the check derives from them
        # but does not count their exams as taken.
        if out:
            prof = None
            at = row["finished_at"] or now_iso()
            for q in seq:
                pf = q.get("profile_fill")
                own = q.get("registry")
                if not pf or (own and own["item"] in out.get(own["exam"], {})):
                    continue  # answered in the session: its own answer stands
                target = own if pf.get("answer") else pf.get("from")
                if not target or target["item"] in out.get(target["exam"], {}):
                    continue
                if prof is None:
                    prof = self.profile_values(account_id)
                if self._profile_filled(q, prof):
                    out.setdefault(target["exam"], {})[target["item"]] = {"answer": prof[pf["key"]], "at": at,
                                                                          "profile": True}
        return out
