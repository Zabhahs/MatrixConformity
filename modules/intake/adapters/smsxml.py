"""Android "SMS Backup & Restore" XML.

    <smses count="..">
      <sms address="+15550100" date="1696252522000" type="1|2" body="..." contact_name="Sam" />
      <mms date="1696252522000" msg_box="1|2" address="+15550100~+15550101" contact_name="..">
        <parts><part ct="text/plain" text="..."/><part ct="image/jpeg" name="IMG.jpg"/></parts>
        <addrs><addr address="+15550100" type="137"/>...</addrs>
      </mms>
    </smses>

sms type 1 = received (sender = address), 2/4/5/6 = sent by the phone's owner ("Me").
mms msg_box 2 = sent; otherwise the sender is the addr of type 137.
Dates are epoch milliseconds (UTC); local time uses --tz. The app writes emoji as UTF-16
surrogate character references (&#55357;&#56832;), which are recombined before parsing.
Parsing is incremental (XMLPullParser) so the file is never held in memory.
"""
import os
import re
import xml.etree.ElementTree as ET

from ..core import record

SURR = re.compile(r"&#(\d+);&#(\d+);|&#(\d+);")


def _fix_refs(chunk):
    def rep(m):
        if m.group(1):
            hi, lo = int(m.group(1)), int(m.group(2))
            if 0xD800 <= hi <= 0xDBFF and 0xDC00 <= lo <= 0xDFFF:
                return "&#%d;" % (0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00))
            return _one(hi) + _one(lo)
        return _one(int(m.group(3)))
    return SURR.sub(rep, chunk)


def _one(v):
    if 0xD800 <= v <= 0xDFFF:
        return "&#65533;"
    return "&#%d;" % v


def sniff(head, path):
    return "<smses" in head or "<sms " in head


def read(path, clock, opts):
    parser = ET.XMLPullParser(events=("start", "end"))
    root = None
    tail = ""
    n = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        while True:
            data = f.read(1 << 20)
            text = tail + data
            if data:
                # keep a possibly split character reference for the next round
                cut = text.rfind("&", max(0, len(text) - 24))
                if cut != -1:
                    text, tail = text[:cut], text[cut:]
                else:
                    tail = ""
            else:
                tail = ""
            parser.feed(_fix_refs(text))
            if not data:
                parser.close()
            for ev, el in parser.read_events():
                if ev == "start":
                    if root is None:
                        root = el
                    continue
                if el.tag in ("sms", "mms"):
                    n += 1
                    yield from _emit(el, n, clock, opts)
                    if root is not None:
                        del root[:]
            if not data:
                break


def _addr(s):
    return (s or "").strip()


def _emit(el, n, clock, opts):
    a = el.attrib
    try:
        ms = float(a.get("date", "0"))
    except ValueError:
        return
    u, loc, tz = clock.epoch(ms / 1000.0 if ms > 1e11 else ms)
    contact = a.get("contact_name")
    if contact in ("(Unknown)", "null", ""):
        contact = None
    nid = "n%d" % n
    if el.tag == "sms":
        address = _addr(a.get("address"))
        conv = getattr(opts, "conversation", None) or address
        sent = a.get("type") in ("2", "4", "5", "6")
        who, disp = ("Me", None) if sent else (address, contact)
        yield record(conv, who, u, loc, tz, a.get("body") or "", display=disp, native_id=nid,
                     meta={"box": a.get("type")})
        return
    addresses = sorted({_addr(x) for x in (a.get("address") or "").split("~") if _addr(x)})
    conv = getattr(opts, "conversation", None) or "~".join(addresses)
    text, att = [], []
    for p in el.iter("part"):
        ct = p.get("ct", "")
        if ct == "application/smil":
            continue
        if ct.startswith("text/plain"):
            if p.get("text") and p.get("text") != "null":
                text.append(p.get("text"))
        else:
            att.append(p.get("name") or p.get("cl") or ct)
    sent = a.get("msg_box") == "2"
    who, disp = "Me", None
    if not sent:
        who = next((_addr(x.get("address")) for x in el.iter("addr") if x.get("type") == "137"), None) \
            or (addresses[0] if addresses else "_unknown")
        disp = contact if len(addresses) <= 1 else None
    yield record(conv, who, u, loc, tz, "\n".join(text), display=disp, attachments=att, native_id=nid,
                 meta={"box": a.get("msg_box"), "mms": True})
