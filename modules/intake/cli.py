"""Command line: python3 -m intake [--store DIR] <subcommand> ...

Auditing fictitious narratives against benchmark: synthetic narratives will be generated,
specific factors changed, and the tool's output measured to gauge its effectiveness.
"""
import argparse
import json
import os
import sys
import time

from . import actors as actors_mod
from . import adapters, export, flags, synth
from .readings import span_days_epochs
from .store import Store, ingest


def _p(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True))


def build_parser():
    ap = argparse.ArgumentParser(prog="intake", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--store", default=os.environ.get("INTAKE_STORE", "intake_store"),
                    help="store directory holding index.sqlite and the logs (default ./intake_store or $INTAKE_STORE)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ingest", help="stream files into per-speaker logs and the index")
    p.add_argument("paths", nargs="+", help="files or directories (directories are walked)")
    p.add_argument("--source", help="source name (default: first file's name); re-ingesting a name replaces it")
    p.add_argument("--adapter", default="auto", choices=["auto"] + sorted(adapters.ADAPTERS))
    p.add_argument("--tz", default="UTC", help="IANA zone for sources whose times carry no zone, and for "
                   "rendering local time of sources that carry only UTC (default UTC)")
    p.add_argument("--date-order", default="auto", choices=["auto", "dmy", "mdy", "ymd"],
                   help="WhatsApp date order; also numeric dates (04/11/2023) in journal date lines")
    p.add_argument("--fix-mojibake", default="auto", choices=["auto", "off"], help="Facebook/Instagram encoding repair")
    p.add_argument("--conversation", help="force one conversation name for every record")
    for c in ("time", "speaker", "text", "conversation", "id", "reply", "react", "reaction"):
        p.add_argument("--col-" + c, dest="col_" + c, help="generic CSV/TSV/JSONL: column (name, dotted path or index) for " + c)
    p.add_argument("--delimiter", help="generic CSV delimiter")
    p.add_argument("--time-format", help="strptime format for generic sources")
    p.add_argument("--sep", help="plain text: separator regex between timestamp and speaker")
    p.add_argument("--line-regex", help="plain text: full line regex with groups ts, speaker, text")
    g = p.add_argument_group("journal entries and blog posts (adapters journal, html, dayone, journal-json, "
                             "wordpress, rss, atom)")
    g.add_argument("--author", help="identity of the writer for every entry (default: the source's own author "
                   "field, else 'Me')")
    g.add_argument("--only-author", help="keep only entries whose source author field equals this (multi-author blogs)")
    g.add_argument("--include-drafts", action="store_true",
                   help="also take entries that are not published (WordPress status, front matter draft, Atom app:draft)")
    g.add_argument("--post-types", default="post", help="WordPress post types to take, comma-separated (default post)")
    g.add_argument("--entry-split", default="auto", choices=["auto", "file", "date"],
                   help="Markdown/text: auto = several entries per file when the file is a dated log; "
                        "file = one entry per file; date = split at every date line")
    g.add_argument("--col-title", dest="col_title", help="journal-json: key (dotted path) of the title")

    p = sub.add_parser("actors", help="list identities, or apply an actor map")
    p.add_argument("action", choices=["list", "apply", "show"])
    p.add_argument("map", nargs="?", help="actor map (YAML or JSON) for apply")

    p = sub.add_parser("resolve", help="propose an actor map for the operator to confirm")
    p.add_argument("-o", "--out", help="write the proposal here (default stdout)")
    p.add_argument("--format", choices=["yaml", "json"], default="yaml")
    p.add_argument("--window", type=float, default=180, help="seconds for identical-message evidence")
    p.add_argument("--min-shared", type=int, default=2)

    p = sub.add_parser("synthesize", help="merge all sources for chosen actors into one sequence")
    p.add_argument("--actors", required=True, help="comma-separated actor names from the map")
    p.add_argument("--map", help="apply this actor map first")
    p.add_argument("--name", help="sequence name (default actors joined by -)")
    p.add_argument("--dedup-window", type=float, default=120.0, help="seconds (default 120)")
    p.add_argument("--gap-days", type=float, default=7.0, help="report silences longer than this (default 7)")
    p.add_argument("--conversations", choices=["shared", "all"], default="shared",
                   help="shared: only conversations where at least two of the actors speak (default); all: every conversation")
    p.add_argument("--prefer", help="comma-separated source order: which copy of a duplicate is primary")
    p.add_argument("--sources", help="comma-separated sources to include (default all)")
    p.add_argument("--entries", choices=["include", "exclude", "only"], default="include",
                   help="journal entries / blog posts of the actors: include (default, in the same sequence), "
                        "exclude, or only (entries alone)")
    p.add_argument("-o", "--out", help="output directory (default <store>/synth/<name>)")

    p = sub.add_parser("flag", help="attach a named flag to a message, id range or time range; or list flags")
    p.add_argument("--name")
    p.add_argument("--note", default="")
    p.add_argument("--id")
    p.add_argument("--from-id")
    p.add_argument("--to-id")
    p.add_argument("--source")
    p.add_argument("--speaker", help="speaker name (log file stem) or identity")
    p.add_argument("--from-time")
    p.add_argument("--to-time")
    p.add_argument("--tz", default="UTC", help="zone for naive --from-time/--to-time")
    p.add_argument("--list", action="store_true")

    for nm, hlp in (("context", "surrounding conversation (all speakers) of a flag or message"),
                    ("mine", "context windows of every flag of a name, as one file")):
        p = sub.add_parser(nm, help=hlp)
        if nm == "context":
            g = p.add_mutually_exclusive_group(required=True)
            g.add_argument("--flag", type=int)
            g.add_argument("--id")
            p.add_argument("--json", action="store_true")
        else:
            p.add_argument("--name", required=True)
            p.add_argument("-o", "--out", required=True)
            p.add_argument("--format", choices=["text", "jsonl"], default="text")
        p.add_argument("-n", type=int, default=10, help="messages either side (default 10)")
        p.add_argument("--minutes", type=float, help="use a time window of T minutes either side instead")
        p.add_argument("--scope", choices=["conversation", "source", "all"], default="conversation")

    p = sub.add_parser("export-analysis", help="write chunk files in the analysis reader format")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--synth", help="name of a synthesized sequence in the store, or a sequence.jsonl path")
    g.add_argument("--log", help="a per-speaker log (.jsonl) to export alone")
    p.add_argument("--only-actor", help="per-speaker-only: render this actor's messages alone")
    p.add_argument("--actor-name", help="actor name for --log (default: the log's file stem)")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--budget", type=int, default=235000, help="max characters per chunk (default 235000)")
    p.add_argument("--day-offset", type=float, default=5.0, help="hours subtracted from local time to find the day (default 5)")
    p.add_argument("--seed", default="0", help="seed for the per-chunk speaker letters")
    p.add_argument("--sample", type=int, default=0, help="0 = full coverage (default); N = only N chunks chosen by seed")
    p.add_argument("--entry-breaks", choices=["space", "slash", "pipe"], default="space",
                   help="entries: how a line break inside a paragraph is written (default space: ' ', slash: ' / ', pipe: ' | ')")

    p = sub.add_parser("stats", help="counts per source, speaker and kind; --journal: journal.* profile per writer")
    p.add_argument("--source")
    p.add_argument("--journal", action="store_true",
                   help="report the journal.* profile (entries, words, span ...) per actor, or per source "
                        "identity when no actor is mapped")
    p.add_argument("--actor", help="with --journal: this actor only")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == "export-analysis":
        if a.synth:
            path = a.synth if a.synth.endswith(".jsonl") else os.path.join(a.store, "synth", a.synth, "sequence.jsonl")
            m = export.export_analysis(path, a.out, a.budget, a.day_offset, a.seed, only_actor=a.only_actor, sample=a.sample,
                                       entry_breaks=a.entry_breaks)
        else:
            name = a.actor_name or os.path.splitext(os.path.basename(a.log))[0]
            m = export.export_analysis(a.log, a.out, a.budget, a.day_offset, a.seed, log_actor=name, sample=a.sample,
                                       entry_breaks=a.entry_breaks)
        _p({k: m[k] for k in ("chunks_total", "messages", "coverage", "reactions_rendered", "reactions_unrendered",
                              "entries") if k in m})
        return 0
    st = Store(a.store)
    try:
        if a.cmd == "ingest":
            t0 = time.time()
            info = ingest(st, a.paths, a.source, a.adapter, a.tz, a)
            info["seconds"] = round(time.time() - t0, 2)
            info["store"] = st.source_dir(info["source"])
            _p(info)
        elif a.cmd == "actors":
            if a.action == "apply":
                if not a.map:
                    raise SystemExit("actors apply needs a map file")
                actors_mod.apply_map(st, actors_mod.load_map(a.map))
            if a.action == "show":
                _p(st.kv_get("actor_map") or {})
            else:
                for r in actors_mod.list_identities(st):
                    print("%-20s %-28s %-24s %7d  %s" % (r["source"], r["identity"], r["display"] or "",
                                                         r["messages"], r["actor"] or "-"))
        elif a.cmd == "resolve":
            prop = actors_mod.resolve(st, a.window, a.min_shared)
            text = actors_mod.dump_yaml(prop) if a.format == "yaml" else json.dumps(prop, indent=1, ensure_ascii=False) + "\n"
            if a.out:
                with open(a.out, "w", encoding="utf-8") as f:
                    f.write(text)
            else:
                sys.stdout.write(text)
        elif a.cmd == "synthesize":
            if a.map:
                actors_mod.apply_map(st, actors_mod.load_map(a.map))
            rep, out = synth.synthesize(st, [x.strip() for x in a.actors.split(",") if x.strip()], a.name,
                                        a.dedup_window, a.gap_days, a.conversations,
                                        [x for x in (a.prefer or "").split(",") if x],
                                        [x for x in (a.sources or "").split(",") if x] or None, a.out,
                                        entries=a.entries)
            rep["out"] = out
            _p(rep)
        elif a.cmd == "flag":
            if a.list:
                _p(flags.list_flags(st, a.name))
            else:
                if not a.name:
                    raise SystemExit("flag needs --name")
                _p(flags.add_flag(st, a.name, a.note, a.id, a.from_id, a.to_id, a.source, a.speaker,
                                  a.from_time, a.to_time, a.tz))
        elif a.cmd == "context":
            rows = flags.context(st, a.flag, a.id, a.n, a.minutes, a.scope)
            if a.json:
                for r in rows:
                    print(json.dumps(r, ensure_ascii=False, sort_keys=True))
            else:
                sys.stdout.write(flags.render_context(rows))
        elif a.cmd == "mine":
            n = flags.mine(st, a.name, a.out, a.n, a.minutes, a.scope, a.format)
            _p({"flags": n, "out": a.out})
        elif a.cmd == "stats":
            _p(journal_stats(st, a.source, a.actor) if a.journal else stats(st, a.source))
    finally:
        st.close()
    return 0


def stats(st, source=None):
    db = st.db
    out = {"sources": []}
    for s in ([source] if source else st.sources()):
        row = db.execute("SELECT count(*), min(ts_utc), max(ts_utc), count(DISTINCT conversation) FROM messages WHERE source=?",
                         (s,)).fetchone()
        kinds = {r[0]: r[1] for r in db.execute("SELECT kind, count(*) FROM messages WHERE source=? GROUP BY kind ORDER BY kind", (s,))}
        sp = [{"speaker": r["speaker"], "identity": r["identity"], "records": r["messages"]}
              for r in db.execute("SELECT * FROM speakers WHERE source=? ORDER BY speaker", (s,))]
        out["sources"].append({"source": s, "records": row[0], "first_utc": row[1], "last_utc": row[2],
                               "conversations": row[3], "kinds": kinds, "speakers": sp})
    out["total_records"] = db.execute("SELECT count(*) FROM messages").fetchone()[0]
    out["flags"] = db.execute("SELECT count(*) FROM flags").fetchone()[0]
    out["actors"] = {r[0]: r[1] for r in db.execute("SELECT actor, count(*) FROM messages WHERE actor IS NOT NULL GROUP BY actor ORDER BY actor")}
    return out


def journal_stats(st, source=None, actor=None):
    """The journal.* profile: one block per writer (actor when mapped, else source + identity)."""
    from .adapters.entries import word_counts
    from datetime import datetime
    db = st.db
    where, args = "kind='entry'", []
    if source:
        where += " AND source=?"
        args.append(source)
    if actor:
        where += " AND actor=?"
        args.append(actor)
    groups = {}
    for r in db.execute("SELECT * FROM messages WHERE %s ORDER BY epoch, source, src_order" % where, args):
        key = ("actor", r["actor"]) if r["actor"] else ("identity", "%s:%s" % (r["source"], r["identity"]))
        groups.setdefault(key, []).append(r)
    out = []
    for (kind, name), rs in sorted(groups.items()):
        words = [word_counts(r["text"]) for r in rs]
        own = sorted(w[0] for w in words)
        n = len(rs)
        metas = [json.loads(r["meta"] or "{}") for r in rs]
        first, last = rs[0], rs[-1]
        days = sorted({r["local"][:10] for r in rs})
        gaps = [(datetime.fromisoformat(b) - datetime.fromisoformat(a)).days for a, b in zip(days, days[1:])]
        years = {}
        for r in rs:
            years[r["local"][:4]] = years.get(r["local"][:4], 0) + 1
        mid = n // 2
        median = own[mid] if n % 2 else (own[mid - 1] + own[mid]) / 2
        out.append({
            "subject": name, "subject_kind": kind,
            "journal.entries_count": n,
            "journal.words": sum(own),
            "journal.quoted_words": sum(w[1] for w in words),
            "journal.mean_words": round(sum(own) / n, 1),
            "journal.median_words": median,
            "journal.max_words": own[-1],
            "journal.first": first["ts_utc"],
            "journal.last": last["ts_utc"],
            "journal.first_local": first["local"],
            "journal.last_local": last["local"],
            "journal.span_days": span_days_epochs(first["epoch"], last["epoch"]),
            "journal.active_days": len(days),
            "journal.max_gap_days": max(gaps) if gaps else 0,
            "journal.titled": sum(1 for m in metas if m.get("title")),
            "journal.time_inferred": sum(1 for r in rs if r["time_inferred"]),
            "journal.with_quotes": sum(1 for m in metas if m.get("quoted_paragraphs")),
            "journal.by_year": dict(sorted(years.items())),
            "journal.sources": sorted({r["source"] for r in rs}),
            "journal.conversations": len({r["conversation"] for r in rs}),
        })
    return {"profiles": out, "namespace": "journal", "source": source, "actor": actor}
