"""Evernote export (.enex): XML <en-export> of <note> elements, each with a title, ENML content, created /
updated times (20231104T214000Z), tags and resources (attachments, named here and not kept)."""
import re
import xml.etree.ElementTree as ET
from datetime import datetime

from . import entries as E


def read(path, clock, opts):
    conv = getattr(opts, "conversation", None) or "evernote"
    for n, (_event, note) in enumerate((ev for ev in ET.iterparse(path) if ev[1].tag == "note"), 1):
        # ENML's XML declaration and DOCTYPE are not text
        content = re.sub(r"<[?!][^>]*>", "", note.findtext("content") or "")
        stamp = note.findtext("created") or note.findtext("updated")
        meta = {"date_from": "created"}
        try:
            utc = datetime.strptime(stamp or "", "%Y%m%dT%H%M%SZ").replace(tzinfo=E.UTC)
            when = clock.epoch(utc.timestamp()) + ({}, False)
        except ValueError:
            when, meta["date_from"] = E.mtime_when(clock, path), "mtime"
        tags = [t.text for t in note.findall("tag") if t.text]
        if tags:
            meta["tags"] = tags
        yield E.entry(conv, E.identity_for(opts, None), when, E.html_to_text(content)["text"],
                      title=note.findtext("title"), url=note.findtext("note-attributes/source-url"), meta=meta,
                      native_id="n%d" % n,
                      attachments=[r.findtext("resource-attributes/file-name") or r.findtext("mime") or "attachment"
                                   for r in note.findall("resource")])
        note.clear()    # the attachments' base64 is large
