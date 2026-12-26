"""Google Keep notes from a Google Takeout export: one JSON file per note (textContent or listContent, title,
createdTimestampUsec, userEditedTimestampUsec, labels, attachments). A note in the bin (isTrashed) is left out."""
import json

from . import entries as E


def sniff(head):
    return '"isTrashed"' in head or '"userEditedTimestampUsec"' in head


def read(path, clock, opts):
    with open(path, "r", encoding="utf-8-sig") as f:
        note = json.load(f)
    if note.get("isTrashed"):
        E.skipped(opts, "trashed")
        return
    text = note.get("textContent") or "\n".join(
        "[%s] %s" % ("x" if i.get("isChecked") else " ", i.get("text") or "") for i in note.get("listContent") or [])
    usec = note.get("createdTimestampUsec") or note.get("userEditedTimestampUsec")
    if usec:
        utc, local, tz = clock.epoch(int(usec) / 1e6)
        w, date_from = (utc, local, tz, {}, False), "createdTimestampUsec"
    else:
        w, date_from = E.mtime_when(clock, path), "mtime"
    meta = {"date_from": date_from}
    labels = [l["name"] for l in note.get("labels") or [] if l.get("name")]
    if labels:
        meta["tags"] = labels
    conv = getattr(opts, "conversation", None) or "keep"
    yield E.entry(conv, E.identity_for(opts, None), w, text, title=note.get("title"), meta=meta,
                  attachments=[a["filePath"] for a in note.get("attachments") or [] if a.get("filePath")])
