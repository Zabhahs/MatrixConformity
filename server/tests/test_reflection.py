"""Reflection (examrunner/reflection.py): today's exercise and keeping a completed one as a journal entry.
Run from server/: python3 -m unittest tests.test_reflection -v"""
import datetime as dt
import json
import re
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import journal, reflection
from examrunner.app import App
from intake.core import iso_utc
from reflection import select

METHOD = re.compile(r"\b(?:DBT|CBT|ABA|ACT|(?i:therapy|treatment))\b")


class Reflection(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.token = self.sign_in("writer")

    def ok(self, method, path, body=None, expect=200, token=None):
        tok = self.token if token is None else token
        st, out = self.app.dispatch(method, path, {}, {"Authorization": "Bearer " + tok} if tok else {},
                                    json.dumps(body).encode() if body is not None else b"", "application/json")
        self.assertEqual(st, expect, out)
        return out

    def sign_in(self, subject):
        return self.ok("POST", "/api/auth/dev", {"subject": subject}, token="")["token"]

    def today(self, **kw):
        return self.ok("GET", "/api/me/reflection/today", **kw)

    def body(self, exercise, op="op-1"):
        answers = {}
        for s in exercise["steps"]:
            for f in s["fields"]:
                answers[f["name"]] = {"list": ["walk", "", "tea"], "scale": "7"}.get(f["kind"], "the garden")
        return {"exercise_id": exercise["id"], "answers": answers, "op_id": op}

    def entries(self, **kw):
        return self.ok("GET", "/api/me/journal", **kw)["entries"]

    def test_a_new_account_is_offered_an_exercise(self):
        out = self.today()
        self.assertEqual(sorted(out), ["done_today", "exercise"])
        self.assertFalse(out["done_today"])
        self.assertEqual(sorted(out["exercise"]), ["id", "minutes", "reason", "steps", "title"])
        self.assertTrue(select.offerable(out["exercise"]["id"]))

    def test_a_completed_exercise_is_one_journal_entry_listed_and_exported(self):
        x = self.today()["exercise"]
        e = self.ok("POST", "/api/me/reflection", self.body(x), expect=201)
        self.assertEqual((e["kind"], e["exercise_id"], e["ref"], e["title"]), ("reflection", x["id"], "op-1", x["title"]))
        self.assertIn(x["steps"][0]["prompt"], e["text"])
        self.assertIn("- walk\n- tea", e["text"])
        again = self.ok("POST", "/api/me/reflection", self.body(x))
        self.assertEqual(again["id"], e["id"])
        self.assertEqual([r["id"] for r in self.entries()], [e["id"]])
        self.assertEqual([r["exercise_id"] for r in self.ok("GET", "/api/me/export")["journal"]], [x["id"]])
        self.assertTrue(self.today()["done_today"])

    def test_yesterdays_exercise_does_not_count_as_today(self):
        x = self.today()["exercise"]
        self.ok("POST", "/api/me/reflection", dict(self.body(x), at="2020-01-01T10:00:00Z"), expect=201)
        self.assertFalse(self.today()["done_today"])

    def test_what_cannot_be_kept(self):
        x = self.today()["exercise"]
        closed = next(i for i in select.EXERCISES if not select.offerable(i))
        for bad in (dict(self.body(x), exercise_id="nothing"), dict(self.body(x), exercise_id=closed),
                    dict(self.body(x), answers={}), dict(self.body(x), answers="text"),
                    dict(self.body(x), answers={x["steps"][0]["fields"][0]["name"]: {"a": 1}})):
            self.ok("POST", "/api/me/reflection", bad, expect=400)
        self.assertEqual(self.entries(), [])

    def test_insights_are_read_only_while_a_row_but_the_default_is_approved(self):
        off = [dict(r, status="approved" if "none_of_the_above" in r["when"] else "proposed")
               for r in select.MAPPING["rows"]]
        with mock.patch.dict(select.MAPPING, rows=off), \
                mock.patch.object(reflection, "_insights", side_effect=KeyError("broken")) as read:
            self.assertEqual(self.today()["exercise"]["reason"], "row-27")
        self.assertFalse(read.called)
        with mock.patch.object(reflection, "_insights", return_value=["RAADSR-TOTAL"]):
            self.assertEqual(self.today()["exercise"]["reason"], "row-7")

    def take(self, observed, total):
        """A RAADS-R take in the profile, observed at that instant."""
        uid = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        with self.app.store.batch() as s:
            s.append(uid, "raadsr", {"observation": {"observation_id": "r-%s" % total, "observed_at": iso_utc(observed),
                                                     "source": "in_app"}, "values": {"raadsr.total": total}})

    def test_the_day_is_chosen_from_what_was_known_when_it_began(self):
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        midnight = now.replace(hour=0, minute=0, second=0)
        first = self.today()["exercise"]
        self.take(midnight, 150)    # a questionnaire finished today
        self.assertEqual(self.today()["exercise"], first)
        self.assertEqual(first["reason"], "row-27")
        self.take(midnight - dt.timedelta(seconds=1), 151)    # one finished yesterday
        self.assertEqual(self.today()["exercise"]["reason"], "row-7")

    def test_the_day_begins_at_the_persons_midnight(self):
        self.assertEqual(reflection._began({"tz": "America/New_York"}, "2026-12-28"), "2026-12-28T04:59:59Z")
        self.assertEqual(reflection._began({"tz": None}, "2026-12-28"), "2026-12-27T23:59:59Z")

    def test_yesterdays_page_that_arrives_today_does_not_move_the_choice(self):
        fired = mock.patch.object(reflection, "_insights", return_value=["RAADSR-TOTAL", "QCAE-PT-LOW"])
        two = [dict(r, status="approved") if r["id"] == "row-23" else r for r in select.MAPPING["rows"]]
        with fired, mock.patch.dict(select.MAPPING, rows=two):    # a second row on, so there is another to move to
            first = self.today()["exercise"]
            yesterday = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)
            self.ok("POST", "/api/me/reflection", dict(self.body(first), at=iso_utc(yesterday)), expect=201)
            self.assertEqual(self.today()["exercise"], first)
            self.app.db.x("UPDATE journal_entry SET created_at = ?", (iso_utc(yesterday),))    # kept yesterday
            self.assertNotEqual(self.today()["exercise"]["id"], first["id"])

    def test_a_value_that_is_not_text_or_a_number_names_its_field(self):
        x = self.today()["exercise"]
        name = x["steps"][0]["fields"][0]["name"]
        for bad in (True, None, float("nan"), float("inf"), {"a": 1}, [True], [["a"]], [{"a": 1}], [None]):
            out = self.ok("POST", "/api/me/reflection", dict(self.body(x), answers={name: bad}), expect=400)
            self.assertIn(name, out["error"], bad)
        self.assertEqual(self.entries(), [])
        self.ok("POST", "/api/me/reflection", dict(self.body(x), answers={name: [1, 2.5, 10 ** 400]}), expect=201)

    def test_nul_characters_count_as_nothing(self):
        x = self.today()["exercise"]
        name = x["steps"][0]["fields"][0]["name"]
        for empty in ("\x00\x00", ["\x00", " \x00 "]):
            self.ok("POST", "/api/me/reflection", dict(self.body(x), answers={name: empty}), expect=400)
        a = self.ok("POST", "/api/me/reflection", self.body(x, op="\x00"), expect=201)
        b = self.ok("POST", "/api/me/reflection", self.body(x, op="\x00\x00"), expect=201)
        self.assertNotEqual(a["id"], b["id"])

    def test_a_deeply_nested_body_is_bad_json(self):
        st, out = self.app.dispatch("POST", "/api/me/reflection", {}, {"Authorization": "Bearer " + self.token},
                                    b"[" * 100000, "application/json")
        self.assertEqual((st, out), (400, {"error": "body must be JSON"}))

    def test_no_method_is_named(self):
        x = self.today()["exercise"]
        shown = [x] + [select._screen(e, "r") for i, e in select.EXERCISES.items() if select.offerable(i)]
        text = json.dumps(shown)
        self.assertIsNone(METHOD.search(text))
        self.assertNotIn('"family"', text)
        self.assertNotIn('"source', text)

    def test_another_account_never_sees_it(self):
        x = self.today()["exercise"]
        self.ok("POST", "/api/me/reflection", self.body(x), expect=201)
        other = self.sign_in("other")
        self.assertFalse(self.today(token=other)["done_today"])
        self.assertEqual(self.entries(token=other), [])
        aid = self.app.authenticate({"Authorization": "Bearer " + other})["id"]
        self.assertEqual(journal.export(self.app.db, aid), {})    # what the export route puts under `journal`
        self.ok("POST", "/api/me/reflection", self.body(x), expect=201, token=other)    # the same op_id is its own
        self.ok("GET", "/api/me/reflection/today", expect=401, token="")


if __name__ == "__main__":
    unittest.main()
