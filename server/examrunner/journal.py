"""The in-app journal and the journal import (docs/modules/server.md, Journal; docs/research/product/architecture.md 5).

Entries live in the runner's database (intake.store.EntryStore). Another part of the server writes one with
add_entry. The routes are listed by routes(app). The profile holds counts of the entries, never their text."""
import base64
import datetime as dt
import functools
import hashlib
import io
import json
import os
import secrets
import tempfile
import types
import zipfile

from intake import adapters
from intake.adapters import entries as E
from intake.core import Clock, epoch_seconds, iso_utc
from intake.readings import entry_of, journal_counts
from intake.store import EntryStore

from .runner import now_iso

# the kinds that are the writer's journal (the profile's counts); explanations and reflections answer a prompt
COUNTED = ("written", "import")
PROFILE_KEYS = ("journal.entries_count", "journal.words", "journal.span_days")
PAGE = 50
IMPORT_PATH = "/api/me/journal/import"
MAX_IMPORT = 32 * 1024 * 1024       # the import's request body; every other route keeps app.MAX_BODY
MAX_UNZIPPED = 256 * 1024 * 1024    # what one ZIP may unpack to
MARKDOWN_OR_PLAIN = adapters.MD_EXT | {".txt", ".text", ""}


def zone_of(account):
    """The account's time zone: the account row's `tz` when the row has one, else UTC."""
    return (account["tz"] if "tz" in account.keys() else None) or "UTC"


def _clock(db, account_id):
    return Clock(zone_of(db.one("SELECT * FROM account WHERE id = ?", (account_id,))))


def _clean(s):
    """Text both databases can hold: no NUL, no lone surrogate."""
    return str(s).replace("\x00", "").encode("utf-8", "replace").decode("utf-8")


def add_entry(db, account_id, text, kind="written", ref=None, exercise_id=None, *, title=None, at=None,
              record=None, source="app"):
    """Store a journal entry of the account and return it as a dict.

    kind: written / import / explanation / reflection. ref: an optional outside id; a second call with the same
    account, kind and ref adds nothing and returns the stored entry, except for an explanation, whose text is
    replaced. at: when it was written (ISO-8601; now when missing). record: an intake adapter's record, which
    gives its own time and meta. The returned dict's "added" is False when the ref was already there."""
    if record is None:
        clock = _clock(db, account_id)
        date = E.parse_any_date(at) if at else None
        date = date or (dt.datetime.now(dt.timezone.utc).replace(microsecond=0), False)
        if date[0].tzinfo is not None:    # an instant: shown in the account's zone, not the sender's offset
            (utc, local, tz), meta, inferred = clock.epoch(date[0].timestamp()), {}, False
        else:
            utc, local, tz, meta, inferred = E.when(clock, date[0], date[1], "journal")
    else:
        utc, local, tz = record["utc"], record["local"], record["tz"]
        meta, inferred = record["meta"], record["time_inferred"]
        title = title or meta.get("title")
    row = {"kind": kind, "ref": ref, "exercise_id": exercise_id, "title": _clean(title) if title else None,
           "text": _clean(text), "ts_utc": iso_utc(utc), "local": local, "tz": tz, "time_inferred": int(inferred),
           "source": source, "meta": _clean(json.dumps(meta, ensure_ascii=False, sort_keys=True)) if meta else None}
    stored, added = EntryStore(db).put(account_id, row, now_iso())
    return dict(_public(stored), added=added)


def _public(row):
    out = {k: v for k, v in row.items() if k != "account_id"}
    out["meta"] = json.loads(out["meta"]) if out["meta"] else {}
    out["time_inferred"] = bool(out["time_inferred"])
    return out


def search(db, account_id, query, limit=PAGE, offset=0):
    return [_public(r) for r in EntryStore(db).search(account_id, query, limit, offset)]


def export(db, account_id):
    """The export's `journal`: every entry, oldest first; no key at all when there are none."""
    rows = EntryStore(db).entries(account_id)
    return {"journal": [_public(r) for r in reversed(rows)]} if rows else {}


# ---- the profile's journal keys ------------------------------------------------------------------
def _counts(db, account_id):
    rows = [r for r in reversed(EntryStore(db).entries(account_id)) if r["kind"] in COUNTED]
    es = [entry_of(dict(r, epoch=epoch_seconds(dt.datetime.fromisoformat(r["ts_utc"].replace("Z", "+00:00"))),
                        conversation=r["source"])) for r in rows]
    counts = journal_counts(es)
    return {k: counts.get(k, 0) for k in PROFILE_KEYS}


def _write_counts(app, account):
    """Append the counts to the profile after entries were added or removed.
    shortcut: reads every entry each time; keep running totals if a journal reaches many thousands."""
    at, tag = now_iso(), secrets.token_hex(3)
    subject = account["subject_uid"]
    app.store.append_keys(subject, "journal", [
        (k, v, {"observation_id": "%s-%s-%s" % (k.replace(".", "-"), at, tag), "observed_at": at,
                "rater": "self", "source": "in_app", "instrument": "journal"})
        for k, v in _counts(app.db, account["id"]).items()])
    app.store.refresh_readings(subject)


# ---- import ---------------------------------------------------------------------------------------
def _ref(title, text, ts):
    """An imported entry's ref: the same entry imported twice is stored once."""
    return "i:" + hashlib.sha256(json.dumps([ts, title, text]).encode("utf-8", "replace")).hexdigest()


def _unzip(data, into, skipped):
    """The ZIP's files the adapters can read, unpacked under `into`."""
    size = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n, info in enumerate(z.infolist()):
            base = info.filename.rsplit("/", 1)[-1]
            if info.is_dir() or base.startswith(".") or os.path.splitext(base)[1].lower() not in adapters.DATA_EXT:
                continue
            size += info.file_size
            if size > MAX_UNZIPPED:
                skipped.append({"file": base, "why": "the ZIP unpacks to more than %d MB" % (MAX_UNZIPPED >> 20)})
                return
            os.makedirs(os.path.join(into, str(n)))    # the member's own folder: no path of the ZIP's is used
            path = os.path.join(into, str(n), base)
            with open(path, "wb") as f:
                f.write(z.read(info))
            stamp = dt.datetime(*info.date_time, tzinfo=dt.timezone.utc).timestamp()
            os.utime(path, (stamp, stamp))


def _read_file(path, in_zip, clock, skipped):
    """One uploaded file -> (adapter name, [records])."""
    name = os.path.basename(path)
    ext = os.path.splitext(name)[1].lower()
    opts = types.SimpleNamespace(conversation="journal", input_root=os.path.dirname(path))
    try:
        # inside a ZIP only Markdown is taken without a date: a Takeout holds lists and pages that are not entries
        adapter = adapters.detect(path, opts, from_dir=in_zip and ext not in adapters.MD_EXT)
        if adapter is None and not in_zip and ext in MARKDOWN_OR_PLAIN:
            adapter = "journal"
        if adapter not in adapters.ENTRY_ADAPTERS:
            skipped.append({"file": name, "why": "not a journal format"})
            return None, []
        return adapter, list(adapters.ADAPTERS[adapter](path, clock, opts))
    except Exception as e:      # one unreadable file does not stop the rest
        skipped.append({"file": name, "why": "could not be read (%s)" % type(e).__name__})
        return None, []


def import_files(db, account_id, files):
    """files: [{"name", "data" (base64), "modified" (ms, optional)}] -> {"added", "already", "skipped"}."""
    clock, out = _clock(db, account_id), {"added": 0, "already": 0, "skipped": []}
    for f in files:
        name = os.path.basename(str(f.get("name") or "").replace("\\", "/"))[-200:] if isinstance(f, dict) else ""
        try:
            data = base64.b64decode(f.get("data"), validate=True) if name else None
        except (ValueError, TypeError):
            data = None
        if data is None:
            out["skipped"].append({"file": name, "why": "no name or no base64 data"})
            continue
        with tempfile.TemporaryDirectory() as d:
            paths, in_zip = [], name.lower().endswith(".zip")
            try:
                if in_zip:
                    _unzip(data, d, out["skipped"])
                    paths = sorted(os.path.join(root, fn) for root, _, fns in os.walk(d) for fn in fns)
                else:
                    paths = [os.path.join(d, name)]
                    with open(paths[0], "wb") as fh:
                        fh.write(data)
                    if isinstance(f.get("modified"), (int, float)):
                        os.utime(paths[0], (f["modified"] / 1000, f["modified"] / 1000))
            except (zipfile.BadZipFile, OSError, ValueError, RuntimeError, NotImplementedError) as e:
                out["skipped"].append({"file": name, "why": "could not be opened (%s)" % type(e).__name__})
                continue
            for path in paths:
                adapter, records = _read_file(path, in_zip, clock, out["skipped"])
                for r in records:
                    title = r["meta"].get("title")
                    if not r["text"] and not title:
                        continue
                    # a date that is only the file's own time is not part of what the entry is
                    ts = None if r["meta"].get("date_from") == "mtime" else iso_utc(r["utc"])
                    e = add_entry(db, account_id, r["text"], "import", _ref(title, r["text"], ts), record=r,
                                  source=adapter)
                    out["added" if e["added"] else "already"] += 1
    return out


def import_notes(db, account_id, notes):
    """The JSON body of an Apple Shortcut: [{"text", "title", "date"}] -> {"added", "already", "skipped"}."""
    out = {"added": 0, "already": 0, "skipped": []}
    for n, note in enumerate(notes, 1):
        note = note if isinstance(note, dict) else {}
        text, title = str(note.get("text") or "").strip(), str(note.get("title") or "").strip() or None
        if not text and not title:
            out["skipped"].append({"file": "note %d" % n, "why": "no text"})
            continue
        date = str(note.get("date") or "").strip() or None
        e = add_entry(db, account_id, text, "import", _ref(title, text, date), title=title, at=date, source="shortcut")
        out["added" if e["added"] else "already"] += 1
    return out


# ---- routes: (app, request) -> (status, body) -----------------------------------------------------
def _int(req, name, default, error):
    try:
        return max(0, int(req.query.get(name, default)))
    except (ValueError, TypeError):
        raise error(400, "%s: a number" % name)


def get_journal(app, req):
    """GET /api/me/journal[?q=words][&offset=n]"""
    from .app import HTTPError
    offset = _int(req, "offset", 0, HTTPError)
    q = (req.query.get("q") or "").strip()
    if q:
        rows = search(app.db, req.account["id"], q, PAGE + 1, offset)
    else:
        rows = [_public(r) for r in EntryStore(app.db).entries(req.account["id"], PAGE + 1, offset)]
    return 200, {"entries": rows[:PAGE], "more": len(rows) > PAGE}


def post_journal(app, req):
    """POST /api/me/journal {text, title?, at?, op_id?}: op_id makes a repeated send harmless."""
    from .app import HTTPError
    text = str(req.body.get("text") or "").strip()
    if not text:
        raise HTTPError(400, "text is required")
    title = str(req.body.get("title") or "").strip() or None
    op = str(req.body.get("op_id") or "")[:100] or None
    e = add_entry(app.db, req.account["id"], text, ref=op, title=title, at=str(req.body.get("at") or "") or None)
    _write_counts(app, req.account)    # on a repeat too: the first try may have stopped before this
    return (201 if e.pop("added") else 200), e


def delete_journal(app, req):
    """DELETE /api/me/journal?id=n"""
    from .app import HTTPError
    if not EntryStore(app.db).delete(req.account["id"], _int(req, "id", None, HTTPError)):
        raise HTTPError(404, "no such entry")
    _write_counts(app, req.account)
    return 200, {"ok": True}


def post_import(app, req):
    """POST /api/me/journal/import, with the sign-in or an import token: {files: [...]}, {entries: [...]} or one
    note {text, title?, date?}. The one route an import token opens, and the one place an account is read
    other than through authenticate()."""
    from .app import HTTPError, _hash
    auth = req.headers.get("Authorization") or ""
    account = app.db.one("SELECT a.* FROM journal_token t JOIN account a ON a.id = t.account_id "
                         "WHERE t.token_hash = ? AND t.revoked_at IS NULL", (_hash(auth[7:].strip()),)) \
        if auth.startswith("Bearer ") else None
    req.account = account or app.authenticate(req.headers)
    files, notes = req.body.get("files"), req.body.get("entries")
    if notes is None and "text" in req.body:
        notes = [req.body]
    if not isinstance(files if notes is None else notes, list):
        raise HTTPError(400, "give files, entries or text")
    out = (import_files(app.db, req.account["id"], files) if notes is None
           else import_notes(app.db, req.account["id"], notes))
    if out["added"] or out["already"]:
        _write_counts(app, req.account)
    return 200, out


def get_tokens(app, req):
    rows = app.db.q("SELECT id, label, created_at, revoked_at FROM journal_token WHERE account_id = ? ORDER BY id",
                    (req.account["id"],))
    return 200, {"tokens": [dict(r) for r in rows]}


def post_token(app, req):
    """POST /api/me/journal/tokens {label?}: the token is in this answer only; its hash is stored."""
    from .app import _hash
    token = secrets.token_urlsafe(32)
    label = _clean(req.body.get("label") or "")[:100] or None
    app.db.x("INSERT INTO journal_token(account_id, token_hash, label, created_at) VALUES (?,?,?,?)",
             (req.account["id"], _hash(token), label, now_iso()))
    return 201, {"token": token}


def delete_token(app, req):
    """DELETE /api/me/journal/tokens?id=n: revoke."""
    from .app import HTTPError
    cur = app.db.x("UPDATE journal_token SET revoked_at = ? WHERE id = ? AND account_id = ? AND revoked_at IS NULL",
                   (now_iso(), _int(req, "id", None, HTTPError), req.account["id"]))
    if not cur.rowcount:
        raise HTTPError(404, "no such token")
    return 200, {"ok": True}


def routes(app):
    """The journal's rows of App.routes."""
    return [(method, path, functools.partial(fn, app), auth) for method, path, fn, auth in (
        ("GET", r"/api/me/journal", get_journal, True),
        ("POST", r"/api/me/journal", post_journal, True),
        ("DELETE", r"/api/me/journal", delete_journal, True),
        ("POST", IMPORT_PATH, post_import, False),
        ("GET", r"/api/me/journal/tokens", get_tokens, True),
        ("POST", r"/api/me/journal/tokens", post_token, True),
        ("DELETE", r"/api/me/journal/tokens", delete_token, True),
    )]
