"""The login days of an account, and what is read from them: the two meters, the level, the day's maxim and
the garden (modules/garden, modules/visualizer/resolver/garden.py; docs/modules/garden.md)."""
import datetime as dt
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from garden import cultivation
from visualizer.resolver import garden as layer


def local_date(account, now=None):
    """The account's local date: in its `tz` column when the account has one, else UTC."""
    now = now or dt.datetime.now(dt.timezone.utc)
    zone = dt.timezone.utc
    tz = account["tz"] if "tz" in account.keys() else None
    if tz:
        try:
            zone = ZoneInfo(tz)
        except (ZoneInfoNotFoundError, ValueError, OSError):
            pass
    return now.astimezone(zone).date()


def record(db, account, now=None):
    """Keep the day of a signed-in request; the first one of a local day writes the row."""
    now = now or dt.datetime.now(dt.timezone.utc)
    key = (account["id"], local_date(account, now).isoformat())
    if db.one("SELECT 1 FROM login_day WHERE account_id = ? AND day = ?", key) is None:
        db.x("INSERT INTO login_day(account_id, day, first_at) VALUES (?,?,?) ON CONFLICT (account_id, day) DO NOTHING",
             key + (now.isoformat(),))


def zone_set(db, account_id, tz):
    """For when an account's zone is first stored: re-date its rows from their first_at in that zone. Rows that move
    to a later date go newest first, then rows that move earlier go oldest first, so a run of days stays a run.
    A row whose new date another row of the account holds is left as it is."""
    moves = [(r["day"], local_date({"tz": tz}, dt.datetime.fromisoformat(r["first_at"])).isoformat())
             for r in db.q("SELECT day, first_at FROM login_day WHERE account_id = ? ORDER BY first_at, day", (account_id,))]
    for old, new in [m for m in reversed(moves) if m[1] > m[0]] + [m for m in moves if m[1] < m[0]]:
        db.x("UPDATE login_day SET day = ? WHERE account_id = ? AND day = ? AND NOT EXISTS "
             "(SELECT 1 FROM login_day WHERE account_id = ? AND day = ?)", (new, account_id, old, account_id, new))


def scene_input(db, account, now=None):
    """The resolver's `garden` input: the login days in the order they happened."""
    days = [r["day"] for r in db.q("SELECT day FROM login_day WHERE account_id = ? ORDER BY first_at, day",
                                   (account["id"],))]
    return {"seed": account["subject_uid"], "days": days,
            "streak": cultivation.streak(days, local_date(account, now).isoformat())}


def _words(n, tail):
    return "%d %s %s" % (n, "day" if n == 1 else "days", tail)


def meters_and_maxim(db, account, now=None, garden=None):
    """-> {meters: {total, streak: {days, words}}, level: {score, number, name, placeholder, next}, maxim}."""
    g = garden or scene_input(db, account, now)
    counts = {"total": cultivation.total(g["days"]), "streak": g["streak"]}
    data = layer.load()
    score = counts[data["meters"]["level"]]
    reached, nxt = cultivation.level(score, data["levels"])
    line = cultivation.maxim(cultivation.load_maxims(), g["days"][0], local_date(account, now).isoformat()) \
        if g["days"] else None
    return {"meters": {"total": {"days": counts["total"], "words": _words(counts["total"], "in the garden")},
                       "streak": {"days": counts["streak"], "words": _words(counts["streak"], "in a row")}},
            "level": {"score": score, "number": reached["number"] if reached else 0,
                      "name": reached["name"] if reached else None,
                      "placeholder": bool(data.get("levels_are_placeholders")),
                      "next": {"name": nxt["name"], "days": nxt["days"]} if nxt else None},
            "maxim": line}


def screen(db, account, now=None):
    """GET /api/me/garden: meters_and_maxim() and the scene's garden."""
    g = scene_input(db, account, now)
    return dict(meters_and_maxim(db, account, now, garden=g), garden=layer.build(g))
