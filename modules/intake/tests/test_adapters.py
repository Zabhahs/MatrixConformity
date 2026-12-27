import json
import os
import shutil
import tempfile
import time
import unittest
from datetime import datetime, timezone

from intake import adapters
from intake.adapters import entries as E, journal as journal_read
from intake.core import Clock, iso_local, iso_utc
from intake.jsonstream import iter_arrays
from intake.tests.helpers import TMP, fresh, fx, log, rows, run, run_json, speakers


class IMessage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = fresh("imessage")
        cls.info = run_json(cls.s, "ingest", fx("imessage"), "--source", "imsg", "--tz", "America/New_York")
        cls.me = log(cls.s, "imsg", "Me")
        cls.sam = log(cls.s, "imsg", "+15550100")

    def test_detect(self):
        self.assertEqual(self.info["adapters"], ["imessage"])

    def test_counts_and_reply_thread_dedup(self):
        msgs = rows(self.s, "SELECT * FROM messages WHERE kind='message'")
        self.assertEqual(len(msgs), 10)
        self.assertEqual(sum(1 for m in msgs if m["text"] == "Which map?"), 1)
        great = next(m for m in self.me if m["text"].startswith("Great"))
        self.assertEqual(great["text"], "Great. Bring the map.")  # the quoted thread did not leak in
        which = next(m for m in self.sam if m["text"] == "Which map?")
        self.assertEqual(which["reply_to"], great["id"])
        self.assertTrue(which["meta"]["is_reply"])

    def test_multiline_and_attachment(self):
        note = next(m for m in self.sam if m["text"].startswith("Line one"))
        self.assertEqual(note["text"], "Line one of a long note\n\nline three after a blank line")
        self.assertEqual(len(note["attachments"]), 1)
        self.assertTrue(note["attachments"][0].endswith("IMG_0001.jpeg"))

    def test_tapbacks_in_reactor_log(self):
        reacts = [m for m in self.me if m["kind"] == "reaction"]
        self.assertEqual([r["reaction"] for r in reacts], ["Loved", "Laughed"])
        yes = next(m for m in self.sam if m["text"].startswith("Yes"))
        self.assertEqual(reacts[0]["react_to"], yes["id"])
        self.assertTrue(reacts[0]["time_inferred"])
        self.assertFalse(any(m["kind"] == "reaction" for m in self.sam))

    def test_dst_fall_back(self):
        t = {m["text"]: m for m in self.me + self.sam if m["kind"] == "message"}
        self.assertEqual(t["first one-thirty, before the clocks go back"]["ts_utc"], "2023-11-05T05:30:00Z")
        self.assertEqual(t["one-ten, after the clocks went back"]["ts_utc"], "2023-11-05T06:10:00Z")
        self.assertEqual(t["one-ten, after the clocks went back"]["local"], "2023-11-05T01:10:00-05:00")
        self.assertEqual(t["first one-thirty, before the clocks go back"]["tz"], "America/New_York")

    def test_markers(self):
        st = next(m for m in self.me if m["attachments"] and m["attachments"][0].startswith("sticker"))
        self.assertEqual(st["text"], "")
        self.assertTrue(any(m["unsent"] for m in self.me))
        ed = next(m for m in self.sam if m["edited"])
        self.assertEqual(ed["text"], "Edited text final")
        self.assertEqual(self.me[0]["meta"]["receipt"], "Read by them after 2 seconds")

    def test_log_order_and_positions(self):
        self.assertEqual([m["pos"] for m in self.me], list(range(1, len(self.me) + 1)))
        self.assertEqual([m["ts_utc"] for m in self.me], sorted(m["ts_utc"] for m in self.me))


class WhatsApp(unittest.TestCase):
    def test_ios(self):
        s = fresh("wa_ios")
        info = run_json(s, "ingest", fx("whatsapp_ios.txt"), "--source", "w", "--tz", "Europe/London")
        self.assertEqual(info["adapters"], ["whatsapp"])
        alex, sam, sysl = log(s, "w", "Alex"), log(s, "w", "Sam"), log(s, "w", "_system")
        self.assertEqual(alex[0]["ts_utc"], "2023-10-02T08:15:22Z")       # BST
        self.assertEqual(alex[0]["local"], "2023-10-02T09:15:22+01:00")
        self.assertEqual(sam[0]["text"], "Morning. Two things:\n1. the plan\n2. the time")
        self.assertEqual(sam[1]["text"], "")
        self.assertIn("image omitted", sam[1]["attachments"][0])
        self.assertTrue(sam[2]["unsent"])
        self.assertEqual(alex[1]["text"], "Fixed it")
        self.assertTrue(alex[1]["edited"])
        self.assertEqual(alex[1]["ts_utc"], "2023-10-13T17:00:00Z")      # 13/10 => day first
        self.assertEqual(sysl[0]["kind"], "system")

    def test_android_and_dst_gap(self):
        s = fresh("wa_and")
        run(s, "ingest", fx("whatsapp_android.txt"), "--source", "w", "--tz", "America/New_York")
        alex, sam = log(s, "w", "Alex"), log(s, "w", "Sam")
        self.assertEqual(alex[0]["ts_utc"], "2023-03-12T06:59:00Z")
        self.assertEqual(alex[1]["ts_utc"], "2023-03-12T07:01:00Z")      # 3:01 EDT
        gap = sam[0]
        self.assertEqual(gap["meta"]["nonexistent_local"], "2023-03-12T02:30:00")
        self.assertEqual(sam[1]["attachments"], ["<Media omitted>"])
        self.assertEqual(sam[2]["text"], "multi\nline\nmessage")
        self.assertEqual(sam[2]["local"], "2023-10-15T21:20:00-04:00")

    def test_date_order_override(self):
        s = fresh("wa_order")
        p = os.path.join(s, "wa.txt")
        with open(p, "w", encoding="utf-8") as f:
            f.write("[03/04/2023, 10:00:00] Alex: which month?\n")
        run(s, "ingest", p, "--source", "a", "--date-order", "mdy")
        self.assertEqual(log(s, "a", "Alex")[0]["ts_utc"], "2023-03-04T10:00:00Z")
        run(s, "ingest", p, "--source", "b")
        self.assertEqual(log(s, "b", "Alex")[0]["ts_utc"], "2023-04-03T10:00:00Z")


class FacebookInstagram(unittest.TestCase):
    def test_facebook_mojibake_order_reactions(self):
        s = fresh("fb")
        info = run_json(s, "ingest", fx("facebook"), "--source", "fb", "--tz", "America/New_York")
        self.assertEqual(info["adapters"], ["facebook"])
        alex, sam = log(s, "fb", "Alex_Doe"), log(s, "fb", "Sam_River")
        self.assertEqual(sam[0]["text"], "Café at 9? \U0001F600")
        self.assertEqual(alex[0]["text"], "Zoë says hi – see you")
        self.assertEqual([m["ts_utc"] for m in alex], sorted(m["ts_utc"] for m in alex))
        r = next(m for m in alex if m["kind"] == "reaction")
        self.assertEqual(r["reaction"], "❤")
        self.assertEqual(r["react_to"], sam[0]["id"])
        self.assertTrue(alex[-1]["unsent"])
        self.assertTrue(alex[1]["attachments"][0].endswith("p1.jpg"))
        conv = rows(s, "SELECT label FROM conversations")
        self.assertEqual(conv[0]["label"], "samriver_123")

    def test_instagram_detection_and_no_fix(self):
        s = fresh("ig")
        d = os.path.join(s, "your_instagram_activity", "messages", "inbox", "sam_1")
        os.makedirs(d)
        shutil.copy(fx("facebook", "inbox", "samriver_123", "message_1.json"), os.path.join(d, "message_1.json"))
        info = run_json(s, "ingest", os.path.join(s, "your_instagram_activity"), "--source", "ig")
        self.assertEqual(info["adapters"], ["instagram"])
        run(s, "ingest", d, "--source", "raw", "--fix-mojibake", "off")
        self.assertNotEqual(log(s, "raw", "Sam_River")[0]["text"], "Café at 9? \U0001F600")


class Telegram(unittest.TestCase):
    def test_telegram(self):
        s = fresh("tg")
        info = run_json(s, "ingest", fx("telegram_result.json"), "--source", "tg")
        self.assertEqual(info["adapters"], ["telegram"])
        sp = speakers(s, "tg")
        self.assertEqual(set(sp), {"Alex__user1001", "Sam__user1002"})
        alex, sam = log(s, "tg", "Alex__user1001"), log(s, "tg", "Sam__user1002")
        self.assertEqual(alex[0]["ts_utc"], "2023-10-02T07:15:22Z")
        self.assertEqual(alex[0]["tz"], "+02:00")
        self.assertEqual(alex[0]["local"], "2023-10-02T09:15:22+02:00")
        self.assertEqual(sam[0]["text"], "Hello Alex!")
        self.assertEqual(sam[0]["reply_to"], alex[0]["id"])
        r = next(m for m in alex if m["kind"] == "reaction")
        self.assertEqual((r["reaction"], r["react_to"], r["ts_utc"], r["time_inferred"]),
                         ("\U0001F44D", sam[0]["id"], "2023-10-02T07:17:00Z", False))
        self.assertTrue(sam[1]["edited"])
        self.assertEqual(sam[1]["attachments"], ["photo:photos/photo_1.jpg"])
        self.assertTrue(any(m["kind"] == "system" and m["text"].startswith("pin_message") for m in alex))

    def test_full_export_nesting(self):
        s = fresh("tg_full")
        with open(fx("telegram_result.json"), encoding="utf-8") as f:
            chat = json.load(f)
        other = dict(chat, id=77, name="Other")
        p = os.path.join(s, "result.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"about": "x", "chats": {"about": "y", "list": [chat, other]}}, f)
        run(s, "ingest", p, "--source", "full")
        self.assertEqual(len(rows(s, "SELECT DISTINCT conversation FROM messages")), 2)
        self.assertEqual(len(rows(s, "SELECT * FROM messages WHERE reply_to IS NOT NULL")), 2)


class Discord(unittest.TestCase):
    def test_json(self):
        s = fresh("dc")
        info = run_json(s, "ingest", fx("discord.json"), "--source", "dc")
        self.assertEqual(info["adapters"], ["discord"])
        alex, sam = log(s, "dc", "Alex__111"), log(s, "dc", "Sam__222")
        self.assertEqual(alex[0]["ts_utc"], "2023-10-02T13:15:22.123Z")
        self.assertEqual(alex[0]["tz"], "-04:00")
        self.assertEqual(sam[0]["reply_to"], alex[0]["id"])
        self.assertTrue(sam[0]["edited"])
        self.assertEqual(sam[0]["attachments"], ["pic.png"])
        r = [m for m in alex if m["kind"] == "reaction"]
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["react_to"], sam[0]["id"])
        un = log(s, "dc", "_unattributed")
        self.assertEqual(un[0]["meta"]["count"], 1)

    def test_csv(self):
        s = fresh("dcc")
        info = run_json(s, "ingest", fx("discord.csv"), "--source", "dcc")
        self.assertEqual(info["adapters"], ["discord-csv"])
        sam = log(s, "dcc", "sam_r__222")
        self.assertEqual(sam[0]["text"], "line one\nline two")


class SmsXml(unittest.TestCase):
    def test_sms(self):
        s = fresh("sms")
        info = run_json(s, "ingest", fx("sms.xml"), "--source", "sms", "--tz", "America/New_York")
        self.assertEqual(info["adapters"], ["sms-xml"])
        me, sam = log(s, "sms", "Me"), log(s, "sms", "Sam__+15550100")
        self.assertEqual(me[0]["text"], "Hey, are we still on for tomorrow?")
        self.assertEqual(sam[2]["text"], "Good night \U0001F600 & sleep well")
        self.assertEqual(sam[3]["text"], "photo from the trip")
        self.assertEqual(sam[3]["attachments"], ["IMG_0002.jpg"])
        self.assertEqual(sam[0]["local"], "2023-11-01T09:00:00-04:00")


class Generic(unittest.TestCase):
    def test_csv(self):
        s = fresh("gcsv")
        run(s, "ingest", fx("generic.csv"), "--source", "g")
        sam = log(s, "g", "Sam")
        self.assertEqual(sam[0]["text"], "two\nlines")
        alex = log(s, "g", "Alex")
        self.assertEqual(alex[1]["ts_utc"], "2023-10-02T13:17:00Z")   # epoch seconds
        self.assertEqual(len(rows(s, "SELECT DISTINCT conversation FROM messages")), 1)

    def test_tsv_with_mapping(self):
        s = fresh("gtsv")
        run(s, "ingest", fx("generic.tsv"), "--source", "g", "--col-time", "when", "--col-speaker", "who",
            "--col-text", "what", "--time-format", "%d.%m.%Y %H:%M", "--tz", "Europe/Berlin")
        self.assertEqual(log(s, "g", "Alex")[0]["ts_utc"], "2023-10-02T07:15:00Z")

    def test_jsonl_mapping_reply_reaction(self):
        s = fresh("gjsonl")
        run(s, "ingest", fx("generic.jsonl"), "--source", "g", "--col-time", "ts", "--col-speaker", "user.name",
            "--col-text", "body", "--col-id", "mid", "--col-reply", "parent", "--col-react", "target",
            "--col-reaction", "emoji")
        alex, sam = log(s, "g", "Alex"), log(s, "g", "Sam")
        self.assertEqual(sam[0]["reply_to"], alex[0]["id"])
        self.assertEqual((alex[1]["kind"], alex[1]["reaction"], alex[1]["react_to"]), ("reaction", "Loved", sam[0]["id"]))

    def test_plain_text(self):
        s = fresh("plain")
        info = run_json(s, "ingest", fx("plain.txt"), "--source", "p", "--tz", "America/Chicago")
        self.assertEqual(info["adapters"], ["text"])
        sam = log(s, "p", "Sam")
        self.assertEqual(sam[0]["text"], "answer with: a colon\n  and a continuation line")
        self.assertEqual(sam[0]["ts_utc"], "2023-10-02T14:16:00Z")

    def test_plain_text_custom_regex(self):
        s = fresh("plain_rx")
        p = os.path.join(s, "custom.log")
        with open(p, "w", encoding="utf-8") as f:
            f.write("<Alex @ 2023-10-02 09:15> hi\n<Sam @ 2023-10-02 09:16> yo\n")
        run(s, "ingest", p, "--source", "c", "--adapter", "text",
            "--line-regex", r"^<(?P<speaker>\w+) @ (?P<ts>[\d\- :]+)> (?P<text>.*)$")
        self.assertEqual(log(s, "c", "Sam")[0]["text"], "yo")


class Streaming(unittest.TestCase):
    def test_tiny_chunks_equal_full_parse(self):
        for name, targets, descend in (("telegram_result.json", {"messages"}, ()),
                                       ("discord.json", {"messages"}, ())):
            with open(fx(name), encoding="utf-8") as f:
                full = json.load(f)["messages"]
            for chunk in (1, 7, 64):
                with open(fx(name), encoding="utf-8") as f:
                    got = [m for _, m in iter_arrays(f, targets, descend, chunk=chunk)]
                self.assertEqual(got, full, (name, chunk))

    def test_detection_table(self):
        expect = {"whatsapp_ios.txt": "whatsapp", "whatsapp_android.txt": "whatsapp", "plain.txt": "text",
                  "telegram_result.json": "telegram", "discord.json": "discord", "discord.csv": "discord-csv",
                  "sms.xml": "sms-xml", "generic.csv": "csv", "generic.tsv": "tsv", "generic.jsonl": "jsonl"}
        for fn, a in expect.items():
            self.assertEqual(adapters.detect(fx(fn)), a, fn)
        self.assertEqual(adapters.detect(fx("imessage", "+15550100.txt")), "imessage")
        self.assertEqual(adapters.detect(fx("facebook", "inbox", "samriver_123", "message_1.json")), "facebook")


class KeepAndEvernote(unittest.TestCase):
    def test_keep_takeout_folder(self):
        s = fresh("keep")
        info = run_json(s, "ingest", fx("takeout"), "--source", "k", "--tz", "Europe/London")
        self.assertEqual(info["adapters"], ["keep"])           # not the note's HTML twin, not Labels.txt
        self.assertEqual(info["skipped"], {"trashed": 1})
        walk, = [m for m in log(s, "k", "Me") if m["meta"].get("title") == "Evening walk"]
        self.assertEqual(walk["text"], "Walked to the river.\n\nIt was still.")
        self.assertEqual(walk["ts_utc"], "2023-11-04T21:40:00Z")
        self.assertEqual(walk["meta"]["tags"], ["journal"])
        self.assertIn("[x] call Sam\n[ ] sleep early", [m["text"] for m in log(s, "k", "Me")])

    def test_enex(self):
        self.assertEqual(adapters.detect(fx("notes.enex")), "enex")
        s = fresh("enex")
        run_json(s, "ingest", fx("notes.enex"), "--source", "e", "--tz", "America/New_York")
        day, = [m for m in log(s, "e", "Me") if m["meta"]["title"] == "A quiet day"]
        self.assertEqual(day["text"], "Stayed in.\n\nRead & slept.")
        self.assertEqual(day["local"], "2023-11-04T17:40:00-04:00")
        self.assertEqual(day["attachments"], ["image/png"])
        self.assertEqual(day["meta"]["tags"], ["home"])
        self.assertEqual(len(log(s, "e", "Me")), 2)



class Robust(unittest.TestCase):
    def quick(self, f, *args):
        t = time.time()
        out = f(*args)
        self.assertLess(time.time() - t, 3.0)
        return out

    def test_years_before_1000_are_four_digits(self):
        d = datetime(1, 2, 3, 4, 5, 6, tzinfo=timezone.utc)
        self.assertEqual(iso_utc(d), "0001-02-03T04:05:06Z")
        self.assertEqual(iso_local(d), "0001-02-03T04:05:06+00:00")
        self.assertEqual(iso_utc(d.replace(microsecond=7000)), "0001-02-03T04:05:06.007Z")

    def test_unclosed_tags_and_many_images_are_linear(self):
        out = self.quick(E.html_to_text, "<b>" * 20000 + "text" + "</i>" * 20000)
        self.assertEqual(out["text"], "text")
        out = self.quick(E.html_to_text, "".join('<img src="%d">' % i for i in range(60000)) + '<img src="1">')
        self.assertEqual(len(out["attachments"]), 60000)
        self.assertEqual(out["attachments"][:2], ["0", "1"])

    def test_a_heading_with_a_long_run_of_spaces(self):
        title, rest = self.quick(journal_read._take_heading, ["# a" + " " * 3000 + "x ##", "body"])
        self.assertEqual((title[0], title[-1], rest), ("a", "x", ["body"]))
        self.assertEqual(journal_read._take_heading(["## A walk ##"]), ("A walk", []))

    def test_enex_of_unclosed_declarations(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        path = os.path.join(d, "a.enex")
        with open(path, "w", encoding="utf-8") as f:
            f.write("<en-export><note><title>t</title><content><![CDATA[<?xml version='1.0'?><!DOCTYPE en-note "
                    "SYSTEM 'x.dtd'><en-note>kept</en-note>" + "<!" * 100000 + "]]></content></note></en-export>")
        rec, = self.quick(list, adapters.ADAPTERS["enex"](path, Clock("UTC"), None))
        self.assertTrue(rec["text"].startswith("kept"), rec["text"][:80])
        self.assertNotIn("DOCTYPE", rec["text"])


if __name__ == "__main__":
    unittest.main()
