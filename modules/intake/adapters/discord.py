"""Discord exports made with DiscordChatExporter.

JSON: {"guild": {...}, "channel": {"id", "name", ...}, "messages": [{"id", "type",
"timestamp": ISO with offset, "timestampEdited", "content", "author": {"id", "name",
"nickname"}, "attachments": [{"fileName", "url"}], "stickers": [{"name"}],
"reactions": [{"emoji": {"name"}, "count", "users": [{"id", "name", "nickname"}]}],
"reference": {"messageId"}}]}

CSV: AuthorID,Author,Date,Content,Attachments,Reactions
Reactions without a user list cannot be attributed to an actor; they are stored as reaction
events of the pseudo-identity "_unattributed".
"""
import csv
import os
import sys

from ..core import parse_time_value, record
from ..jsonstream import iter_arrays

SYSTEM_TYPES = {"RecipientAdd", "RecipientRemove", "Call", "ChannelNameChange", "ChannelIconChange",
                "ChannelPinnedMessage", "GuildMemberJoin", "ThreadCreated"}


def sniff(head, path):
    return '"guild"' in head and '"channel"' in head


def sniff_csv(header):
    h = [c.strip().lower() for c in header]
    return "authorid" in h and "content" in h and "date" in h


def read(path, clock, opts):
    stem = os.path.splitext(os.path.basename(path))[0]
    with open(path, "r", encoding="utf-8-sig") as f:
        for ctx, m in iter_arrays(f, targets={"messages"}):
            top = ctx[0] if ctx else {}
            ch = top.get("channel") or {}
            conv = getattr(opts, "conversation", None) or str(ch.get("id") or ch.get("name") or stem)
            a = m.get("author") or {}
            who = str(a.get("id") or a.get("name") or "_unknown")
            disp = a.get("nickname") or a.get("name")
            u, loc, tz, meta = parse_time_value(m["timestamp"], clock, conv)
            att = ["%s" % (x.get("fileName") or x.get("url") or "") for x in m.get("attachments") or []]
            att += ["sticker:%s" % x.get("name", "") for x in m.get("stickers") or []]
            nid = str(m.get("id"))
            if m.get("isPinned"):
                meta["pinned"] = True
            kind = "system" if m.get("type") in SYSTEM_TYPES else "message"
            ref = (m.get("reference") or {}).get("messageId")
            yield record(conv, who, u, loc, tz, m.get("content") or "", kind=kind, display=disp,
                         attachments=att, edited=bool(m.get("timestampEdited")), native_id=nid,
                         reply_native=ref or None, meta=meta)
            for j, r in enumerate(m.get("reactions") or [], 1):
                emoji = (r.get("emoji") or {}).get("name") or (r.get("emoji") or {}).get("code")
                users = r.get("users") or []
                for i, us in enumerate(users, 1):
                    yield record(conv, str(us.get("id") or us.get("name")), u, loc, tz, kind="reaction",
                                 display=us.get("nickname") or us.get("name"), reaction=emoji,
                                 native_id="%s:r%d.%d" % (nid, j, i), react_native=nid, time_inferred=True)
                rest = int(r.get("count") or 0) - len(users)
                if rest > 0:
                    yield record(conv, "_unattributed", u, loc, tz, kind="reaction", reaction=emoji,
                                 native_id="%s:r%d.u" % (nid, j), react_native=nid, time_inferred=True,
                                 meta={"count": rest})


def read_csv(path, clock, opts):
    csv.field_size_limit(sys.maxsize)
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        header = [c.strip().lower() for c in next(rd)]
        ix = {k: header.index(k) for k in header}
        for n, row in enumerate(rd, 1):
            if not row:
                continue
            get = lambda k: row[ix[k]] if k in ix and ix[k] < len(row) else ""
            u, loc, tz, meta = parse_time_value(get("date"), clock, conv, getattr(opts, "time_format", None))
            att = [a.strip() for a in get("attachments").split(",") if a.strip()]
            nid = "n%d" % n
            yield record(conv, get("authorid") or get("author"), u, loc, tz, get("content"),
                         display=get("author") or None, attachments=att, native_id=nid, meta=meta)
            if get("reactions").strip():
                yield record(conv, "_unattributed", u, loc, tz, kind="reaction", reaction=get("reactions").strip(),
                             native_id=nid + ":r", react_native=nid, time_inferred=True)
