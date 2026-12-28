"""Pure functions over the login days (ISO dates) and the data in garden.json and maxims.json."""
import datetime as dt
import json
import os

MAXIMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maxims.json")


def total(days):
    """Every day with a login. It never falls."""
    return len(set(days))


def streak(days, today):
    """Consecutive days with a login, ending today, or yesterday while today has none yet."""
    have = set(days)
    day = dt.date.fromisoformat(today)
    if today not in have:
        day -= dt.timedelta(days=1)
    n = 0
    while day.isoformat() in have:
        n, day = n + 1, day - dt.timedelta(days=1)
    return n


def level(score, ladder):
    """-> (the highest rung reached or None, the next rung or None). A rung: {days, name}."""
    reached = nxt = None
    for number, rung in enumerate(sorted(ladder, key=lambda r: r["days"]), 1):
        if rung["days"] <= score:
            reached = dict(rung, number=number)
        else:
            nxt = dict(rung, number=number)
            break
    return reached, nxt


def load_maxims(path=MAXIMS):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def maxim(data, first_day, today):
    """The day's maxim in the file's order, or None while the file holds none. data["counted_from"]:
    "first_day" (each person starts at the first maxim on their first day) or "date" (everyone reads the
    same one on a given date)."""
    lines = data["maxims"]
    if not lines:
        return None
    day = dt.date.fromisoformat(today)
    if data["counted_from"] == "date":
        n = day.toordinal()
    else:
        n = max(0, (day - dt.date.fromisoformat(first_day)).days)
    return lines[n % len(lines)]
