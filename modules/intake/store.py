"""The store: SQLite index + per-speaker logs.

Layout of a store directory:
    index.sqlite                                    the single index (all sources)
    sources/<source>/source.json                    summary: files, adapter, zone, speakers
    sources/<source>/speakers/<speaker>.jsonl       one speaker's own messages, nothing else
    sources/<source>/speakers/<speaker>.txt         plain-text rendering of the same log
                                                    (records of kind message, reaction, system, entry)
    synth/<name>/sequence.jsonl, report.json        synthesized sequences (synth.py)

EntryStore is the other store: the in-app journal's entries in the server's own database.
"""
import mclog
import json
import os
import re
import sqlite3
import unicodedata

from . import adapters
from .core import Clock, epoch_seconds, iso_utc, short_hash, slug, text_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages(
  id TEXT, seq INTEGER, source TEXT, conversation TEXT, identity TEXT, display TEXT,
  speaker TEXT, actor TEXT, kind TEXT, ts_utc TEXT, epoch REAL, local TEXT, tz TEXT,
  pos INTEGER, src_order INTEGER, native_id TEXT, reply_native TEXT, react_native TEXT,
  reply_to TEXT, react_to TEXT, reaction TEXT, text TEXT, attachments TEXT,
  edited INTEGER, unsent INTEGER, time_inferred INTEGER, thash TEXT, meta TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS m_order ON messages(source, src_order);
CREATE INDEX IF NOT EXISTS m_id ON messages(id);
CREATE INDEX IF NOT EXISTS m_native ON messages(source, conversation, native_id);
CREATE INDEX IF NOT EXISTS m_seq ON messages(seq);
CREATE INDEX IF NOT EXISTS m_log ON messages(source, identity, pos);
CREATE INDEX IF NOT EXISTS m_conv ON messages(conversation, seq);
CREATE INDEX IF NOT EXISTS m_thash ON messages(thash);
CREATE TABLE IF NOT EXISTS sources(source TEXT PRIMARY KEY, info TEXT);
CREATE TABLE IF NOT EXISTS conversations(conv_id TEXT PRIMARY KEY, source TEXT, label TEXT);
CREATE TABLE IF NOT EXISTS speakers(source TEXT, identity TEXT, speaker TEXT, display TEXT,
  messages INTEGER, log TEXT, PRIMARY KEY(source, identity));
CREATE TABLE IF NOT EXISTS flags(flag_id INTEGER PRIMARY KEY, name TEXT, note TEXT, source TEXT,
  speaker TEXT, start_id TEXT, end_id TEXT, start_utc TEXT, end_utc TEXT);
CREATE TABLE IF NOT EXISTS flag_members(flag_id INTEGER, message_id TEXT);
CREATE INDEX IF NOT EXISTS fm_flag ON flag_members(flag_id);
CREATE TABLE IF NOT EXISTS actor_map(source TEXT, identity TEXT, actor TEXT, PRIMARY KEY(source, identity));
CREATE TABLE IF NOT EXISTS kv(key TEXT PRIMARY KEY, value TEXT);
"""

COLS = ("id", "source", "conversation", "identity", "display", "kind", "ts_utc", "epoch", "local", "tz",
        "src_order", "native_id", "reply_native", "react_native", "reaction", "text", "attachments",
        "edited", "unsent", "time_inferred", "thash", "meta")



class Store:
    def __init__(self, path):
        self.dir = path
        os.makedirs(path, exist_ok=True)
        self.db = sqlite3.connect(os.path.join(path, "index.sqlite"))
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.commit()
        self.db.close()

    def kv_get(self, key, default=None):
        r = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(r[0]) if r else default

    def kv_set(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO kv VALUES(?,?)", (key, json.dumps(value, sort_keys=True)))

    def source_dir(self, source):
        return os.path.join(self.dir, "sources", source)

    def sources(self):
        return [r[0] for r in self.db.execute("SELECT source FROM sources ORDER BY source")]

    def message(self, mid):
        return self.db.execute("SELECT * FROM messages WHERE id=?", (mid,)).fetchone()


# ------------------------------------------------------------------ ingest
@mclog.traced("intake.parse", arg=1)
def ingest(store, paths, source=None, adapter="auto", tz="UTC", opts=None, progress=None):
    db = store.db
    if not source:
        first = os.path.abspath(paths[0]).rstrip(os.sep)
        source = slug(os.path.splitext(os.path.basename(first))[0])
    source = slug(source)
    clock = Clock(tz)
    db.execute("DELETE FROM messages WHERE source=?", (source,))
    db.execute("DELETE FROM conversations WHERE source=?", (source,))
    db.execute("DELETE FROM speakers WHERE source=?", (source,))
    files, used = [], []
    order = 0
    batch = []
    convs = {}
    ins = "INSERT INTO messages(%s) VALUES(%s)" % (",".join(COLS), ",".join("?" * len(COLS)))
    for path, from_dir, root in adapters.iter_files_rooted(paths):
        name = adapter if adapter and adapter != "auto" else adapters.detect(path, opts, from_dir)
        if name is None:
            if from_dir:
                continue
            raise SystemExit("%s: format not recognized; pass --adapter (one of %s)"
                             % (path, ", ".join(sorted(adapters.ADAPTERS))))
        files.append({"path": path, "adapter": name})
        if name not in used:
            used.append(name)
        if opts is not None and name in adapters.ENTRY_ADAPTERS:
            opts.input_root = root      # journal adapters name the journal after the input directory
        for rec in adapters.ADAPTERS[name](path, clock, opts):
            order += 1
            ck = (rec["conversation"])
            cid = convs.get(ck)
            if cid is None:
                cid = convs[ck] = "c_" + short_hash(source, ck, n=10)
            u = iso_utc(rec["utc"])
            mid = "m_" + short_hash(source, cid, u, rec["identity"], rec["kind"], rec["text"],
                                   rec["reaction"], rec["react_native"])
            batch.append((mid, source, cid, rec["identity"], rec["display"], rec["kind"], u,
                          epoch_seconds(rec["utc"]), rec["local"], rec["tz"], order, rec["native_id"],
                          rec["reply_native"], rec["react_native"], rec["reaction"], rec["text"],
                          json.dumps(rec["attachments"], ensure_ascii=False),
                          int(rec["edited"]), int(rec["unsent"]), int(rec["time_inferred"]),
                          text_hash(rec["text"], rec["attachments"]) if rec["kind"] in ("message", "entry") else None,
                          json.dumps(rec["meta"], ensure_ascii=False, sort_keys=True)))
            if len(batch) >= 5000:
                db.executemany(ins, batch)
                batch.clear()
                if progress:
                    progress(order)
    if batch:
        db.executemany(ins, batch)
    db.executemany("INSERT OR REPLACE INTO conversations VALUES(?,?,?)",
                   sorted((cid, source, label) for label, cid in convs.items()))
    _finalize(store, source)
    info = {"source": source, "adapters": used, "files": files, "tz": clock.zone_name, "records": order}
    if getattr(opts, "journal_skipped", None):
        info["skipped"] = dict(sorted(opts.journal_skipped.items()))   # entries left out, by reason
        opts.journal_skipped = {}
    db.execute("INSERT OR REPLACE INTO sources VALUES(?,?)", (source, json.dumps(info, sort_keys=True)))
    from .actors import apply_stored
    apply_stored(store)
    db.commit()
    write_logs(store, source)
    db.commit()
    return info


def _finalize(store, source):
    db = store.db
    # identical content at the same instant: disambiguate ids in file order
    dups = db.execute("SELECT id FROM messages WHERE source=? GROUP BY id HAVING count(*)>1 ORDER BY id",
                      (source,)).fetchall()
    for (mid,) in dups:
        rows = db.execute("SELECT rowid FROM messages WHERE source=? AND id=? ORDER BY src_order",
                          (source, mid)).fetchall()
        db.executemany("UPDATE messages SET id=? WHERE rowid=?",
                       [("%s-%d" % (mid, k), r[0]) for k, r in enumerate(rows[1:], 2)])
    for col, nat in (("reply_to", "reply_native"), ("react_to", "react_native")):
        db.execute("""UPDATE messages SET %s = t.id FROM messages AS t
                      WHERE messages.source=? AND messages.%s IS NOT NULL AND t.source=messages.source
                      AND t.conversation=messages.conversation AND t.native_id=messages.%s
                      AND t.kind != 'reaction'""" % (col, nat, nat), (source,))
    db.execute("""UPDATE messages SET pos = r.rn FROM
                  (SELECT rowid AS rid, ROW_NUMBER() OVER (PARTITION BY identity ORDER BY epoch, src_order) AS rn
                   FROM messages WHERE source=?) AS r WHERE messages.rowid = r.rid""", (source,))
    db.execute("""UPDATE messages SET seq = r.rn FROM
                  (SELECT rowid AS rid, ROW_NUMBER() OVER (ORDER BY epoch, source, src_order) AS rn
                   FROM messages) AS r WHERE messages.rowid = r.rid""")
    # speakers: one log per identity of this source
    rows = db.execute("""SELECT identity, count(*) AS n FROM messages WHERE source=?
                         GROUP BY identity ORDER BY identity""", (source,)).fetchall()
    taken = set()
    out = []
    for r in rows:
        ident = r["identity"]
        disp = db.execute("""SELECT display, count(*) c FROM messages WHERE source=? AND identity=?
                             AND display IS NOT NULL GROUP BY display ORDER BY c DESC, display LIMIT 1""",
                          (source, ident)).fetchone()
        disp = disp[0] if disp else None
        if ident.startswith("_"):
            base = "_" + slug(ident)
        elif disp and disp != ident:
            base = slug(disp) + "__" + slug(ident)
        else:
            base = slug(ident)
        sp, k = base, 2
        while sp.lower() in taken:
            sp, k = "%s_%d" % (base, k), k + 1
        taken.add(sp.lower())
        out.append((source, ident, sp, disp, r["n"], "sources/%s/speakers/%s.jsonl" % (source, sp)))
    db.executemany("INSERT OR REPLACE INTO speakers VALUES(?,?,?,?,?,?)", out)
    db.executemany("UPDATE messages SET speaker=? WHERE source=? AND identity=?",
                   [(o[2], o[0], o[1]) for o in out])


def log_record(r):
    return {
        "id": r["id"], "pos": r["pos"], "conversation": r["conversation"], "kind": r["kind"],
        "ts_utc": r["ts_utc"], "local": r["local"], "tz": r["tz"], "text": r["text"],
        "attachments": json.loads(r["attachments"]), "edited": bool(r["edited"]),
        "unsent": bool(r["unsent"]), "reply_to": r["reply_to"], "react_to": r["react_to"],
        "reaction": r["reaction"], "time_inferred": bool(r["time_inferred"]),
        "meta": json.loads(r["meta"]),
    }


def render_log_line(rec):
    head = "%s %s [%s]" % (rec["local"], rec["id"], rec["conversation"])
    if rec["kind"] == "reaction":
        return "%s (reaction %s -> %s)" % (head, rec["reaction"], rec["react_to"] or "?")
    if rec["kind"] == "entry":
        title = (rec.get("meta") or {}).get("title")
        head += " (entry%s)" % (": " + title if title else "")
    body = rec["text"].replace("\n", "\n\t")
    extra = "".join(" [attachment: %s]" % a for a in rec["attachments"])
    if rec["reply_to"]:
        extra += " (reply to %s)" % rec["reply_to"]
    if rec["edited"]:
        extra += " (edited)"
    if rec["unsent"]:
        extra += " (unsent)"
    if rec["kind"] == "system":
        head += " (system)"
    return ("%s %s%s" % (head, body, extra)) if body else head + extra


def write_logs(store, source):
    db = store.db
    d = os.path.join(store.source_dir(source), "speakers")
    os.makedirs(d, exist_ok=True)
    for fn in os.listdir(d):
        os.remove(os.path.join(d, fn))
    speakers = db.execute("SELECT * FROM speakers WHERE source=? ORDER BY speaker", (source,)).fetchall()
    summary = []
    for sp in speakers:
        base = os.path.join(d, sp["speaker"])
        first = last = None
        with open(base + ".jsonl", "w", encoding="utf-8", newline="\n") as fj, \
                open(base + ".txt", "w", encoding="utf-8", newline="\n") as ft:
            for r in db.execute("SELECT * FROM messages WHERE source=? AND identity=? ORDER BY pos",
                                (source, sp["identity"])):
                rec = log_record(r)
                fj.write(json.dumps(rec, ensure_ascii=False) + "\n")
                ft.write(render_log_line(rec) + "\n")
                first = first or rec["ts_utc"]
                last = rec["ts_utc"]
        summary.append({"speaker": sp["speaker"], "identity": sp["identity"], "display": sp["display"],
                        "records": sp["messages"], "first_utc": first, "last_utc": last,
                        "log": "speakers/%s.jsonl" % sp["speaker"], "text": "speakers/%s.txt" % sp["speaker"]})
    info = json.loads(db.execute("SELECT info FROM sources WHERE source=?", (source,)).fetchone()[0])
    info["speakers"] = summary
    info["conversations"] = [dict(r) for r in db.execute(
        "SELECT conv_id, label FROM conversations WHERE source=? ORDER BY conv_id", (source,))]
    with open(os.path.join(store.source_dir(source), "source.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


# ------------------------------------------------------------------ the in-app journal
ENTRY_COLS = ("kind", "ref", "exercise_id", "title", "text", "ts_utc", "local", "tz", "time_inferred", "source", "meta")
# must read as the index of server/examrunner/migrations/0010_journal.sql does, or PostgreSQL does not use it
PG_VECTOR = "array_to_tsvector(string_to_array(e.words, ' '))"
# shortcut: the distinct words of an entry are indexed up to this many bytes (a tsvector holds 1 MB), and a word up
# to 255 characters; raise the first only as far as that
MAX_WORDS, MAX_WORD = 500_000, 255


def search_words(s):
    """The words of `s` as both databases index and search them: letters, marks and numbers, without case or Latin
    accents. Neither database's own tokeniser gets to decide: they disagree on addresses, dates, paths and Hindi."""
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not "\u0300" <= c <= "\u036f").casefold()
    breaks = {ord(c): " " for c in set(s)
              if unicodedata.category(c)[0] not in "LNM" and unicodedata.category(c) != "Co"}
    return [w[:MAX_WORD] for w in s.translate(breaks).split()]


def index_words(title, text):
    """The `words` column: each word of the title and the text once."""
    out, size = [], 0
    for w in dict.fromkeys(search_words((title or "") + " " + text)):
        size += len(w.encode("utf-8")) + 1
        if size > MAX_WORDS:
            break
        out.append(w)
    return " ".join(out)


class EntryStore:
    """Journal entries in the server's database. `db` is the server's DB (examrunner/db.py): the storage adapter's
    connection with q / one / x and a lock, SQLite or PostgreSQL. Every read and write names the account."""

    def __init__(self, db):
        self.db = db

    def put(self, account_id, row, created_at):
        """Store one entry (ENTRY_COLS) -> (the stored entry, whether it was added). A row whose (kind, ref) the
        account already holds adds nothing; an explanation replaces that entry's text instead."""
        cols = ENTRY_COLS + ("words",)
        row = dict(row, words=index_words(row["title"], row["text"]))
        values = [row[c] for c in cols]
        with self.db.lock, self.db.conn.transaction():
            run = self.db.conn.execute
            # the insert comes first: another process storing the same ref makes it add nothing, not fail
            cur = run("INSERT INTO journal_entry(account_id, created_at, %s) VALUES (%s) "
                      "ON CONFLICT (account_id, kind, ref) DO NOTHING"
                      % (", ".join(cols), ", ".join("?" * (len(cols) + 2))), [account_id, created_at] + values)
            added = cur.rowcount == 1
            if added:
                new = run("SELECT * FROM journal_entry WHERE id = ?", (cur.lastrowid,)).fetchone()
            else:
                key = (account_id, row["kind"], row["ref"])
                where = " WHERE account_id = ? AND kind = ? AND ref = ?"
                if row["kind"] == "explanation":
                    run("UPDATE journal_entry SET %s%s" % (", ".join(c + " = ?" for c in cols), where),
                        values + list(key))
                new = run("SELECT * FROM journal_entry" + where, key).fetchone()
            return dict(new), added

    def entries(self, account_id, limit=None, offset=0):
        """Newest first."""
        sql, args = "SELECT * FROM journal_entry WHERE account_id = ? ORDER BY ts_utc DESC, id DESC", [account_id]
        if limit is not None:
            sql, args = sql + " LIMIT ? OFFSET ?", args + [limit, offset]
        return [dict(r) for r in self.db.q(sql, args)]

    def search(self, account_id, query, limit, offset=0):
        """Entries holding every word of `query` (each as the start of a word), newest first."""
        words = search_words(query)
        if not words:
            return []
        if self.db.dialect == "postgres":
            sql = "SELECT e.* FROM journal_entry e WHERE e.account_id = ? AND %s @@ ?::tsquery" % PG_VECTOR
            match = " & ".join("'%s':*" % w for w in words)
        else:
            sql = ("SELECT e.* FROM journal_fts f JOIN journal_entry e ON e.id = f.rowid "
                   "WHERE e.account_id = ? AND journal_fts MATCH ?")
            match = " ".join('"%s"*' % w for w in words)
        sql += " ORDER BY e.ts_utc DESC, e.id DESC LIMIT ? OFFSET ?"
        return [dict(r) for r in self.db.q(sql, (account_id, match, limit, offset))]

    def delete(self, account_id, entry_id):
        return self.db.x("DELETE FROM journal_entry WHERE id = ? AND account_id = ?", (entry_id, account_id)).rowcount > 0
