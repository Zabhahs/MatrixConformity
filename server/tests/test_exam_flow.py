"""Answers that can be changed, replayed and resumed: save-as-you-go, the whole-session read, the cursor, the
open-session list, branch changes that hide answers, and Finish refused while questions remain
(docs/research/daily-practice/exam-flow.md, 3.3 and 4.1).
Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import os
import shutil
import threading
import time
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import db as dbmod
from examrunner.app import App
from examrunner.db import DB, VERSION_TABLE, dumps, loads
from examrunner.runner import Runner, _sequence, now_iso
from uprofile import adapter

DECISIONS = {"qcae19-raadsr6": "ask_once"}  # qcae 19 also answers raadsr 6, with a before-16 part


def t(n):
    """Client times that sort in order."""
    return "2026-03-01T10:00:%02dZ" % n


class Base(unittest.TestCase):
    def setUp(self):
        tmp = H.tempdir(self)
        cfg = H.config(tmp)
        path = os.path.join(tmp, "decisions.json")
        with open(path, "w") as f:
            json.dump(DECISIONS, f)
        cfg.consistency_decisions = path
        self.app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.token = self.sign_in("flow")
        self.ops = 0

    def sign_in(self, subject):
        st, out = self.app.dispatch("POST", "/api/auth/dev", {}, {}, json.dumps({"subject": subject}).encode(), "application/json")
        self.assertEqual(st, 200, out)
        return out["token"]

    def call(self, method, path, body=None, query=None, token=None):
        tok = self.token if token is None else token
        headers = {"Authorization": "Bearer " + tok} if tok else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    def new_session(self, exams, token=None):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": exams}, token=token)
        self.assertEqual(st, 201, xs)
        return xs["session_id"]

    def script(self, sid):
        st, out = self.call("GET", "/api/exam-sessions/%s/script" % sid)
        self.assertEqual(st, 200, out)
        return out

    def item(self, sid, exam, item):
        return next(i for i in self.script(sid)["items"] if i["exam"] == exam and i["item"] == item)

    def put(self, sid, exam, item, body, expect=200):
        body = dict(body)
        self.ops += 1
        body.setdefault("op_id", "op-%d" % self.ops)
        st, out = self.call("PUT", "/api/exam-sessions/%s/answers/%s/%s" % (sid, exam, item), body)
        self.assertEqual(st, expect, out)
        return out

    def state(self, sid):
        st, out = self.call("GET", "/api/exam-sessions/%s" % sid)
        self.assertEqual(st, 200, out)
        return out

    def row(self, sid, exam, item):
        return self.app.db.one("SELECT * FROM answer WHERE session_id = ? AND exam = ? AND item = ?", (sid, exam, item))

    def count(self, sid, exam, item):
        return self.app.db.one("SELECT count(*) FROM answer WHERE session_id = ? AND exam = ? AND item = ?",
                               (sid, exam, item))[0]

    def aid(self):
        return self.app.db.one("SELECT id FROM account ORDER BY id LIMIT 1")[0]

    def row_of_session(self, sid):
        return self.app.db.one("SELECT * FROM exam_session WHERE id = ?", (sid,))

    def valid(self, it, n=0):
        """An answer the item accepts."""
        r = it["response"]
        if r.get("options"):
            return r["options"][n % len(r["options"])]["value"]
        if r["type"] in ("integer", "number", "unanchored"):
            lo, hi = r.get("min", 0), r.get("max", 20)
            return int(lo + (n * 7) % (hi - lo + 1))
        return {"date": "2000-01-01", "time": "12:00"}.get(r["type"], "an answer")

    def answer_all(self, sid, skip=False):
        """Answer (or skip) every item on the path until none is left."""
        for _ in range(2000):
            st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
            if nxt["done"]:
                return
            q = nxt["question"]
            if skip:
                self.put(sid, q["exam"], q["item"], {"skip": True, "client_at": now_iso()})
            else:
                body = {"answer": self.valid(q), "client_at": now_iso()}
                if q.get("part_b"):
                    body["before_16"] = "Yes"
                self.put(sid, q["exam"], q["item"], body)
        self.fail("the path did not end")

    def pasqb_session(self, pole="E"):
        sid = self.new_session(["pasqb"])
        self.put(sid, "pasqb", "primd1", {"answer": pole, "client_at": t(1)})
        return sid


class Navigation(Base):
    def test_change_earlier_answer(self):  # 1
        sid = self.new_session(["qcae"])
        for n, i in enumerate(("1", "2", "3")):
            self.put(sid, "qcae", i, {"answer": 1, "client_at": t(n)})
        before = self.state(sid)["progress"]
        out = self.put(sid, "qcae", "1", {"answer": 4, "client_at": t(10)})
        self.assertEqual(out["saved"]["revision"], 2)
        self.assertEqual(out["saved"]["answer"], 4)
        self.assertFalse(out["superseded"])
        self.assertEqual(self.item(sid, "qcae", "1")["state"], {"answered": True, "skipped": False, "answer": 4,
                                                                 "before_16": None, "revision": 2})
        self.assertEqual(self.state(sid)["progress"]["answered"], before["answered"])
        self.assertEqual(out["session"]["progress"]["answered"], 3)

    def test_post_answers_accepts_revisit(self):  # 2
        sid = self.new_session(["qcae"])
        st, first = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "qcae", "item": "1", "answer": 1})
        self.assertEqual(st, 200, first)
        st, second = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "qcae", "item": "1", "answer": 3})
        self.assertEqual(st, 200, second)
        self.assertEqual(second["question"]["item"], first["question"]["item"])
        self.assertEqual(second["saved"]["answer"], 3)
        self.assertEqual(loads(self.row(sid, "qcae", "1")["answer"]), 3)

    def test_skip_then_answer(self):  # 3
        sid = self.new_session(["qcae"])
        self.put(sid, "qcae", "1", {"skip": True, "client_at": t(1)})
        self.assertEqual(self.row(sid, "qcae", "1")["skipped"], 1)
        self.assertEqual(self.state(sid)["progress"]["answered"], 1)
        self.put(sid, "qcae", "1", {"answer": 2, "client_at": t(2)})
        self.assertEqual(self.row(sid, "qcae", "1")["skipped"], 0)
        self.assertEqual(self.state(sid)["progress"]["answered"], 1)
        self.assertEqual(self.count(sid, "qcae", "1"), 1)

    def test_answer_then_skip(self):  # 4
        sid = self.new_session(["qcae"])
        self.put(sid, "qcae", "1", {"answer": 2, "client_at": t(1)})
        self.assertIn("1", self.app.runner.by_exam(self.aid(), sid)["qcae"])
        self.put(sid, "qcae", "1", {"skip": True, "client_at": t(2)})
        self.assertEqual(self.row(sid, "qcae", "1")["skipped"], 1)
        self.assertNotIn("qcae", self.app.runner.by_exam(self.aid(), sid))

    def test_merged_edit_rewrites_answers_for(self):  # 5
        sid = self.new_session(["qcae", "raadsr"])
        self.assertEqual(self.item(sid, "qcae", "19")["answers_for"], ["raadsr.6"])
        self.put(sid, "qcae", "19", {"answer": 2, "before_16": "Yes", "client_at": t(1)})
        self.assertEqual(loads(self.row(sid, "raadsr", "6")["answer"]), 2)
        self.put(sid, "qcae", "19", {"answer": 4, "before_16": "Yes", "client_at": t(2)})
        a, b = self.row(sid, "qcae", "19"), self.row(sid, "raadsr", "6")
        self.assertEqual((loads(a["answer"]), loads(b["answer"])), (4, 4))
        self.assertEqual(b["via"], "qcae.19")
        self.assertEqual(a["answered_at"], b["answered_at"])
        self.assertEqual(b["revision"], 2)

    def test_part_b_round_trip(self):  # 6
        sid = self.new_session(["qcae", "raadsr"])
        self.put(sid, "qcae", "19", {"answer": 3, "before_16": "Yes", "client_at": t(1)})
        self.assertEqual(self.item(sid, "qcae", "19")["state"]["before_16"], "Yes")
        out = self.put(sid, "qcae", "19", {"answer": 3, "before_16": "No", "client_at": t(2)})
        self.assertEqual(out["saved"]["before_16"], "No")
        self.assertEqual(out["saved"]["revision"], 2)
        self.assertEqual(self.item(sid, "qcae", "19")["state"]["before_16"], "No")
        self.put(sid, "qcae", "19", {"answer": 3, "before_16": "Maybe", "client_at": t(3)}, expect=400)

    def test_unknown_round_trip(self):  # 7
        sid = self.new_session(["anima_animus"])
        self.assertTrue(self.item(sid, "anima_animus", "presentation")["response"]["allow_unknown"])
        self.put(sid, "anima_animus", "presentation", {"answer": "unknown", "client_at": t(1)})
        st = self.item(sid, "anima_animus", "presentation")["state"]
        self.assertEqual((st["answered"], st["answer"]), (True, "unknown"))


class Branching(Base):
    def stored_poles(self, sid):
        return {r["item"] for r in self.app.db.q("SELECT item FROM answer WHERE session_id = ?", (sid,))}

    def visible(self, sid):
        return self.app.runner.by_exam(self.aid(), sid).get("pasqb", {})

    def test_show_if_flip_hides_and_reveals(self):  # 8
        sid = self.pasqb_session("E")
        self.put(sid, "pasqb", "E1", {"answer": self.valid(self.item(sid, "pasqb", "E1")), "client_at": t(2)})
        self.put(sid, "pasqb", "E2", {"answer": self.valid(self.item(sid, "pasqb", "E2")), "client_at": t(3)})
        self.assertEqual(self.state(sid)["progress"]["answered"], 3)
        out = self.put(sid, "pasqb", "primd1", {"answer": "I", "client_at": t(4)})
        self.assertEqual(out["session"]["frontier"], {"exam": "pasqb", "item": "primd2"})  # primd2 never answered
        self.put(sid, "pasqb", "primd2", {"answer": "R", "client_at": t(5)})
        self.put(sid, "pasqb", "primd3", {"answer": "A", "client_at": t(6)})
        nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)[1]
        self.assertEqual(nxt["question"]["item"], "I1")
        self.assertTrue({"E1", "E2"} <= self.stored_poles(sid))  # kept
        prog = self.state(sid)["progress"]
        self.assertEqual(prog["answered"], 3)  # primd1-3 only: E1 and E2 are hidden
        self.assertEqual(prog["total"], 39)  # the three poles and 36 variants of the new ones
        vis = self.visible(sid)
        self.assertNotIn("E1", vis)
        self.assertNotIn("E2", vis)
        self.assertEqual(set(vis), {"primd1", "primd2", "primd3"})
        self.assertNotIn("pasqb", self.app.runner.consistency_responses(self.aid(), sid))

    def test_show_if_flip_back_restores(self):  # 9
        sid = self.pasqb_session("E")
        a1 = self.valid(self.item(sid, "pasqb", "E1"), 1)
        self.put(sid, "pasqb", "E1", {"answer": a1, "client_at": t(2)})
        self.put(sid, "pasqb", "primd1", {"answer": "I", "client_at": t(3)})
        self.assertNotIn("E1", self.visible(sid))
        self.put(sid, "pasqb", "primd1", {"answer": "E", "client_at": t(4)})
        self.assertEqual(self.visible(sid)["E1"]["answer"], a1)
        self.assertEqual(self.item(sid, "pasqb", "E1")["state"]["answer"], a1)
        self.assertEqual(self.count(sid, "pasqb", "E1"), 1)

    def test_pasqb_scoring_ignores_hidden_twin(self):  # 10
        from exams import load
        from pas import observe
        sid = self.pasqb_session("E")
        e1 = self.valid(self.item(sid, "pasqb", "E1"), 1)
        self.put(sid, "pasqb", "E1", {"answer": e1, "client_at": t(2)})
        self.put(sid, "pasqb", "E2", {"answer": e1, "client_at": t(3)})
        self.put(sid, "pasqb", "primd1", {"answer": "I", "client_at": t(4)})
        self.answer_all(sid)  # every answer is the first option
        i1 = self.valid(self.item(sid, "pasqb", "I1"), 0)
        self.assertNotEqual(i1, e1)
        seen = []
        real = observe.score

        def spy(inp):
            seen.append(inp)
            return real(inp)

        from examrunner import pipeline as P
        job = P.score_pas

        def scorer_only(*a, **k):
            # Count only the scorer's own call. The session check's replay (it scores the answers again) and the
            # readings refresh at the finish (ProfileStore.refresh_readings opens the PAS take and so works the
            # readings out again) both run outside this wrapper, so the patched function is not counted there.
            # tests/test_readings_table.py holds the refresh.
            with mock.patch("pas.observe.score", side_effect=spy):
                return job(*a, **k)

        with mock.patch.object(P, "score_pas", scorer_only):
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        basic = [i["basic"] for i in seen if "basic" in i]
        self.assertEqual(len(basic), 1)
        order = {i["id"]: i["order"] for i in load("pasqb")["items"]}
        self.assertEqual(sorted(basic[0]["answers"], key=int), [str(n) for n in range(1, 37)])
        self.assertEqual(basic[0]["answers"][str(order["I1"])], i1)
        self.assertEqual(basic[0]["answers"][str(order["I2"])], i1)
        self.assertEqual(basic[0]["primitive_poles"]["ei"], "I")
        self.assertEqual(self.count(sid, "pasqb", "E1"), 1)  # kept in the store, not scored

    def test_pasqb_scoring_ignores_hidden_twin_that_comes_later(self):
        # In the scorer's answers a twin pair shares one position (E1 and I1 share order 1), and the answer put in
        # last wins it. The test above has the hidden E twins come before the shown I twins, so a scorer that let
        # them in would still be overwritten and the test would pass. Here the pole goes the other way: the hidden
        # I twins come after the shown E twins and would win the position if they were scored.
        from exams import load
        from pas import observe
        sid = self.new_session(["pasqb"])
        self.put(sid, "pasqb", "primd1", {"answer": "I", "client_at": t(1)})
        i1 = self.valid(self.item(sid, "pasqb", "I1"), 1)
        self.put(sid, "pasqb", "I1", {"answer": i1, "client_at": t(2)})
        self.put(sid, "pasqb", "I2", {"answer": i1, "client_at": t(3)})
        self.put(sid, "pasqb", "primd1", {"answer": "E", "client_at": t(4)})
        self.answer_all(sid)  # every answer is the first option
        e1 = self.valid(self.item(sid, "pasqb", "E1"), 0)
        self.assertNotEqual(i1, e1)
        seen = []
        real = observe.score

        def spy(inp):
            seen.append(inp)
            return real(inp)

        from examrunner import pipeline as P
        job = P.score_pas

        def scorer_only(*a, **k):
            with mock.patch("pas.observe.score", side_effect=spy):
                return job(*a, **k)

        with mock.patch.object(P, "score_pas", scorer_only):
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        basic = [i["basic"] for i in seen if "basic" in i]
        self.assertEqual(len(basic), 1)
        order = {i["id"]: i["order"] for i in load("pasqb")["items"]}
        self.assertEqual(basic[0]["answers"][str(order["E1"])], e1)
        self.assertEqual(basic[0]["answers"][str(order["E2"])], e1)
        self.assertEqual(basic[0]["primitive_poles"]["ei"], "E")
        self.assertEqual(self.count(sid, "pasqb", "I1"), 1)  # kept in the store, not scored

    def test_partner_presentation_hidden_after_orientation_change(self):  # 11
        sid = self.new_session(["anima_animus"])
        self.put(sid, "anima_animus", "orientation", {"answer": "bisexual", "client_at": t(1)})
        self.put(sid, "anima_animus", "partner_presentation",
                 {"answer": self.valid(self.item(sid, "anima_animus", "partner_presentation")), "client_at": t(2)})
        self.assertIn("partner_presentation", self.app.runner.by_exam(self.aid(), sid)["anima_animus"])
        self.put(sid, "anima_animus", "orientation", {"answer": "heterosexual", "client_at": t(3)})
        self.assertNotIn("partner_presentation", self.app.runner.by_exam(self.aid(), sid)["anima_animus"])
        self.assertEqual(self.count(sid, "anima_animus", "partner_presentation"), 1)


class Idempotency(Base):
    def test_replay_same_op_id(self):  # 12
        sid = self.new_session(["qcae"])
        body = {"answer": 2, "op_id": "same", "client_at": t(1)}
        a = self.put(sid, "qcae", "1", body)
        b = self.put(sid, "qcae", "1", body)
        self.assertEqual(a["saved"], b["saved"])
        self.assertEqual(b["saved"]["revision"], 1)
        self.assertFalse(b["superseded"])
        self.assertEqual(self.count(sid, "qcae", "1"), 1)

    def batch(self, sid, ops, expect=200):
        st, out = self.call("POST", "/api/exam-sessions/%s/answers:batch" % sid, {"ops": ops})
        self.assertEqual(st, expect, out)
        return out

    def test_batch_in_order(self):  # 13
        sid = self.new_session(["pasqb"])
        e1 = self.valid(self.item(sid, "pasqb", "E1"))
        out = self.batch(sid, [
            {"exam": "pasqb", "item": "primd1", "answer": "E", "op_id": "a", "client_at": t(1)},
            {"exam": "pasqb", "item": "E1", "answer": e1, "op_id": "b", "client_at": t(2)},
            {"exam": "pasqb", "item": "primd1", "answer": "I", "op_id": "c", "client_at": t(3)}])
        self.assertEqual([r["ok"] for r in out["results"]], [True, True, True])
        self.assertEqual([r["op_id"] for r in out["results"]], ["a", "b", "c"])
        self.assertEqual(loads(self.row(sid, "pasqb", "primd1")["answer"]), "I")
        self.assertEqual(self.count(sid, "pasqb", "E1"), 1)
        self.assertNotIn("E1", self.app.runner.by_exam(self.aid(), sid)["pasqb"])
        self.assertEqual(out["session"]["progress"]["answered"], 1)

    def test_batch_partial_failure(self):  # 14
        sid = self.new_session(["qcae"])
        out = self.batch(sid, [
            {"exam": "qcae", "item": "1", "answer": 1, "op_id": "a", "client_at": t(1)},
            {"exam": "qcae", "item": "2", "answer": 99, "op_id": "b", "client_at": t(2)},
            {"exam": "qcae", "item": "3", "answer": 2, "op_id": "c", "client_at": t(3)}])
        res = out["results"]
        self.assertEqual([r["ok"] for r in res], [True, False, True])
        self.assertEqual(res[1]["status"], 400)
        self.assertIn("error", res[1])
        self.assertEqual(self.count(sid, "qcae", "2"), 0)
        self.assertEqual(out["session"]["progress"]["answered"], 2)

    def test_older_client_at_superseded(self):  # 15
        sid = self.new_session(["qcae"])
        self.put(sid, "qcae", "1", {"answer": 4, "client_at": t(20)})
        out = self.put(sid, "qcae", "1", {"answer": 1, "client_at": t(10)})
        self.assertTrue(out["superseded"])
        self.assertEqual(out["saved"]["answer"], 4)
        self.assertEqual(loads(self.row(sid, "qcae", "1")["answer"]), 4)
        self.assertEqual(self.row(sid, "qcae", "1")["revision"], 1)
        newer = self.put(sid, "qcae", "1", {"answer": 2, "client_at": t(30)})
        self.assertFalse(newer["superseded"])
        self.assertEqual(newer["saved"]["answer"], 2)

    def test_off_path_item_accepted(self):  # 16
        sid = self.pasqb_session("E")
        out = self.put(sid, "pasqb", "I1", {"answer": self.valid(self.item(sid, "pasqb", "I1")), "client_at": t(2)})
        self.assertEqual(out["saved"]["revision"], 1)
        self.assertEqual(self.count(sid, "pasqb", "I1"), 1)
        self.assertNotIn("I1", self.app.runner.by_exam(self.aid(), sid)["pasqb"])
        self.assertEqual(self.state(sid)["progress"]["answered"], 1)

    def test_non_subject_or_unasked_item_refused(self):  # 17
        sid = self.new_session(["anima_animus", "qcae", "raadsr"])
        seq = loads(self.row_of_session(sid)["sequence"])
        observer = next(q for q in seq if q["respondent"] != "subject")
        self.put(sid, observer["exam"], observer["item"], {"answer": 1, "client_at": t(1)}, expect=404)
        unasked = next(q for q in seq if not q["asked"] and q["respondent"] == "subject")
        self.put(sid, unasked["exam"], unasked["item"], {"answer": 1, "client_at": t(1)}, expect=404)
        self.put(sid, "qcae", "nope", {"answer": 1, "client_at": t(1)}, expect=404)
        st, out = self.call("PUT", "/api/exam-sessions/xs-none/answers/qcae/1", {"answer": 1, "op_id": "x", "client_at": t(1)})
        self.assertEqual(st, 404)


class ProfileReadOnce(unittest.TestCase):
    """Inside one call that writes answers only the profile values are read once for each account and thread;
    nothing is kept after the call."""

    def test_one_read_in_a_call_and_none_kept(self):
        calls = []
        r = Runner(None, profile_values=lambda aid: calls.append(aid) or {"k": len(calls)})
        with r._profile_once():
            self.assertEqual((r.profile_values(1), r.profile_values(1)), ({"k": 1}, {"k": 1}))
            self.assertEqual(r.profile_values(2), {"k": 2})            # another account has its own read
            seen = []
            th = threading.Thread(target=lambda: seen.append(r.profile_values(1)))
            th.start()
            th.join()
            self.assertEqual(seen, [{"k": 3}])                          # another thread reads for itself
        self.assertEqual(r.profile_values(1), {"k": 4})                 # outside the call: read again
        self.assertEqual(calls, [1, 2, 1, 1])


class AnswerOnce(Base):
    """One answer works out the path once and decodes each distinct stored text once; nothing of it is kept for the next answer."""

    def test_the_question_handed_on_is_the_one_a_fresh_read_gives(self):
        sid = self.new_session(["borderline_pas"])
        _, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        r, n = self.app.runner, 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"], "answer": self.valid(q, n)}
            if n % 7 == 3:
                body = {"exam": q["exam"], "item": q["item"], "skip": True}
            with mock.patch.object(r, "_path", side_effect=r._path) as path:
                st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual((st, path.call_count), (200, 1))
            fresh = self.call("GET", "/api/exam-sessions/%s/next" % sid)[1]
            self.assertEqual({k: v for k, v in nxt.items() if k not in ("saved", "superseded")}, fresh)
            n += 1
        self.assertGreater(n, 50)

    def test_the_saved_time_is_the_one_stored(self):
        sid = self.new_session(["qcae"])
        self.app.db.x("UPDATE exam_session SET updated_at = '2000-01-01T00:00:00Z' WHERE id = ?", (sid,))
        out = self.put(sid, "qcae", "1", {"answer": 1})
        self.assertGreater(out["session"]["updated_at"], "2026")
        self.assertEqual(out["session"]["updated_at"], self.row_of_session(sid)["updated_at"])

    def test_a_session_closed_after_the_save_is_seen(self):
        sid = self.new_session(["qcae"])
        r, real = self.app.runner, self.app.runner._save_answer

        def closed_meanwhile(*a):
            out = real(*a)
            self.app.db.x("UPDATE exam_session SET status = 'finishing' WHERE id = ?", (sid,))
            return out
        with mock.patch.object(r, "_save_answer", closed_meanwhile):
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "qcae", "item": "1", "answer": 1})
        self.assertEqual((st, nxt["done"], nxt["status"]), (200, True, "finishing"))

    def test_stored_texts_are_decoded_once_in_a_call_and_not_kept(self):
        sid = self.new_session(["qcae"])
        for i, text in enumerate(("1", '"1"', "true", "1.0", "null", "1", '"1"'), 1):
            self.app.db.x("INSERT INTO answer(session_id, exam, item, answer, before_16, skipped, answered_at, revision) "
                          "VALUES (?, 'qcae', ?, ?, 'null', 0, ?, 1)", (sid, str(i), text, t(i)))
        for _ in range(2):  # the second call decodes again
            with mock.patch("examrunner.runner.loads", side_effect=loads) as dec:
                got = self.app.runner.answers(sid)
            self.assertEqual(sorted(c.args[0] for c in dec.call_args_list if c.args[0] is not None),
                             sorted(("1", '"1"', "true", "1.0", "null")))
        self.assertEqual([repr(got[("qcae", str(i))]["answer"]) for i in range(1, 8)],
                         ["1", "'1'", "True", "1.0", "None", "1", "'1'"])


class FrozenListShared(Base):
    """A session's frozen question list is parsed once and shared by every session with the same text: no reader changes it."""

    def test_no_reader_changes_the_shared_list(self):
        self.addCleanup(_sequence.cache_clear)
        self.app.runner._read_profile = lambda aid: {"pas.%s.primitive" % a: p for a, p in (("ei", "E"), ("rf", "R"), ("au", "A"))}
        sid = self.new_session(["borderline_pas"])
        self.assertTrue([i for i in self.script(sid)["items"] if i["item"].startswith("pasqbs.")])  # worded from the pole
        self.answer_all(sid)
        self.state(sid)
        row = self.row_of_session(sid)
        self.app.runner.by_exam(self.aid(), sid)
        self.app.runner.consistency_responses(self.aid(), sid)
        self.assertEqual(_sequence(row["sequence"]), loads(row["sequence"]))
        self.app.runner.sequence(row).clear()  # what the pipeline is given is its own copy
        self.assertEqual(_sequence(row["sequence"]), loads(row["sequence"]))


class Lifecycle(Base):
    def test_write_after_finish_is_409(self):  # 18
        sid = self.new_session(["qcae"])
        self.answer_all(sid)
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        out = self.put(sid, "qcae", "1", {"answer": 1, "client_at": t(50)}, expect=409)
        self.assertEqual(out["status"], "scored")
        st, out = self.call("POST", "/api/exam-sessions/%s/answers:batch" % sid,
                            {"ops": [{"exam": "qcae", "item": "1", "answer": 1, "op_id": "z", "client_at": t(51)}]})
        self.assertEqual(st, 409, out)
        self.assertEqual(out["status"], "scored")

    def test_finish_refused_with_unanswered(self):  # 19
        sid = self.new_session(["qcae"])
        self.put(sid, "qcae", "1", {"answer": 1, "client_at": t(1)})
        st, out = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        n = self.state(sid)["progress"]["remaining"]
        self.assertEqual(st, 409, out)
        self.assertEqual(out["remaining"], n)
        self.assertGreater(n, 0)
        self.assertEqual(self.state(sid)["status"], "open")
        self.answer_all(sid, skip=True)  # skipping counts as having dealt with them
        st, out = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, out)

    def test_open_sessions_list(self):  # 20
        a = self.new_session(["qcae"])
        b = self.new_session(["soir", "qcae"])
        done = self.new_session(["soir"])
        self.answer_all(done)
        self.assertEqual(self.call("POST", "/api/exam-sessions/%s/finish" % done)[0], 200)
        time.sleep(1.1)  # the clock keeps whole seconds: a's write must not fall in the second b was made in
        self.put(a, "qcae", "1", {"answer": 1, "client_at": t(1)})  # a is now the newest
        st, out = self.call("GET", "/api/exam-sessions", query={"status": "open"})
        self.assertEqual(st, 200, out)
        s = out["sessions"]
        self.assertEqual([x["session_id"] for x in s], [a, b])
        self.assertEqual(s[0]["exams"], ["qcae"])
        self.assertEqual(len(s[1]["short_titles"]), 2)
        self.assertTrue(all(isinstance(x, str) and x for x in s[0]["short_titles"]))
        self.assertEqual(s[0]["status"], "open")
        self.assertEqual(s[0]["progress"]["answered"], 1)
        self.assertGreater(s[0]["progress"]["total"], 1)
        self.assertEqual(set(s[0]), {"session_id", "exams", "short_titles", "status", "progress", "created_at", "updated_at"})
        self.assertGreaterEqual(s[0]["updated_at"], s[1]["updated_at"])
        other = self.sign_in("someone-else")
        st, out = self.call("GET", "/api/exam-sessions", query={"status": "open"}, token=other)
        self.assertEqual((st, out), (200, {"sessions": []}))
        st, out = self.call("GET", "/api/exam-sessions/%s/script" % a, token=other)
        self.assertEqual(st, 404)

    def test_cursor_round_trip_and_stale_ignored(self):  # 21
        sid = self.new_session(["qcae"])
        self.assertIsNone(self.script(sid)["cursor"])
        st, out = self.call("PUT", "/api/exam-sessions/%s/cursor" % sid, {"exam": "qcae", "item": "5", "client_at": t(20)})
        self.assertEqual((st, out), (204, {}))
        st, out = self.call("PUT", "/api/exam-sessions/%s/cursor" % sid, {"exam": "qcae", "item": "2", "client_at": t(10)})
        self.assertEqual(st, 204)
        self.assertEqual(self.script(sid)["cursor"], {"exam": "qcae", "item": "5"})
        self.assertEqual(self.state(sid)["cursor"], {"exam": "qcae", "item": "5"})
        self.call("PUT", "/api/exam-sessions/%s/cursor" % sid, {"exam": "qcae", "item": "7", "client_at": t(30)})
        self.assertEqual(self.script(sid)["cursor"], {"exam": "qcae", "item": "7"})
        st, out = self.call("PUT", "/api/exam-sessions/%s/cursor" % sid, {"exam": "qcae", "item": "nope", "client_at": t(40)})
        self.assertEqual(st, 404)

    def test_script_contents(self):  # 22
        sid = self.new_session(["anima_animus", "qcae", "raadsr"])
        out = self.script(sid)
        seq = loads(self.row_of_session(sid)["sequence"])
        want = [(q["exam"], q["item"]) for q in seq if q["asked"] and q["respondent"] == "subject"]
        got = [(i["exam"], i["item"]) for i in out["items"]]
        self.assertEqual(got, want)
        self.assertNotIn(("anima_animus", "polarity_observer"), got)
        self.assertTrue(all(q["respondent"] == "subject" for q in seq if (q["exam"], q["item"]) in set(got)))
        pp = next(i for i in out["items"] if i["item"] == "partner_presentation")
        self.assertEqual(pp["show_if"], {"item": "orientation", "in": ["homosexual", "bisexual"]})
        self.assertEqual(out["frontier"], {"exam": want[0][0], "item": want[0][1]})
        self.assertEqual(out["status"], "open")

        def keys(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    yield k
                    yield from keys(v)
            elif isinstance(o, list):
                for v in o:
                    yield from keys(v)

        bad = [k for k in set(keys(out)) if "scor" in k.lower() or "reverse" in k.lower()]
        self.assertEqual(bad, [])
        # the session read before any answer: nothing stored, nothing answered
        self.assertTrue(all(i["state"] == {"answered": False, "skipped": False, "answer": None, "before_16": None, "revision": 0}
                            for i in out["items"]))

    def test_expired_token_then_resume(self):  # 23
        sid = self.new_session(["qcae"])
        body = {"answer": 3, "op_id": "keep-me", "client_at": t(1)}
        self.put(sid, "qcae", "1", body)
        self.app.db.x("UPDATE auth_session SET expires_at = ?", ("2000-01-01T00:00:00+00:00",))
        st, out = self.call("PUT", "/api/exam-sessions/%s/answers/qcae/1" % sid, body)
        self.assertEqual(st, 401)
        self.token = self.sign_in("flow")
        out = self.put(sid, "qcae", "1", body)
        self.assertEqual(out["saved"]["revision"], 1)
        self.assertEqual(self.count(sid, "qcae", "1"), 1)
        again = self.put(sid, "qcae", "2", {"answer": 1, "client_at": t(2)})  # and new writes work
        self.assertEqual(again["session"]["progress"]["answered"], 2)

    def test_migration_0003_adopts_existing_store(self):  # 24
        d = H.tempdir(self)
        older = os.path.join(d, "m12")
        os.makedirs(older)
        for name in ("0001_init.sql", "0002_query.sql"):
            shutil.copy(os.path.join(dbmod.MIGRATIONS, name), older)
        path = os.path.join(d, "old.sqlite")
        conn = adapter.connect(path)
        adapter.migrate(conn, older, VERSION_TABLE)
        from exams import administration
        seq = administration(["qcae"], None)["sequence"]
        conn.execute("INSERT INTO account(subject_uid, email, created_at) VALUES (?,?,?)", ("u-old", None, now_iso()))
        aid = conn.execute("SELECT id FROM account").fetchone()[0]
        conn.execute("INSERT INTO exam_session(id, account_id, exams, sequence, plan, status, created_at) VALUES (?,?,?,?,?,?,?)",
                     ("xs-old", aid, dumps(["qcae"]), dumps(seq), None, "open", "2026-01-01T00:00:00Z"))
        conn.execute("INSERT INTO answer(session_id, exam, item, answer, before_16, skipped, via, answered_at) VALUES (?,?,?,?,?,?,?,?)",
                     ("xs-old", "qcae", "1", "2", None, 0, None, "2026-01-01T00:00:05Z"))
        conn.commit()
        conn.close()
        db = DB(path)
        self.addCleanup(db.close)
        self.assertEqual(db.one("SELECT max(version) FROM %s" % VERSION_TABLE)[0], 7)
        old = db.one("SELECT * FROM answer WHERE session_id = 'xs-old'")
        self.assertEqual((old["revision"], old["client_at"], old["op_id"]), (1, None, None))
        self.assertIsNotNone(db.one("SELECT updated_at FROM exam_session")[0])
        self.assertEqual(len(db.q("SELECT * FROM v_answer")), 1)  # the views still read
        r = Runner(db)
        out = r.save_answer(aid, "xs-old", "qcae", "1", {"answer": 4, "op_id": "n1", "client_at": t(1)})
        self.assertEqual((out["saved"]["answer"], out["saved"]["revision"]), (4, 2))
        self.assertEqual(r.script(aid, "xs-old")["items"][0]["state"]["answer"], 4)
        self.assertEqual(r.open_sessions(aid)["sessions"][0]["session_id"], "xs-old")

    def test_concurrent_puts_same_item(self):  # 25
        sid = self.new_session(["qcae"])
        items = [str(n) for n in range(1, 21)]
        errors, codes = [], []

        def write(item, value, at):
            try:
                st, out = self.call("PUT", "/api/exam-sessions/%s/answers/qcae/%s" % (sid, item),
                                    {"answer": value, "op_id": "c-%s-%d" % (item, value), "client_at": at})
                codes.append(st)
            except Exception as e:  # pragma: no cover
                errors.append(e)

        threads = []
        for n, item in enumerate(items):
            first, second = (1, 4) if n % 2 else (4, 1)  # start the later write first in half the rounds
            threads.append(threading.Thread(target=write, args=(item, 1, t(10))))
            threads.append(threading.Thread(target=write, args=(item, 4, t(20))))
        for th in threads:
            th.start()
        for th in threads:
            th.join()
        self.assertEqual(errors, [])
        self.assertEqual(set(codes), {200})
        for item in items:
            row = self.row(sid, "qcae", item)
            self.assertEqual((loads(row["answer"]), row["client_at"]), (4, t(20)), item)
            self.assertEqual(self.count(sid, "qcae", item), 1)


if __name__ == "__main__":
    unittest.main()
