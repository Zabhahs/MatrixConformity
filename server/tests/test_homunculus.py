"""The conversation with the Homunculus (examrunner/homunculus.py), on the fake provider only: a turn, the draught and
its top-ups, what is not counted, the scripted result, memory, the name, what is new, the export, deletion.
Run from server/: python3 -m unittest tests.test_homunculus -v"""
import json
import http.client
import os
import re
import threading
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import homunculus, journal
from examrunner.app import App, serve
from examrunner.config import Config
from examrunner.db import DB
from homunculus import context, scripted
from homunculus.provider import FakeProvider
from uprofile import bundle

BASE = "/api/me/homunculus/"
INSIGHT = {"id": "JY-MD", "title": "Your period", "text": "The long period is Saturn's.", "score": 7}
TABLES = ("conversation", "conversation_message", "conversation_memory", "usage_ledger")


def said(text="It will keep.", *sources, **extra):
    return dict({"text": text, "sources": list(sources), "tokens_in": 1000, "tokens_out": 50, "refused": False}, **extra)


class Case(unittest.TestCase):
    def setUp(self):
        cfg = H.config(H.tempdir(self))
        cfg.homunculus_prices = {"fake": (3.0, 15.0)}
        self.app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.fake = FakeProvider({"Hello.": said(), "More.": said("Go on."), "Refuse.": said("", refused=True),
                                  "Score.": said("You scored 41.")})
        p = mock.patch.dict(homunculus.PROVIDERS, fake=lambda model: self.fake)
        p.start()
        self.addCleanup(p.stop)
        self.insights = []
        self.token = self.sign_in("one")

    def show(self, *insights):
        """The insights the screens would get from now on."""
        if not self.insights:
            for name, value in (("gathered", None), ("gathered_value", None), ("insights_full", None)):
                p = mock.patch.object(homunculus.outputs, name, return_value=value)
                p.start()
                self.addCleanup(p.stop)
            for p in (mock.patch.object(self.app.store, "snapshot", return_value={"modules": {}}),
                      mock.patch.object(homunculus.outputs, "insights_screen",
                                        side_effect=lambda _: {"groups": {"next": self.insights}})):
                p.start()
                self.addCleanup(p.stop)
        self.insights = list(insights)

    def call(self, method, path, body=None, token=None, **query):
        tok = self.token if token is None else token
        return self.app.dispatch(method, path if path.startswith("/") else BASE + path, {k: str(v) for k, v in query.items()},
                                 {"Authorization": "Bearer " + tok} if tok else {},
                                 json.dumps(body).encode() if body is not None else b"", "application/json")

    def ok(self, *a, expect=200, **kw):
        st, out = self.call(*a, **kw)
        self.assertEqual(st, expect, out)
        return out

    def sign_in(self, subject):
        return self.ok("POST", "/api/auth/dev", {"subject": subject}, token="")["token"]

    def say(self, text, conversation=None, expect=200, **kw):
        return self.ok("POST", "messages", {"text": text, "conversation_id": conversation}, expect=expect, **kw)

    def rows(self, table):
        return [dict(r) for r in self.app.db.q("SELECT * FROM %s ORDER BY id" % table)]


class Turn(Case):
    def test_a_turn_is_stored_counted_and_written_to_the_ledger(self):
        self.show(INSIGHT)
        self.fake.recorded["Hello."] = said("Saturn, then.", "insight:JY-MD")
        out = self.say("Hello.")
        self.assertEqual((out["status"], out["text"], out["draught"]), ("ok", "Saturn, then.", {"size": 6, "left": 5}))
        self.assertEqual(out["sources"], [{"id": "insight:JY-MD", "kind": "insight", "title": "Your period",
                                           "text": "The long period is Saturn's.", "date": None}])
        self.say("More.", out["conversation_id"])
        self.assertEqual([m["text"] for m in self.fake.requests[1]["messages"]], ["Hello.", "Saturn, then.", "More."])
        got = self.ok("GET", "conversations")
        self.assertEqual([[m["role"], m["text"]] for m in got["conversations"][0]["messages"]],
                         [["person", "Hello."], ["homunculus", "Saturn, then."], ["person", "More."], ["homunculus", "Go on."]])
        self.assertEqual(got["conversations"][0]["messages"][1]["sources"], out["sources"])
        self.assertEqual(got["draught"], {"size": 6, "left": 4})
        row = self.rows("usage_ledger")[0]
        self.assertEqual((row["route"], row["provider"], row["model"], row["status"], row["counted"], row["tokens_in"],
                          row["tokens_out"], row["cost"]), ("reply", "fake", "fake", "ok", 1, 1000, 50, 3750))
        self.assertIsNotNone(json.loads(self.rows("conversation_message")[1]["versions"])["stance"])
        self.show()     # the insight no longer fires: the chip keeps its id and has nothing to open
        self.assertIsNone(self.ok("GET", "conversations")["conversations"][0]["messages"][1]["sources"][0]["text"])
        self.say("  ", expect=400)

    def test_the_draught_is_checked_before_the_call(self):
        cid = self.say("Hello.")["conversation_id"]
        for _ in range(5):
            self.say("More.", cid)
        calls = len(self.fake.requests)
        for conversation in (cid, None):
            out = self.say("More.", conversation, expect=429)
            self.assertEqual((out["status"], out["draught"]["left"]), ("out", 0))
        self.assertEqual(len(self.fake.requests), calls)
        self.assertEqual((len(self.rows("usage_ledger")), len(self.rows("conversation_message"))), (6, 12))
        aid = self.rows("usage_ledger")[0]["account_id"]
        self.ok("POST", "/api/me/journal", {"text": "A line."}, expect=201)
        self.assertEqual(self.say("More.", cid)["draught"], {"size": 8, "left": 1})
        journal.add_entry(self.app.db, aid, "Because.", "explanation", "x")                     # not written as an entry
        journal.add_entry(self.app.db, aid, "Long ago.", at="2020-01-01T10:00:00Z")             # not today's
        self.assertEqual(self.ok("GET", "conversations")["draught"], {"size": 8, "left": 1})
        self.ok("DELETE", "conversations", id=cid)                                              # deleting gives nothing back
        self.assertEqual(self.ok("GET", "conversations")["draught"], {"size": 8, "left": 1})

    def test_two_messages_at_once_do_not_share_the_last_of_the_draught(self):
        self.app.cfg.homunculus_draught = 1
        got = []
        threads = [threading.Thread(target=lambda: got.append(self.call("POST", "messages", {"text": "Hello."})[0])) for _ in range(4)]
        [t.start() for t in threads], [t.join() for t in threads]
        self.assertEqual(sorted(got), [200, 429, 429, 429])

    def test_what_is_not_shown_is_not_counted_or_stored(self):
        for text, status, tokens in (("Refuse.", "refused", 1000), ("Score.", "failed", 1000), ("Not recorded.", "failed", 0)):
            out = self.say(text)
            self.assertEqual((out["status"], out["counted"], out["draught"]["left"]), (status, False, 6))
            self.assertNotIn("text", out)
            row = self.rows("usage_ledger")[-1]
            self.assertEqual((row["status"], row["counted"], row["tokens_in"]), (status, 0, tokens))
        self.assertEqual(self.rows("conversation"), [])

    def test_a_scripted_result_passes_unchanged_and_ends_the_conversation(self):
        phrase = context.STANCE["self_harm"]["phrases"][0]
        cid = self.say("Hello.")["conversation_id"]
        calls = len(self.fake.requests)
        expected = dict(scripted.response(None), status="scripted", counted=False, tokens_in=0, tokens_out=0)
        for conversation in (cid, None):
            out = self.say(phrase, conversation)
            ended, draught = out.pop("conversation_id"), out.pop("draught")
            self.assertEqual((out, draught["left"]), (expected, 5))
            self.say("Hello.", ended, expect=409)
        self.app.cfg.homunculus_draught = 1                       # with the draught out it is the same
        self.assertEqual(self.say(phrase)["status"], "scripted")
        self.assertEqual((len(self.fake.requests), len(self.rows("usage_ledger"))), (calls, 1))
        self.assertTrue(all(c["ended_at"] for c in self.rows("conversation")))

    def test_a_new_conversation_keeps_a_summary_and_the_commitments_of_the_last(self):
        self.fake.recorded[homunculus.KEEP] = said("They spoke of a sister.", commitments=[
            {"text": "Write to her.", "due": "2020-01-01"}, {"text": "Score 41.", "due": None}])
        first = self.say("Hello.")["conversation_id"]
        second = self.say("More.")["conversation_id"]
        self.assertNotEqual(first, second)
        self.say("Hello.", first, expect=409)
        items = self.ok("GET", "conversations")["memory"]
        self.assertEqual({(i["kind"], i["text"], i["due"]) for i in items},
                         {("summary", "They spoke of a sister.", None), ("commitment", "Write to her.", "2020-01-01")})
        self.say("More.", second)
        self.assertEqual({s["text"] for s in self.fake.requests[-1]["sources"] if s["kind"] == "memory"},
                         {"They spoke of a sister.", "Write to her. Due 2020-01-01."})
        self.assertEqual([(r["route"], r["counted"]) for r in self.rows("usage_ledger")],
                         [("reply", 1), ("reply", 1), ("summary", 0), ("reply", 1)])
        for i in items:
            self.ok("DELETE", "memory", id=i["id"])
        self.ok("DELETE", "memory", expect=404, id=items[0]["id"])
        self.assertEqual(self.ok("GET", "conversations")["memory"], [])

    def test_a_first_message_that_gets_no_answer_ends_nothing(self):
        cid = self.say("Hello.")["conversation_id"]
        for text in ("Not recorded.", "Refuse.", "Score."):
            self.assertIsNone(self.say(text)["conversation_id"])
        self.assertIsNone(self.rows("conversation")[0]["ended_at"])
        self.assertEqual([r["route"] for r in self.rows("usage_ledger")], ["reply"] * 4)
        self.say("More.", cid)

    def test_a_malformed_reply_is_a_failed_turn_with_a_ledger_row(self):
        no_tokens = said()
        del no_tokens["tokens_in"]
        for reply, tokens in ((None, 0), ("text", 0), (no_tokens, 0), (said(None), 1000), (dict(said(), sources=None), 1000),
                              (said("a", {"id": 1}), 1000), (said("a", ["x"]), 1000), (dict(said(), tokens_in=None), 0),
                              (dict(said(), refused="no"), 1000), (said(commitments=["Write to her."]), 1000)):
            self.fake.recorded["Q"] = reply
            out = self.say("Q")
            self.assertEqual((out["status"], out["draught"]["left"]), ("failed", 6), reply)
            row = self.rows("usage_ledger")[-1]
            self.assertEqual((row["status"], row["tokens_in"]), ("failed", tokens), reply)
        self.assertEqual((len(self.rows("usage_ledger")), self.rows("conversation")), (10, []))

    def test_a_malformed_summary_keeps_nothing_and_the_turn_stands(self):
        self.say("Hello.")
        self.fake.recorded[homunculus.KEEP] = said("They spoke.", commitments=["Write to her."])
        self.assertEqual(self.say("More.")["status"], "ok")
        row = self.rows("usage_ledger")[-1]
        self.assertEqual((row["route"], row["status"], row["tokens_in"]), ("summary", "failed", 1000))
        self.assertEqual(self.rows("conversation_memory"), [])

    def test_a_text_or_name_that_is_not_a_string_is_refused(self):
        for bad in (5, True, False, 0, ["a"], {"a": 1}):
            self.say(bad, expect=400)
            self.ok("PUT", "name", {"name": bad}, expect=400)
        self.assertEqual((self.rows("conversation"), self.ok("GET", "conversations")["name"]), ([], None))

    def test_a_scripted_conversation_is_listed_with_its_services(self):
        self.say("Hello.")
        self.say("More.")
        self.say(context.STANCE["self_harm"]["phrases"][0])
        got = self.ok("GET", "conversations")["conversations"]
        self.assertEqual([c.get("resources") for c in got], [scripted.response()["resources"], None, None])

    def test_deleting_a_conversation_takes_what_was_kept_from_it(self):
        self.fake.recorded[homunculus.KEEP] = said("They spoke of a sister.")
        first = self.say("Hello.")["conversation_id"]
        second = self.say("More.")["conversation_id"]
        self.ok("DELETE", "conversations", id=first)
        got = self.ok("GET", "conversations")
        self.assertEqual(([c["id"] for c in got["conversations"]], got["memory"]), ([second], []))
        self.ok("DELETE", "conversations", expect=404, id=first)
        for bad in (first, "x", True, 2 ** 70):
            self.say("Hello.", bad, expect=404)

    def test_journal_text_enters_only_when_the_setting_is_on(self):
        self.fake.recorded["The river again"] = said("Yes.")
        self.ok("POST", "/api/me/journal", {"text": "I walked by the river."}, expect=201)
        with mock.patch.object(homunculus.journal, "search") as search, mock.patch.object(homunculus.EntryStore, "entries") as entries:
            self.say("The river again")
            self.ok("GET", "conversations")
            search.assert_not_called(), entries.assert_not_called()
        self.assertNotIn("river.", json.dumps(self.fake.requests[-1]["sources"]))
        self.app.cfg.homunculus_journal = True
        self.say("The river again")
        asked = [r for r in self.fake.requests if r["messages"][-1]["text"] == "The river again"][-1]   # not the summary's
        entry = next(s for s in asked["sources"] if s["kind"] == "journal")
        self.assertEqual(entry["text"], "I walked by the river.")
        self.fake.recorded["The river again"] = said("Yes.", entry["id"])
        self.assertEqual(self.say("The river again")["sources"][0]["text"], "I walked by the river.")

    def test_the_stream_over_a_socket(self):
        self.app.quiet = True
        srv = serve(self.app, "127.0.0.1", 0)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        def post(text, stream):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=30)
            self.addCleanup(c.close)
            c.request("POST", BASE + "messages", json.dumps({"text": text, "stream": stream}),
                      {"Authorization": "Bearer " + self.token, "Accept-Encoding": "gzip"})
            return c.getresponse()
        r = post("Hello.", True)
        self.assertEqual((r.status, r.version, r.headers["Transfer-Encoding"], r.headers["Content-Length"]), (200, 11, "chunked", None))
        raw = r.fp.read()     # past http.client's own reading: the chunks as they are on the wire
        chunks = re.findall(rb"[0-9a-f]+\r\n(\{.*?\}\n)\r\n", raw)
        self.assertTrue(raw.endswith(b"0\r\n\r\n"))
        lines = [json.loads(c) for c in chunks]
        self.assertEqual([l["text"] for l in lines[:-1]], ["It", " will", " keep."])
        self.assertEqual((lines[-1]["done"]["status"], lines[-1]["done"]["text"]), ("ok", "It will keep."))
        self.assertEqual([json.loads(l) for l in post("Refuse.", True).read().splitlines()][0]["done"]["status"], "refused")
        self.assertEqual(json.loads(post("Hello.", False).read())["text"], "It will keep.")

    def test_the_development_replies(self):
        self.show(INSIGHT)
        fake = homunculus._fake("fake")
        with mock.patch.dict(homunculus.PROVIDERS, fake=lambda model: fake):
            got = {t: self.say(t)["status"] for t in fake.recorded if t not in (homunculus.KEEP, "Which planet rules my years?")}
        self.assertEqual(sorted(got.values()), ["failed", "ok", "ok", "ok", "refused"])
        self.assertIn(homunculus.KEEP, fake.recorded)


class NameAndNew(Case):
    def test_the_self_harm_insight_is_new_without_its_title_or_words(self):
        marked = {"id": "BL-SELF-HARM-MARKED", "title": "You marked self-harm", "text": "You marked that."}
        self.show(INSIGHT)
        self.ok("POST", "insights-seen", {})
        self.show(INSIGHT, marked)
        out = self.ok("GET", "today", done="hand,reveal")
        self.assertEqual((out["invitation"]["text"], out["invitation"]["insight"]),
                         ("There is something new to read in the analysis.", "BL-SELF-HARM-MARKED"))
        self.say("Hello.")
        self.assertNotIn("marked", json.dumps(self.fake.requests[0]))

    def test_the_name(self):
        self.assertIsNone(self.ok("GET", "conversations")["name"])
        self.assertEqual(self.ok("PUT", "name", {"name": "  Old \x00 Soot "})["name"], "Old Soot")
        self.assertEqual(self.ok("GET", "conversations")["name"], "Old Soot")
        self.say("Hello.")
        self.assertEqual(self.fake.requests[0]["day"]["name"], "Old Soot")
        self.assertIsNone(self.ok("PUT", "name", {"name": " "})["name"])

    def test_insights_seen_and_what_is_new(self):
        def slots():
            return [l["slot"] for l in self.ok("GET", "today", done="hand,reveal")["lines"]]
        self.show(INSIGHT)
        self.assertNotIn("after_reveal", slots())                   # nothing marked yet: he does not say
        self.assertEqual(self.ok("POST", "insights-seen", {})["seen"], ["JY-MD"])
        out = self.ok("GET", "today", done="hand,reveal")
        self.assertEqual(([l["slot"] for l in out["lines"]], out["invitation"]["reason"]),
                         (["greeting", "after_reveal"], "reminder"))     # nothing new, and no reminder chosen yet
        self.show(INSIGHT, dict(INSIGHT, id="JY-AD", title="The next one"))
        out = self.ok("GET", "today", done="hand,reveal")
        self.assertEqual((out["invitation"]["reason"], out["invitation"]["insight"]), ("new_insight", "JY-AD"))
        self.ok("POST", "insights-seen", {})
        self.assertEqual(self.ok("GET", "today", done="hand,reveal")["invitation"]["reason"], "reminder")


class Account(Case):
    def fill(self):
        self.fake.recorded[homunculus.KEEP] = said("They spoke of a sister.")
        self.ok("PUT", "name", {"name": "Soot"})
        self.say("Hello.")
        return self.say("More.")["conversation_id"]

    def test_no_account_sees_anothers(self):
        cid = self.fill()
        item = self.ok("GET", "conversations")["memory"][0]["id"]
        other = self.sign_in("two")
        got = self.ok("GET", "conversations", token=other)
        self.assertEqual(got, {"conversations": [], "memory": [], "draught": {"size": 6, "left": 6}, "name": None})
        self.say("Hello.", cid, expect=404, token=other)
        self.ok("DELETE", "conversations", expect=404, id=cid, token=other)
        self.ok("DELETE", "memory", expect=404, id=item, token=other)
        self.assertEqual(self.call("GET", "conversations", token="")[0], 401)
        self.say("Hello.", token=other)
        self.assertEqual(self.fake.requests[-1]["sources"], [])
        self.assertEqual(len(self.ok("GET", "conversations")["conversations"]), 2)

    def test_export_with_conversations_and_an_empty_profile(self):
        self.say("Hello.")
        out = self.ok("GET", "/api/me/export")
        self.assertEqual([out[k] for k in ("birth", "profile", "profile_loose", "readings", "insights", "writeup")], [None] * 6)
        self.assertEqual([m["text"] for m in out["homunculus"]["conversations"][0]["messages"]], ["Hello.", "It will keep."])

    def test_export_the_bundle_and_deletion_with_the_account(self):
        account = self.app.authenticate({"Authorization": "Bearer " + self.token})
        self.assertEqual(homunculus.export(self.app, account), {})
        self.fill()
        self.ok("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
        out = self.ok("GET", "/api/me/export")["homunculus"]
        self.assertEqual((out["name"], [m["text"] for m in out["conversations"][0]["messages"]], out["memory"][0]["text"]),
                         ("Soot", ["Hello.", "It will keep."], "They spoke of a sister."))
        d = H.tempdir(self)
        bundle.export_bundle(os.path.join(d, "bundle"), runner=self.app.cfg.db_path)
        target = H.pg_database() if H.PG_ALL else os.path.join(d, "r.sqlite")
        bundle.import_bundle(os.path.join(d, "bundle"), runner=target)
        db = DB(target)
        self.addCleanup(db.close)
        for t in TABLES:
            self.assertEqual([dict(r) for r in db.q("SELECT * FROM %s ORDER BY id" % t)], self.rows(t), t)
            self.assertTrue(self.rows(t), t)
        for t in ("auth_session", "identity"):
            self.app.db.x("DELETE FROM %s WHERE account_id = ?" % t, (account["id"],))
        self.app.db.x("DELETE FROM account WHERE id = ?", (account["id"],))
        for t in TABLES:
            self.assertEqual(self.rows(t), [], t)


class Settings(unittest.TestCase):
    def test_a_price_that_is_not_two_numbers_from_0_up_stops_the_server(self):
        for text in ("big=3", "big=3/15/2", "big", "big=nan/1", "big=1/inf", "big=-3/1", "big=3/-1"):
            with mock.patch.dict(os.environ, {"MC_HOMUNCULUS_PRICES": text}, clear=True):
                self.assertRaises(ValueError, Config.from_env)

    def test_defaults_and_environment(self):
        with mock.patch.dict(os.environ, clear=True):
            c = Config.from_env()
            self.assertEqual((c.homunculus_routes, c.homunculus_prices, c.homunculus_draught, c.homunculus_journal),
                             (Config().homunculus_routes, Config().homunculus_prices, 6, False))
        with mock.patch.dict(os.environ, {"MC_HOMUNCULUS_REPLY": "fake:big", "MC_HOMUNCULUS_PRICES": "big=3/15, small=0.5/2",
                                          "MC_HOMUNCULUS_DRAUGHT": "9", "MC_HOMUNCULUS_JOURNAL": "1"}, clear=True):
            c = Config.from_env()
        self.assertEqual((c.homunculus_routes, c.homunculus_prices["big"], c.homunculus_prices["small"], c.homunculus_draught,
                          c.homunculus_journal), ({"reply": ("fake", "big"), "summary": ("fake", "fake")}, (3.0, 15.0), (0.5, 2.0), 9, True))

    def test_an_unknown_provider_or_an_unpriced_model_stops_the_server(self):
        for route in (("other", "fake"), ("fake", "unpriced")):
            cfg = Config(homunculus_routes={"reply": route})
            self.assertRaises(ValueError, homunculus.routes, mock.Mock(cfg=cfg))


if __name__ == "__main__":
    unittest.main()
