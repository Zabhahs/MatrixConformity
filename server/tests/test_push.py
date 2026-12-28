"""Reminders (examrunner/push.py): the routes, that a subscription is its account's own, who is due at which local
minute, the thinning after a lapse, the sender seam, the calendar file, the export and deletion with the account,
and the files the installed app is made of. Nothing here may open a connection.
Run from server/: python3 -m unittest tests.test_push -v"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import runpy
import socket
import sys
import unittest
import urllib.request
from unittest import mock

from tests import helpers as H
from examrunner import push
from examrunner.app import App
from examrunner.db import DB
from uprofile import bundle

UI = os.path.join(H.REPO, "ui", "prototype")
# nothing below is a real endpoint or key
END = "https://push.invalid/device/1"
KEYS = {"p256dh": "test-p256dh", "auth": "test-auth"}


def utc(text):
    return dt.datetime.fromisoformat(text).replace(tzinfo=dt.timezone.utc)


class Delivering(push.RecordingSender):
    delivers = True


class Push(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.token = self.sign_in("sleeper")
        # any attempt to reach a network, from here to the end of the test, fails it (psycopg uses its own
        # C library, so a PostgreSQL store is not touched by this)
        def nothing(*a, **kw):
            raise AssertionError("something tried to reach the network: %r" % (a,))
        for target, name in ((socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "create_connection"),
                             (urllib.request, "urlopen"), (socket, "getaddrinfo")):
            p = mock.patch.object(target, name, nothing)
            p.start()
            self.addCleanup(p.stop)

    def call(self, method, path, body=None, token=None):
        tok = self.token if token is None else token
        return self.app.dispatch(method, path, {}, {"Authorization": "Bearer " + tok} if tok else {},
                                 json.dumps(body).encode() if body is not None else b"", "application/json")

    def ok(self, method, path, body=None, expect=200, **kw):
        st, out = self.call(method, path, body, **kw)
        self.assertEqual(st, expect, out)
        return out

    def ok_query(self, query):
        st, out = self.app.dispatch("GET", "/api/me/homunculus/today", dict(p.split("=") for p in query.split("&")),
                                    {"Authorization": "Bearer " + self.token}, b"", "application/json")
        self.assertEqual(st, 200, out)
        return out

    def sign_in(self, subject):
        return self.ok("POST", "/api/auth/dev", {"subject": subject}, token="")["token"]

    def aid(self, token=None):
        return self.app.authenticate({"Authorization": "Bearer " + (token or self.token)})["id"]

    def profile(self, token=None):
        """The export answers once the profile holds something."""
        self.ok("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"}, token=token)

    def subscribe(self, endpoint=END, **kw):
        return self.ok("POST", "/api/me/push-subscriptions", {"endpoint": endpoint, "keys": KEYS}, expect=201, **kw)

    def set_up(self, at="08:00", seen="2026-03-02", endpoint=END, token=None):
        self.ok("PUT", "/api/me/reminder", {"at": at, "on": True}, token=token)
        self.subscribe(endpoint, token=token)
        self.app.db.x("UPDATE reminder SET seen_on = ? WHERE account_id = ?", (seen, self.aid(token)))

    def due(self, when):
        return [a["id"] for a, _ in push.due(self.app.db, utc(when))]

    def test_the_routes(self):
        first = self.ok("GET", "/api/me/reminder")
        self.assertEqual((first["at"], first["on"], first["tz"], first["vapid_public_key"], first["subscriptions"]),
                         ("19:00", False, "UTC", None, []))
        self.assertFalse(first["saved"])
        self.assertIsNone(self.app.db.one("SELECT 1 FROM reminder"))     # asking writes nothing
        self.assertEqual(self.ok("PUT", "/api/me/reminder", {"at": "07:30", "on": True})["at"], "07:30")
        self.assertEqual(self.ok("PUT", "/api/me/reminder", {"on": False})["at"], "07:30")    # what is not given stays
        self.assertFalse(self.ok("PUT", "/api/me/reminder", {"at": "21:05"})["on"])
        for bad in ({"at": "24:00"}, {"at": "7:30"}, {"at": 730}, {"on": "yes"}):
            self.ok("PUT", "/api/me/reminder", bad, expect=400)
        made = self.subscribe()
        self.assertEqual((made["channel"], made["endpoint"], made["last_success_at"]), ("webpush", END, None))
        self.assertNotIn("auth", made)
        self.assertEqual(self.subscribe()["id"], made["id"])             # the same device twice is one row
        self.ok("POST", "/api/me/push-subscriptions", {"channel": "apns", "endpoint": "a-phone-token"}, expect=201)
        for bad in ({"endpoint": "http://push.invalid/x", "keys": KEYS}, {"endpoint": END}, {"keys": KEYS},
                    {"endpoint": END, "channel": "pigeon", "keys": KEYS}):
            self.ok("POST", "/api/me/push-subscriptions", bad, expect=400)
        self.ok("DELETE", "/api/me/push-subscriptions", {"endpoint": END})
        self.ok("DELETE", "/api/me/push-subscriptions", {"endpoint": END}, expect=404)
        self.assertEqual([s["channel"] for s in self.ok("GET", "/api/me/reminder")["subscriptions"]], ["apns"])
        for method, path in (("GET", "/api/me/reminder"), ("PUT", "/api/me/reminder"), ("GET", "/api/me/reminder.ics"),
                             ("POST", "/api/me/push-subscriptions"), ("DELETE", "/api/me/push-subscriptions")):
            self.ok(method, path, expect=401, token="")

    def test_a_subscription_is_the_accounts_own(self):
        self.set_up()
        other = self.sign_in("other")
        self.profile(other)
        self.assertEqual(self.ok("GET", "/api/me/reminder", token=other)["subscriptions"], [])
        self.ok("DELETE", "/api/me/push-subscriptions", {"endpoint": END}, expect=404, token=other)
        self.assertNotIn("reminder", self.ok("GET", "/api/me/export", token=other))
        self.assertEqual(len(self.ok("GET", "/api/me/reminder")["subscriptions"]), 1)
        # the same device subscribes under the next account: that account has it, the first no longer does
        self.subscribe(token=other)
        self.assertEqual(self.ok("GET", "/api/me/reminder")["subscriptions"], [])
        self.assertEqual(len(self.ok("GET", "/api/me/reminder", token=other)["subscriptions"]), 1)

    def test_due_at_the_local_minute_in_two_time_zones(self):
        east = self.sign_in("east")
        self.app.db.x("UPDATE account SET tz = ? WHERE id = ?", ("Asia/Kolkata", self.aid(east)))        # +5:30
        self.app.db.x("UPDATE account SET tz = ? WHERE id = ?", ("America/New_York", self.aid()))         # -5, -4
        self.set_up(token=east, endpoint=END + "e")
        self.set_up()
        e, w = self.aid(east), self.aid()
        self.assertEqual(self.due("2026-03-03T02:29:00"), [])
        self.assertEqual(self.due("2026-03-03T02:30:00"), [e])
        self.assertEqual(self.due("2026-03-03T03:44:00"), [e])
        self.assertEqual(self.due("2026-03-03T03:45:00"), [])
        self.assertEqual(self.due("2026-03-03T12:59:00"), [])
        self.assertEqual(self.due("2026-03-03T13:00:00"), [w])
        self.app.db.x("UPDATE reminder SET seen_on = '2026-03-08'")
        self.assertEqual(self.due("2026-03-09T11:59:00"), [])          # the clocks changed: 08:00 is 12:00 UTC
        self.assertEqual(self.due("2026-03-09T12:00:00"), [w])

    def test_a_time_before_midnight_is_still_due_after_it(self):
        self.set_up(at="23:30")
        (account, day), = push.due(self.app.db, utc("2026-03-04T00:10:00"))
        self.assertEqual(day, "2026-03-03")

    def test_a_time_the_clocks_skip_is_sent_at_the_next_minute_there_is(self):
        self.app.db.x("UPDATE account SET tz = ? WHERE id = ?", ("America/New_York", self.aid()))
        for at in ("02:00", "02:30"):                                   # neither exists on 8 March 2026
            self.set_up(at=at, seen="2026-03-07")
            self.assertEqual(self.due("2026-03-08T06:59:00"), [], at)
            (account, day), = push.due(self.app.db, utc("2026-03-08T07:00:00"))     # 03:00 in New York
            self.assertEqual(day, "2026-03-08")

    def test_runs_75_minutes_apart_do_not_miss_a_reminder(self):
        self.set_up()
        self.assertEqual(self.due("2026-03-03T07:59:59"), [])
        self.assertEqual(self.due("2026-03-03T09:00:00"), [self.aid()])

    def test_an_overlapping_run_does_not_send_again(self):
        self.set_up()
        now, db, second = utc("2026-03-03T08:00:00"), self.app.db, push.RecordingSender()

        class Overlapped(push.RecordingSender):
            def send(self, s, m):
                push.remind(db, second, now)                            # another run, while this one sends
                super().send(s, m)
        first = Overlapped()
        push.remind(db, first, now)
        self.assertEqual((len(first.sent), second.sent), (1, []))

    def test_a_day_that_could_not_be_sent_is_given_back(self):
        self.set_up()
        self.app.db.x("UPDATE reminder SET sent_on = '2026-03-02'")

        class Dead(push.RecordingSender):
            def send(self, s, m):
                raise OSError("gone")
        with self.assertLogs("examrunner.push", "ERROR"):
            self.assertEqual(push.remind(self.app.db, Dead(), utc("2026-03-03T08:00:00")), [])
        self.assertEqual(self.app.db.one("SELECT sent_on FROM reminder")["sent_on"], "2026-03-02")
        self.assertEqual(self.due("2026-03-03T08:05:00"), [self.aid()])

    def test_a_daily_plan_with_other_columns_is_not_read(self):
        self.set_up()
        self.app.db.x("CREATE TABLE daily_plan (account_id INTEGER, local_date TEXT, completed_at TEXT)")
        self.assertEqual(self.due("2026-03-03T08:00:00"), [self.aid()])

    def test_no_thanks_ends_the_invitation(self):
        def invited():
            return self.ok_query("done=hand,reveal")["invitation"]
        self.assertEqual(invited()["reason"], "reminder")
        self.ok("PUT", "/api/me/reminder", {"on": False})                # no row before it
        self.assertTrue(self.ok("GET", "/api/me/reminder")["saved"])
        self.assertNotEqual((invited() or {}).get("reason"), "reminder")

    def test_the_cadence_thins_after_a_lapse_then_stops(self):
        self.set_up(seen="2026-01-01")
        start = dt.date(2026, 1, 1)
        sent = [n for n in range(0, 200) if self.due("%sT08:00:00" % (start + dt.timedelta(days=n)))]
        self.assertEqual(sent, [0, 1, 2, 4, 6, 14, 21, 28, 60, 90])
        self.ok("GET", "/api/me/reminder")                              # the person returns: daily again
        self.assertEqual(self.due("%sT08:00:00" % (dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=1))),
                         [self.aid()])

    def test_not_due_when_off_without_a_device_or_when_the_day_is_done(self):
        when = "2026-03-03T08:00:00"
        self.ok("PUT", "/api/me/reminder", {"at": "08:00", "on": True})
        self.assertEqual(self.due(when), [])                            # nothing to send to
        self.set_up()
        self.assertEqual(self.due(when), [self.aid()])
        self.ok("PUT", "/api/me/reminder", {"on": False})
        self.app.db.x("UPDATE reminder SET seen_on = '2026-03-02'")
        self.assertEqual(self.due(when), [])
        self.ok("PUT", "/api/me/reminder", {"on": True})
        self.app.db.x("UPDATE reminder SET seen_on = '2026-03-02'")
        self.app.db.x("CREATE TABLE daily_plan (account_id INTEGER, date TEXT, completed_at TEXT)")
        self.app.db.x("INSERT INTO daily_plan VALUES (?, '2026-03-03', NULL)", (self.aid(),))
        self.assertEqual(self.due(when), [self.aid()])
        self.app.db.x("UPDATE daily_plan SET completed_at = 'x'")
        self.assertEqual(self.due(when), [])

    def test_the_sender_receives_what_remind_sends(self):
        self.set_up()
        self.subscribe(END + "2")
        recorded = push.sender(self.app.cfg)
        self.assertIsInstance(recorded, push.RecordingSender)
        (account, sent), = push.remind(self.app.db, recorded, utc("2026-03-03T08:00:00"))
        self.assertEqual([s["endpoint"] for s, _ in recorded.sent], [END, END + "2"])
        self.assertEqual({(m["title"], m["body"]) for _, m in recorded.sent},
                         {(push.TEXT["title"], push.TEXT["body"])})
        self.assertNotRegex(push.TEXT["body"], r"\d")                   # no score in it
        self.assertEqual(push.remind(self.app.db, recorded, utc("2026-03-03T08:05:00")), [])    # once a day
        self.assertEqual(self.app.db.one("SELECT count(last_success_at) AS n FROM push_subscription")["n"], 0)
        real = Delivering()
        push.remind(self.app.db, real, utc("2026-03-04T08:00:00"))
        self.assertEqual(self.app.db.one("SELECT count(last_success_at) AS n FROM push_subscription")["n"], 2)

    def test_one_dead_device_does_not_stop_the_others(self):
        self.set_up()
        self.subscribe(END + "2")

        class Half(push.RecordingSender):
            def send(self, s, m):
                if s["endpoint"] == END:
                    raise OSError("gone")
                super().send(s, m)
        half = Half()
        with self.assertLogs("examrunner.push", "ERROR"):
            push.remind(self.app.db, half, utc("2026-03-03T08:00:00"))
        self.assertEqual([s["endpoint"] for s, _ in half.sent], [END + "2"])

    def test_the_command(self):
        now = dt.datetime.now(dt.timezone.utc)
        self.set_up(at=now.strftime("%H:%M"), seen=now.date().isoformat())
        recorded = push.RecordingSender()

        def run(*args):
            out = io.StringIO()
            with mock.patch.dict(os.environ, {"MC_DB": self.app.cfg.db_path}), \
                    mock.patch.object(sys, "argv", ["examrunner", "remind", *args]), \
                    mock.patch.object(push, "sender", lambda cfg: recorded), contextlib.redirect_stdout(out):
                with self.assertRaises(SystemExit) as e:
                    runpy.run_module("examrunner", run_name="__main__")
            self.assertEqual(e.exception.code, 0)
            return out.getvalue()
        self.assertIn("1 due", run("--dry-run"))
        self.assertEqual(recorded.sent, [])
        self.assertIsNone(self.app.db.one("SELECT sent_on FROM reminder")["sent_on"])
        self.assertIn("1 reminded, 1 messages recorded, none sent", run())
        self.assertEqual(len(recorded.sent), 1)
        self.assertIn("0 reminded", run())

    def test_the_calendar_file(self):
        self.ok("PUT", "/api/me/reminder", {"at": "06:45", "on": False})
        out = self.ok("GET", "/api/me/reminder.ics")
        self.assertEqual(out["_type"], "text/calendar; charset=utf-8")
        text = out["_text"]
        self.assertTrue(text.endswith("\r\n"))
        self.assertNotIn("\n", text.replace("\r\n", ""))
        open_, fields = [], {}
        for line in text.split("\r\n")[:-1]:
            self.assertLessEqual(len(line.encode()), 75, line)
            name, value = line.split(":", 1)
            if name == "BEGIN":
                open_.append(value)
            elif name == "END":
                self.assertEqual(open_.pop(), value)
            else:
                fields.setdefault((open_[-1], name), value)
        self.assertEqual(open_, [])
        self.assertRegex(fields["VEVENT", "DTSTART"], r"^\d{8}T064500$")   # floating: the calendar's own time
        self.assertEqual(fields["VEVENT", "RRULE"], "FREQ=DAILY")
        self.assertTrue(fields["VEVENT", "UID"] and fields["VEVENT", "DTSTAMP"])
        self.assertEqual(fields["VALARM", "TRIGGER"], "PT0S")

    def test_a_long_calendar_line_is_folded(self):
        self.app.cfg.ui_url = "https://a-long-preview-name-for-the-site.example.invalid/" + "\u00e9/" * 40 + "live.html"
        text = self.ok("GET", "/api/me/reminder.ics")["_text"]
        for line in text.split("\r\n"):
            self.assertLessEqual(len(line.encode()), 75, line)
        self.assertIn("\r\nURL:%s\r\n" % self.app.cfg.ui_url, text.replace("\r\n ", ""))

    def test_export_bundle_and_deletion_with_the_account(self):
        self.set_up()
        self.profile()
        out = self.ok("GET", "/api/me/export")["reminder"]
        self.assertEqual((out["at"], out["on"], [s["endpoint"] for s in out["subscriptions"]]), ("08:00", True, [END]))
        self.assertNotIn(KEYS["auth"], json.dumps(out))
        d = H.tempdir(self)
        bundled = os.path.join(d, "bundle")
        bundle.export_bundle(bundled, runner=self.app.cfg.db_path)
        with mock.patch.object(socket, "getaddrinfo", socket._socket.getaddrinfo):
            target = H.pg_database() if H.PG_ALL else os.path.join(d, "r.sqlite")
        bundle.import_bundle(bundled, runner=target)
        db = DB(target)
        self.addCleanup(db.close)
        self.assertEqual(db.one("SELECT auth FROM push_subscription")["auth"], KEYS["auth"])
        self.assertEqual(db.one("SELECT at_time FROM reminder")["at_time"], "08:00")
        aid = self.aid()
        for t in ("auth_session", "identity"):
            self.app.db.x("DELETE FROM %s WHERE account_id = ?" % t, (aid,))
        self.app.db.x("DELETE FROM account WHERE id = ?", (aid,))
        for t in ("reminder", "push_subscription"):
            self.assertEqual(self.app.db.one("SELECT count(*) AS n FROM %s" % t)["n"], 0, t)


class InstalledApp(unittest.TestCase):
    def test_the_manifest_and_what_the_worker_keeps(self):
        with open(os.path.join(UI, "manifest.webmanifest"), encoding="utf-8") as f:
            m = json.load(f)
        self.assertEqual((m["name"], m["display"], m["start_url"], m["scope"]),
                         ("MatrixConformity", "standalone", "./live.html", "./"))
        for icon in m["icons"]:
            with open(os.path.join(UI, icon["src"]), "rb") as f:
                head = f.read(24)
            if icon["type"] == "image/png":
                self.assertEqual("%dx%d" % (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")),
                                 icon["sizes"])
        with open(os.path.join(UI, "sw.js"), encoding="utf-8") as f:
            sw = f.read()
        kept = re.findall(r'"((?:fonts|icons)/[^"]+|manifest\.webmanifest)"', sw)
        kept += ["../../modules/visualizer/renderer/%s.js" % n for n in
                 ("embed", "renderer", "gl", "geometry", "eye_moon_pattern", "homunculus")]
        for rel in kept:
            self.assertTrue(os.path.isfile(os.path.join(UI, rel)), rel)
        shaders = os.listdir(os.path.join(H.REPO, "modules", "visualizer", "shaders"))
        for name in shaders:
            self.assertIn('"%s"' % name[:-len(".glsl")], sw)


if __name__ == "__main__":
    unittest.main()
