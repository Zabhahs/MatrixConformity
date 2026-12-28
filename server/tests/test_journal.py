"""The journal (examrunner/journal.py): the routes, the three import paths, what an import token opens, add_entry,
search, the export, deletion with the account, and that no account sees another's entries.
Run from server/: python3 -m unittest tests.test_journal -v"""
import base64
import io
import json
import os
import re
import shutil
import subprocess
import threading
import unittest
import zipfile
import zlib
from unittest import mock

from tests import helpers as H
from tests import test_passage as TP
from examrunner import journal
from examrunner.app import App, serve
from examrunner.db import DB
from intake.store import EntryStore
from uprofile import bundle

FIX = os.path.join(H.REPO, "modules", "intake", "tests", "fixtures")
IMPORT = "/api/me/journal/import"


def b64(data):
    return base64.b64encode(data).decode()


def takeout_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        keep = os.path.join(FIX, "takeout", "Takeout", "Keep")
        for fn in sorted(os.listdir(keep)):
            z.write(os.path.join(keep, fn), "Takeout/Keep/" + fn)
        z.writestr("../../escape.md", "---\ndate: 2023-11-07\n---\nstays inside")
    return buf.getvalue()


def bad_zip():
    """A ZIP of two good notes with, between them, one member broken in each way."""
    def md(name):
        return "---\ndate: 2023-11-07\n---\n" + name

    def method(name, compress=zipfile.ZIP_STORED, when=None):
        info = zipfile.ZipInfo(name, (2023, 11, 7, 0, 0, 0))
        info.compress_type = compress
        return info

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(method("first.md"), md("first"))
        zero = method("zero-date.md")
        zero.date_time = (1980, 0, 0, 0, 0, 0)
        z.writestr(zero, md("zero date"))
        z.writestr(method("checksum.md"), md("CHECKSUM"))
        z.writestr(method("locked.md"), md("locked"))
        z.writestr(method("n" * 300 + ".md"), md("long name"))
        z.writestr(method("deflate.md", zipfile.ZIP_DEFLATED), md("deflate " * 50))
        z.writestr(method("last.md"), md("last"))
        offsets = {i.filename: i.header_offset for i in z.infolist()}
    data = bytearray(buf.getvalue().replace(b"CHECKSUM", b"CHECKSUm"))
    at = data.rindex(b"locked.md") - 46     # its central directory record: set the encrypted bit
    data[at + 8] |= 1
    at = offsets["deflate.md"] + 30 + len("deflate.md")
    data[at:at + 4] = b"\xff\xff\xff\xff"
    return bytes(data)


class Journal(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.token = self.sign_in("writer")

    def call(self, method, path, body=None, token=None, **query):
        tok = self.token if token is None else token
        return self.app.dispatch(method, path, {k: str(v) for k, v in query.items()},
                                 {"Authorization": "Bearer " + tok} if tok else {},
                                 json.dumps(body).encode() if body is not None else b"", "application/json")

    def ok(self, method, path, body=None, expect=200, **kw):
        st, out = self.call(method, path, body, **kw)
        self.assertEqual(st, expect, out)
        return out

    def sign_in(self, subject):
        return self.ok("POST", "/api/auth/dev", {"subject": subject}, token="")["token"]

    def aid(self, token=None):
        return self.app.authenticate({"Authorization": "Bearer " + (token or self.token)})["id"]

    def texts(self, **kw):
        return [e["text"] for e in self.ok("GET", "/api/me/journal", **kw)["entries"]]

    def values(self):
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        return self.app.store.values(subject)

    def test_write_list_delete_and_the_profile_counts(self):
        one = self.ok("POST", "/api/me/journal", {"text": "The sea was loud.", "at": "2026-03-01T22:00:00Z",
                                                  "op_id": "a"}, expect=201)
        self.assertEqual((one["kind"], one["ref"], one["tz"], one["local"]),
                         ("written", "a", "UTC", "2026-03-01T22:00:00+00:00"))
        again = self.ok("POST", "/api/me/journal", {"text": "The sea was loud.", "op_id": "a"})
        self.assertEqual(again["id"], one["id"])                                    # a replay from the outbox
        self.ok("POST", "/api/me/journal", {"text": "Quiet.", "title": "Later", "at": "2026-03-03T22:00:00Z"},
                expect=201)
        self.assertEqual(self.texts(), ["Quiet.", "The sea was loud."])
        v = self.values()
        self.assertEqual((v["journal.entries_count"], v["journal.words"], v["journal.span_days"]), (2, 5, 2.0))
        self.assertNotIn("sea", json.dumps(self.ok("GET", "/api/me/profile")))
        self.ok("DELETE", "/api/me/journal", id=one["id"])
        self.ok("DELETE", "/api/me/journal", expect=404, id=one["id"])
        self.assertEqual(self.texts(), ["Quiet."])
        self.assertEqual(self.values()["journal.entries_count"], 1)
        self.ok("POST", "/api/me/journal", {"text": "  "}, expect=400)

    def test_the_account_zone(self):
        self.assertEqual(journal.zone_of({"tz": "Asia/Tokyo"}), "Asia/Tokyo")
        with mock.patch.object(journal, "zone_of", lambda account: "Asia/Tokyo"):
            e = journal.add_entry(self.app.db, self.aid(), "morning", at="2026-03-01T22:00:00Z")
        self.assertEqual((e["local"], e["tz"]), ("2026-03-02T07:00:00+09:00", "Asia/Tokyo"))

    def test_add_entry_replaces_an_explanation_of_the_same_prompt(self):
        aid = self.aid()
        a = journal.add_entry(self.app.db, aid, "first words", kind="explanation", ref="D-QCAE-RAADS-3")
        b = journal.add_entry(self.app.db, aid, "second words", kind="explanation", ref="D-QCAE-RAADS-3")
        self.assertEqual((a["id"], b["text"], b["created_at"]), (b["id"], "second words", a["created_at"]))
        self.assertEqual(self.texts(), ["second words"])
        self.assertEqual(self.texts(q="second"), ["second words"])
        self.assertEqual(self.texts(q="first"), [])                                 # the index follows
        r = journal.add_entry(self.app.db, aid, "one", kind="reflection", exercise_id="ex-1")
        self.assertEqual((r["kind"], r["exercise_id"], r["ref"]), ("reflection", "ex-1", None))
        journal.add_entry(self.app.db, aid, "two", kind="reflection")               # no ref: never merged
        self.assertEqual(len(self.texts()), 3)

    def test_search(self):
        for text in ("I walked by the river", "Rivers of paperwork", "nothing here"):
            self.ok("POST", "/api/me/journal", {"text": text}, expect=201)
        self.ok("POST", "/api/me/journal", {"text": "body", "title": "Gardening"}, expect=201)
        self.assertEqual(sorted(self.texts(q="river")), ["I walked by the river", "Rivers of paperwork"])
        self.assertEqual(self.texts(q="walked river"), ["I walked by the river"])
        self.assertEqual(self.texts(q="garden"), ["body"])
        self.assertEqual(self.texts(q='"* OR ('), [])                               # not query syntax

    def test_import_files_and_a_takeout_zip(self):
        with open(os.path.join(FIX, "notes.enex"), "rb") as f:
            enex = f.read()
        files = [{"name": "notes.enex", "data": b64(enex), "modified": 1700000000000},
                 {"name": "Takeout.zip", "data": b64(takeout_zip())},
                 {"name": "plain.txt", "data": b64(b"a thought with no date"), "modified": 1700000000000},
                 {"name": "photo.png", "data": b64(b"\x89PNG")}, {"name": "bad.zip", "data": b64(b"not a zip")}]
        out = self.ok("POST", IMPORT, {"files": files})
        self.assertEqual((out["added"], out["already"]), (6, 0), out)   # 2 Evernote, 2 Keep, escape.md, plain.txt
        self.assertEqual(sorted(s["file"] for s in out["skipped"]), ["Labels.txt", "bad.zip", "binned.json", "photo.png", "walk.html"])
        texts = self.texts()
        self.assertIn("Stayed in.\n\nRead & slept.", texts)
        self.assertIn("Walked to the river.\n\nIt was still.", texts)
        self.assertIn("stays inside", texts)
        self.assertNotIn("thrown away", texts)
        self.assertEqual(self.values()["journal.entries_count"], 6)
        again = self.ok("POST", IMPORT, {"files": files})
        self.assertEqual((again["added"], again["already"]), (0, 6), again)

    def test_an_import_token_opens_the_import_and_nothing_else(self):
        tok = self.ok("POST", "/api/me/journal/tokens", {}, expect=201)["token"]
        note = {"title": "From Notes", "text": "sent by the shortcut", "date": "2026-02-01T08:00:00+01:00"}
        self.assertEqual(self.ok("POST", IMPORT, note, token=tok)["added"], 1)
        self.assertEqual(self.ok("POST", IMPORT, {"entries": [note, {"text": "another"}]}, token=tok),
                         {"added": 1, "already": 1, "skipped": []})
        for method, pat, _, auth in self.app.routes:
            path = re.sub(r"\((\w+)\|[\w|]+\)", r"\1", pat).replace(r"([\w-]+)", "x").replace(r"([\w.-]+)", "x").replace("\\.", ".")
            if auth:
                self.assertEqual(self.call(method, path, {}, token=tok)[0], 401, (method, path))
        listed, = self.ok("GET", "/api/me/journal/tokens")["tokens"]
        self.assertEqual(sorted(listed), ["created_at", "id", "revoked_at"])
        self.assertNotIn(tok, json.dumps([dict(r) for r in self.app.db.q("SELECT * FROM journal_token")]))
        other = self.sign_in("other")
        self.ok("DELETE", "/api/me/journal/tokens", expect=404, id=listed["id"], token=other)
        self.ok("DELETE", "/api/me/journal/tokens", id=listed["id"])
        self.ok("POST", IMPORT, note, token=tok, expect=401)
        self.ok("POST", IMPORT, note, token="", expect=401)

    # ---- what the verifier broke --------------------------------------------------------------------
    def files(self, *files):
        return self.ok("POST", IMPORT, {"files": [{"name": n, "data": b64(d)} for n, d in files]})

    def test_a_date_before_year_1000_reads_back(self):
        e = self.ok("POST", "/api/me/journal", {"text": "old", "at": "0001-01-01T00:00:00Z"}, expect=201)
        self.assertEqual(e["local"], "0001-01-01T00:00:00+00:00")
        self.ok("POST", "/api/me/journal", {"text": "new"}, expect=201)
        self.assertEqual(self.ok("POST", IMPORT, {"text": "note", "date": "0999-01-01T00:00:00Z"})["added"], 1)
        self.assertEqual(self.files(("old.md", b"---\ndate: 0002-01-01T00:00:00Z\n---\nbody"))["added"], 1)
        self.assertEqual(self.values()["journal.entries_count"], 4)

    def test_one_bad_member_does_not_lose_the_zip(self):
        out = self.files(("z.zip", bad_zip()))
        self.assertEqual(sorted(self.texts()), ["first", "last", "zero date"], out)
        self.assertEqual(sorted(s["file"] for s in out["skipped"]),
                         sorted(["checksum.md", "locked.md", "n" * 197 + ".md", "deflate.md"]), out)

    def test_search_finds_the_same_words_on_both_databases(self):
        text = ("river/lake me@example.com 2026-03-01 3.5 https://a.org/path/to "
                "\u092e\u0941\u091d\u0947 \u0939\u093f\u0928\u094d\u0926\u0940 caf\u00e9 don't snake_case \u00c5ngstr\u00f6m")
        self.ok("POST", "/api/me/journal", {"text": text, "title": "e-mail"}, expect=201)
        for q in ("lake", "river", "example", "example.com", "2026-03-01", "03", "3.5", "path", "\u0939\u093f\u0928\u094d\u0926\u0940",
                  "\u092e\u0941\u091d\u0947", "cafe", "caf\u00e9", "CAFE\u0301", "don't", "case", "angstrom", "mail"):
            self.assertEqual(self.texts(q=q), [text], q)
        for q in ("akes", "\u0928\u094d\u0926", "' & !", "a:*"[1:]):
            self.assertEqual(self.texts(q=q), [], q)
        listed, = self.ok("GET", "/api/me/journal")["entries"]
        self.assertNotIn("words", listed)
        self.assertNotIn("words", self.ok("GET", "/api/me/export")["journal"][0])

    def test_a_very_large_note_does_not_stop_the_batch(self):
        many = " ".join("w%x" % i for i in range(150000))
        out = self.ok("POST", IMPORT, {"entries": [{"title": " ".join("t%05x" % i for i in range(200000)), "text": "after the long title"},
                                                   {"text": many, "title": "many"},
                                                   {"text": "x" * 1500000 + " longword"},
                                                   {"text": "the last one"}]})
        self.assertEqual((out["added"], out["skipped"]), (4, []))
        self.assertEqual(self.texts(q="last"), ["the last one"])
        self.assertEqual(self.texts(q="w1f"), [many])

    def test_a_note_that_cannot_be_stored_is_named_and_the_rest_go_in(self):
        put = EntryStore.put

        def failing(store, account_id, row, created_at):
            if "poison" in row["text"]:
                raise RuntimeError("no")
            return put(store, account_id, row, created_at)
        with mock.patch.object(EntryStore, "put", failing):
            out = self.ok("POST", IMPORT, {"entries": [{"text": "poison"}, {"text": "fine"}]})
            f = self.files(("a.md", b"poison"), ("b.md", b"also fine"))
        self.assertEqual((out["added"], out["skipped"]),
                         (1, [{"file": "note 1", "why": "could not be stored (RuntimeError)"}]))
        self.assertEqual((f["added"], f["skipped"]),
                         (1, [{"file": "a.md", "why": "could not be stored (RuntimeError)"}]))

    def test_impossible_input_is_not_a_500(self):
        dates = ["2026-02-30T10:00:00Z", "2026-13-45T99:99:99Z", "2026-01-01T10:00:00+99:99",
                 "9999-12-31T23:59:59-14:00"]
        for d in dates:
            e = self.ok("POST", "/api/me/journal", {"text": "at " + d, "at": d}, expect=201)
            self.assertGreater(e["local"], "2026", d)
            self.assertLess(e["local"], "2100", d)
        out = self.ok("POST", IMPORT, {"entries": [{"text": d, "date": d} for d in dates] + [{"text": "after"}]})
        self.assertEqual((out["added"], out["skipped"]), (5, []))
        for n, modified in enumerate((1e300, float("inf"), float("nan"))):
            out = self.ok("POST", IMPORT, {"files": [{"name": "m.md", "data": b64(b"m%d" % n), "modified": modified}]})
            self.assertEqual(out["added"], 1, (modified, out))
        for big in (2 ** 63, 10 ** 30):
            self.ok("GET", "/api/me/journal", offset=big, expect=400)
            self.ok("DELETE", "/api/me/journal", id=big, expect=400)
            self.ok("DELETE", "/api/me/journal/tokens", id=big, expect=400)
        e = self.ok("POST", "/api/me/journal", {"text": "lone", "op_id": "a\ud800"}, expect=201)
        self.assertEqual(self.ok("POST", "/api/me/journal", {"text": "lone", "op_id": "a\ud800"})["id"], e["id"])
        self.files(("a\ud800.png", b"x"))

    def test_two_processes_on_one_database(self):
        aid, errors = self.aid(), []
        dbs = [self.app.db, DB(self.app.cfg.db_path)]
        self.addCleanup(dbs[1].close)

        def write(n):
            try:
                for i in range(150):
                    text = "p%d %d" % (n, i)
                    e = journal.add_entry(dbs[n], aid, text)
                    if e["text"] != text:
                        errors.append("asked %r, read %r" % (text, e["text"]))
                    journal.add_entry(dbs[n], aid, "shared %d" % i, ref="shared-%d" % i)
                    journal.add_entry(dbs[n], aid, "said by %d" % n, "explanation", ref="prompt-%d" % i)
            except Exception as e:      # noqa: the thread's failure is the test's
                errors.append(repr(e))
        threads = [threading.Thread(target=write, args=(n,)) for n in (0, 1)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors[:3], [])
        self.assertEqual(self.app.db.one("SELECT count(*) FROM journal_entry")[0], 600)

    def test_skipped_lists_everything_left_out(self):
        inner = io.BytesIO()
        with zipfile.ZipFile(inner, "w") as z:
            z.writestr("x.md", "inner")
        note = {"isTrashed": True, "textContent": "gone", "userEditedTimestampUsec": 1700000000000000}
        picture = {"isTrashed": False, "textContent": "", "userEditedTimestampUsec": 1700000000000000,
                   "attachments": [{"filePath": "p.jpg"}]}
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("k/binned.json", json.dumps(note))
            z.writestr("k/picture.json", json.dumps(picture))
            z.writestr("k/p.jpg", b"jpg")
            z.writestr("k/inner.zip", inner.getvalue())
            z.writestr("k/", "")
        out = self.files(("t.zip", buf.getvalue()), ("empty.md", b""))
        self.assertEqual(out["added"], 0)
        self.assertEqual({s["file"]: s["why"] for s in out["skipped"]},
                         {"binned.json": "in the bin", "picture.json": "no text", "p.jpg": "not a journal format",
                          "inner.zip": "a ZIP inside a ZIP is not opened", "empty.md": "no text"})

    @unittest.skipUnless(shutil.which("node") and not subprocess.run(
        ["node", "-e", "require('playwright')"], capture_output=True, cwd=H.HERE).returncode, "node playwright")
    def test_signing_out_clears_the_journal_screen(self):
        self.app.quiet = True
        srv = serve(self.app, "127.0.0.1", 0)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        r = subprocess.run(["node", os.path.join(H.HERE, "browser", "journal_signout.js"),
                            "http://127.0.0.1:%d" % srv.server_address[1]], capture_output=True, text=True,
                           timeout=200, cwd=H.HERE)
        self.assertEqual(r.stdout.strip(), "ok", r.stdout + r.stderr)

    def test_no_account_sees_anothers_entries(self):
        mine = self.ok("POST", "/api/me/journal", {"text": "only mine", "op_id": "a"}, expect=201)
        other = self.sign_in("other")
        self.assertEqual(self.texts(token=other), [])
        self.assertEqual(self.texts(token=other, q="mine"), [])
        self.ok("DELETE", "/api/me/journal", expect=404, id=mine["id"], token=other)
        theirs = self.ok("POST", "/api/me/journal", {"text": "theirs", "op_id": "a"}, expect=201, token=other)
        self.assertNotEqual(theirs["id"], mine["id"])                               # the same ref, another account
        self.assertEqual(self.texts(), ["only mine"])

    def test_the_bundle_carries_the_journal(self):
        self.ok("POST", "/api/me/journal", {"text": "carried across"}, expect=201)
        d = H.tempdir(self)
        out = os.path.join(d, "bundle")
        bundle.export_bundle(out, runner=self.app.cfg.db_path)
        target = H.pg_database() if H.PG_ALL else os.path.join(d, "r.sqlite")
        bundle.import_bundle(out, runner=target)
        db = DB(target)
        self.addCleanup(db.close)
        self.assertEqual([e["text"] for e in journal.search(db, self.aid(), "carried")], ["carried across"])

    def test_export_and_deletion_with_the_account(self):
        self.ok("POST", "/api/me/journal", {"text": "keep me", "at": "2026-03-01T10:00:00Z"}, expect=201)
        self.ok("POST", "/api/me/journal/tokens", {}, expect=201)
        out = self.ok("GET", "/api/me/export")
        self.assertEqual([e["text"] for e in out["journal"]], ["keep me"])
        self.assertNotIn("account_id", out["journal"][0])
        aid = self.aid()
        for t in ("auth_session", "identity"):
            self.app.db.x("DELETE FROM %s WHERE account_id = ?" % t, (aid,))
        self.app.db.x("DELETE FROM account WHERE id = ?", (aid,))
        for t in ("journal_entry", "journal_token"):
            self.assertEqual(self.app.db.one("SELECT count(*) FROM %s" % t)[0], 0, t)
        if self.app.db.dialect == "sqlite":
            self.assertEqual(self.app.db.q("SELECT rowid FROM journal_fts WHERE journal_fts MATCH 'keep'"), [])


class Explanation(TP.AppCase):
    session = TP.DaatSessionRecords.session

    def test_an_explanation_of_conflicting_answers_is_an_entry(self):
        sid, fin = self.session(["qcae", "raadsr"])
        prompt = fin["follow_ups"][0]["id"]
        for text in ("It changed.", "It changed since."):
            st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": prompt, "text": text})
            self.assertEqual(st, 200, out)
        st, out = self.call("GET", "/api/me/journal")
        self.assertEqual([(e["kind"], e["ref"], e["text"]) for e in out["entries"]],
                         [("explanation", prompt, "It changed since.")])
        self.assertNotIn("journal.entries_count",   # not the writer's journal: not counted
                         self.app.store.values(self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]))


if __name__ == "__main__":
    unittest.main()
