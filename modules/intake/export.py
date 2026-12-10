"""export-analysis: write a synthesized sequence (or one speaker's log) in the analysis reader format.

Each chunk file is at most --budget characters (default 235000) and breaks at day boundaries;
a "day" is local time minus --day-offset hours (default 5), so 01:30 belongs to the previous
day. A day longer than a whole chunk continues in the next chunk under the same day header.

    # Conversation, complete for 2023-10-01 to 2023-10-07. Speakers: A and B. Times are local.
    ## 2023-10-01 Sun
    09:15 A: text / [Loved by B]
    09:16 B: text

Speaker labels are neutral letters assigned at random per chunk from --seed, balanced across
chunks; manifest.json gives each chunk's file, date range, message counts and the
label-to-actor mapping (which is kept out of the chunk text).

Journal entries and blog posts (kind "entry") render as several lines with the entry's time and
label: a header line "[entry] <title>", then one line per paragraph. Quoted paragraphs keep their
"> " prefix; list paragraphs give one line per item; a line break inside a paragraph is written as
--entry-breaks (space by default). Lines after the header count as continuations (like the pieces
of an over-long message). A paragraph longer than a chunk is cut at word boundaries.

    21:40 A: [entry] A walk in the rain
    21:40 A: First paragraph of the entry.
    21:40 A: > A quoted paragraph (not the writer's words).
    21:40 A: Last paragraph.

The chunk header reads "# Entries, complete for ... Writers: A ..." when only entries are
exported, and "# Conversation and entries, complete for ... Speakers: ..." when both are.
"""
import mclog
import glob
import itertools
import json
import os
import random
import re
from datetime import datetime, timedelta

from .adapters.entries import is_quote, paragraphs

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
HEADERS = {
    "chat": "# Conversation, complete for %s to %s. Speakers: %s. Times are local.",
    "entries": "# Entries, complete for %s to %s. Writers: %s. Times are local.",
    "mixed": "# Conversation and entries, complete for %s to %s. Speakers: %s. Times are local.",
}
ENTRY_BREAKS = {"space": " ", "slash": " / ", "pipe": " | "}
LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d{1,3}[.)])\s+")
QUOTE_MARKS = re.compile(r"^\s{0,3}((?:>\s?)+)")


def entry_lines(r, breaks=" "):
    """The export lines of one entry: header, then paragraphs (see the module docstring)."""
    info = r.get("entry") or r.get("meta") or {}
    title = info.get("title")
    head = "[entry]" + (" " + title if title else "")
    if info.get("date_only"):
        head += " (time not given)"
    elif info.get("date_from") == "mtime":
        head += " (date from file modification time)"
    out = [head]
    for p in paragraphs((r.get("text") or "").replace("\r\n", "\n")):
        lines = [l.strip() for l in p.split("\n") if l.strip()]
        if is_quote(p):
            depth = QUOTE_MARKS.match(lines[0]).group(1).count(">")
            inner = [QUOTE_MARKS.sub("", l).strip() for l in lines]
            inner = [l for l in inner if l]
            if inner:
                out.append("> " * depth + breaks.join(inner))
        elif len(lines) > 1 and all(LIST_LINE.match(l) for l in lines):
            out.extend(lines)
        else:
            out.append(breaks.join(lines))
    extras = ["[attachment: %s]" % _att(a) for a in r.get("attachments") or []]
    if extras:
        out[-1] = " ".join([out[-1]] + extras)
    return out


def _labels(k):
    out = []
    for i in range(k):
        s, n = "", i
        while True:
            s = chr(65 + n % 26) + s
            n = n // 26 - 1
            if n < 0:
                break
        out.append(s)
    return out


def _speakers_phrase(labels):
    if len(labels) == 1:
        return labels[0]
    return ", ".join(labels[:-1]) + " and " + labels[-1]


def _wall(local_iso):
    s = local_iso
    if s.endswith("Z"):
        s = s[:-1]
    elif len(s) > 6 and s[-6] in "+-" and s[-3] == ":":
        s = s[:-6]
    return datetime.fromisoformat(s)


def _iter(path, actor_for_log=None):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                if actor_for_log is not None:
                    r["actor"] = actor_for_log
                yield r


def _att(a):
    return os.path.basename(a.rstrip("/")) or a


@mclog.traced("intake.export", arg=None)
def export_analysis(path, out_dir, budget=235000, day_offset=5.0, seed=0, only_actor=None,
                    log_actor=None, sample=0, source_name=None, entry_breaks="space"):
    is_log = log_actor is not None
    breaks = ENTRY_BREAKS.get(entry_breaks, entry_breaks)
    actors, reactions, n_react = set(), {}, 0
    has_msg = has_entry = False
    for r in _iter(path, log_actor):
        if only_actor and r["actor"] != only_actor:
            continue
        actors.add(r["actor"])
        if r["actor"] is not None:
            has_msg = has_msg or r["kind"] == "message"
            has_entry = has_entry or r["kind"] == "entry"
        if r["kind"] == "reaction":
            n_react += 1
            if r.get("react_to"):
                reactions.setdefault(r["react_to"], []).append((r["reaction"] or "Reacted", r["actor"]))
    actors = sorted(a for a in actors if a is not None)
    if not actors:
        raise SystemExit("nothing to export")
    labels = _labels(len(actors))
    lw = max(len(l) for l in labels)
    header_fmt = HEADERS["mixed" if has_msg and has_entry else "entries" if has_entry else "chat"]
    header_len = len((header_fmt + "\n") % ("0000-00-00", "0000-00-00", _speakers_phrase(labels)))
    day_len = len("## 0000-00-00 Ddd\n")
    room = budget - header_len - day_len
    if room < 40:
        raise SystemExit("--budget is too small")

    def size(m):
        n = 5 + 1 + lw + 2 + len(m["text"]) + 1
        for rx, _a in m["reacts"]:
            n += len(" / [") + len(rx) + len(" by ") + lw + 1
        return n

    # ---- pass 2: messages grouped into days, days packed into chunks
    chunks, cur, cur_size = [], [], header_len
    rendered = [0]

    def flush():
        nonlocal cur, cur_size
        if cur:
            chunks.append(cur)
        cur, cur_size = [], header_len

    def add_day(day, msgs):
        nonlocal cur, cur_size
        total = day_len + sum(size(m) for m in msgs)
        if cur_size + total <= budget:
            cur.append((day, msgs))
            cur_size += total
            return
        if cur and total <= budget - header_len:
            flush()
            cur.append((day, msgs))
            cur_size += total
            return
        # the day does not fit in one chunk: continue it across chunks under the same header
        part = []
        if cur_size + day_len + 40 > budget:
            flush()
        cur_size += day_len
        for m in msgs:
            for piece in _split(m, budget - header_len - day_len, size):
                s = size(piece)
                if cur_size + s > budget:
                    if part:
                        cur.append((day, part))
                    flush()
                    part = []
                    cur_size += day_len
                part.append(piece)
                cur_size += s
        if part:
            cur.append((day, part))

    day, msgs = None, []
    for r in _iter(path, log_actor):
        if r["kind"] not in ("message", "entry") or (only_actor and r["actor"] != only_actor) or r["actor"] is None:
            continue
        w = _wall(r["local"])
        d = (w - timedelta(hours=day_offset)).date()
        if r["kind"] == "entry":
            if d != day:
                if msgs:
                    add_day(day, msgs)
                day, msgs = d, []
            for i, line in enumerate(entry_lines(r, breaks)):
                msgs.append({"hhmm": w.strftime("%H:%M"), "actor": r["actor"], "text": line, "reacts": [],
                             "utc": r["ts_utc"], "entry": r["id"], "cont": i > 0})
            continue
        text = " | ".join(x for x in r["text"].replace("\r\n", "\n").split("\n") if x.strip())
        extras = ["[attachment: %s]" % _att(a) for a in r.get("attachments") or []]
        if r.get("unsent") and not text:
            extras.append("[unsent]")
        text = " ".join([t for t in [text] + extras if t])
        reacts = reactions.pop(r["id"], [])
        rendered[0] += len(reacts)
        m = {"hhmm": w.strftime("%H:%M"), "actor": r["actor"], "text": text, "reacts": reacts,
             "utc": r["ts_utc"]}
        if d != day:
            if msgs:
                add_day(day, msgs)
            day, msgs = d, []
        msgs.append(m)
    if msgs:
        add_day(day, msgs)
    flush()

    # ---- labels: balanced random permutations per chunk
    perms = list(itertools.permutations(range(len(actors)))) if len(actors) <= 5 else \
        [tuple((i + s) % len(actors) for i in range(len(actors))) for s in range(len(actors))]
    rng = random.Random(seed)
    order = []
    while len(order) < len(chunks):
        block = perms[:]
        rng.shuffle(block)
        order += block
    keep = list(range(len(chunks)))
    coverage = "full"
    if sample and sample < len(chunks):
        keep = sorted(random.Random("%s:sample" % seed).sample(range(len(chunks)), sample))
        coverage = "sample"

    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "chunk_*.txt")):
        os.remove(old)
    manifest_chunks = []
    entry_chunks = {}
    width = max(3, len(str(len(chunks))))
    for ci in keep:
        ch = chunks[ci]
        perm = order[ci]
        lab = {actors[a]: labels[i] for i, a in enumerate(perm)}
        first, last = ch[0][0], ch[-1][0]
        lines = [header_fmt % (first.isoformat(), last.isoformat(), _speakers_phrase(labels))]
        counts = {a: 0 for a in actors}
        ecounts = {a: 0 for a in actors}
        nre = 0
        for d, ms in ch:
            lines.append("## %s %s" % (d.isoformat(), WEEKDAYS[d.weekday()]))
            for m in ms:
                if m.get("entry"):
                    entry_chunks.setdefault(m["entry"], set()).add(ci)
                    if not m.get("cont"):
                        ecounts[m["actor"]] += 1
                elif not m.get("cont"):
                    counts[m["actor"]] += 1
                s = "%s %s: %s" % (m["hhmm"], lab[m["actor"]], m["text"])
                for rx, a in m["reacts"]:
                    s += " / [%s by %s]" % (rx, lab.get(a, "?"))
                    nre += 1
                lines.append(s)
        text = "\n".join(lines) + "\n"
        fn = "chunk_%0*d.txt" % (width, ci + 1)
        with open(os.path.join(out_dir, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        manifest_chunks.append({
            "file": fn, "first_day": first.isoformat(), "last_day": last.isoformat(),
            "first_utc": ch[0][1][0]["utc"], "last_utc": ch[-1][1][-1]["utc"],
            "messages": sum(counts.values()), "messages_by_actor": counts, "reactions": nre,
            "chars": len(text), "labels": {labels[i]: actors[a] for i, a in enumerate(perm)},
        })
        if has_entry:
            manifest_chunks[-1]["entries"] = sum(ecounts.values())
            manifest_chunks[-1]["entries_by_actor"] = ecounts
    manifest = {
        "format": "analysis-reader", "input": source_name or os.path.basename(path),
        "mode": "per-speaker" if (is_log or only_actor) else "synthesized",
        "actors": actors, "budget": budget, "day_offset_hours": day_offset, "seed": seed,
        "coverage": coverage, "chunks_total": len(chunks), "chunks": manifest_chunks,
        "messages": sum(c["messages"] for c in manifest_chunks),
        "reactions_total": n_react, "reactions_rendered": rendered[0],
        "reactions_unrendered": n_react - rendered[0],
    }
    if has_entry:
        manifest["entries"] = sum(c["entries"] for c in manifest_chunks)
        manifest["entries_split_across_chunks"] = sum(1 for v in entry_chunks.values() if len(v) > 1)
        manifest["entry_breaks"] = entry_breaks
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    return manifest


def _split(m, limit, size):
    """Split one over-long message into continuation lines that each fit a chunk."""
    if size(m) <= limit:
        return [m]
    over = size(dict(m, text=""))
    step = max(1, limit - over - 1)
    t = m["text"]
    if m.get("entry"):
        parts = _word_pieces(t, step)
    else:
        parts = [t[i:i + step] for i in range(0, len(t), step)]
    out = []
    for i, p in enumerate(parts):
        out.append(dict(m, text=p, reacts=m["reacts"] if i == len(parts) - 1 else [],
                        cont=(i > 0) or bool(m.get("cont") and m.get("entry"))))
    return out


def _word_pieces(t, step):
    """Cut an entry line into pieces of at most step characters at the last space of each piece
    (a hard cut only when a piece holds no space in its second half). The space at a cut is dropped."""
    out = []
    while len(t) > step:
        cut = t.rfind(" ", 0, step + 1)
        if cut < step // 2:
            out.append(t[:step])
            t = t[step:]
        else:
            out.append(t[:cut])
            t = t[cut + 1:]
    out.append(t)
    return out
