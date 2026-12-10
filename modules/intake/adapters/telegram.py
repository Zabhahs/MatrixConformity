"""Telegram Desktop JSON export (result.json): a single chat, or a full export with
"chats": {"list": [...]} (and "left_chats").

Message: {"id", "type": "message"|"service", "date": local "YYYY-MM-DDTHH:MM:SS",
"date_unixtime": "...", "from", "from_id", "text": str or [str | {"type", "text"}],
"reply_to_message_id", "edited", "photo", "file", "media_type", "sticker_emoji",
"reactions": [{"emoji", "count", "recent": [{"from", "from_id", "date"}]}]}
The local zone is taken from the difference between "date" and "date_unixtime".
"""
import os
from datetime import datetime, timedelta

from ..core import UTC, fmt_offset, iso_local, parse_iso, record
from ..jsonstream import iter_arrays


def sniff(head, path):
    return ('"date_unixtime"' in head or '"from_id"' in head or '"chats"' in head
            or ('"messages"' in head and '"type": "personal_chat"' in head))


def flatten(text):
    if isinstance(text, str):
        return text
    if isinstance(text, list):
        return "".join(t if isinstance(t, str) else str(t.get("text", "")) for t in text)
    return ""


def _time(m_date, m_unix, clock, stream):
    if m_unix not in (None, ""):
        u = datetime.fromtimestamp(int(m_unix), UTC)
        if m_date:
            loc = parse_iso(m_date)
            if loc is not None and loc.tzinfo is None:
                off = timedelta(seconds=round((loc - u.replace(tzinfo=None)).total_seconds() / 60) * 60)
                tz = fmt_offset(off)
                return u, iso_local(u.astimezone(_fixed(off))), tz, {}
        u2, loc2, tz2 = clock.epoch(int(m_unix))
        return u2, loc2, tz2, {}
    dt = parse_iso(m_date)
    if dt.tzinfo is not None:
        u, loc, tz = clock.aware(dt)
        return u, loc, tz, {}
    return clock.naive(dt, stream)


def _fixed(off):
    from datetime import timezone
    return timezone(off)


def read(path, clock, opts):
    stem = os.path.splitext(os.path.basename(path))[0]
    with open(path, "r", encoding="utf-8") as f:
        for ctx, m in iter_arrays(f, targets={"messages"}, descend={"chats", "left_chats", "list"}):
            chat = ctx[-1] if ctx else {}
            conv = getattr(opts, "conversation", None) or str(chat.get("id") or chat.get("name") or stem)
            if not isinstance(m, dict):
                continue
            u, loc, tz, meta = _time(m.get("date"), m.get("date_unixtime"), clock, conv)
            nid = str(m.get("id"))
            if m.get("type") == "service":
                who = m.get("actor_id") or m.get("actor") or "_system"
                text = m.get("action", "") + ((": " + flatten(m.get("text"))) if flatten(m.get("text")) else "")
                yield record(conv, who, u, loc, tz, text, kind="system", display=m.get("actor"),
                             native_id=nid, meta=meta)
                continue
            who = m.get("from_id") or m.get("from") or "_unknown"
            att = []
            for key in ("photo", "file"):
                if m.get(key):
                    att.append("%s:%s" % (key, m[key]))
            if m.get("media_type"):
                meta["media_type"] = m["media_type"]
                if m.get("sticker_emoji"):
                    att.append("sticker:" + m["sticker_emoji"])
            if m.get("forwarded_from"):
                meta["forwarded"] = True
            reply = m.get("reply_to_message_id")
            yield record(conv, who, u, loc, tz, flatten(m.get("text")), display=m.get("from"),
                         attachments=att, edited=bool(m.get("edited")), native_id=nid,
                         reply_native=None if reply is None else str(reply), meta=meta)
            for j, r in enumerate(m.get("reactions") or [], 1):
                emoji = r.get("emoji") or r.get("document_id") or r.get("type")
                for i, who_r in enumerate(r.get("recent") or [], 1):
                    rid = who_r.get("from_id") or who_r.get("from")
                    if not rid:
                        continue
                    if who_r.get("date"):
                        rd = parse_iso(who_r["date"])
                        if who_r.get("date_unixtime") or rd is None or rd.tzinfo is not None or tz[:1] not in "+-":
                            ru, rloc, rtz, _ = _time(who_r.get("date"), who_r.get("date_unixtime"), clock, conv + ":r")
                        else:  # naive local date: same offset as the exporter's message dates
                            off = timedelta(hours=int(tz[1:3]), minutes=int(tz[4:6])) * (1 if tz[0] == "+" else -1)
                            ru = (rd - off).replace(tzinfo=UTC)
                            rloc, rtz = iso_local(rd.replace(tzinfo=_fixed(off))), tz
                        inferred = False
                    else:
                        ru, rloc, rtz, inferred = u, loc, tz, True
                    yield record(conv, rid, ru, rloc, rtz, kind="reaction", display=who_r.get("from"),
                                 reaction=emoji, native_id="%s:r%d.%d" % (nid, j, i), react_native=nid,
                                 time_inferred=inferred)
