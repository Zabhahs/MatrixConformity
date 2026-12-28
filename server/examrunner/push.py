"""Reminders (docs/modules/reminders.md): the account's reminder time, its push subscriptions, who is due now,
the sender seam and the calendar file. The routes are listed by routes(app)."""
import datetime as dt
import functools
import hashlib
import json
import logging
import os
import re
import zoneinfo

from .journal import zone_of
from .runner import NotFound, RunnerError, now_iso

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reminder.json"), encoding="utf-8") as _f:
    TEXT = json.load(_f)
CHANNELS = ("webpush", "apns", "fcm")
WINDOW = 75     # minutes after the reminder time in which a run of `remind` still sends it
# (up to this many days since the last visit, send every n-th day); after the last row, nothing.
# docs/audit/loop-council/retention-designer.md 4.2 (decision L13).
# shortcut: the paper sends the weekly and monthly ones only on a sky or personal event; no event data exists
# yet, so they go by the calendar. Add the condition in due() when it does.
CADENCE = ((2, 1), (7, 2), (30, 7), (90, 30))


def sends_on(days_away):
    return next((days_away % every == 0 or days_away <= 0 for upto, every in CADENCE if days_away <= upto), False)


# ---- the setting and the subscriptions ------------------------------------------------------------
def _zone(account):
    try:
        return zoneinfo.ZoneInfo(zone_of(account))
    except (ValueError, zoneinfo.ZoneInfoNotFoundError):
        return dt.timezone.utc


def _row(db, account_id):
    return db.one("SELECT * FROM reminder WHERE account_id = ?", (account_id,))


def _today(account):
    return dt.datetime.now(_zone(account)).date().isoformat()


def _save(db, account, at=None, on=None):
    """Write the account's setting; what is not given stays. Saving is a visit."""
    old = _row(db, account["id"])
    at = at or (old["at_time"] if old else TEXT["default_time"])
    on = bool(old and old["enabled"]) if on is None else on
    db.x("INSERT INTO reminder(account_id, at_time, enabled, seen_on, updated_at) VALUES (?,?,?,?,?) "
         "ON CONFLICT (account_id) DO UPDATE SET at_time = excluded.at_time, enabled = excluded.enabled, "
         "seen_on = excluded.seen_on, updated_at = excluded.updated_at",
         (account["id"], at, int(on), _today(account), now_iso()))


def _subscriptions(db, account_id):
    return db.q("SELECT * FROM push_subscription WHERE account_id = ? ORDER BY id", (account_id,))


def _public(s):
    """A subscription without its keys."""
    return {k: s[k] for k in ("id", "channel", "endpoint", "created_at", "last_success_at")}


def export(db, account_id):
    """The export's `reminder`: the setting and the subscriptions; no key at all when there is neither."""
    row, subs = _row(db, account_id), _subscriptions(db, account_id)
    if not row and not subs:
        return {}
    return {"reminder": {"at": row["at_time"] if row else None, "on": bool(row and row["enabled"]),
                         "subscriptions": [_public(s) for s in subs]}}


# ---- who is due -----------------------------------------------------------------------------------
def _done(db, account_id, day):
    """Today's visit is done: daily_plan (the daily loop's table) says so. No such table yet: not done."""
    cols = set(db.conn.columns("daily_plan"))
    col = next((c for c in ("completed_at", "done_at") if c in cols), None)
    if not col or not {"account_id", "date"} <= cols:
        return False
    return bool(db.one("SELECT 1 FROM daily_plan WHERE account_id = ? AND date = ? AND %s IS NOT NULL" % col,
                       (account_id, day)))


def _instant(day, at, zone):
    """The UTC moment of `at` (HH:MM) on `day` in `zone`. A time the clocks skip that day: the next one there is."""
    wall = dt.datetime.combine(day, dt.time.fromisoformat(at))
    while True:
        t = wall.replace(tzinfo=zone).astimezone(dt.timezone.utc)
        if t.astimezone(zone).replace(tzinfo=None) == wall:
            return t
        wall += dt.timedelta(minutes=1)


def due(db, now):
    """The accounts to remind at `now` (an aware datetime): [(account row, local date of the reminder)]."""
    out = []
    for r in db.q("SELECT a.*, r.at_time, r.seen_on, r.sent_on FROM reminder r JOIN account a ON a.id = r.account_id "
                  "WHERE r.enabled = 1 AND EXISTS (SELECT 1 FROM push_subscription p WHERE p.account_id = a.id) "
                  "ORDER BY a.id"):
        zone = _zone(r)
        today = now.astimezone(zone).date()
        # today's reminder, or yesterday's when the window runs past midnight
        day = next((d for d in (today, today - dt.timedelta(days=1))
                    if dt.timedelta(0) <= now - _instant(d, r["at_time"], zone) < dt.timedelta(minutes=WINDOW)), None)
        if (day and r["sent_on"] != day.isoformat()
                and sends_on((day - dt.date.fromisoformat(r["seen_on"])).days)
                and not _done(db, r["id"], day.isoformat())):
            out.append((r, day.isoformat()))
    return out


# ---- sending --------------------------------------------------------------------------------------
class RecordingSender:
    """The sender seam: send(subscription, message), raising when it fails. This one keeps what it would have
    sent and sends nothing (`delivers` False: no last-success time is written for it)."""
    delivers = False

    def __init__(self):
        self.sent = []

    def send(self, subscription, message):
        self.sent.append((subscription, message))


def sender(cfg):
    """The configured sender. A Web Push sender would be chosen here."""
    return RecordingSender()


def remind(db, send_with, now=None):
    """Send every due account its reminder, one per subscription. Returns [(account row, subscriptions sent)]."""
    out = []
    message = {"title": TEXT["title"], "body": TEXT["body"]}
    for account, day in due(db, now or dt.datetime.now(dt.timezone.utc)):
        # the day is claimed before sending, so an overlapping run leaves it alone
        if db.x("UPDATE reminder SET sent_on = ? WHERE account_id = ? AND (sent_on IS NULL OR sent_on <> ?)",
                (day, account["id"], day)).rowcount != 1:
            continue
        sent = []
        for s in _subscriptions(db, account["id"]):
            try:
                send_with.send(dict(s), message)
            except Exception:    # one dead device must not stop the others
                logging.getLogger(__name__).exception("reminder not sent to subscription %s", s["id"])
                continue
            sent.append(s["id"])
            if send_with.delivers:
                db.x("UPDATE push_subscription SET last_success_at = ? WHERE id = ?", (now_iso(), s["id"]))
        if sent:
            out.append((account, sent))
        else:
            db.x("UPDATE reminder SET sent_on = ? WHERE account_id = ?", (account["sent_on"], account["id"]))
    return out


# ---- the calendar file ----------------------------------------------------------------------------
def _fold(line):
    """A calendar line in pieces of at most 75 octets, the later ones starting with a space (RFC 5545 3.1)."""
    out, piece = [], ""
    for ch in line:
        if len((piece + ch).encode()) > 75:
            out.append(piece)
            piece = " "
        piece += ch
    return "\r\n".join(out + [piece])


def ics(account, at, url):
    """A daily event at `at`, in floating time: the calendar's own local time, wherever that is."""
    uid = hashlib.sha256(account["subject_uid"].encode()).hexdigest()[:24]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    esc = lambda s: s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//MatrixConformity//reminder//EN",
             "BEGIN:VEVENT", "UID:reminder-%s@matrixconformity" % uid, "DTSTAMP:" + stamp,
             "DTSTART:%sT%s00" % (_today(account).replace("-", ""), at.replace(":", "")), "DURATION:PT10M",
             "RRULE:FREQ=DAILY", "SUMMARY:" + esc(TEXT["title"]), "DESCRIPTION:" + esc(TEXT["body"])]
    if url:
        lines.append("URL:" + url)
    lines += ["BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(TEXT["body"]), "TRIGGER:PT0S", "END:VALARM",
              "END:VEVENT", "END:VCALENDAR"]
    return "".join(_fold(l) + "\r\n" for l in lines)


# ---- routes ---------------------------------------------------------------------------------------
def _state(app, account):
    row = _row(app.db, account["id"])
    return {"at": row["at_time"] if row else TEXT["default_time"], "on": bool(row and row["enabled"]),
            "saved": bool(row),
            "tz": zone_of(account), "vapid_public_key": app.cfg.vapid_public_key,
            "subscriptions": [_public(s) for s in _subscriptions(app.db, account["id"])]}


def get_reminder(app, req):
    """GET /api/me/reminder. The page asks on each visit, which is how the last visit is known."""
    app.db.x("UPDATE reminder SET seen_on = ? WHERE account_id = ?", (_today(req.account), req.account["id"]))
    return 200, _state(app, req.account)


def put_reminder(app, req):
    """PUT /api/me/reminder {at?: "HH:MM", on?: bool}"""
    at, on = req.body.get("at"), req.body.get("on")
    if at is not None and not (isinstance(at, str) and re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", at)):
        raise RunnerError("at is a time of day, HH:MM")
    if on is not None and not isinstance(on, bool):
        raise RunnerError("on is true or false")
    _save(app.db, req.account, at, on)
    return 200, _state(app, req.account)


def _text(v, name):
    if not (isinstance(v, str) and 0 < len(v) <= 2048 and v.isprintable()):
        raise RunnerError("%s is missing or not text" % name)
    return v


def post_subscription(app, req):
    """POST /api/me/push-subscriptions {endpoint, keys: {p256dh, auth}, channel?}: a browser's
    PushSubscription.toJSON() as it is, or a phone shell's {channel, endpoint}."""
    channel = req.body.get("channel", "webpush")
    if channel not in CHANNELS:
        raise RunnerError("channel is one of " + ", ".join(CHANNELS))
    endpoint, p256dh, auth = _text(req.body.get("endpoint"), "endpoint"), None, None
    if channel == "webpush":
        if not endpoint.startswith("https://"):
            raise RunnerError("a web push endpoint is an https URL")
        keys = req.body.get("keys") if isinstance(req.body.get("keys"), dict) else {}
        p256dh, auth = _text(keys.get("p256dh"), "keys.p256dh"), _text(keys.get("auth"), "keys.auth")
    # one device, one account: subscribing again, by this account or the next one on the device, takes it over
    app.db.x("INSERT INTO push_subscription(account_id, channel, endpoint, p256dh, auth, created_at) "
             "VALUES (?,?,?,?,?,?) ON CONFLICT (endpoint) DO UPDATE SET account_id = excluded.account_id, "
             "channel = excluded.channel, p256dh = excluded.p256dh, auth = excluded.auth",
             (req.account["id"], channel, endpoint, p256dh, auth, now_iso()))
    if not _row(app.db, req.account["id"]):
        _save(app.db, req.account)
    return 201, _public(app.db.one("SELECT * FROM push_subscription WHERE endpoint = ?", (endpoint,)))


def delete_subscription(app, req):
    """DELETE /api/me/push-subscriptions {endpoint}"""
    cur = app.db.x("DELETE FROM push_subscription WHERE account_id = ? AND endpoint = ?",
                   (req.account["id"], _text(req.body.get("endpoint"), "endpoint")))
    if not cur.rowcount:
        raise NotFound("no such subscription")
    return 200, {"ok": True}


def get_ics(app, req):
    """GET /api/me/reminder.ics"""
    return 200, {"_text": ics(req.account, _state(app, req.account)["at"], app.cfg.ui_url),
                 "_type": "text/calendar; charset=utf-8"}


def routes(app):
    """The reminders' rows of App.routes."""
    return [(method, path, functools.partial(fn, app), True) for method, path, fn in (
        ("GET", r"/api/me/reminder", get_reminder),
        ("PUT", r"/api/me/reminder", put_reminder),
        ("GET", r"/api/me/reminder\.ics", get_ics),
        ("POST", r"/api/me/push-subscriptions", post_subscription),
        ("DELETE", r"/api/me/push-subscriptions", delete_subscription))]
