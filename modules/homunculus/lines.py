"""Today's lines from the Homunculus: authored frames (lines/guide.json) around engine text.

THE DAY (the one input, a plain dict; every caller maps its own payload onto this):

  account_id              str    with the date, chooses between variants
  date                    str    YYYY-MM-DD, the person's local date
  local_hour              int    0-23, the person's local hour (his idle state)
  days_since_first_login  int    0 on the first day
  done                    list   steps of the loop done today, any of "horoscope", "hand", "reveal", "journal"
  in_hand                 bool   a hand is being answered now (he is silent)
  seconds_on_card         list   seconds spent on each card of the hand just ended, in the order shown; optional
  insights                list   insights as the screens get them (insights_screen in server/examrunner/outputs.py),
                                 one flat list in rank order: id, title, text, actions, timing {text}
  new_insights            list   ids of the insights that fired since the last visit; [] is none, and leaving it
                                 out is unknown: then he says nothing about what is new after the soul is seen
  words                   dict   profile keys whose value is a name, {"jyotish.mahadasha": "Saturn"}; optional
  name                    str    the name the person gave him; optional
  reminder_unset          bool   the person has not yet chosen a reminder, on or off; optional

Anything else in the dict, or in an insight, is not read: scores beside the words never reach a line.
"""
import datetime
import hashlib
import json
import os
import re
import statistics

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lines", "guide.json"), encoding="utf-8") as _f:
    GUIDE = json.load(_f)

THINGS = ("journal", "hand", "soul", "tree", "garden", "flask")
SLOT = re.compile(r"\{([^{}]+)\}")
ORDINALS = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh")
FIRST_WEEK_DAYS = 7
QUICK_SECONDS = 3     # every card under this: the hand was quick
LINGER_RATIO = 2      # the longest card against the hand's median


def today(day):
    """{state, lines, idle, invitation, interface}: what he says at this point of the day."""
    ctx = _context(day)
    if ctx["state"] == "in_hand":
        return {"state": "in_hand", "lines": [], "idle": {"state": "watching", "line": None},
                "invitation": None, "interface": {}}
    slots = ["greeting"] + {"before_hand": ["before_hand"], "after_hand": ["hand_reaction"],
                            "after_reveal": ["after_reveal"]}.get(ctx["state"], [])
    skip = set() if ctx["hand"] else {"hand_reaction"}
    if "new_insights" not in day:
        skip.add("after_reveal")
    lines = [_pick(s, ctx, day) for s in slots if s not in skip]
    return {"state": ctx["state"],
            "lines": [l for l in lines if l],
            "idle": {"state": ctx["idle"], "line": _pick("idle", ctx, day)},
            "invitation": _invitation(ctx, day),
            "interface": {t: _pick("interface", dict(ctx, thing=t), day) for t in THINGS}}


def _context(day):
    """The facts a line's conditions are matched against."""
    done, new = day["done"], _new_insight(day)
    if day.get("in_hand"):
        state = "in_hand"
    elif "reveal" in done:
        state = "done" if "journal" in done else "after_reveal"
    elif "hand" in done:
        state = "after_hand"
    else:
        state = "before_hand" if "horoscope" in done else "arrival"
    hour = day["local_hour"]
    if new:
        idle = "pressed_to_glass"
    elif hour >= 23 or hour < 6:
        idle = "asleep"
    elif "journal" in done:
        idle = "turning_page"
    else:
        idle = "reading" if hour >= 18 else "at_rest"
    return {"state": state, "idle": idle, "hand": _hand(day.get("seconds_on_card")),
            "week": "first" if day["days_since_first_login"] < FIRST_WEEK_DAYS else "later",
            "new_insight": new is not None, "insight": new and new["id"]}


def _hand(seconds):
    if not seconds:
        return None
    if max(seconds) < QUICK_SECONDS:
        return "quick"
    return "lingered" if max(seconds) >= LINGER_RATIO * statistics.median(seconds) else "even"


def _new_insight(day):
    new = day.get("new_insights") or []
    return next((i for i in day["insights"] if i["id"] in new), None)


def _invitation(ctx, day):
    """At most one, with its reason, once the soul has been seen. No reason, no invitation."""
    if ctx["state"] not in ("after_reveal", "done"):
        return None
    reasons = []
    if ctx["new_insight"]:
        reasons.append("new_insight")
    if FIRST_WEEK_DAYS <= day["days_since_first_login"] < 2 * FIRST_WEEK_DAYS and not _name(day):
        reasons.append("unnamed")
    if ctx["hand"] == "lingered" and ctx["state"] == "after_reveal":
        reasons.append("lingered")
    if day.get("reminder_unset"):
        reasons.append("reminder")
    for reason in reasons:
        line = _pick("invitation", dict(ctx, reason=reason), day)
        if line:
            return dict(line, reason=reason, insight=ctx["insight"] if reason == "new_insight" else None)
    return None


def _pick(slot, ctx, day):
    """Of the slot's lines whose conditions hold and whose placeholders all resolve, the most specific;
    variants take turns by date, from a start set by the account."""
    fit = []
    for line in GUIDE["lines"]:
        if line["slot"] == slot and all(ctx.get(k) == v for k, v in line["when"].items()):
            text = _fill(line["text"], day)
            if text:
                fit.append((len(line["when"]), {"id": line["id"], "slot": slot, "text": text}))
    if not fit:
        return None
    most = max(n for n, _ in fit)
    fit = [out for n, out in fit if n == most]
    start = int(hashlib.sha256(f"{day['account_id']}:{slot}".encode()).hexdigest(), 16)
    return fit[(start + datetime.date.fromisoformat(day["date"]).toordinal()) % len(fit)]


def _fill(text, day):
    """The text with every placeholder filled, or None when one cannot be."""
    values = {ref: _value(ref, day) for ref in SLOT.findall(text)}
    return SLOT.sub(lambda m: values[m[1]], text) if all(values.values()) else None


def _name(day):
    return day.get("name") or GUIDE["name"]


def _value(ref, day):
    """The placeholder's words: a non-blank string holding no brace, else None."""
    v = _lookup(ref, day)
    return v if isinstance(v, str) and v.strip() and not set(v) & set("{}") else None


def _lookup(ref, day):
    """name | hand.longest_card | profile.<key> | insight.<ID or new>.<title, text, action or timing>"""
    if ref == "name":
        return _name(day)
    kind, _, rest = ref.partition(".")
    if kind == "hand":
        seconds = day.get("seconds_on_card") or []
        i = seconds.index(max(seconds)) if seconds else len(ORDINALS)
        return ORDINALS[i] if i < len(ORDINALS) else None
    if kind == "profile":
        word = (day.get("words") or {}).get(rest)
        return word if isinstance(word, str) and not re.search(r"\d", word) else None
    iid, _, field = rest.partition(".")
    ins = _new_insight(day) if iid == "new" else next((i for i in day["insights"] if i["id"] == iid), None)
    if not ins:
        return None
    if field == "action":
        return (ins.get("actions") or [None])[0]
    return (ins.get("timing") or {}).get("text") if field == "timing" else ins.get(field)
