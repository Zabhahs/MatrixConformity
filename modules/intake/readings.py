"""The readings of the page's first readings (the journal and chat counts), worked out when the sphere's vessel
is opened (docs/design/essence.md, sections 1.5 and 3.1). They leave by the first channel of the station's
route (modules/structure/tree.json `ruling`; the registry's passages rows record it). The counts are the
essence; the two spans are made from them. `intake stats --journal` (cli.py) and the store's manifest ingest
(uprofile/ingest.py) call the same span functions.

One file serves both namespaces of the intake module, `journal` and `intake`: HOME names both, and the
registry's passages rows of each name `intake.readings.work_out`."""
from datetime import date, datetime, timezone

HOME = ("journal", "intake")
VERSION = "1"

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "journal.span_days": ("journal.first", "journal.last"),
    "intake.span_days": ("intake.first_day", "intake.last_day"),
}


def span_days_epochs(first_epoch, last_epoch):
    """journal.span_days: the days between the first and the last entry, to 2 places."""
    return round((last_epoch - first_epoch) / 86400, 2)


def span_days_dates(first_day, last_day):
    """intake.span_days: the calendar days from the first to the last day with a message, both counted."""
    return (date.fromisoformat(str(last_day)[:10]) - date.fromisoformat(str(first_day)[:10])).days + 1


def _epoch(ts):
    try:
        dt = datetime.fromisoformat(str(ts).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def work_out(essence, as_of=None):
    """{key: value} of the span its namespace's counts allow."""
    v = essence.values or {}
    out = {}
    if essence.module == "journal":
        a, b = _epoch(v.get("journal.first")), _epoch(v.get("journal.last"))
        if a is not None and b is not None:
            out["journal.span_days"] = span_days_epochs(a, b)
    elif essence.module == "intake":
        if v.get("intake.first_day") and v.get("intake.last_day"):
            try:
                out["intake.span_days"] = span_days_dates(v["intake.first_day"], v["intake.last_day"])
            except ValueError:
                pass
    return out
