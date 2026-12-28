"""The course: one exam session that holds every instrument with cards, answered in hands (hands.py). What is done,
when a module is scored, when a retake opens, and the map of it all (docs/modules/server.md, The course)."""
import datetime as dt
import functools
import json
import os

from exams import load_all
from exams.loader import read_groups
from pas import pasq

from . import REPO
from . import app as web  # HTTPError and _without_answers; used at call time only (app imports this module)
from . import birthrecord, daily, hands, outputs
from .db import dumps, loads
from .pipeline import EARLIER_GROUPS
from .runner import card_groups, now_iso

# Worded or chosen by the primitive poles, so dealt only once PASQ Primitive is complete.
NEED_POLES = (("pasqb", "basic"), ("borderline_pas", "pasqbs"))


@functools.lru_cache(maxsize=1)
def _clarity():
    with open(os.path.join(REPO, "modules", "visualizer", "maps", "clarity.json"), encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def stations():
    """module -> station, from modules/structure/tree.json."""
    from uprofile.registry import tree_ruling
    return tree_ruling()[0]


def latest(app, aid):
    return app.db.one("SELECT * FROM exam_session WHERE account_id = ? AND kind = 'course' ORDER BY course_no DESC LIMIT 1",
                      (aid,))


class State:
    """What is answered in a course, worked out from its answers. groups: {group id: {"group", "cards" (the sequence
    rows on the person's path, or as many as there will be while `locked`), "pending", "locked" (why it cannot be
    dealt yet, in words, or None)}}, in file order."""

    def __init__(self, app, row):
        self.app, self.row, self.aid, self.sid = app, row, row["account_id"], row["id"]
        self.ans = app.runner.answers(self.sid)
        self.marks = {r["group_id"]: r for r in app.db.q("SELECT * FROM group_state WHERE session_id = ?", (self.sid,))}
        exams = loads(row["exams"])
        by_group = {g["id"]: [] for g in read_groups() if g["exam"] in exams}
        self.groups = {g["id"]: {"group": g} for g in read_groups() if g["id"] in by_group}
        for q in app.runner._path(self.aid, row, self.ans):
            g = card_groups().get((q["exam"], q["item"]))
            if g:
                by_group[g["id"]].append(q)
        poles = self.poles = any(m["locked_at"] for i, m in self.marks.items() if self.groups[i]["group"]["exam"] == "pasq")
        later = retakes(app, self.aid) if row["course_no"] > 1 and row["status"] == "open" else {}
        started = {self.groups[i]["group"]["module"] for i in self.marks}
        for i, g in self.groups.items():
            cards, spec, lock = by_group[i], g["group"], None
            if not poles and (spec["exam"], spec["block"]) in NEED_POLES:
                lock, cards = "after PASQ", spec["items"]
            elif later.get(spec["module"], "") > daily.local_date(app, daily._account(app, self.aid)).isoformat() \
                    and spec["module"] not in started:
                lock = "again from " + later[spec["module"]]
            g.update(cards=cards, locked=lock,
                     pending=[] if lock else [q for q in cards if (q["exam"], q["item"]) not in self.ans])
        if not poles:  # of PASQ Basic's groups, half are asked: one pole of each pair
            twins = [g for g in self.groups.values() if g["group"]["exam"] == "pasqb"]
            order = {q["item"]: q["order"] for q in app.runner.sequence(row) if q["exam"] == "pasqb"}
            seen = set()
            for g in twins:
                g["cards"] = [i for i in g["cards"] if order[i] not in seen and not seen.add(order[i])]

    def done(self, g):
        return not g["locked"] and not g["pending"]

    def count(self, groups):
        """(cards answered or skipped, cards) of these groups."""
        total = sum(len(g["cards"]) for g in groups)
        return total - sum(len(g["cards"] if g["locked"] else g["pending"]) for g in groups), total

    def by(self, field):
        """{exam or module: its groups}."""
        out = {}
        for g in self.groups.values():
            out.setdefault(g["group"][field], []).append(g)
        return out

    def ready(self):
        """The modules with every card that feeds them answered or skipped."""
        return {m for m, gs in self.by("module").items() if all(self.done(g) for g in gs)}

    def summary(self):
        done, total = self.count(self.groups.values())
        exams = self.by("exam").values()
        return {"session_id": self.sid, "number": self.row["course_no"], "cards_total": total, "cards_done": done,
                "instruments_total": len(exams), "instruments_done": sum(all(map(self.done, gs)) for gs in exams)}

    def object(self):
        return dict(self.summary(), started_at=self.row["created_at"])


def retakes(app, aid):
    """{module: the date a retake of it opens}, for the course's modules that have a take: the last take's date and the
    module's interval (clarity.json, tables.retake). A module with no interval there is not named."""
    days = _clarity()["tables"]["retake"]["min_interval_days"]
    snap = app._profile_snapshot(aid) or {}
    out = {}
    for m in {g["module"] for g in read_groups()}:
        at = (((snap.get("modules") or {}).get(m) or {}).get("observation") or {}).get("observed_at")
        if at and days.get(m) is not None:
            out[m] = (dt.date.fromisoformat(at[:10]) + dt.timedelta(days=days[m])).isoformat()
    return out


# ---- after a hand ------------------------------------------------------------------------------
def settle(app, account, hand=None):
    """Brings the course up to date with its answers: marks the groups and instruments that are complete, takes the
    primitive poles, and scores each module whose cards are all in. Safe to repeat. hand: the daily_plan row being
    closed; its number and date are kept with what it completed. -> State"""
    row = latest(app, account["id"])
    st = State(app, row)
    if row["status"] != "open":
        return st
    _mark(app, st, hand)
    if _take_poles(app, st):
        st = State(app, row)
    # The provisional role (phase 9) goes here: a reading of the modules that are not ready yet.
    _score(app, account, st)
    runs = _runs(app, st.sid)
    if all(map(st.done, st.groups.values())) and not any(map(_unfinished, runs)):
        app.db.x("UPDATE exam_session SET status = 'scored', finished_at = ? WHERE id = ? AND status = 'open'",
                 (runs[-1]["at"] if runs else now_iso(), st.sid))
    return State(app, latest(app, account["id"]))


def _mark(app, st, hand):
    at = now_iso()
    by = (hand["local_date"], hand["number"]) if hand else (None, None)

    def upsert(table, column, key, groups):
        first = [st.ans[k]["at"] for g in groups for k in ((g["group"]["exam"], i) for i in g["group"]["items"]) if k in st.ans]
        if not first:
            return
        done = (at, *by) if all(map(st.done, groups)) else (None, None, None)
        app.db.x("INSERT INTO {0}(session_id, {1}, started_at, done_at, done_on, done_hand) VALUES (?,?,?,?,?,?) "
                 "ON CONFLICT (session_id, {1}) DO UPDATE SET done_at = excluded.done_at, done_on = excluded.done_on, "
                 "done_hand = excluded.done_hand WHERE {0}.done_at IS NULL".format(table, column),
                 (st.sid, key, min(first), *done))
    for i, g in st.groups.items():
        upsert("group_state", "group_id", i, [g])
    for e, gs in st.by("exam").items():
        upsert("exam_progress", "exam", e, gs)


def _lock(app, st, groups):
    at = now_iso()
    for g in groups:
        app.db.x("INSERT INTO group_state(session_id, group_id, started_at, locked_at) VALUES (?,?,?,?) "
                 "ON CONFLICT (session_id, group_id) DO UPDATE SET locked_at = excluded.locked_at",
                 (st.sid, g["group"]["id"], at, at))


def _take_poles(app, st):
    """Once PASQ Primitive is complete, the poles it gives are kept as the answers to PASQ Basic's own questions for
    them, which choose its cards. Nothing goes to the profile yet. -> True when they were taken now."""
    groups = st.by("exam")["pasq"]
    if st.poles or not all(map(st.done, groups)):
        return False
    given = {i: a["answer"] for (e, i), a in st.ans.items() if e == "pasq" and not a["skipped"]}
    symbols = pasq.score_primitive(given, pasq.load_key())["symbols"]
    for q in app.runner.sequence(st.row):
        if q.get("prefill"):
            pole = symbols.get(q["prefill"]["profile_key"].split(".")[1])
            if pole:  # none when every card of the dimension was skipped: its Basic cards are not dealt
                app.runner.save_answer(st.aid, st.sid, q["exam"], q["item"], {"answer": pole.rstrip("+")})
    _lock(app, st, groups)
    return True


def _runs(app, sid):
    return (loads(app.db.one("SELECT scored FROM exam_session WHERE id = ?", (sid,))["scored"]) or {}).get("runs", [])


def _unfinished(run):
    """Interrupted, or a scorer failed (a refusal, "not scored: ...", is an outcome and is not tried again)."""
    return "scored" not in run or any(not str(e).startswith("not scored:") for e in run["errors"].values())


def _score(app, account, st):
    """The completion runs: each module once, when everything that feeds it is in, as an ordinary take under the run
    id "<course>.<n>". A run is written down before it starts, so an interrupted one is repeated under its own id."""
    runs = _runs(app, st.sid)
    new = sorted(st.ready() - {m for r in runs for m in r["modules"]})
    if new:
        runs.append({"id": "%s.%d" % (st.sid, len(runs) + 1), "at": now_iso(), "modules": new})
        _lock(app, st, [g for g in st.groups.values() if g["group"]["module"] in new])
        app.db.x("UPDATE exam_session SET scored = ? WHERE id = ?", (dumps({"runs": runs}), st.sid))
    todo = [r for r in runs if _unfinished(r)]
    subject, runner = account["subject_uid"], app.runner
    for run in todo:
        given = {}  # read after the lock, so no later change is missed
        for exam, items in runner.by_exam(st.aid, st.sid).items():
            for i, a in items.items():
                g = card_groups().get((exam, i))
                # an answer that is on no card (the poles, "About you") goes where its instrument goes
                if (g["module"] if g else load_all()[exam]["module"]) in run["modules"]:
                    given.setdefault(exam, {})[i] = a
        row = dict(runner.session(st.aid, st.sid), finished_at=run["at"])
        earlier = runner.earlier_answers(st.aid, st.sid, EARLIER_GROUPS, before=run["at"], profile=app._kept_answers(subject))
        before, _ = app._records_around(st.aid, subject, row)
        res = app.pipeline.run(subject, run["id"], given, runner.consistency_responses(st.aid, st.sid), at=run["at"],
                               earlier=earlier, seq=runner.sequence(row), prior_checks=before, only=run["modules"],
                               course=st.sid)
        run.update(scored=res["scored"], errors=res["errors"])
        app.db.x("UPDATE exam_session SET scored = ? WHERE id = ?", (dumps({"runs": runs}), st.sid))
    if todo:
        app.store.refresh_readings(subject)


def check(app, st):
    """The consistency check on everything answered so far; the result is kept as the course's. -> the ids of the
    divergences no earlier hand of the course had found."""
    responses = app.runner.consistency_responses(st.aid, st.sid)
    if not responses:
        return []
    res = app.pipeline.consistency(responses, now_iso())
    app.db.x("UPDATE exam_session SET consistency = ? WHERE id = ?", (dumps(web._without_answers(res)), st.sid))
    known = {d for r in app.db.q("SELECT divergences FROM daily_plan WHERE session_id = ?", (st.sid,))
             for d in loads(r["divergences"]) or []}
    return [d["id"] for d in res["values"].get("consistency.divergences") or [] if d["id"] not in known]


# ---- the routes --------------------------------------------------------------------------------
def start(app, req):
    """POST /api/me/course."""
    aid = req.account["id"]
    with app.course_lock:
        row = latest(app, aid)
        fresh = row is None or row["status"] != "open"
        if fresh:
            exams = list(dict.fromkeys(e for e, _ in hands.ORDER))
            app.runner.create(aid, exams, course_no=row["course_no"] + 1 if row else 1)
            row = latest(app, aid)
        return 201 if fresh else 200, State(app, row).object()


def path(app, req):
    """GET /api/me/path."""
    aid = req.account["id"]
    row = latest(app, aid)
    if row is None:
        raise web.HTTPError(409, "no course has been started", reason="no_course")
    st = State(app, row)
    instruments = []
    for e, gs in st.by("exam").items():
        x = load_all()[e]
        done, total = st.count(gs)
        left = [g for g in gs if not st.done(g)]
        status = "done" if not left else "started" if done else "locked" if all(g["locked"] for g in left) else "available"
        instruments.append({"exam": e, "title": x["title"], "short_title": x.get("short_title"),
                            "station": stations().get(x["module"]), "status": status,
                            "locked_reason": left[0]["locked"] if status == "locked" else None,
                            "cards_done": done, "cards_total": total,
                            # which half of PASQ Basic is asked is not known while it waits
                            "groups": [_group(st, g) for g in gs if g["cards"] and not (e == "pasqb" and g["locked"])]})
    birth = app.db.one("SELECT time, time_source FROM birth WHERE account_id = ?", (aid,))
    wechsler = any(r["status"] == "scored" and "pas_wechsler" in loads(r["exams"])
                   for r in app.db.q("SELECT exams, status FROM exam_session WHERE account_id = ?", (aid,)))
    verified = birth is not None and birth["time"] is not None and birth["time_source"] in birthrecord.RECORD_SOURCES
    return 200, {"course": st.summary(), "instruments": instruments,
                 "side": [{"id": "pas_wechsler", "status": "done" if wechsler else "available"},
                          {"id": "verified_birth_time", "status": "done" if verified else "available"}],
                 "stages": _stages(app, req.account),
                 "retakes": [{"module": m, "available_on": on} for m, on in sorted(retakes(app, aid).items())]}


def _group(st, g):
    done, total = st.count([g])
    return {"id": g["group"]["id"], "idea": g["group"]["idea"],
            "status": "done" if st.done(g) else "started" if done else "waiting", "cards_done": done, "cards_total": total}


def _stages(app, account):
    """The stages of emergence in order, each reached or not, in words."""
    names = next(k["range"] for k in _clarity()["parameters"] if k["name"] == "clarity.emergence_name")
    snap = daily.snapshot_on(app.store, account["subject_uid"], daily.local_date(app, account))
    now = -1
    if snap and snap.get("modules"):
        now = names.index(outputs.gathered(snap).keys["clarity.emergence_name"].value)
    return [{"name": daily._stage(n), "reached": i <= now} for i, n in enumerate(names)]
