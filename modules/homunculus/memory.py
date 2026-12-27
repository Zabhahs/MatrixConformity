"""What he keeps between conversations, as plain dicts in a list; the server stores them.

  id    the caller's (its row id); a reply cites the item as memory:<id>
  kind  summary (of a session), commitment (what the person said they would do) or folio (a note he keeps)
  text  what he kept, in words
  date  YYYY-MM-DD, the day it was kept
  due   YYYY-MM-DD, the day a commitment comes back; None for the rest

The person can open each one and remove it (decision H7)."""

KINDS = ("summary", "commitment", "folio")


def add(items, item_id, kind, text, date, due=None):
    if kind not in KINDS:
        raise ValueError("kind: one of %s" % ", ".join(KINDS))
    if any(i["id"] == item_id for i in items):
        raise ValueError("there is an item %s already" % item_id)
    return items + [{"id": item_id, "kind": kind, "text": text, "date": date, "due": due}]


def listed(items, kind=None):
    """The items, or those of one kind, newest first."""
    return sorted((i for i in items if kind in (None, i["kind"])), key=lambda i: i["date"], reverse=True)


def due(items, date):
    """The commitments whose day has come."""
    return [i for i in items if i["due"] and i["due"] <= date]


def remove(items, item_id):
    return [i for i in items if i["id"] != item_id]
