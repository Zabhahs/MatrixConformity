"""The journal's Reflection part (docs/modules/reflection.md): today's guided exercise and keeping a completed one.

The exercise is chosen by modules/reflection/select.py. A completed one is a journal entry of kind reflection."""
import datetime as dt
import functools
import time

from intake.core import Clock
from reflection import select

from . import outputs
from .journal import _write_counts, add_entry, zone_of
from .runner import RunnerError

PROMPTS = r"/api/me/prompts"


def _today(account):
    return Clock(zone_of(account)).epoch(int(time.time()))[1][:10]


def _done(db, account_id, days):
    """local date -> ids of the exercises completed that day."""
    out = {}
    for r in db.q("SELECT exercise_id, substr(local, 1, 10) AS day FROM journal_entry WHERE account_id = ? "
                  "AND kind = 'reflection' AND substr(local, 1, 10) IN (?, ?)", (account_id,) + days):
        out.setdefault(r["day"], []).append(r["exercise_id"])
    return out


def _insights(app, account):
    """The ids of the insights that fired, read the way the Homunculus's route reads them."""
    snap = app.store.snapshot(account["subject_uid"], None, strict=False)
    if not snap:
        return []
    return [i["id"] for group in outputs.insights_full(outputs.gathered(snap))["groups"].values() for i in group]


def _prompts(app, req):
    """GET /api/me/prompts (docs/design/daily-loop-api.md 7.2), when the server has that route; else none."""
    for method, path, fn, _ in app.routes:
        if method == "GET" and path == PROMPTS:
            return fn(req)[1].get("prompts") or []
    return []


def get_today(app, req):
    """GET /api/me/reflection/today -> {exercise: {id, title, minutes, steps, reason} or null, done_today}"""
    account = req.account
    date = _today(account)
    yesterday = (dt.date.fromisoformat(date) - dt.timedelta(1)).isoformat()
    done = _done(app.db, account["id"], (yesterday, date))
    # shortcut: no `hand` yet, the server has no hands to read; add it when the daily loop's hands are merged
    exercise = select.today({"account_id": str(account["id"]), "date": date, "insights": _insights(app, account),
                             "prompts": _prompts(app, req), "done": done})
    return 200, {"exercise": exercise, "done_today": date in done}


def _value(v):
    """An answer as readable text: a list is one line an item."""
    if isinstance(v, list):
        return "\n".join("- " + str(x).strip() for x in v if str(x).strip())
    if isinstance(v, (str, int, float)):
        return str(v).strip()
    if v is None:
        return ""
    raise RunnerError("answers: text, a number or a list")


def _page(step, answers):
    """One step's prompt and what was written under it; empty when nothing was."""
    names = [f["name"] for f in step["fields"]]
    written = []
    for name in names:
        text = _value(answers.get(name))
        if text:
            label = name.replace("_", " ").capitalize() + ":\n" if len(names) > 1 else ""
            written.append(label + text)
    return "\n".join([step["prompt"]] + written) if written else ""


def post_reflection(app, req):
    """POST /api/me/reflection {exercise_id, answers: {field name: value}, op_id, at?}: one journal entry."""
    xid = str(req.body.get("exercise_id") or "")
    if xid not in select.EXERCISES or not select.offerable(xid):
        raise RunnerError("unknown exercise_id")
    answers = req.body.get("answers")
    if not isinstance(answers, dict):
        raise RunnerError("answers is required")
    exercise = select.EXERCISES[xid]
    text = "\n\n".join(filter(None, (_page(s, answers) for s in exercise["steps"])))
    if not text:
        raise RunnerError("answers is required")
    op = str(req.body.get("op_id") or "")[:100] or None
    e = add_entry(app.db, req.account["id"], text, "reflection", op, xid, title=exercise["title"],
                  at=str(req.body.get("at") or "") or None)
    _write_counts(app, req.account)    # as after every new entry; it also makes the profile the export needs
    return (201 if e.pop("added") else 200), e


def routes(app):
    """The reflection's rows of App.routes."""
    return [("GET", r"/api/me/reflection/today", functools.partial(get_today, app), True),
            ("POST", r"/api/me/reflection", functools.partial(post_reflection, app), True)]
