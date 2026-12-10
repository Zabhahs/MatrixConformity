"""iMessage text export (imessage-exporter "txt" style).

    Oct 02, 2023  9:15:22 AM (Read by them after 2 seconds)
    Me
    body line(s)
    [attachment paths, "Sticker from ...", "Tapbacks:" block, reply-thread block]
    <blank line>

Indented reply threads (indented timestamp / sender / text) repeat later messages: they are
never counted as messages and never enter a body, but they tell which earlier message a later
"This message responded to an earlier message." reply answers.
"""
import os
import re
from datetime import datetime

from ..core import record

TS_RE = re.compile(r"^([A-Z][a-z]{2} \d{1,2}, \d{4})\s+(\d{1,2}:\d{2}:\d{2}\s?[AP]M)(?:\s+\((.*)\))?\s*$")
REPLY_LINE = "This message responded to an earlier message."
TAPBACK_RE = re.compile(r"^(.+?) by (.+?)\s*$")
UNSENT_RE = re.compile(r"^(?:This message was unsent\b.*|.*\bunsent this message\b.*)$", re.I)
EDITED_RE = re.compile(r"^(?:This message was edited\b.*|Edited (?:\d+ \w+ (?:later|after)|on |at )\S.*)$")
STICKER_RE = re.compile(r"^Sticker from [^:]*(?::\s*(.*))?$")
PATH_RE = re.compile(r"^(?:/|~/|[A-Za-z]:\\|\.{0,2}/?attachments/)\S.*\.[A-Za-z0-9]{2,5}$|.*/Attachments/.+")


def parse_ts(m):
    return datetime.strptime("%s %s" % (m.group(1), m.group(2).replace(" ", " ").replace("  ", " ")),
                             "%b %d, %Y %I:%M:%S %p")


def sniff(lines):
    return any(TS_RE.match(l) for l in lines)


def read(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    thread_parent = {}   # (naive ts, sender) of a quoted reply -> native id of the message it replies to
    counter = [0]
    cur = None

    def new(m):
        counter[0] += 1
        return {"ts": parse_ts(m), "receipt": m.group(3), "sender": None, "body": [], "att": [],
                "taps": [], "reply": False, "edited": [], "unsent": False,
                "native": "n%d" % counter[0], "thread": []}

    def finish(c):
        if c is None or c["sender"] is None:
            return
        body = c["body"]
        while body and not body[-1].strip():
            body.pop()
        while body and not body[0].strip():
            body.pop(0)
        u, loc, tz, meta = clock.naive(c["ts"], conv)
        if c["receipt"]:
            meta["receipt"] = c["receipt"]
        if c["edited"]:
            meta["edit_markers"] = c["edited"]
        reply_native = thread_parent.pop((c["ts"], c["sender"]), None)
        if c["reply"]:
            meta["is_reply"] = True
        for child in c["thread"]:
            thread_parent.setdefault(child, c["native"])
        yield record(conv, c["sender"], u, loc, tz, "\n".join(body), attachments=c["att"],
                     edited=bool(c["edited"]), unsent=c["unsent"], native_id=c["native"],
                     reply_native=reply_native, meta=meta)
        for k, (name, who) in enumerate(c["taps"], 1):
            yield record(conv, who, u, loc, tz, kind="reaction", reaction=name,
                         native_id="%s:t%d" % (c["native"], k), react_native=c["native"],
                         time_inferred=True)

    state = "idle"          # idle | sender | body | tapbacks | thread
    child_ts, child_wait = None, False
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            indented = line[:1] in (" ", "\t")
            if not indented:
                m = TS_RE.match(line)
                if m:
                    yield from finish(cur)
                    cur = new(m)
                    state = "sender"
                    continue
            if cur is None:
                continue
            if state == "sender":
                if line.strip():
                    cur["sender"] = line.strip()
                    state = "body"
                continue
            if indented:
                m = TS_RE.match(line.strip())
                if m:
                    state, child_ts, child_wait = "thread", parse_ts(m), True
                    continue
            if state == "thread":
                if indented or not line.strip():
                    if child_wait and line.strip():
                        cur["thread"].append((child_ts, line.strip()))
                        child_wait = False
                    continue
                state = "body"
            s = line.strip()
            if state == "tapbacks":
                m = TAPBACK_RE.match(s) if s else None
                if m:
                    cur["taps"].append((m.group(1), m.group(2)))
                    continue
                state = "body"
                if not s:
                    continue
            if s == "Tapbacks:":
                state = "tapbacks"
                continue
            if s == REPLY_LINE:
                cur["reply"] = True
                continue
            if s and UNSENT_RE.match(s):
                cur["unsent"] = True
                continue
            if s and EDITED_RE.match(s):
                cur["edited"].append(s)
                continue
            m = STICKER_RE.match(s) if s else None
            if m:
                cur["att"].append("sticker" + (":" + m.group(1) if m.group(1) else ""))
                continue
            if s and PATH_RE.match(s):
                cur["att"].append(s)
                continue
            cur["body"].append(line)
    yield from finish(cur)
