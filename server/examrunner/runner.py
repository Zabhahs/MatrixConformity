"""Exam sessions: the administration sequence (modules/exams, with ask-once and split responses from
modules/consistency), the next question, answer checks and the answers in the consistency format.

What a screen gets for a question: wording, response options, block instructions and progress.
Never a score.
"""
import datetime as dt
import json
import re
import secrets

from exams import administration, load, load_all
from exams.loader import exam_ids

from .db import dumps, loads

TEXT_MAX = 4000
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{2}:\d{2}$")
# Scale-level prompts (modules/consistency/check.py) place the subject as a percentage of a scale's
# range; a screen gets the place in words (scores are never shown on screen).
PCT_RE = re.compile(r"your answers place you at (\d+)% of that scale's range")


def _pct_words(m):
    p = int(m.group(1))
    where = "toward the low end" if p < 34 else "toward the high end" if p > 66 else "in the middle"
    return "your answers place you %s of that scale's range" % where


class RunnerError(Exception):
    status = 400


class NotFound(RunnerError):
    status = 404


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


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


class Runner:
    def __init__(self, db, decisions=None, profile_values=None):
        self.db = db
        self.decisions = decisions
        self.profile_values = profile_values or (lambda account_id: {})  # for `fills` and `prefill`

    # ---- sessions ----------------------------------------------------------------------------
    def create(self, account_id, exams):
        if not exams or not isinstance(exams, list):
            raise RunnerError("give a list of exam ids")
        known = set(exam_ids())
        bad = [e for e in exams if e not in known]
        if bad or len(set(exams)) != len(exams):
            raise RunnerError("unknown or repeated exam ids: %s; known: %s" % (bad or exams, sorted(known)))
        adm = administration(exams, self.decisions)
        sid = "xs-" + secrets.token_urlsafe(12)
        plan = adm["plan"] and {k: adm["plan"][k] for k in ("count_total", "count_asked", "count_saved")}
        self.db.x("INSERT INTO exam_session(id, account_id, exams, sequence, plan, status, created_at) VALUES (?,?,?,?,?,?,?)",
                  (sid, account_id, dumps(exams), dumps(adm["sequence"]), dumps(plan), "open", now_iso()))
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
                                          "skipped": bool(r["skipped"]), "via": r["via"], "at": r["answered_at"]}
        return out

    def _pending(self, account_id, row):
        """The questions still to ask, in order, with the reason others are passed over."""
        seq = loads(row["sequence"])
        ans = self.answers(row["id"])
        prof = None
        out = []
        for q in seq:
            key = (q["exam"], q["item"])
            if key in ans or not q["asked"] or q["respondent"] != "subject":
                continue
            cond = q.get("show_if")
            if cond:
                a = ans.get((q["exam"], cond["item"]))
                v = a and a["answer"]
                if "equals" in cond and v != cond["equals"]:
                    continue
                if "in" in cond and v not in cond["in"]:
                    continue
            if q.get("fills"):
                if prof is None:
                    prof = self.profile_values(account_id)
                pole = prof.get(q["fills"]["by"])
                if pole is None or str(pole).rstrip("+") not in q["fills"]["values"]:
                    continue  # needs the subject's primitive PAS reading first
            out.append(q)
        return out

    def state(self, account_id, sid):
        row = self.session(account_id, sid)
        seq = loads(row["sequence"])
        ans = self.answers(sid)
        pending = self._pending(account_id, row) if row["status"] == "open" else []
        given = sum(1 for a in ans.values() if a["via"] is None)
        return {"session_id": sid, "exams": loads(row["exams"]), "status": row["status"],
                "progress": {"answered": given, "remaining": len(pending)},
                "plan": loads(row["plan"]), "created_at": row["created_at"], "finished_at": row["finished_at"],
                "follow_ups": self.follow_ups(row)}

    def follow_ups(self, row):
        c = loads(row["consistency"])
        if not c:
            return []
        out = []
        for d in c["values"]["consistency.divergences"]:
            if d["prompt"].get("ready"):
                out.append({"id": d["id"], "text": PCT_RE.sub(_pct_words, d["prompt"]["text"]), "input": d["prompt"].get("input", "short_text"),
                            "explanation": d.get("explanation")})
        return out

    # ---- questions ---------------------------------------------------------------------------
    def next_question(self, account_id, sid):
        row = self.session(account_id, sid)
        if row["status"] != "open":
            return {"done": True, "status": row["status"]}
        pending = self._pending(account_id, row)
        if not pending:
            return {"done": True, "status": row["status"]}
        q = pending[0]
        return {"done": False, "question": self.present(account_id, q), "remaining": len(pending)}

    def present(self, account_id, q):
        x = load(q["exam"])
        block = next(b for b in x["blocks"] if b["id"] == q["block"])
        rf = q["response_format"]
        m = q.get("merged") or {}
        text = m.get("text") or (q.get("label") if q["text_kind"] in ("field description", "field label") else None) or q["text"]
        options = m.get("options") or q.get("options") or rf.get("options")
        if q.get("fills"):
            pole = str(self.profile_values(account_id).get(q["fills"]["by"])).rstrip("+")
            vals = q["fills"]["values"][pole]
            text = text.replace("{natural}", vals["natural"]).replace("{acquired}", vals["acquired"])
        resp = {"type": rf["type"], "options": options}
        for k in ("min", "max", "points", "stem", "time_frame", "direction"):
            if rf.get(k) is not None:
                resp[k] = rf[k]
        if q.get("allow_unknown"):
            resp["allow_unknown"] = True
        out = {"exam": q["exam"], "item": q["item"], "exam_title": x["title"], "block": q["block"],
               "block_title": block.get("title"), "instructions": block.get("instructions") or x.get("instructions"),
               "text": text, "response": resp, "display": block.get("display")}
        if m.get("part_b"):
            out["part_b"] = m["part_b"]
        if m.get("answers_for"):
            out["answers_for"] = m["answers_for"]
        it = next((i for i in x["items"] if i["id"] == q["item"]), {})
        if it.get("prefill"):
            v = self.profile_values(account_id).get(it["prefill"]["profile_key"])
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

    def answer(self, account_id, sid, body):
        """Record one answer. body: {exam, item, answer | skip: true, before_16?}. -> the next question."""
        row = self.session(account_id, sid)
        if row["status"] != "open":
            raise RunnerError("this exam session is %s" % row["status"])
        exam, item = body.get("exam"), str(body.get("item"))
        pending = {(q["exam"], q["item"]): q for q in self._pending(account_id, row)}
        q = pending.get((exam, item))
        if q is None:
            raise RunnerError("%s.%s is not a question waiting in this session" % (exam, item))
        at = now_iso()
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
        rows = [(sid, exam, item, dumps(val), dumps(b16), skipped, None, at)]
        for other in (q.get("merged") or {}).get("answers_for", []):
            oe, oi = other.split(".", 1)
            rows.append((sid, oe, oi, dumps(val), dumps(b16), skipped, "%s.%s" % (exam, item), at))
        with self.db.lock, self.db.conn.transaction():  # an answer and the answers it fills go in together
            for r in rows:
                self.db.conn.execute("INSERT INTO answer(session_id, exam, item, answer, before_16, skipped, via, "
                                     "answered_at) VALUES (?,?,?,?,?,?,?,?) ON CONFLICT (session_id, exam, item) DO UPDATE SET "
                                     "answer = excluded.answer, before_16 = excluded.before_16, skipped = excluded.skipped, "
                                     "via = excluded.via, answered_at = excluded.answered_at", r)
        return self.next_question(account_id, sid)

    # ---- answers in the formats downstream reads ---------------------------------------------
    def by_exam(self, sid):
        """{exam id: {item: answer}} of the answered (not skipped) items, by exam definition ids."""
        out = {}
        for (e, i), a in self.answers(sid).items():
            if not a["skipped"]:
                out.setdefault(e, {})[i] = a
        return out

    def earlier_answers(self, account_id, sid, exam, prefix, before=None):
        """{exam: {item: {answer}}}: the answered (not skipped) `exam` items whose ids start with
        `prefix`, from the account's other session that answered one of them most recently (up to
        `before`, an ISO time), or {}."""
        rows = [r for r in self.db.q("SELECT a.session_id, a.item, a.answer, a.answered_at FROM answer a "
                                     "JOIN exam_session s ON s.id = a.session_id WHERE s.account_id = ? "
                                     "AND a.session_id <> ? AND a.exam = ? AND a.skipped = 0 "
                                     "ORDER BY a.answered_at DESC", (account_id, sid, exam))
                if r["item"].startswith(prefix) and (before is None or r["answered_at"] <= before)]
        if not rows:
            return {}
        latest = rows[0]["session_id"]
        return {exam: {r["item"]: {"answer": loads(r["answer"])} for r in rows if r["session_id"] == latest}}

    def consistency_responses(self, sid):
        """exam -> item -> {answer, at, before_16} under the consistency registry's ids."""
        row = self.db.one("SELECT sequence FROM exam_session WHERE id = ?", (sid,))
        reg = {(q["exam"], q["item"]): q["registry"] for q in loads(row["sequence"]) if q.get("registry")}
        out = {}
        for (e, i), a in self.answers(sid).items():
            r = reg.get((e, i))
            if r is None or a["skipped"]:
                continue
            rec = {"answer": a["answer"], "at": a["at"]}
            if a["before_16"] is not None:
                rec["before_16"] = a["before_16"]
            out.setdefault(r["exam"], {})[r["item"]] = rec
        return out
