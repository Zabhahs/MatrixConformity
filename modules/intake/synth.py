"""Same-actor synthesis across sources.

All sources are merged, for a chosen set of actors, into one complete chronological sequence.
A message that appears in more than one export (same actor, same normalized text, times within
--dedup-window seconds, from different sources) is kept once, with every source that carried it
listed in its provenance. Gaps (no messages from a source for longer than --gap-days inside its
own span) and overlaps (time spans two sources share, and how many messages they share) are
reported per source.

Journal entries and blog posts (kind "entry") of the chosen actors are included whatever
--conversations says (a journal is one writer's, not an exchange between the actors): entries="include"
(default) merges them into the same chronological sequence, "only" writes the entries alone,
"exclude" leaves them out. The same entry carried by two sources (a WordPress export and the blog's
feed) is kept once, like a message.
"""
import mclog
import json
import os
from collections import deque

from .core import slug

# meta keys of an entry carried into the sequence record under "entry"
ENTRY_KEYS = ("title", "url", "date_from", "date_only", "status", "post_type", "tags", "source_author",
              "paragraphs", "quoted_paragraphs", "content_from", "file")


@mclog.traced("intake.synth", arg=1)
def synthesize(store, actors, name=None, window=120.0, gap_days=7.0, conversations="shared",
               prefer=None, sources=None, out_dir=None, entries="include"):
    db = store.db
    actors = sorted(set(actors))
    known = {r[0] for r in db.execute("SELECT DISTINCT actor FROM messages WHERE actor IS NOT NULL")}
    missing = [a for a in actors if a not in known]
    if missing:
        raise SystemExit("actor(s) %s not in the index; apply an actor map first (intake actors apply MAP)"
                         % ", ".join(missing))
    name = slug(name or "-".join(actors))
    q_act = ",".join("?" * len(actors))
    db.execute("DROP TABLE IF EXISTS temp.syn_conv")
    db.execute("CREATE TEMP TABLE syn_conv(conversation TEXT PRIMARY KEY)")
    need = min(2, len(actors)) if conversations == "shared" else 1
    db.execute("""INSERT INTO temp.syn_conv SELECT conversation FROM messages WHERE actor IN (%s)
                  GROUP BY conversation HAVING count(DISTINCT actor) >= ?""" % q_act, actors + [need])
    chat = "kind IN ('message','reaction') AND conversation IN (SELECT conversation FROM temp.syn_conv)"
    if entries == "only":
        where = "actor IN (%s) AND kind='entry'" % q_act
    elif entries == "exclude":
        where = "actor IN (%s) AND %s" % (q_act, chat)
    else:
        where = "actor IN (%s) AND (%s OR kind='entry')" % (q_act, chat)
    args = list(actors)
    if sources:
        where += " AND source IN (%s)" % ",".join("?" * len(sources))
        args += list(sources)
    rank = {s: i for i, s in enumerate(prefer or [])}
    out_dir = out_dir or os.path.join(store.dir, "synth", name)
    os.makedirs(out_dir, exist_ok=True)
    seq_path = os.path.join(out_dir, "sequence.jsonl")

    pending = deque()
    index = {}
    remap = {}
    stats = {}
    pair = {}
    last_seen = {}
    gaps = {}
    n_out = [0]
    n_entries = [0]
    all_gaps, last_any = [], [None]
    gap_s = gap_days * 86400

    def key_of(e):
        r = e["row"]
        if r["kind"] == "reaction":
            return (r["actor"], "r", r["reaction"], remap.get(r["react_to"], r["react_to"]))
        if r["kind"] == "entry":
            return (r["actor"], "e", r["thash"])
        return (r["actor"], "m", r["thash"])

    def emit(e, f):
        r = e["row"]
        k = e["key"]
        lst = index.get(k)
        if lst:
            lst.remove(e)
            if not lst:
                del index[k]
        n_out[0] += 1
        rec = {"seq": n_out[0], "id": r["id"], "actor": r["actor"], "kind": r["kind"],
               "ts_utc": r["ts_utc"], "local": r["local"], "tz": r["tz"], "text": r["text"],
               "attachments": json.loads(r["attachments"]), "edited": bool(r["edited"]),
               "unsent": bool(r["unsent"]),
               "reply_to": remap.get(r["reply_to"], r["reply_to"]),
               "react_to": remap.get(r["react_to"], r["react_to"]), "reaction": r["reaction"],
               "time_inferred": bool(r["time_inferred"]), "source": r["source"],
               "conversation": r["conversation"], "provenance": e["prov"]}
        if r["kind"] == "entry":
            meta = json.loads(r["meta"] or "{}")
            rec["entry"] = {k: meta[k] for k in ENTRY_KEYS if k in meta}
            n_entries[0] += 1
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        stats[r["source"]]["kept"] += 1

    with open(seq_path, "w", encoding="utf-8", newline="\n") as f:
        for r in db.execute("SELECT * FROM messages WHERE %s ORDER BY epoch, source, src_order" % where, args):
            src = r["source"]
            st = stats.setdefault(src, {"source": src, "records": 0, "kept": 0, "duplicates": 0,
                                        "first_utc": r["ts_utc"], "last_utc": None})
            st["records"] += 1
            st["last_utc"] = r["ts_utc"]
            ep = r["epoch"]
            if src in last_seen and ep - last_seen[src][0] > gap_s:
                gaps.setdefault(src, []).append({"from": last_seen[src][1], "to": r["ts_utc"],
                                                 "days": round((ep - last_seen[src][0]) / 86400, 2)})
            last_seen[src] = (ep, r["ts_utc"])
            if last_any[0] is not None and ep - last_any[0][0] > gap_s:
                all_gaps.append({"from": last_any[0][1], "to": r["ts_utc"],
                                 "days": round((ep - last_any[0][0]) / 86400, 2)})
            last_any[0] = (ep, r["ts_utc"])
            while pending and pending[0]["row"]["epoch"] < ep - window:
                emit(pending.popleft(), f)
            e = {"row": r, "prov": [{"source": src, "id": r["id"], "conversation": r["conversation"],
                                     "ts_utc": r["ts_utc"]}], "sources": {src}}
            k = e["key"] = key_of(e)
            best = None
            for c in index.get(k, ()):
                if src in c["sources"] or abs(c["row"]["epoch"] - ep) > window:
                    continue
                if best is None or abs(c["row"]["epoch"] - ep) < abs(best["row"]["epoch"] - ep):
                    best = c
            if best is not None:
                best["sources"].add(src)
                best["prov"].append(e["prov"][0])
                st["duplicates"] += 1
                p = tuple(sorted((src, best["row"]["source"])))
                pair[p] = pair.get(p, 0) + 1
                if rank.get(src, 1e9) < rank.get(best["row"]["source"], 1e9):
                    # the preferred source's copy becomes the primary
                    old = best["row"]
                    stats[old["source"]]["duplicates"] += 1
                    st["duplicates"] -= 1
                    best["row"] = r
                    best["prov"].sort(key=lambda p_: p_["id"] != r["id"])
                    remap[old["id"]] = r["id"]
                else:
                    remap[r["id"]] = best["row"]["id"]
                continue
            pending.append(e)
            index.setdefault(k, []).append(e)
        while pending:
            emit(pending.popleft(), f)

    srcs = sorted(stats)
    overlaps = []
    for i, a in enumerate(srcs):
        for b in srcs[i + 1:]:
            lo = max(stats[a]["first_utc"], stats[b]["first_utc"])
            hi = min(stats[a]["last_utc"], stats[b]["last_utc"])
            if lo <= hi:
                overlaps.append({"sources": [a, b], "from": lo, "to": hi, "shared_messages": pair.get((a, b), 0)})
    report = {"name": name, "actors": actors, "conversations": conversations,
              "dedup_window_seconds": window, "gap_days": gap_days, "prefer": list(prefer or []),
              "messages": n_out[0],
              "sources": [dict(stats[s], gaps=gaps.get(s, [])) for s in srcs],
              "overlaps": overlaps, "sequence_gaps": all_gaps,
              "sequence": "sequence.jsonl"}
    if n_entries[0] or entries != "include":
        report["entries"] = n_entries[0]
        report["entries_mode"] = entries
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    return report, out_dir
