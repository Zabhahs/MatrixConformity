"""Generic sources: CSV / TSV / JSONL with column mapping, and plain text lines.

Column mapping flags (a header name, a dotted JSON path for JSONL, or a 0-based column index):
  --col-time --col-speaker --col-text --col-conversation --col-id --col-reply --col-react
  --col-reaction --time-format (strptime; default: epoch s/ms/us or ISO-8601 or common forms)
Unmapped columns are guessed from common header names.

Plain text: one message per line, "timestamp<sep>speaker: text"; lines that do not match
continue the previous message. --sep sets the separator regex, --line-regex replaces the whole
pattern (it must define the named groups ts, speaker, text).
"""
import csv
import json
import os
import re
import sys

from ..core import parse_time_value, record

GUESS = {
    "time": ["timestamp", "time", "date", "datetime", "sent_at", "created_at", "ts", "timestamp_ms"],
    "speaker": ["speaker", "sender", "author", "from", "name", "user", "sender_name"],
    "text": ["text", "message", "content", "body", "msg"],
    "conversation": ["conversation", "conversation_id", "thread", "thread_id", "chat", "chat_id", "channel"],
    "id": ["id", "message_id", "msg_id"],
    "reply": ["reply_to", "reply_to_id", "in_reply_to", "reply_to_message_id"],
    "react": ["react_to", "reaction_to", "reacts_to"],
    "reaction": ["reaction", "emoji"],
}

TS = r"(?P<ts>\[[^\]]{6,40}\]|\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)"
DEFAULT_SEP = r"(?:\s*\t\s*|\s+-\s+|\s*\|\s*|,\s*|\s+)"


def line_regex(opts):
    if getattr(opts, "line_regex", None):
        return re.compile(opts.line_regex)
    sep = getattr(opts, "sep", None) or DEFAULT_SEP
    return re.compile(r"^" + TS + sep + r"(?P<speaker>[^:\t\n]{1,80}?):\s?(?P<text>.*)$")


def _mapping(header, opts):
    lower = [h.strip().lower() for h in header]
    out = {}
    for key, names in GUESS.items():
        flag = getattr(opts, "col_" + key, None)
        if flag is not None:
            out[key] = int(flag) if str(flag).isdigit() and str(flag) not in lower else lower.index(str(flag).lower())
            continue
        for nm in names:
            if nm in lower:
                out[key] = lower.index(nm)
                break
    return out


def _require(mp, what):
    for k in ("time", "speaker", "text"):
        if k not in mp:
            raise SystemExit("%s: no %s column found; pass --col-%s" % (what, k, k))


def _rows_to_records(rows, conv_default, clock, opts):
    fmt = getattr(opts, "time_format", None)
    for n, get in rows:
        conv = get("conversation") or conv_default
        u, loc, tz, meta = parse_time_value(get("time"), clock, conv, fmt)
        nid = get("id") or "n%d" % n
        react = get("react")
        kind = "reaction" if react else "message"
        yield record(conv, get("speaker"), u, loc, tz, "" if react else get("text"), kind=kind, native_id=nid,
                     reply_native=get("reply") or None, react_native=react or None,
                     reaction=(get("reaction") or get("text")) if react else None, meta=meta)


def read_csv(path, clock, opts, delimiter=None):
    csv.field_size_limit(sys.maxsize)
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    delim = delimiter or getattr(opts, "delimiter", None) or ("\t" if path.lower().endswith(".tsv") else ",")
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f, delimiter=delim)
        header = next(rd)
        mp = _mapping(header, opts)
        _require(mp, path)

        def rows():
            for n, row in enumerate(rd, 1):
                if not row:
                    continue
                yield n, (lambda k, row=row: (row[mp[k]] if k in mp and mp[k] < len(row) else "") or "")
        yield from _rows_to_records(rows(), conv, clock, opts)


def read_tsv(path, clock, opts):
    return read_csv(path, clock, opts, delimiter="\t")


def _dig(obj, path):
    for part in path.split("."):
        if isinstance(obj, dict):
            obj = obj.get(part)
        else:
            return None
    return obj


def read_jsonl(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    keys = {}
    for key, names in GUESS.items():
        flag = getattr(opts, "col_" + key, None)
        keys[key] = [flag] if flag else names

    def rows():
        with open(path, "r", encoding="utf-8-sig") as f:
            for n, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)

                def get(k, obj=obj):
                    for nm in keys[k]:
                        v = _dig(obj, nm)
                        if v is not None:
                            return v if isinstance(v, str) else json.dumps(v) if isinstance(v, (dict, list)) else str(v)
                    return ""
                if n == 1 or not get("time"):
                    for k in ("time", "speaker"):
                        if not get(k):
                            raise SystemExit("%s line %d: no %s field; pass --col-%s" % (path, n, k, k))
                yield n, get
    yield from _rows_to_records(rows(), conv, clock, opts)


def sniff_text(lines, opts):
    rx = line_regex(opts)
    return any(rx.match(l) for l in lines)


def read_text(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    rx = line_regex(opts)
    fmt = getattr(opts, "time_format", None)
    cur, n = None, 0

    def finish(c):
        ts, who, text, nid = c
        u, loc, tz, meta = parse_time_value(ts.strip("[] "), clock, conv, fmt)
        return record(conv, who.strip(), u, loc, tz, text, native_id=nid, meta=meta)

    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m = rx.match(line)
            if m:
                if cur:
                    yield finish(cur)
                n += 1
                cur = [m.group("ts"), m.group("speaker"), m.group("text"), "n%d" % n]
            elif cur:
                cur[2] += "\n" + line
    if cur:
        yield finish(cur)
