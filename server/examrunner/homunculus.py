"""The Homunculus on the server: the guide's day, and the conversation (docs/modules/homunculus.md).

GET    /api/me/homunculus/today[?done=hand,reveal][&seconds=4.2,9,3]   his lines (modules/homunculus/lines.py)
POST   /api/me/homunculus/messages {text, conversation_id?, stream?}   one turn
GET    /api/me/homunculus/conversations                                conversations, memory, draught, name
DELETE /api/me/homunculus/conversations?id=n
DELETE /api/me/homunculus/memory?id=n
PUT    /api/me/homunculus/name {name}
POST   /api/me/homunculus/insights-seen                                the insights of now have been seen

done and seconds are what the page saw happen; the server stores neither yet. The journal it does store."""
import datetime as dt
import functools
import json
import math
import os
import re
import threading
import zoneinfo

import mclog
from homunculus import context, conversation, grounding, lines, memory, scripted
from homunculus.provider import FakeProvider
from intake.store import EntryStore

from . import journal, outputs
from .db import dumps, loads
from .runner import Conflict, NotFound, RunnerError, now_iso

STEPS = ("horoscope", "hand", "reveal")
FIELDS = ("id", "title", "text", "actions", "timing")
# handled in the analysis only (TODO.md section 2): he says there is something new to read, never its title or words
ANALYSIS_ONLY = {"BL-SELF-HARM-MARKED"}
PER_ENTRY = 2                       # replies a journal entry adds (docs/audit/loop-council/companion-lead.md 4.3)
KEY_WORDS, ENTRIES = 3, 5           # words of a message the journal is searched for, entries brought at most
MEMORIES = 20                       # memory items brought to a turn, besides the commitments that are due
PAGE = 50                           # conversations listed, newest first
NAME_LENGTH = 40
# the last message of a summary's request
KEEP = "Keep what matters from this conversation in a sentence or two, and what I said I would do, with its day."


# ---- the day ----------------------------------------------------------------------------------------
def _day(app, account, query):
    """The day modules/homunculus/lines.py describes, from what the server holds."""
    now = dt.datetime.now(dt.timezone.utc)
    try:
        zone = zoneinfo.ZoneInfo(journal.zone_of(account))
    except (ValueError, zoneinfo.ZoneInfoNotFoundError):
        zone = dt.timezone.utc
    local = now.astimezone(zone)
    date = local.date()
    first = dt.datetime.fromisoformat(account["created_at"].replace("Z", "+00:00")).astimezone(zone).date()

    insights, words = [], {}
    snap = app.store.snapshot(account["subject_uid"], None, strict=False)
    if snap:  # an empty profile still gets his lines
        g = outputs.gathered(snap)
        screen = outputs.insights_screen(outputs.insights_full(g))
        insights = [{k: i[k] for k in (("id",) if i["id"] in ANALYSIS_ONLY else FIELDS) if k in i}
                    for group in screen["groups"].values() for i in group]
        lord = outputs.gathered_value(g, "jyotish.mahadasha")
        if isinstance(lord, str):
            words["jyotish.mahadasha"] = lord

    seconds = _seconds(query.get("seconds"))
    said = query.get("done", "").split(",") + (["hand"] if seconds else [])
    done = [s for s in STEPS if s in said]
    if _entries_written(app, account, date.isoformat()):
        done.append("journal")

    day = {"account_id": str(account["id"]), "date": date.isoformat(), "local_hour": local.hour,
           "days_since_first_login": max(0, (date - first).days), "done": done, "in_hand": False,
           "seconds_on_card": seconds, "insights": insights, "words": words,
           "reminder_unset": not app.db.one("SELECT 1 FROM reminder WHERE account_id = ?",
                                          (account["id"],))}
    if account["homunculus_name"]:
        day["name"] = account["homunculus_name"]
    seen = loads(account["insights_seen"])
    if seen is not None:    # None: the page has never said, so what is new is not known
        day["new_insights"] = [i["id"] for i in insights if i["id"] not in seen]
    return day


def guide_today(app, req):
    return lines.today(_day(app, req.account, req.query))


def _seconds(text):
    """The query's seconds per card: at most a hand of seven; anything unreadable is no hand."""
    try:
        out = [float(s) for s in (text or "").split(",")[:7]]
    except ValueError:
        return []
    return out if all(math.isfinite(s) and s >= 0 for s in out) else []


# ---- the draught --------------------------------------------------------------------------------------
def _entries_written(app, account, date):
    """How many entries the person wrote that day: a count, no text."""
    return app.db.one("SELECT count(*) FROM journal_entry WHERE account_id = ? AND kind = 'written' "
                      "AND substr(local, 1, 10) = ?", (account["id"], date))[0]


def _draught(app, account, date):
    """{size, left}: the day's replies with their top-ups, and how many are left."""
    size = app.cfg.homunculus_draught + PER_ENTRY * _entries_written(app, account, date)
    used = app.db.one("SELECT count(*) FROM usage_ledger WHERE account_id = ? AND date = ? AND counted = 1",
                      (account["id"], date))[0]
    return {"size": size, "left": max(0, size - used)}


# ---- the provider --------------------------------------------------------------------------------------
def _fake(model):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "homunculus_replies.json"),
              encoding="utf-8") as f:
        return FakeProvider(json.load(f)["replies"])


# name -> f(model) -> an object with reply(request) (modules/homunculus/provider.py). The names config.py's routes take.
PROVIDERS = {"fake": _fake}


class DraughtOut(Exception):
    pass


class NoReply(Exception):
    def __init__(self, tokens_in=0, tokens_out=0):
        super().__init__()
        self.tokens = {"tokens_in": tokens_in, "tokens_out": tokens_out}


def _count(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _shaped(reply):
    """Whether a reply has the shape modules/homunculus/provider.py gives; a refused one's text and sources are not read."""
    if not (isinstance(reply["refused"], bool) and _count(reply["tokens_in"]) and _count(reply["tokens_out"])):
        return False
    if reply["refused"]:
        return True
    commitments = reply.get("commitments") or []
    return (isinstance(reply["text"], str) and isinstance(reply["sources"], list)
            and all(isinstance(i, str) for i in reply["sources"]) and isinstance(commitments, list)
            and all(isinstance(c, dict) and isinstance(c.get("text"), str) for c in commitments))


class Seam:
    """The configured provider of a route, called only while the draught lasts; whatever goes wrong in it is NoReply."""

    def __init__(self, app, route, left):
        self.name, self.model = app.cfg.homunculus_routes[route]
        self.left = left

    def reply(self, request):
        if self.left <= 0:
            raise DraughtOut()
        reply = None
        try:
            reply = PROVIDERS[self.name](self.model).reply(request)
            if not _shaped(reply):
                raise ValueError("not a reply")
            return reply
        except Exception as e:      # the fake has no reply for the message; a real one cannot be reached, or is malformed
            mclog.emit("server.homunculus.provider", mclog.WARNING, provider=self.name, model=self.model,
                       error=type(e).__name__)
            got = reply if isinstance(reply, dict) else {}
            raise NoReply(*(got[k] if _count(got.get(k)) else 0 for k in ("tokens_in", "tokens_out"))) from e


def _ledger(app, account, date, route, status, counted=False, tokens_in=0, tokens_out=0):
    """The statement and values of one ledger row. A price is dollars per million tokens, so tokens times price is
    millionths of a dollar."""
    provider, model = app.cfg.homunculus_routes[route]
    price_in, price_out = app.cfg.homunculus_prices[model]
    return ("INSERT INTO usage_ledger(account_id, date, route, provider, model, status, counted, tokens_in, tokens_out, "
            "cost, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (account["id"], date, route, provider, model, status, int(counted), tokens_in, tokens_out,
             round(tokens_in * price_in + tokens_out * price_out), now_iso()))


# ---- what he brings to a turn ------------------------------------------------------------------------------
def _journal(app, account, message="", ids=()):
    """Journal entries for his context (by the message's key words) or for the chips of a reply (by id). The one place
    the conversation reads journal text; nothing unless MC_HOMUNCULUS_JOURNAL is on."""
    if not app.cfg.homunculus_journal:
        return []
    if ids:
        return [e for e in EntryStore(app.db).entries(account["id"]) if str(e["id"]) in ids]
    words = sorted({w for w in re.findall(r"\w+", message.lower()) if len(w) > 3}, key=lambda w: (-len(w), w))
    found = {e["id"]: e for w in words[:KEY_WORDS] for e in journal.search(app.db, account["id"], w, ENTRIES)}
    return sorted(found.values(), key=lambda e: e["ts_utc"], reverse=True)[:ENTRIES]


def _memory(app, account):
    return memory.listed([dict(r) for r in app.db.q(
        "SELECT id, kind, text, date, due FROM conversation_memory WHERE account_id = ? ORDER BY id DESC", (account["id"],))])


def _cards(app, account, ids, day, items):
    """What each cited id is, as it stands now: {id: {id, kind, title, text, date}}; text None when it is gone."""
    entries = _journal(app, account, ids={i[8:] for i in ids if i.startswith("journal:")}) \
        if any(i.startswith("journal:") for i in ids) else []
    known = {s["id"]: s for s in context.build(day, [], journal=entries, memory=items)["sources"]}
    return {i: known.get(i) or {"id": i, "kind": i.partition(":")[0], "title": None, "text": None, "date": None} for i in ids}


def _messages(app, conversation_id):
    return app.db.q("SELECT role, text, sources, created_at FROM conversation_message WHERE conversation_id = ? ORDER BY id",
                    (conversation_id,))


def _summarise(app, account, conversation_id, day):
    """End a conversation and keep what the provider makes of it: its text as a summary, and each of `commitments`
    ([{text, due}], which a summary's reply may carry beside the usual fields). What fails the checks is not kept."""
    app.db.x("UPDATE conversation SET ended_at = ? WHERE id = ?", (now_iso(), conversation_id))
    talk = [{"role": m["role"], "text": m["text"]} for m in _messages(app, conversation_id)]
    request = context.build(day, talk + [{"role": "person", "text": KEEP}])
    try:
        reply = Seam(app, "summary", 1).reply(request)
    except NoReply as e:
        app.db.x(*_ledger(app, account, day["date"], "summary", "failed", **e.tokens))
        return
    kept = []
    if not reply["refused"]:
        for kind, c in [("summary", reply)] + [("commitment", c) for c in reply.get("commitments") or []]:
            if not grounding.check({"text": c["text"], "sources": []}, request):
                kept = memory.add(kept, len(kept), kind, c["text"], day["date"], _date(c.get("due")))
    app.db.x(*_ledger(app, account, day["date"], "summary", "refused" if reply["refused"] else "ok" if kept else "failed",
                      tokens_in=reply["tokens_in"], tokens_out=reply["tokens_out"]))
    for i in kept:
        app.db.x("INSERT INTO conversation_memory(account_id, conversation_id, kind, text, date, due) VALUES (?,?,?,?,?,?)",
                 (account["id"], conversation_id, i["kind"], i["text"], i["date"], i["due"]))


def _date(text):
    try:
        return dt.date.fromisoformat(text).isoformat()
    except (TypeError, ValueError):
        return None


# ---- routes: (app, request) -> (status, body) ---------------------------------------------------------------
# One turn at a time per account, so two messages sent together cannot both take the last of the draught.
# shortcut: holds within one server process; count and claim in one database transaction when there are several.
_TURNS = {}


def _turn_lock(account):
    return _TURNS.setdefault(account["id"], threading.Lock())


def _string(req, key):
    """The body's string under key, "" when it has none."""
    value = req.body.get(key)
    if value is not None and not isinstance(value, str):
        raise RunnerError("%s must be a string" % key)
    return journal._clean(value or "")


def post_message(app, req):
    text = _string(req, "text").strip()
    if not text:
        raise RunnerError("text is required")
    with _turn_lock(req.account):
        body = _turn(app, req.account, text, req.body.get("conversation_id"))
    if body["status"] == "out":
        return 429, body
    if req.body.get("stream"):
        return 200, {"_stream": _stream(body), "_type": "application/x-ndjson; charset=utf-8"}
    return 200, body


def _stream(body):
    """One JSON line per word of the checked reply, {"text"}, then one line with the whole answer, {"done"}."""
    for piece in re.findall(r"\s*\S+", body.get("text") or ""):
        yield json.dumps({"text": piece}, ensure_ascii=False) + "\n"
    yield json.dumps({"done": body}, ensure_ascii=False) + "\n"


def _turn(app, account, text, conversation_id):
    talk = []
    if conversation_id is not None:
        row = app.db.one("SELECT ended_at FROM conversation WHERE id = ? AND account_id = ?",
                         (conversation_id, account["id"])) if _is_id(conversation_id) else None
        if row is None:
            raise NotFound("no such conversation")
        if row["ended_at"]:
            raise Conflict("this conversation has ended")
        talk = [{"role": m["role"], "text": m["text"]} for m in _messages(app, conversation_id)]

    day = _day(app, account, {})
    date = day["date"]
    draught = _draught(app, account, date)
    items = _memory(app, account)
    due = memory.due(items, date)
    brought = due + [i for i in items if i not in due][:MEMORIES]

    try:
        result = conversation.turn(Seam(app, "reply", draught["left"]), day, talk + [{"role": "person", "text": text}],
                                   journal=_journal(app, account, text), memory=brought)
    except DraughtOut:
        return {"status": "out", "error": "The draught is out for today.", "draught": draught}
    except NoReply as e:
        result = dict(e.tokens, status="failed", counted=False)

    if result["status"] == "scripted":
        cid = _store(app, account, conversation_id, text, ended=True)
        return dict(result, conversation_id=cid, draught=draught)
    row = _ledger(app, account, date, "reply", result["status"], result["counted"], result["tokens_in"], result["tokens_out"])
    if result["status"] != "ok":
        app.db.x(*row)
        if result.get("failures"):
            mclog.emit("server.homunculus.dropped", mclog.WARNING, failures=len(result["failures"]))
        return {"status": result["status"], "counted": False, "conversation_id": conversation_id, "draught": draught}
    cid = _store(app, account, conversation_id, text, result, row)
    if conversation_id is None:     # his first reply of a new conversation ends the open ones, each kept as a summary
        for r in app.db.q("SELECT id FROM conversation WHERE account_id = ? AND ended_at IS NULL AND id <> ? ORDER BY id",
                          (account["id"], cid)):
            _summarise(app, account, r["id"], day)
    cards = _cards(app, account, result["sources"], day, items)
    return {"status": "ok", "counted": True, "text": result["text"], "sources": [cards[i] for i in result["sources"]],
            "conversation_id": cid, "draught": _draught(app, account, date)}


def _store(app, account, conversation_id, text, result=None, ledger=None, ended=False):
    """The person's message, his reply to it and its ledger row, in one transaction; returns the conversation's id."""
    now = now_iso()
    message = ("INSERT INTO conversation_message(conversation_id, role, text, sources, versions, created_at) "
               "VALUES (?,?,?,?,?,?)")
    with app.db.lock, app.db.conn.transaction():
        run = app.db.conn.execute
        if conversation_id is None:
            conversation_id = run("INSERT INTO conversation(account_id, started_at) VALUES (?,?)", (account["id"], now)).lastrowid
        run(message, (conversation_id, "person", text, None, None, now))
        if result:
            run(message, (conversation_id, "homunculus", result["text"], dumps(result["sources"]), dumps(result["versions"]), now))
        if ledger:
            run(*ledger)
        if ended:
            run("UPDATE conversation SET ended_at = ? WHERE id = ?", (now, conversation_id))
    return conversation_id


def _is_id(v):
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 2 ** 63


def _conversations(app, account, limit=None):
    """Newest first, each with its messages; sources are ids."""
    rows = app.db.q("SELECT id, started_at, ended_at FROM conversation WHERE account_id = ? ORDER BY id DESC"
                    + (" LIMIT %d" % limit if limit else ""), (account["id"],))
    return [dict(r, messages=[dict(m, sources=loads(m["sources"]) or []) for m in _messages(app, r["id"])])
            for r in map(dict, rows)]


def get_conversations(app, req):
    account, day = req.account, _day(app, req.account, {})
    talks, items = _conversations(app, account, PAGE), _memory(app, account)
    cards = _cards(app, account, {i for c in talks for m in c["messages"] for i in m["sources"]}, day, items)
    for c in talks:
        for m in c["messages"]:
            m["sources"] = [cards[i] for i in m["sources"]]
        # only a scripted turn leaves the person's message last: its services, for the card to be shown again
        if c["ended_at"] and c["messages"] and c["messages"][-1]["role"] == "person":
            c["resources"] = scripted.response()["resources"]
    return 200, {"conversations": talks, "memory": items, "draught": _draught(app, account, day["date"]),
                 "name": lines._name(day) or None}


def delete_conversation(app, req):
    with _turn_lock(req.account):
        return _delete(app, req, "conversation")


def delete_memory(app, req):
    return _delete(app, req, "conversation_memory")


def _delete(app, req, table):
    if not app.db.x("DELETE FROM %s WHERE id = ? AND account_id = ?" % table,
                    (journal._int(req, "id", None), req.account["id"])).rowcount:
        raise NotFound("nothing with that id")
    return 200, {"ok": True}


def put_name(app, req):
    """PUT {name}: an empty name takes it back."""
    name = " ".join(_string(req, "name").split())[:NAME_LENGTH].strip() or None
    app.db.x("UPDATE account SET homunculus_name = ? WHERE id = ?", (name, req.account["id"]))
    return 200, {"name": name}


def post_insights_seen(app, req):
    ids = [i["id"] for i in _day(app, req.account, {})["insights"]]
    app.db.x("UPDATE account SET insights_seen = ? WHERE id = ?", (dumps(ids), req.account["id"]))
    return 200, {"seen": ids}


def export(app, account):
    """The export's `homunculus`: his name, every conversation and what he keeps; no key when there is none of it."""
    out = {"name": account["homunculus_name"], "conversations": _conversations(app, account)[::-1],
           "memory": _memory(app, account)}
    return {"homunculus": out} if any(out.values()) else {}


def routes(app):
    """The Homunculus's rows of App.routes. A route set to a provider or a model the server does not know stops it here."""
    for route, (provider, model) in app.cfg.homunculus_routes.items():
        if provider not in PROVIDERS or model not in app.cfg.homunculus_prices:
            raise ValueError("Homunculus route %s: no provider %r, or no price for the model %r" % (route, provider, model))
    path = r"/api/me/homunculus/"
    return [("GET", path + "today", lambda req: (200, guide_today(app, req)), True)] + [
        (method, path + name, functools.partial(fn, app), True) for method, name, fn in (
            ("POST", "messages", post_message),
            ("GET", "conversations", get_conversations),
            ("DELETE", "conversations", delete_conversation),
            ("DELETE", "memory", delete_memory),
            ("PUT", "name", put_name),
            ("POST", "insights-seen", post_insights_seen),
        )]
