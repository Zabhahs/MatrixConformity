"""Today's exercise: the data (exercises.json) chosen by the proposed table (mapping.json).

THE DAY (the one input, a plain dict; every caller maps its own payload onto this):

  account_id  str   with the date, chooses among the exercises that qualify
  date        str   YYYY-MM-DD, the person's local date
  insights    list  ids of the insights that fired for the person
  hand        list  the day's question cards, {exam, item, ms_on_card}; optional
  prompts     list  conflicting-answer prompts, {id, text, input, explanation}; open while explanation is null; optional
  done        dict  local date -> ids of the exercises done that day; only yesterday's is read; optional

today(day) returns {id, title, minutes, steps: [{prompt, fields}], reason} or None; reason is the id of
the mapping entry ("row-15", "open_prompt"). Family, sources and the notes on them stay in the data.
No profile key is read: no row keyed on one has a cut-off.
"""
import datetime
import hashlib
import json
import os
import statistics

from homunculus.lines import LINGER_RATIO  # "took long": at least this many times the hand's median

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(*path):
    with open(os.path.join(_HERE, *path), encoding="utf-8") as f:
        return json.load(f)


EXERCISES = {e["id"]: e for e in _load("exercises.json")["exercises"]}
MAPPING = _load("mapping.json")
# the polar line of each question that is on one
LINES = {(i["exam"], i["item"]): i["line"] for i in _load("..", "polar", "data", "key.json")["items"] if i["line"]}


def offerable(exercise_id):
    """Every prompt has wording."""
    return all(s["prompt"] for s in EXERCISES[exercise_id]["steps"])


def today(day):
    yesterday = (datetime.date.fromisoformat(day["date"]) - datetime.timedelta(1)).isoformat()
    done = set((day.get("done") or {}).get(yesterday, []))
    tiers = _tiers(day)
    for avoid in (done, set()):
        for entries in tiers:
            picks = {}
            for entry in entries:
                for x in (entry["first"], entry["second"]):
                    if offerable(x) and x not in avoid:
                        picks.setdefault(x, entry["id"])
                        break
            if picks:
                seed = hashlib.sha256(f"{day['account_id']}:{day['date']}".encode()).hexdigest()
                x = list(picks)[int(seed, 16) % len(picks)]
                return _screen(EXERCISES[x], picks[x])
    return None


def _tiers(day):
    """Lists of mapping entries in mapping.md's order: open prompt, hesitated card, insights; the default
    row only when none of those has an exercise to offer."""
    default = [[r for r in MAPPING["rows"] if "none_of_the_above" in r["when"]]]
    if MAPPING["status"] != "approved":  # the table is the owner's to approve (J-R1): until then, the default row only
        return default
    fired = set(day["insights"])
    rows =[r for r in MAPPING["rows"] if "none_of_the_above" not in r["when"]]
    open_prompt = any(not p.get("explanation") for p in day.get("prompts") or [])
    line = _hesitated_line(day.get("hand"))
    tiers = [[MAPPING["open_prompt"]] if open_prompt else [],
             [r for r in rows if line and _on_line(r, line, fired)],
             [r for r in rows if _on(r, fired)]]
    if any(offerable(e[k]) for t in tiers for e in t for k in ("first", "second")):
        return tiers
    return default


def _on(row, fired):
    """A profile signal has no cut-off, so it never holds."""
    (mode, signals), = row["when"].items()
    return (all if mode == "all" else any)(s.get("insight") in fired for s in signals)


def _on_line(row, line, fired):
    """The row names the line of the hesitated card; an `all` row also needs its insights."""
    (mode, signals), = row["when"].items()
    keys = ("polar." + line.lower(), "raadsr.polar." + line.lower())
    return (any(s.get("profile") in keys for s in signals)
            and (mode == "any" or all(s["insight"] in fired for s in signals if "insight" in s)))


def _hesitated_line(hand):
    timed = [c for c in hand or [] if c.get("ms_on_card")]
    if not timed:
        return None
    card = max(timed, key=lambda c: c["ms_on_card"])
    if card["ms_on_card"] < LINGER_RATIO * statistics.median(c["ms_on_card"] for c in timed):
        return None
    return LINES.get((card["exam"], card["item"]))


def _screen(e, reason):
    return {"id": e["id"], "title": e["title"], "minutes": e["minutes"],
            "steps": [{"prompt": s["prompt"], "fields": [{k: v for k, v in f.items() if k != "range_note"} for f in s["fields"]]}
                      for s in e["steps"]],
            "reason": reason}
