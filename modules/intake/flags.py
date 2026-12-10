"""Flags, context retrieval and mining.

flag    attaches a named flag (with a note) to a message id, an id range or a time range in one
        speaker's log; flags live in the index (tables flags, flag_members).
context returns the surrounding conversation from ALL speakers around a flag or message id:
        N messages or T minutes either side, in global sequence order.
mine    emits the context windows of every flag of a given name as one file.
"""
import mclog
import json

from .core import Clock, epoch_seconds, parse_iso


def _log_of(store, source, speaker):
    r = store.db.execute("SELECT * FROM speakers WHERE source=? AND (speaker=? OR identity=?)",
                         (source, speaker, speaker)).fetchone()
    if r is None:
        raise SystemExit("no speaker %r in source %r" % (speaker, source))
    return r


def _when(s, tz):
    dt = parse_iso(s)
    if dt is None:
        raise SystemExit("not an ISO time: %r" % s)
    if dt.tzinfo is None:
        return epoch_seconds(Clock(tz).naive(dt)[0])
    return epoch_seconds(dt)


@mclog.traced("intake.flag", arg=None)
def add_flag(store, name, note="", mid=None, from_id=None, to_id=None, source=None, speaker=None,
             from_time=None, to_time=None, tz="UTC"):
    db = store.db
    if mid:
        r = store.message(mid)
        if r is None:
            raise SystemExit("no message %r" % mid)
        members = [r]
    elif from_id or to_id:
        a = store.message(from_id or to_id)
        b = store.message(to_id or from_id)
        if a is None or b is None:
            raise SystemExit("unknown message id in range")
        if (a["source"], a["identity"]) != (b["source"], b["identity"]):
            raise SystemExit("an id range must lie in one speaker log (both ids from the same speaker)")
        lo, hi = sorted((a["pos"], b["pos"]))
        members = db.execute("SELECT * FROM messages WHERE source=? AND identity=? AND pos BETWEEN ? AND ? ORDER BY pos",
                             (a["source"], a["identity"], lo, hi)).fetchall()
    elif from_time or to_time:
        if not (source and speaker):
            raise SystemExit("a time range needs --source and --speaker (the speaker log it lies in)")
        sp = _log_of(store, source, speaker)
        lo = _when(from_time, tz) if from_time else -1e18
        hi = _when(to_time, tz) if to_time else 1e18
        members = db.execute("SELECT * FROM messages WHERE source=? AND identity=? AND epoch BETWEEN ? AND ? ORDER BY pos",
                             (source, sp["identity"], lo, hi)).fetchall()
    else:
        raise SystemExit("flag needs --id, --from-id/--to-id, or --from-time/--to-time")
    if not members:
        raise SystemExit("the flag range holds no messages")
    first, last = members[0], members[-1]
    cur = db.execute("INSERT INTO flags(name, note, source, speaker, start_id, end_id, start_utc, end_utc) VALUES(?,?,?,?,?,?,?,?)",
                     (name, note, first["source"], first["speaker"], first["id"], last["id"], first["ts_utc"], last["ts_utc"]))
    fid = cur.lastrowid
    db.executemany("INSERT INTO flag_members VALUES(?,?)", [(fid, m["id"]) for m in members])
    db.commit()
    return {"flag_id": fid, "name": name, "note": note, "source": first["source"], "speaker": first["speaker"],
            "start_id": first["id"], "end_id": last["id"], "messages": len(members)}


def list_flags(store, name=None):
    q = "SELECT f.*, (SELECT count(*) FROM flag_members m WHERE m.flag_id=f.flag_id) AS messages FROM flags f"
    args = ()
    if name:
        q += " WHERE name=?"
        args = (name,)
    return [dict(r) for r in store.db.execute(q + " ORDER BY flag_id", args)]


def _anchors(store, flag_id=None, mid=None):
    db = store.db
    if flag_id is not None:
        rows = db.execute("""SELECT m.* FROM flag_members f JOIN messages m ON m.id=f.message_id
                             WHERE f.flag_id=? ORDER BY m.seq""", (flag_id,)).fetchall()
        if not rows:
            raise SystemExit("no flag %r (or its messages are no longer in the index)" % flag_id)
        return rows
    r = store.message(mid)
    if r is None:
        raise SystemExit("no message %r" % mid)
    return [r]


def context(store, flag_id=None, mid=None, n=10, minutes=None, scope="conversation"):
    """Rows (dicts) of the surrounding exchange, all speakers, ordered by global seq."""
    db = store.db
    anchors = _anchors(store, flag_id, mid)
    anchor_ids = {a["id"] for a in anchors}
    groups = {}
    for a in anchors:
        k = a["conversation"] if scope == "conversation" else a["source"] if scope == "source" else "*"
        groups.setdefault(k, []).append(a)
    col = {"conversation": "conversation", "source": "source"}.get(scope)
    seen, rows = set(), []
    for k, an in sorted(groups.items()):
        where, args = ("%s=?" % col, [k]) if col else ("1=1", [])
        if minutes is not None:
            lo = min(a["epoch"] for a in an) - minutes * 60
            hi = max(a["epoch"] for a in an) + minutes * 60
            part = db.execute("SELECT * FROM messages WHERE %s AND epoch BETWEEN ? AND ? ORDER BY seq" % where,
                              args + [lo, hi]).fetchall()
        else:
            s0, s1 = min(a["seq"] for a in an), max(a["seq"] for a in an)
            before = db.execute("SELECT * FROM messages WHERE %s AND seq<? ORDER BY seq DESC LIMIT ?" % where,
                                args + [s0, n]).fetchall()
            mid_rows = db.execute("SELECT * FROM messages WHERE %s AND seq BETWEEN ? AND ? ORDER BY seq" % where,
                                  args + [s0, s1]).fetchall()
            after = db.execute("SELECT * FROM messages WHERE %s AND seq>? ORDER BY seq LIMIT ?" % where,
                               args + [s1, n]).fetchall()
            part = list(reversed(before)) + mid_rows + after
        for r in part:
            if r["id"] not in seen:
                seen.add(r["id"])
                rows.append(r)
    rows.sort(key=lambda r: r["seq"])
    return [_ctx_row(r, r["id"] in anchor_ids) for r in rows]


def _ctx_row(r, flagged):
    row = {"seq": r["seq"], "id": r["id"], "source": r["source"], "conversation": r["conversation"],
            "speaker": r["speaker"], "actor": r["actor"], "who": r["actor"] or r["display"] or r["identity"],
            "kind": r["kind"], "ts_utc": r["ts_utc"], "local": r["local"], "text": r["text"],
            "attachments": json.loads(r["attachments"]), "reply_to": r["reply_to"], "react_to": r["react_to"],
            "reaction": r["reaction"], "unsent": bool(r["unsent"]), "flagged": flagged}
    if r["kind"] == "entry":
        meta = json.loads(r["meta"] or "{}")
        row["title"] = meta.get("title")
        row["url"] = meta.get("url")
    return row


def render_context(rows):
    out = []
    for r in rows:
        mark = ">>" if r["flagged"] else "  "
        if r["kind"] == "reaction":
            body = "[%s %s -> %s]" % (r["who"], r["reaction"], r["react_to"] or "?")
            out.append("%s %s #%s %s %s" % (mark, r["local"], r["seq"], r["id"], body))
            continue
        text = r["text"].replace("\n", "\n\t")
        if r["kind"] == "entry":
            text = "[entry%s]\n\t%s" % (": " + r["title"] if r.get("title") else "", text)
        text += "".join(" [attachment: %s]" % a for a in r["attachments"])
        if r["unsent"]:
            text += " [unsent]"
        out.append("%s %s #%s %s %s: %s" % (mark, r["local"], r["seq"], r["id"], r["who"], text))
    return "\n".join(out) + ("\n" if out else "")


@mclog.traced("intake.flag.mine", arg=None)
def mine(store, name, out_path, n=10, minutes=None, scope="conversation", fmt="text"):
    flags = list_flags(store, name)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        if fmt == "text":
            f.write("# Flag %s: %d flagged areas with their context\n\n" % (name, len(flags)))
        for fl in flags:
            rows = context(store, flag_id=fl["flag_id"], n=n, minutes=minutes, scope=scope)
            if fmt == "jsonl":
                f.write(json.dumps({"flag": fl, "context": rows}, ensure_ascii=False, sort_keys=True) + "\n")
            else:
                f.write("## flag %d [%s] %s | %s/%s %s .. %s (%d flagged)\n" % (
                    fl["flag_id"], fl["name"], fl["note"] or "", fl["source"], fl["speaker"],
                    fl["start_utc"], fl["end_utc"], fl["messages"]))
                f.write(render_context(rows) + "\n")
    return len(flags)
