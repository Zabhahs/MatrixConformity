"""The Homunculus's day from the server's data (examrunner/homunculus.py).
Run from server/: python3 -m unittest tests.test_homunculus_guide -v"""
import json
import types
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import homunculus, journal
from examrunner.app import App

ROUTE = "/api/me/homunculus/today"


class Guide(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        _, out = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "guest"}', "application/json")
        self.auth = {"Authorization": "Bearer " + out["token"]}

    def req(self, **query):
        return types.SimpleNamespace(account=self.app.authenticate(self.auth), query=query)

    def test_an_empty_profile_on_the_first_day(self):
        out = homunculus.guide_today(self.app, self.req())
        self.assertEqual(out["state"], "arrival")
        self.assertTrue(out["lines"] and out["idle"]["line"])
        self.assertIsNone(out["invitation"])

    def test_the_hand_the_page_reports(self):
        out = homunculus.guide_today(self.app, self.req(seconds="4,4,20"))
        self.assertEqual(out["state"], "after_hand")
        self.assertIn("hand_reaction", [l["slot"] for l in out["lines"]])
        for bad in ("x", "nan", "-1", ""):
            self.assertEqual(homunculus.guide_today(self.app, self.req(seconds=bad))["state"], "arrival", bad)

    def test_reveal_and_todays_journal_entry(self):
        self.assertEqual(homunculus.guide_today(self.app, self.req(done="hand,reveal"))["state"], "after_reveal")
        journal.add_entry(self.app.db, self.req().account["id"], "A line.")
        self.assertEqual(homunculus.guide_today(self.app, self.req(done="hand,reveal"))["state"], "done")

    def test_the_written_entry_is_found_behind_newer_ones_of_other_kinds(self):
        aid = self.req().account["id"]
        journal.add_entry(self.app.db, aid, "A line.")
        for n in range(20):
            journal.add_entry(self.app.db, aid, "Because.", "explanation", str(n))
        self.assertEqual(homunculus.guide_today(self.app, self.req(done="hand,reveal"))["state"], "done")

    def test_nothing_is_said_of_what_is_new(self):
        out = homunculus.guide_today(self.app, self.req(done="hand,reveal"))
        self.assertEqual([l["slot"] for l in out["lines"]], ["greeting"])

    def test_the_day_holds_screen_fields_only(self):
        screen = {"groups": {"next": [{"id": "A", "title": "T", "text": "Words.", "score": 7, "symbols": []}]}}
        with mock.patch.object(self.app.store, "snapshot", return_value={"modules": {}}), \
                mock.patch.object(homunculus.outputs, "gathered"), mock.patch.object(homunculus.outputs, "insights_full"), \
                mock.patch.object(homunculus.outputs, "insights_screen", return_value=screen), \
                mock.patch.object(homunculus.lines, "today", side_effect=lambda day: day):
            day = homunculus.guide_today(self.app, self.req())
        self.assertEqual(day["insights"], [{"id": "A", "title": "T", "text": "Words."}])
        self.assertNotIn("name", day)

    def test_the_route(self):
        status, out = self.app.dispatch("GET", ROUTE, {}, self.auth, b"", "")
        self.assertEqual(status, 200, out)
        self.assertEqual(out["state"], "arrival")
        self.assertNotIn("score", json.dumps(out))
        self.assertEqual(self.app.dispatch("GET", ROUTE, {}, {}, b"", "")[0], 401)


if __name__ == "__main__":
    unittest.main()
