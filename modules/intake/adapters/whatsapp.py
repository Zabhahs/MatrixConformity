"""WhatsApp .txt chat export.

iOS:      [02/10/2023, 09:15:22] Alex: text
Android:  10/2/23, 9:15 AM - Alex: text      (also 24-hour "02/10/2023, 09:15 - Alex: text")

Lines that do not start with a header continue the previous message (multi-line messages).
A header without "Name: " is a system line. <Media omitted>, "<attached: ...>", "image omitted",
"This message was deleted" and "<This message was edited>" are recognized.
Day/month order: --date-order dmy|mdy|ymd, or auto (decided from the file's own dates).
"""
import os
import re
from datetime import datetime

from ..core import record

_D = r"(\d{1,4})[./-](\d{1,2})[./-](\d{1,4}),?\s(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s?([AaPp]\.?\s?[Mm]\.?))?"
IOS_RE = re.compile(r"^[‎‏]?\[" + _D + r"\]\s(.*)$")
AND_RE = re.compile(r"^[‎‏]?" + _D + r"\s[-–]\s(.*)$")
SENDER_RE = re.compile(r"^([^:]{1,100}?):\s?(.*)$", re.S)
MEDIA_RE = re.compile(r"^[‎]?(?:<Media omitted>|(?:image|video|audio|sticker|GIF|document|Contact card) omitted|<attached: [^>]+>.*)$", re.I)
DELETED_RE = re.compile(r"^[‎]?(?:This message was deleted\.?|You deleted this message\.?)$")
EDITED_SUFFIX = "<This message was edited>"


def _norm(line):
    return line.replace(" ", " ").replace(" ", " ")


def match(line):
    line = _norm(line)
    m = IOS_RE.match(line)
    if m:
        return m, "ios"
    m = AND_RE.match(line)
    if m:
        return m, "android"
    return None, None


def sniff(lines):
    return any(match(l)[0] for l in lines)


def decide_order(path, form_default, limit=50000):
    seen = 0
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            m, _ = match(line)
            if not m:
                continue
            a, b = int(m.group(1)), int(m.group(2))
            if len(m.group(1)) == 4:
                return "ymd"
            if a > 12:
                return "dmy"
            if b > 12:
                return "mdy"
            seen += 1
            if seen >= limit:
                break
    return form_default


def to_dt(m, order):
    a, b, c = m.group(1), m.group(2), m.group(3)
    if order == "ymd":
        y, mo, d = a, b, c
    elif order == "mdy":
        mo, d, y = a, b, c
    else:
        d, mo, y = a, b, c
    y = int(y)
    if y < 100:
        y += 2000
    h, mi, s = int(m.group(4)), int(m.group(5)), int(m.group(6) or 0)
    ap = (m.group(7) or "").lower().replace(".", "").replace(" ", "")
    if ap == "pm" and h < 12:
        h += 12
    elif ap == "am" and h == 12:
        h = 0
    return datetime(y, int(mo), int(d), h, mi, s)


def read(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    order = getattr(opts, "date_order", None) or "auto"
    if order == "auto":
        first_form = None
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            for line in f:
                m, form = match(line)
                if m:
                    first_form = form
                    break
        default = "mdy" if first_form == "android" and _has_ampm(path) else "dmy"
        order = decide_order(path, default)
    n = 0
    cur = None

    def finish(c):
        if c is None:
            return None
        ts, rest = c
        u, loc, tz, meta = clock.naive(ts, conv)
        sm = SENDER_RE.match(rest)
        nid = "n%d" % n
        if not sm:
            return record(conv, "_system", u, loc, tz, rest.strip(), kind="system", native_id=nid, meta=meta)
        who, text = sm.group(1).strip().lstrip("‎"), sm.group(2)
        text = text.lstrip("‎")
        att, edited, unsent = [], False, False
        if text.rstrip().endswith(EDITED_SUFFIX):
            edited = True
            text = text.rstrip()[: -len(EDITED_SUFFIX)].rstrip()
        first, _, more = text.partition("\n")
        if MEDIA_RE.match(first.strip()):
            att.append(first.strip().lstrip("‎"))
            text = more
        if DELETED_RE.match(text.strip()):
            unsent, text = True, ""
        return record(conv, who, u, loc, tz, text, attachments=att, edited=edited, unsent=unsent,
                      native_id=nid, meta=meta)

    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m, _ = match(line)
            if m:
                r = finish(cur)
                if r:
                    yield r
                n += 1
                cur = (to_dt(m, order), m.group(8))
            elif cur is not None:
                cur = (cur[0], cur[1] + "\n" + line)
    r = finish(cur)
    if r:
        yield r


def _has_ampm(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for i, line in enumerate(f):
            m, _ = match(line)
            if m:
                return bool(m.group(7))
            if i > 1000:
                break
    return False
