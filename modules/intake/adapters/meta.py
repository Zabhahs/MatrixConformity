"""Facebook Messenger and Instagram JSON exports (message_1.json, message_2.json, ...).

    {"participants": [{"name": ...}], "messages": [{"sender_name": ..., "timestamp_ms": ...,
      "content": ..., "photos": [{"uri": ...}], "reactions": [{"reaction": ..., "actor": ...}],
      "is_unsent": false}, ...], "title": ..., "thread_path": ...}

Also the newer per-thread form with "senderName", "timestamp", "text", "media".
Strings are mojibake (UTF-8 bytes escaped as latin-1 code points) and are repaired.
Messages are stored newest first in the file; the store orders them by time.
The conversation id is the thread folder name (inbox/<thread>/message_N.json).
"""
import os

from ..core import fix_mojibake_deep, record
from ..jsonstream import iter_arrays

MEDIA_KEYS = ("photos", "videos", "audio_files", "files", "gifs", "media")


def sniff(head, path):
    return ('"sender_name"' in head or '"senderName"' in head) and ("timestamp_ms" in head or '"timestamp"' in head)


def read(path, clock, opts):
    folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
    stem = os.path.splitext(os.path.basename(path))[0]
    conv = getattr(opts, "conversation", None) or (folder if stem.startswith("message_") else stem)
    fix = getattr(opts, "fix_mojibake", "auto") != "off"
    with open(path, "r", encoding="utf-8") as f:
        for k, (ctx, m) in enumerate(iter_arrays(f, targets={"messages"})):
            if fix:
                m = fix_mojibake_deep(m)
            who = m.get("sender_name", m.get("senderName"))
            ts = m.get("timestamp_ms", m.get("timestamp"))
            if who is None or ts is None:
                continue
            ts = float(ts)
            sec = ts / 1000.0 if ts > 1e11 else ts
            u, loc, tz = clock.epoch(sec)
            text = m.get("content", m.get("text")) or ""
            att = []
            for key in MEDIA_KEYS:
                for it in m.get(key) or []:
                    att.append(it.get("uri", "") if isinstance(it, dict) else str(it))
            if isinstance(m.get("sticker"), dict):
                att.append("sticker:" + m["sticker"].get("uri", ""))
            meta = {}
            share = m.get("share")
            if isinstance(share, dict) and share.get("link"):
                meta["share_link"] = share["link"]
            if m.get("call_duration") is not None:
                meta["call_duration"] = m["call_duration"]
            if m.get("type") and m["type"] not in ("Generic",):
                meta["type"] = m["type"]
            nid = "%s:%d" % (stem, k)
            yield record(conv, who, u, loc, tz, text, attachments=att,
                         unsent=bool(m.get("is_unsent") or m.get("isUnsent")), native_id=nid, meta=meta)
            for j, r in enumerate(m.get("reactions") or [], 1):
                actor = r.get("actor")
                if not actor:
                    continue
                rts = r.get("timestamp")
                if rts:
                    rts = float(rts)
                    ru, rloc, rtz = clock.epoch(rts / 1000.0 if rts > 1e11 else rts)
                    inferred = False
                else:
                    ru, rloc, rtz, inferred = u, loc, tz, True
                yield record(conv, actor, ru, rloc, rtz, kind="reaction", reaction=r.get("reaction"),
                             native_id="%s:r%d" % (nid, j), react_native=nid, time_inferred=inferred)
