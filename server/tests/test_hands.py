"""The dealer (examrunner/hands.py): what a hand holds, the day's cap, carry-over and a whole round, day by day.
Run from server/: python -m unittest tests.test_hands"""
import datetime as dt
import json
import unittest
from collections import Counter

from examrunner import course, hands
from tests.test_daily import Day


class Table(Day):
    """A signed-in person with a course and a clock that starts at noon (test_course uses it too)."""

    def setUp(self):
        super().setUp()
        self.now = dt.datetime(2027, 1, 1, 12, tzinfo=dt.timezone.utc)
        st, self.course = self.call("POST", "/api/me/course", {})
        self.assertEqual(st, 201, self.course)
        self.sid = self.course["session_id"]

    def post(self, path, expect, body=None):
        st, out = self.call("POST", path, body or {})
        self.assertEqual(st, expect, out)
        return out

    @staticmethod
    def questions(hand):
        return [c for c in hand["cards"] if c["kind"] == "question"]

    @staticmethod
    def value(card):
        """An answer that is not the same for every card, and the same each time."""
        r = card["response"]
        values = [o["value"] for o in r["options"]] if r.get("options") else list(range(r["min"], r["max"] + 1))
        return values[sum(map(ord, card["item"])) % len(values)]

    def answer(self, hand, cards=None, **meta):
        ops = [{"exam": c["exam"], "item": c["item"], "answer": self.value(c),
                "op_id": "%s-%s-%s" % (hand["local_date"], c["exam"], c["item"]),
                "meta": dict({"hand": hand["number"], "presentation": hand["presentation"], "ms_on_card": 1500,
                              "changes": 0}, **meta)}
               for c in (self.questions(hand) if cards is None else cards)]
        out = self.post("/api/exam-sessions/%s/answers:batch" % self.sid, 200, {"ops": ops})
        self.assertTrue(all(r["ok"] for r in out["results"]), out)

    def finish(self, hand):
        return self.post("/api/me/hand/%d/finish" % hand["number"], 200)

    def play(self):
        """Deals the next hand (on the next day when today's are used up), answers it all and finishes it."""
        if len(self.app.db.q("SELECT 1 FROM daily_plan WHERE local_date = ?", (self.now.date().isoformat(),))) == 3:
            self.now += dt.timedelta(days=1)
        hand = self.post("/api/me/hand", 201)
        self.answer(hand)
        return self.finish(hand)

    def play_until(self, module):
        for _ in range(70):
            self.play()
            runs = course._runs(self.app, self.sid)
            if any(module in r["modules"] for r in runs):
                return runs
        self.fail("%s was never scored" % module)


class Hand(Table):
    def test_a_hand_and_its_answers(self):
        h = self.get("/api/me/hand")  # deals hand 1
        self.assertEqual(set(h), {"local_date", "session_id", "number", "cap", "status", "presentation", "dealt_at",
                                  "done_at", "cards", "progress", "result", "can_deal_next"})
        self.assertEqual((h["local_date"], h["session_id"], h["number"], h["cap"], h["status"], h["done_at"], h["result"]),
                         ("2027-01-01", self.sid, 1, 3, "open", None, None))
        qs = self.questions(h)
        self.assertEqual([c["position"] for c in qs], list(range(1, 8)))
        self.assertTrue(all(c["saved"] is None and c["text"] and c["group"] for c in qs))
        self.assertEqual(h["progress"], {"answered": 0, "total": 7})
        self.assertEqual(self.get("/api/me/hand"), h)
        self.answer(h, qs[:2])
        self.call("PUT", "/api/exam-sessions/%s/answers/%s/%s" % (self.sid, qs[2]["exam"], qs[2]["item"]), {"skip": True})
        now = self.get("/api/me/hand", number="1")
        self.assertEqual([c["saved"] for c in self.questions(now)][:4],
                         [{"answer": self.value(qs[0]), "skipped": False}, {"answer": self.value(qs[1]), "skipped": False},
                          {"answer": None, "skipped": True}, None])
        self.assertEqual(now["progress"], {"answered": 3, "total": 7})  # a skip is an answer given
        self.assertEqual([(c["kind"], c.get("item")) for c in now["cards"]], [(c["kind"], c.get("item")) for c in h["cards"]])

    def test_an_instruction_card_comes_once_before_its_block(self):
        first = self.post("/api/me/hand", 201)
        at = [i for i, c in enumerate(first["cards"]) if c["kind"] == "instruction"]
        self.assertEqual([first["cards"][i]["exam"] for i in at], ["soir"])  # QCAE has no instructions to show
        self.assertEqual(set(first["cards"][at[0]]), {"kind", "exam", "exam_title", "block", "block_title", "instructions"})
        self.assertEqual(first["cards"][at[0] + 1]["exam"], "soir")
        self.assertNotIn("soir", [c["exam"] for c in first["cards"][:at[0]]])
        self.answer(first)
        self.finish(first)
        second = self.post("/api/me/hand", 201)
        self.assertIn("soir", [c["exam"] for c in self.questions(second)])
        self.assertEqual(len(second["cards"]), len(self.questions(second)))

    def test_the_days_limit_and_the_errors(self):
        h = self.post("/api/me/hand", 201)
        self.assertEqual(self.post("/api/me/hand", 409)["reason"], "hand_open")
        self.assertEqual(self.call("POST", "/api/me/hand/2/finish", {})[0], 404)
        self.assertEqual(self.call("GET", "/api/me/hand", number="2")[0], 404)
        self.assertEqual(self.call("GET", "/api/me/hand", number="x")[0], 400)
        for n in (1, 2, 3):
            self.assertEqual(h["number"], n)
            self.answer(h)
            self.assertEqual(self.finish(h)["can_deal_next"], n < 3)
            if n < 3:
                h = self.post("/api/me/hand", 201)
        out = self.post("/api/me/hand", 409)
        self.assertEqual((out["reason"], out["cap"]), ("cap", 3))
        self.assertEqual(self.get("/api/me/hand")["number"], 3)
        self.assertEqual(self.get("/api/me/hand", number="1")["status"], "done")
        self.now += dt.timedelta(days=1)
        self.assertEqual(self.get("/api/me/hand")["number"], 1)

    def test_the_limit_is_one_setting(self):
        self.app.cfg.hands_per_day = 1
        self.play()
        self.assertEqual(self.post("/api/me/hand", 409)["cap"], 1)

    def test_no_course(self):
        self.token = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "b"}', "application/json")[1]["token"]
        for method, path in (("GET", "/api/me/hand"), ("POST", "/api/me/hand"), ("GET", "/api/me/path")):
            st, out = self.call(method, path, {} if method == "POST" else None)
            self.assertEqual((st, out.get("reason")), (409, "no_course"), path)
        self.assertEqual(self.call("POST", "/api/me/hand/1/finish", {})[0], 404)

    def test_unanswered_cards_come_first_in_the_next_hand_and_skipped_ones_do_not(self):
        h = self.post("/api/me/hand", 201)
        qs = self.questions(h)
        self.answer(h, qs[:1] + qs[3:5])
        self.call("PUT", "/api/exam-sessions/%s/answers/%s/%s" % (self.sid, qs[1]["exam"], qs[1]["item"]), {"skip": True})
        left = [(c["exam"], c["item"]) for c in (qs[2], *qs[5:])]
        self.assertEqual(self.finish(h)["progress"], {"answered": 4, "total": 7})
        nxt = self.post("/api/me/hand", 201)
        dealt = [(c["exam"], c["item"]) for c in self.questions(nxt)]
        self.assertTrue(set(left) <= set(dealt))
        self.assertNotIn((qs[1]["exam"], qs[1]["item"]), dealt)
        for exam in {e for e, _ in left}:  # first within the run of their block
            mine = [k for k in left if k[0] == exam]
            self.assertEqual([k for k in dealt if k[0] == exam][:len(mine)], mine)
        self.assertLessEqual(len(dealt), 7)

    def test_a_hand_left_open_overnight_is_closed_and_carried_over(self):
        h = self.post("/api/me/hand", 201)
        self.now += dt.timedelta(days=1)
        nxt = self.get("/api/me/hand")
        self.assertEqual((nxt["number"], nxt["local_date"]), (1, "2027-01-02"))
        self.assertEqual([c["item"] for c in self.questions(nxt)], [c["item"] for c in self.questions(h)])
        self.assertTrue(all(r["done_at"] for r in self.app.db.q("SELECT done_at FROM daily_plan WHERE local_date = '2027-01-01'")))

    def test_finish_twice(self):
        h = self.post("/api/me/hand", 201)
        self.answer(h)
        first = self.finish(h)
        self.assertEqual(first["status"], "done")
        self.assertEqual(self.finish(h), first)
        self.play(), self.play()
        self.assertEqual(self.finish(h)["done_at"], first["done_at"])
        self.assertEqual(len(course._runs(self.app, self.sid)), 1)  # SOI-R, once

    def test_presentation_is_assigned_once_and_the_setting_comes_first(self):
        given = self.get("/api/me/hand")["presentation"]
        self.assertEqual(self.app.db.one("SELECT presentation_assigned FROM account")[0], given)
        self.assertIsNone(self.get("/api/me/today")["settings"]["presentation"])
        other = {"cards": "list", "list": "cards"}[given]
        self.call("PUT", "/api/me/settings", {"presentation": other})
        self.assertEqual(self.get("/api/me/hand")["presentation"], other)
        self.call("PUT", "/api/me/settings", {"presentation": None})
        self.assertEqual(self.get("/api/me/hand")["presentation"], given)

    def test_presentation_halves_the_accounts(self):
        self.app.db.conn.execute("DELETE FROM daily_plan")
        for n in range(400):
            self.app.db.x("INSERT INTO account(subject_uid, created_at) VALUES (?, ?)", ("subject-%d" % n, "2027-01-01T00:00:00Z"))
        got = Counter(hands.presentation(self.app, a) for a in self.app.db.q("SELECT id FROM account"))
        self.assertGreater(min(got["cards"], got["list"]), 160, got)

    def test_the_station_of_the_day_breaks_ties(self):
        st = course.State(self.app, course.latest(self.app, 1))
        plain = hands.deal(st.groups, set(), set())
        self.assertEqual([(g["group"]["id"], q) for g, q in plain],
                         [(g["group"]["id"], q) for g, q in hands.deal(st.groups, set(), set())])
        station = course.stations()["aacs"]
        drawn = hands.deal(st.groups, set(), set(), station)
        self.assertTrue(any(course.stations()[g["group"]["module"]] == station for g, _ in drawn))
        self.assertFalse(any(course.stations()[g["group"]["module"]] == station for g, _ in plain))


class Round(Table):
    def test_a_whole_round(self):
        whole = {i: g for i, g in course.State(self.app, course.latest(self.app, 1)).groups.items()}
        dealt, count, basic_from, primitive_to, days = Counter(), 0, None, None, set()
        while True:
            st, hand = self.call("POST", "/api/me/hand", {})
            if (st, hand.get("reason")) == (409, "cap"):
                self.now += dt.timedelta(days=1)
                continue
            if st == 409:
                self.assertEqual(hand["reason"], "nothing_to_deal")
                break
            count += 1
            days.add(hand["local_date"])
            qs = self.questions(hand)
            self.assertLessEqual(len(qs), 7)
            runs = [c["exam"] + "." + c["block"] for c in qs]
            runs = [b for i, b in enumerate(runs) if i == 0 or runs[i - 1] != b]
            self.assertLessEqual(len(runs), 2, runs)
            for group, n in Counter(c["group"] for c in qs).items():  # whole, and never in two hands
                self.assertEqual(n, len(whole[group]["group"]["items"]), group)
            dealt.update((c["exam"], c["item"]) for c in qs)
            if any(c["exam"] == "pasq" for c in qs):
                primitive_to = count
            if basic_from is None and any(c["exam"] == "pasqb" for c in qs):
                basic_from = count
            self.answer(hand)
            self.finish(hand)
        self.assertEqual(set(dealt.values()), {1})
        self.assertEqual(sum(dealt.values()), 391)
        self.assertLess(primitive_to, basic_from)
        self.assertEqual((count, len(days)), (59, 20))
        row = course.latest(self.app, 1)
        self.assertEqual(row["status"], "scored")
        runs = json.loads(row["scored"])["runs"]
        self.assertEqual([r["errors"] for r in runs], [{}] * len(runs))
        self.assertEqual(sorted(m for r in runs for m in r["modules"]),
                         ["aacs", "anima_animus", "borderline", "pas", "qcae", "raadsr", "soir"])
        t = self.get("/api/me/today")
        self.assertEqual((t["course"]["cards_done"], t["course"]["instruments_done"]), (391, 10))
        path = self.get("/api/me/path")
        self.assertEqual({i["status"] for i in path["instruments"]}, {"done"})
        # a second course may start; it waits for each module's retake date
        self.now = dt.datetime.now(dt.timezone.utc)
        again = self.post("/api/me/course", 201)
        self.assertEqual((again["number"], again["cards_done"]), (2, 0))
        soir = next(i for i in self.get("/api/me/path")["instruments"] if i["exam"] == "soir")
        self.assertEqual((soir["status"], soir["locked_reason"][:11]), ("locked", "again from "))


if __name__ == "__main__":
    unittest.main()
