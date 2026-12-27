"""The Homunculus as the guide: what the server holds, mapped onto the day modules/homunculus/lines.py reads.
new_insights is left out: nothing yet stores what was seen last.

GET /api/me/homunculus/today[?done=hand,reveal][&seconds=4.2,9,3]
done and seconds are what the page saw happen; the server stores neither yet. The journal it does store."""
import datetime as dt
import math
import zoneinfo

from homunculus import lines

from . import outputs
from .journal import zone_of

STEPS = ("horoscope", "hand", "reveal")
FIELDS = ("id", "title", "text", "actions", "timing")


def guide_today(app, req):
    account, now = req.account, dt.datetime.now(dt.timezone.utc)
    try:
        zone = zoneinfo.ZoneInfo(zone_of(account))
    except (ValueError, zoneinfo.ZoneInfoNotFoundError):
        zone = dt.timezone.utc
    local = now.astimezone(zone)
    date = local.date()
    first = dt.datetime.fromisoformat(account["created_at"].replace("Z", "+00:00")).astimezone(zone).date()

    insights, words = [], {}
    snap = app.store.snapshot(account["subject_uid"], None, strict=False)
    if snap:  # an empty profile still gets his lines
        screen = outputs.insights_screen(outputs.insights_full(outputs.gathered(snap)))
        insights = [{k: i[k] for k in FIELDS if k in i} for group in screen["groups"].values() for i in group]
        lord = app.store.values_of(snap).get("jyotish.mahadasha")
        if isinstance(lord, str):
            words["jyotish.mahadasha"] = lord

    seconds = _seconds(req.query.get("seconds"))
    said = req.query.get("done", "").split(",") + (["hand"] if seconds else [])
    done = [s for s in STEPS if s in said]
    if app.db.one("SELECT 1 FROM journal_entry WHERE account_id = ? AND kind = 'written' AND substr(local, 1, 10) = ?",
                  (account["id"], date.isoformat())):
        done.append("journal")

    return lines.today({"account_id": str(account["id"]), "date": date.isoformat(), "local_hour": local.hour,
                        "days_since_first_login": max(0, (date - first).days), "done": done, "in_hand": False,
                        "seconds_on_card": seconds, "insights": insights, "words": words})


def _seconds(text):
    """The query's seconds per card: at most a hand of seven; anything unreadable is no hand."""
    try:
        out = [float(s) for s in (text or "").split(",")[:7]]
    except ValueError:
        return []
    return out if all(math.isfinite(s) and s >= 0 for s in out) else []
