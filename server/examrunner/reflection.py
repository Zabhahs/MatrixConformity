"""The journal's Reflection part (docs/modules/reflection.md): today's guided exercise and keeping a completed one.

The exercise is chosen by modules/reflection/select.py. A completed one is a journal entry of kind reflection."""
import datetime as dt
import functools
import math
import time
import zoneinfo

from intake.core import Clock
from reflection import select

from . import outputs
from .journal import _clean, _write_counts, add_entry, zone_of
from .runner import RunnerError


def _today(account):
    return Clock(zone_of(account)).epoch(int(time.time()))[1][:10]


def _began(account, date):
    """The last second before the account's local day `date`, in UTC. What is chosen for a day is chosen from what
    was known then, so the same day gives the same exercise."""
    midnight = dt.datetime.combine(dt.date.fromisoformat(date), dt.time(), zoneinfo.ZoneInfo(zone_of(account)))
    return (midnight.astimezone(dt.timezone.utc) - dt.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _done(db, account_id, yesterday, date, began):
    """local date -> ids of the exercises completed that day; yesterday's only as they were kept by `began`."""
    out = {}
    for r in db.q("SELECT exercise_id, substr(local, 1, 10) AS day FROM journal_entry WHERE account_id = ? "
                  "AND kind = 'reflection' AND (substr(local, 1, 10) = ? OR substr(local, 1, 10) = ? AND created_at <= ?)",
                  (account_id, date, yesterday, began)):
        out.setdefault(r["day"], []).append(r["exercise_id"])
    return out


def _insights(app, account, began):
    """The ids of the insights that had fired by `began`, through the gather."""
    snap = app.store.snapshot(account["subject_uid"], began, strict=False)
    if not (snap and snap.get("modules")):
        return []
    return [i["id"] for group in outputs.insights_full(outputs.gathered(snap))["groups"].values() for i in group]


def _reads_insights():
    """Whether any row but the default one is approved; without one no insight is read."""
    return any(r["status"] == "approved" and "none_of_the_above" not in r["when"] for r in select.MAPPING["rows"])


def get_today(app, req):
    """GET /api/me/reflection/today -> {exercise: {id, title, minutes, steps, reason} or null, done_today}"""
    account = req.account
    date = _today(account)
    yesterday = (dt.date.fromisoformat(date) - dt.timedelta(1)).isoformat()
    began = _began(account, date)
    done = _done(app.db, account["id"], yesterday, date, began)
    # shortcut: no `hand` yet, the server has no hands to read; add it when the daily loop's hands are merged
    exercise = select.today({"account_id": str(account["id"]), "date": date,
                             "insights": _insights(app, account, began) if _reads_insights() else [], "done": done})
    return 200, {"exercise": exercise, "done_today": date in done}


def _value(name, v):
    """An answer as readable text: a list is one line an item."""
    items = v if isinstance(v, list) else [v]
    if not all(type(x) in (str, int) or type(x) is float and math.isfinite(x) for x in items):
        raise RunnerError("%s: text, a number or a list of those" % name)
    texts = [t for t in (_clean(x).strip() for x in items) if t]
    return "\n".join("- " + t for t in texts) if isinstance(v, list) else "".join(texts)


def _page(step, answers):
    """One step's prompt and what was written under it; empty when nothing was."""
    names = [f["name"] for f in step["fields"]]
    written = []
    for name in names:
        text = _value(name, answers[name]) if name in answers else ""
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
    op = _clean(req.body.get("op_id") or "")[:100] or None
    e = add_entry(app.db, req.account["id"], text, "reflection", op, xid, title=exercise["title"],
                  at=str(req.body.get("at") or "") or None)
    _write_counts(app, req.account)    # as after every new entry; it also makes the profile the export needs
    return (201 if e.pop("added") else 200), e


def routes(app):
    """The reflection's rows of App.routes."""
    return [("GET", r"/api/me/reflection/today", functools.partial(get_today, app), True),
            ("POST", r"/api/me/reflection", functools.partial(post_reflection, app), True)]
