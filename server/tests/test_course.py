"""The course (examrunner/course.py): its answers, when a module is scored, the consistency check of each hand, the map.
Run from server/: python -m unittest tests.test_course"""
import json
import time
import unittest

from examrunner import course
from examrunner.runner import card_groups
from tests.test_hands import Table


class Course(Table):
    def stored(self):
        return self.app._profile_snapshot(1) or {"modules": {}}

    def test_start_and_the_keys_of_today(self):
        self.assertEqual({k: v for k, v in self.course.items() if k not in ("session_id", "started_at")},
                         {"number": 1, "cards_total": 391, "cards_done": 0, "instruments_total": 10, "instruments_done": 0})
        self.assertEqual(self.post("/api/me/course", 200), self.course)
        t = self.get("/api/me/today")
        self.assertEqual(t["course"], self.course)
        self.assertEqual(t["hands"], {"cap": 3, "dealt": 0, "done": 0, "current": None, "can_deal_next": True})
        h = self.get("/api/me/hand")
        self.answer(h, self.questions(h)[:2])
        t = self.get("/api/me/today")
        self.assertEqual(t["course"]["cards_done"], 2)
        self.assertEqual(t["hands"], {"cap": 3, "dealt": 1, "done": 0, "can_deal_next": False,
                                      "current": {"number": 1, "status": "open", "answered": 2, "total": 7}})
        self.finish(h)
        self.assertEqual(self.get("/api/me/today")["hands"]["can_deal_next"], True)

    def test_today_without_a_course(self):
        self.token = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "b"}', "application/json")[1]["token"]
        t = self.get("/api/me/today")
        self.assertIsNone(t["course"])
        self.assertEqual(t["hands"], {"cap": 3, "dealt": 0, "done": 0, "current": None, "can_deal_next": False})

    def test_what_is_kept_with_an_answer(self):
        h = self.get("/api/me/hand")
        self.answer(h, ms_on_card=5300, changes=1)
        c = self.questions(h)[0]
        meta = self.app.runner.answers(self.sid)[(c["exam"], c["item"])]["meta"]
        self.assertEqual({k: v for k, v in meta.items() if k != "position"},
                         {"hand": 1, "presentation": h["presentation"], "ms_on_card": 5300, "changes": 1,
                          "local_date": "2027-01-01", "group": c["group"],
                          "subscale": card_groups()[(c["exam"], c["item"])]["subscale"]})
        self.assertTrue(0 <= meta["position"] <= 1)
        path = "/api/exam-sessions/%s/answers/%s/%s" % (self.sid, c["exam"], c["item"])
        for bad in ("x", {"hand": "1"}, {"presentation": "grid"}, {"ms_on_card": -1}):
            self.assertEqual(self.call("PUT", path, {"answer": self.value(c), "meta": bad})[0], 400, bad)
        self.assertEqual(self.call("PUT", path, {"answer": self.value(c)})[0], 200)
        rows = self.app.db.q("SELECT * FROM v_presentation ORDER BY exam, subscale")
        self.assertEqual(sum(r["cards"] for r in rows), 6)  # the last answer named no presentation
        self.assertEqual({(r["presentation"], r["people"], r["skips"], float(r["mean_ms_on_card"])) for r in rows},
                         {(h["presentation"], 1, 0, 5300.0)})

    def test_the_old_routes_do_not_open_a_course_whole(self):
        base = "/api/exam-sessions/%s" % self.sid
        for method, path in (("POST", "/finish"), ("GET", "/next"), ("GET", "/script")):
            st, out = self.call(method, base + path, {} if method == "POST" else None)
            self.assertEqual((st, out.get("reason")), (409, "course"), path)
        self.assertEqual(self.call("GET", base)[0], 200)
        self.assertEqual(self.get("/api/exam-sessions")["sessions"], [])
        c = self.questions(self.get("/api/me/hand"))[0]
        out = self.post(base + "/answers", 200, {"exam": c["exam"], "item": c["item"], "answer": self.value(c)})
        self.assertEqual(card_groups()[(out["question"]["exam"], out["question"]["item"])]["id"], c["group"])

    def test_a_module_is_scored_once_when_its_last_card_is_in(self):
        self.play(), self.play()
        self.assertNotIn("soir", self.stored()["modules"])
        self.assertNotIn("soir", json.dumps(self.get("/api/me/profile")))
        self.play()
        runs = course._runs(self.app, self.sid)
        self.assertEqual([(r["id"], r["modules"], r["scored"], r["errors"]) for r in runs],
                         [(self.sid + ".1", ["soir"], ["soir"], {})])
        take = self.stored()["modules"]["soir"]
        self.assertEqual(take["observation"]["observation_id"], "soir-%s.1" % self.sid)
        self.assertIn("soir", json.dumps(self.get("/api/me/profile")))
        self.assertIn({"module": "soir", "available_on": course.retakes(self.app, 1)["soir"]}, self.get("/api/me/path")["retakes"])
        # QCAE's cards are not all in: only SOI-R's went into a take
        self.assertNotIn("qcae", self.stored()["modules"])
        # what went into a score no longer changes, and the rest of a batch is still saved
        ans = self.app.runner.answers(self.sid)
        q = next(i for e, i in ans if e == "qcae")
        out = self.post("/api/exam-sessions/%s/answers:batch" % self.sid, 200, {"ops": [
            {"exam": "soir", "item": "1", "answer": 1, "op_id": "late-1"}, {"exam": "qcae", "item": q, "answer": 1, "op_id": "late-2"}]})
        self.assertEqual([(r["ok"], r["status"]) for r in out["results"]], [(False, 409), (True, 200)])
        self.assertEqual(self.app.runner.answers(self.sid)[("soir", "1")]["answer"], ans[("soir", "1")]["answer"])

    def test_the_same_answers_give_the_same_values_as_an_ordinary_session(self):
        for _ in range(3):
            self.play()
        ans = {i: a["answer"] for (e, i), a in self.app.runner.answers(self.sid).items() if e == "soir"}
        mine = self.stored()["modules"]["soir"]["values"]
        time.sleep(1.1)
        sid = self.post("/api/exam-sessions", 201, {"exams": ["soir"]})["session_id"]
        for i, v in ans.items():
            self.assertEqual(self.call("PUT", "/api/exam-sessions/%s/answers/soir/%s" % (sid, i), {"answer": v})[0], 200)
        self.assertEqual(self.post("/api/exam-sessions/%s/finish" % sid, 200)["scored_modules"], ["soir"])
        now = self.stored()["modules"]["soir"]
        self.assertEqual(now["observation"]["observation_id"], "soir-" + sid)
        self.assertEqual(now["values"], mine)
        self.assertEqual([a.get("meta") for a in self.app.runner.answers(sid).values()], [None] * 9)
        self.assertEqual(self.get("/api/me/today")["course"]["cards_done"], 21)  # the course is as it was

    def test_an_interrupted_run_is_repeated_under_its_own_id(self):
        self.play(), self.play()
        real, self.app.pipeline.run = self.app.pipeline.run, lambda *a, **k: 1 / 0
        self.now = self.now.replace(hour=13)
        h = self.post("/api/me/hand", 201)
        self.answer(h)
        self.assertEqual(self.call("POST", "/api/me/hand/3/finish", {})[0], 500)
        self.app.pipeline.run = real
        self.assertEqual(self.finish(h)["status"], "done")
        self.assertEqual([(r["id"], r["scored"]) for r in course._runs(self.app, self.sid)], [(self.sid + ".1", ["soir"])])

    def test_the_check_of_each_hand_names_what_is_new(self):
        for _ in range(3):
            self.play()
        rows = self.app.db.q("SELECT divergences FROM daily_plan ORDER BY local_date, number")
        new = [d for r in rows for d in json.loads(r["divergences"])]
        self.assertTrue(new)
        self.assertEqual(len(new), len(set(new)))
        kept = json.loads(course.latest(self.app, 1)["consistency"])
        self.assertTrue({d["id"] for d in kept["values"]["consistency.divergences"]} <= set(new))
        self.assertNotIn("filled_responses", kept["extra"])

    def test_the_path(self):
        self.play()
        p = self.get("/api/me/path")
        self.assertEqual(set(p), {"course", "instruments", "side", "stages", "retakes"})
        self.assertEqual(p["course"], {k: v for k, v in self.get("/api/me/today")["course"].items() if k != "started_at"})
        by = {i["exam"]: i for i in p["instruments"]}
        self.assertEqual(len(by), 10)
        for i in by.values():
            self.assertEqual(set(i), {"exam", "title", "short_title", "station", "status", "locked_reason", "cards_done",
                                      "cards_total", "groups"})
            self.assertTrue(i["station"])
            for g in i["groups"]:
                self.assertEqual(set(g), {"id", "idea", "status", "cards_done", "cards_total"})
        self.assertEqual((by["soir"]["status"], by["soir"]["cards_done"], by["soir"]["cards_total"]), ("started", 3, 9))
        self.assertEqual([g["status"] for g in by["soir"]["groups"]].count("done"), 1)
        self.assertEqual((by["pasqb"]["status"], by["pasqb"]["locked_reason"], by["pasqb"]["cards_total"], by["pasqb"]["groups"]),
                         ("locked", "after PASQ", 36, []))
        self.assertEqual((by["raadsr"]["status"], by["raadsr"]["locked_reason"]), ("available", None))
        self.assertEqual(p["side"], [{"id": "pas_wechsler", "status": "available"}, {"id": "verified_birth_time", "status": "available"}])
        self.assertEqual([s["name"] for s in p["stages"]], ["Membrane", "Struggle", "Melt", "Shake off", "Figure", "Manifest"])
        self.assertEqual(p["retakes"], [])

    def test_a_dimension_of_pasq_skipped_whole_has_no_basic_cards(self):
        """Everything but PASQ is left aside: the answers go in directly, as a client's queue would send them."""
        from pas import pasq
        dims = {i: it["dimension"] for i, it in pasq.load_key()["primitive"]["items"].items()}
        row = course.latest(self.app, 1)
        ops = [{"exam": "pasq", "item": q["item"], "op_id": "p" + q["item"],
                **({"skip": True} if dims[q["item"]] == "ei" else {"answer": "a"})}
               for q in self.app.runner.sequence(row) if q["exam"] == "pasq"]
        out = self.post("/api/exam-sessions/%s/answers:batch" % self.sid, 200, {"ops": ops})
        self.assertTrue(all(r["ok"] for r in out["results"]))
        h = self.get("/api/me/hand")
        st = course.State(self.app, course.latest(self.app, 1))
        self.assertTrue(st.poles)
        self.assertEqual(sum(len(g["cards"]) for g in st.groups.values() if g["group"]["exam"] == "pasqb"), 24)
        self.assertFalse(any(g["locked"] for g in st.groups.values()))
        self.assertNotIn("pas", self.stored()["modules"])  # nothing of PASQ is told before the rest is in
        self.assertEqual(len(self.questions(h)), 7)


if __name__ == "__main__":
    unittest.main()
