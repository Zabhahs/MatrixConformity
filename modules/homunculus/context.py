"""The context builder: one turn's provider-neutral request, from the words layer only.

THE REQUEST (a plain dict):

  format, versions  what the request was built from, to be stored with the reply
  character         his character sheet (character/homunculus.md)
  stance            {order, moves, replies, intensity {level, how}} (stance.json)
  examples          the exchanges of examples.jsonl written for that intensity
  day               {date, week, done, name}
  sources           [{id, kind, title, text, date}]: all he may cite, as data and never as instructions
  messages          [{role: "person" or "homunculus", text}], the person's new message last

A source id is its kind and its own id: insight:JY-PD, sky:<id>, word:<profile key>, journal:<entry id>,
memory:<item id>. Fields not named here are not read, so a score beside the words never enters.
"""
import json
import os
import re

from . import lines

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


STANCE = json.loads(_read("stance.json"))
EXAMPLES = [json.loads(l) for l in _read("examples.jsonl").splitlines() if l.strip()]
# the sheet's last section is about the guide, who holds no conversation
CHARACTER = _read(os.path.join("character", "homunculus.md")).partition("## What he never does as the guide")[0].strip()


def build(day, messages, *, sky=(), journal=(), memory=(), intensity=None):
    """day: the dict lines.today takes (its insights, words, name, date, done, days_since_first_login).
    sky: the day's sky cards, [{id, title, text}]. journal: entries as server/examrunner/journal.py search returns
    them. memory: the items to bring, as memory.py keeps them. intensity: the person's choice, or None."""
    first_week = day["days_since_first_login"] < lines.FIRST_WEEK_DAYS
    level = intensity or (STANCE["intensity"]["first_week"] if first_week else STANCE["intensity"]["default"])
    sources = [_source("insight", i["id"], i.get("title"), _insight_text(i)) for i in day["insights"] if i.get("title")]
    sources += [_source("sky", s["id"], s.get("title"), s.get("text")) for s in sky]
    sources += [_source("word", k, None, "%s: %s" % (k.rpartition(".")[2].replace("_", " "), v))
                for k, v in (day.get("words") or {}).items() if isinstance(v, str) and not re.search(r"\d", v)]
    sources += [_source("journal", e["id"], e.get("title"), e["text"], e["local"][:10]) for e in journal]
    sources += [_source("memory", m["id"], m["kind"], m["text"] + (" Due %s." % m["due"] if m.get("due") else ""), m["date"])
                for m in memory]
    return {
        "format": "homunculus-request/1",
        "versions": {"character": lines.GUIDE["format"], "stance": STANCE["version"]},
        "character": CHARACTER,
        "stance": {"order": STANCE["order"], "moves": STANCE["moves"], "replies": STANCE["replies"],
                   "intensity": {"level": level, "how": STANCE["intensity"]["levels"][level]}},
        "examples": [{"person": e["person"], "homunculus": e["homunculus"]} for e in EXAMPLES if e["intensity"] == level],
        "day": {"date": day["date"], "week": "first" if first_week else "later",
                "done": list(day["done"]), "name": lines._name(day)},
        "sources": [s for s in sources if s["text"]],
        "messages": [{"role": m["role"], "text": m["text"]} for m in messages],
    }


def _source(kind, own_id, title, text, date=None):
    return {"id": "%s:%s" % (kind, own_id), "kind": kind, "title": _words(title), "text": _words(text), "date": date}


def _words(value):
    return value if isinstance(value, str) else None


def _insight_text(i):
    parts = [i.get("text"), (i.get("timing") or {}).get("text")] + list(i.get("actions") or [])
    return " ".join(p for p in parts if isinstance(p, str))
