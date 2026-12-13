"""The readings of the journal entries and the chat intake, worked out when the sphere's vessel is opened
(docs/design/essence.md, sections 1.5 and 3.1). They leave by the first channel of the station's route
(modules/structure/tree.json `ruling`; the registry's passages rows record it).

The journal (decided by delegation, T11 of docs/OPEN-ITEMS.md): the entries themselves are the journal's essence.
A journal take stores each entry as answer rows (instrument ENTRIES, codes "<n>.<field>", n from 1 in the order the counts
are made in), and the counts are worked out from them by `journal_counts`, the same code `intake stats --journal`
(cli.py) reports with. A take stored before the entries were kept holds its counts; they are read as stored, and
`journal.span_days` is worked out from its `journal.first` and `journal.last` when it lacks the span.

The chat intake: the store reads the chat export's manifest, which gives counts and chunk files, not the messages.
Its counts stay stored; `intake.span_days` is worked out from `intake.first_day` and `intake.last_day`.

One file serves both namespaces of the intake module, `journal` and `intake`: HOME names both, and the
registry's passages rows of each name `intake.readings.work_out`."""
import json
from datetime import date, datetime, timezone

HOME = ("journal", "intake")
VERSION = "1"

# The instrument of a journal entry's answer rows, and the fields each entry keeps: what the writer gave (the text
# and its title), when (UTC, the local time, the epoch it is ordered by, whether the time was inferred), and where
# it came from (source, conversation). The counts read nothing else.
ENTRIES = "journal"
ENTRY_FIELDS = ("text", "title", "ts_utc", "local", "epoch", "time_inferred", "source", "conversation")

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "journal.entries_count": ("journal entries",),
    "journal.words": ("journal entries",),
    "journal.span_days": ("journal entries", "or, in a take stored before them, journal.first and journal.last"),
    "intake.span_days": ("intake.first_day", "intake.last_day"),
}


def span_days_epochs(first_epoch, last_epoch):
    """journal.span_days: the days between the first and the last entry, to 2 places."""
    return round((last_epoch - first_epoch) / 86400, 2)


def span_days_dates(first_day, last_day):
    """intake.span_days: the calendar days from the first to the last day with a message, both counted."""
    return (date.fromisoformat(str(last_day)[:10]) - date.fromisoformat(str(first_day)[:10])).days + 1


# ---- journal entries ------------------------------------------------------------------------------
def entry_of(row):
    """One entry as a journal take keeps it, from a row of the intake store's messages table (kind 'entry')."""
    meta = row["meta"]
    meta = json.loads(meta or "{}") if isinstance(meta, str) or meta is None else dict(meta)
    out = {"text": row["text"] or "", "title": meta.get("title") or None, "ts_utc": row["ts_utc"],
           "local": row["local"], "epoch": row["epoch"], "time_inferred": int(row["time_inferred"] or 0),
           "source": row["source"], "conversation": row["conversation"]}
    if meta.get("quoted_paragraphs"):
        out["quoted_paragraphs"] = meta["quoted_paragraphs"]
    return out


def entry_rows(entries):
    """The entries as answer rows {code: answer}: "<n>.<field>", n from 1 in the given order; a field the entry
    lacks (or holds as None) gets no row."""
    out = {}
    for n, e in enumerate(entries, 1):
        for f in ENTRY_FIELDS + ("quoted_paragraphs",):
            v = e.get(f)
            if v is not None:
                out["%d.%s" % (n, f)] = v
    return out


def entries_of(rows):
    """The entries from their answer rows, in order: [entry]; [] when there are none."""
    by = {}
    for code, v in (rows or {}).items():
        n, _, f = str(code).partition(".")
        if n.isdigit() and f:
            by.setdefault(int(n), {})[f] = v
    return [by[n] for n in sorted(by)]


def journal_counts(entries):
    """Every journal.* count of one writer's entries (in the order they were written: epoch, source, source order),
    as `intake stats --journal` reports them. {} for no entries."""
    from .adapters.entries import word_counts
    rs = list(entries)
    if not rs:
        return {}
    words = [word_counts(r.get("text") or "") for r in rs]
    own = sorted(w[0] for w in words)
    n = len(rs)
    first, last = rs[0], rs[-1]
    days = sorted({str(r["local"])[:10] for r in rs})
    gaps = [(datetime.fromisoformat(b) - datetime.fromisoformat(a)).days for a, b in zip(days, days[1:])]
    years = {}
    for r in rs:
        years[str(r["local"])[:4]] = years.get(str(r["local"])[:4], 0) + 1
    mid = n // 2
    median = own[mid] if n % 2 else (own[mid - 1] + own[mid]) / 2
    return {
        "journal.entries_count": n,
        "journal.words": sum(own),
        "journal.quoted_words": sum(w[1] for w in words),
        "journal.mean_words": round(sum(own) / n, 1),
        "journal.median_words": median,
        "journal.max_words": own[-1],
        "journal.first": first["ts_utc"],
        "journal.last": last["ts_utc"],
        "journal.first_local": first["local"],
        "journal.last_local": last["local"],
        "journal.span_days": span_days_epochs(first["epoch"], last["epoch"]),
        "journal.active_days": len(days),
        "journal.max_gap_days": max(gaps) if gaps else 0,
        "journal.titled": sum(1 for r in rs if r.get("title")),
        "journal.time_inferred": sum(1 for r in rs if r.get("time_inferred")),
        "journal.with_quotes": sum(1 for r in rs if r.get("quoted_paragraphs")),
        "journal.by_year": dict(sorted(years.items())),
        "journal.sources": sorted({r["source"] for r in rs}),
        "journal.conversations": len({r["conversation"] for r in rs}),
    }


def _epoch(ts):
    try:
        dt = datetime.fromisoformat(str(ts).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def work_out(essence, as_of=None):
    """{key: value} of the readings its namespace's essence allows: for the journal, the read counts of its entries
    (or, for a take stored before the entries were kept, the span from its first and last); for the chat intake,
    the span of its days."""
    v = essence.values or {}
    out = {}
    if essence.module == "journal":
        entries = entries_of((essence.answers or {}).get(ENTRIES))
        if entries:
            counts = journal_counts(entries)
            return {k: counts[k] for k in READINGS if k in counts}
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
