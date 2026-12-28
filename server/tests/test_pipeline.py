"""Every exam through the runner and every scorer into the profile store; ask-once; divergence
follow-ups and explanations; the self-harm items (owner decision 2026-12-10: no card, raised in the
analysis). Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import unittest

from tests import helpers as H
from tests.test_e2e import pick
from examrunner.app import App

ALL = ["anima_animus", "type_modes", "qcae", "raadsr", "soir", "pasq", "pasqb", "pas_wechsler", "borderline_pas", "aacs"]


class Battery(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        st, out = self.call("POST", "/api/auth/dev", {"subject": "battery"})
        self.token = out["token"]

    def call(self, method, path, body=None, query=None):
        headers = {"Authorization": "Bearer " + self.token} if getattr(self, "token", None) else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    def run_session(self, exams, answer=pick, finish=True):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": exams})
        self.assertEqual(st, 201, xs)
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        seen, n = [], 0
        while not nxt["done"]:
            q = nxt["question"]
            seen.append(q)
            body = {"exam": q["exam"], "item": q["item"], "answer": answer(q, n)}
            if q.get("part_b"):
                body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual(st, 200, (q["exam"], q["item"], nxt))
            self.assertNotIn("card", nxt)
            n += 1
        fin = None
        if finish:
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
            self.assertEqual(st, 200, fin)
        return sid, seen, fin

    def test_all_exams_scored(self):
        sid, seen, fin = H.once(self, "all-exams", lambda: self.run_session(ALL))
        self.assertEqual(fin["not_scored"], {})
        for m in ("qcae", "raadsr", "soir", "pas", "anima_animus", "borderline", "aacs"):
            self.assertIn(m, fin["scored_modules"])
        # an account with no demographics yet: the routing form asks them in the session
        items = [(q["exam"], q["item"]) for q in seen]
        for it in ("sex_at_birth", "sex_now", "gender_identity"):
            self.assertIn(("anima_animus", it), items)
        # the AACS is asked whole, beside the TMF (two separate readings)
        self.assertEqual([i for e, i in items if e == "aacs"], ["1", "2", "3", "4", "5", "6"])
        self.assertTrue(any(i.startswith("tmf_") for e, i in items if e == "anima_animus"))
        # ask-once: the RAADS-R cover gender is answered by the routing form's gender identity
        self.assertNotIn(("raadsr", "cover.gender"), [(q["exam"], q["item"]) for q in seen])
        st, ex = self.call("GET", "/api/me/export")
        mods = ex["profile"]["modules"]
        for m in ("qcae", "raadsr", "soir", "pas", "anima_animus", "borderline", "consistency", "aacs"):
            self.assertIn(m, mods)
        self.assertIn("aacs.continuum", ex["readings"])  # worked out from the AACS answers (group 3)
        self.assertEqual(mods["aacs"]["values"], {})
        answers = {(a["exam"], a["item"]): a for a in ex["exam_sessions"][0]["answers"]}
        self.assertEqual(answers[("raadsr", "cover.gender")]["via"], "anima_animus.gender_identity")
        # observer items are not put to the subject
        self.assertFalse(any(q["item"].startswith("aa_pol_obs_") for q in seen))
        st, wu = self.call("GET", "/api/me/writeup")
        self.assertEqual(st, 200, wu)
        self.assertGreaterEqual(len(wu["sections"]), 6)

    def test_self_harm_items_no_card_raised_in_writeup(self):
        def ans(q, n):
            if q["item"] in ("dcs.5a", "dcs.5b"):
                return 2  # "Sometimes"
            return pick(q, n)
        sid, seen, fin = self.run_session(["borderline_pas"], ans)
        items = [q["item"] for q in seen]
        self.assertIn("dcs.5a", items)
        self.assertEqual(fin["not_scored"], {})
        st, wu = self.call("GET", "/api/me/writeup", query={"format": "md"})
        self.assertIn("ending your life", wu["_text"])
        for word in ("988", "Samaritans", "helpline", "hotline"):
            self.assertNotIn(word, wu["_text"])

    def test_paibor_taken_scored_into_profile(self):
        """The PAI-BOR exam is listed, taken, never scored on screen, and fills all 24 features, the total
        and the subscales in the profile; a later re-score keeps them (earlier answers)."""
        st, ex = self.call("GET", "/api/exams")
        pai = next(x for x in ex["exams"] if x["id"] == "paibor")
        self.assertEqual((pai["items"], pai["module"]), (24, "borderline"))
        raw = lambda item: int(item) % 4
        sid, seen, fin = self.run_session(["paibor"], lambda q, n: raw(q["item"]))
        self.assertEqual([q["item"] for q in seen], [str(n) for n in range(1, 25)])
        self.assertEqual(seen[0]["text"], "My mood can shift quite suddenly.")
        self.assertEqual([o["label"] for o in seen[0]["response"]["options"]],
                         ["False, Not at all true", "Slightly true", "Mainly true", "Very true"])
        for q in seen:
            self.assertFalse({"score", "total", "values"} & set(q), q)
        self.assertEqual(fin["not_scored"], {})
        self.assertIn("borderline", fin["scored_modules"])
        rs = {7, 12, 14, 19, 20, 24}
        scored = {n: (3 - raw(n) if n in rs else raw(n)) for n in range(1, 25)}
        st, ex = self.call("GET", "/api/me/export")
        # Borderline is a finished group (Build plan group 6): the take stores the answers and the coordinate, the features
        # are worked out when it is opened, and the raw total and subscale sums (removed keys) are not stored or shown
        from descent import as_of_view
        stored = ex["profile"]["modules"]["borderline"]["values"]
        self.assertEqual({k for k in stored if k.startswith(("borderline.features.", "borderline.paibor."))}, set())
        v = as_of_view(ex["profile_loose"])["blocks"]["borderline"]["values"]
        for n in range(1, 25):
            self.assertAlmostEqual(v["borderline.features.%d" % n], round(scored[n] / 3, 4), places=4)
        self.assertEqual(sum(round(v["borderline.features.%d" % n] * 3) for n in range(1, 25)), sum(scored.values()))
        self.assertFalse({k for k in v if k.startswith("borderline.paibor.")})
        self.assertIsNotNone(v.get("borderline.coordinate"))
        # SOI-R lies below Tiferet: a session with it alone does not re-score Borderline (docs/VISION.md,
        # seventeenth statement); a module that descends to Tiferet (QCAE) does, and the PAI-BOR take is kept.
        _, _, fin_soir = self.run_session(["soir"])
        self.assertNotIn("borderline", fin_soir["scored_modules"])
        sid2, _, fin2 = self.run_session(["qcae"])
        self.assertIn("borderline", fin2["scored_modules"])
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(ex["profile"]["modules"]["borderline"]["observation"]["observation_id"], "borderline-" + sid2)
        v2 = as_of_view(ex["profile_loose"])["blocks"]["borderline"]["values"]
        self.assertEqual(sum(round(v2["borderline.features.%d" % n] * 3) for n in range(1, 25)), sum(scored.values()))
        self.assertEqual(v2["borderline.features.24"], v["borderline.features.24"])

    def test_divergence_follow_up_and_explanation(self):
        # contradictory answers on items the registry compares
        def ans(q, n):
            opts = (q["response"].get("options") or [])
            if q["exam"] == "qcae":
                return 4
            if q["exam"] == "raadsr" and opts and opts[0]["value"] == "now_and_young":
                return "now_and_young"
            return pick(q, n)
        sid, seen, fin = self.run_session(["qcae", "raadsr"], ans)
        self.assertTrue(fin["follow_ups"], fin)
        f = fin["follow_ups"][0]
        self.assertIn("In a few words", f["text"])
        st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": "It changed."})
        self.assertEqual(st, 200, out)
        self.assertEqual(next(x for x in out["follow_ups"] if x["id"] == f["id"])["explanation"], "It changed.")
        st, ex = self.call("GET", "/api/me/export")
        divs = ex["profile"]["modules"]["consistency"]["values"]["consistency.divergences"]
        self.assertEqual(next(d for d in divs if d["id"] == f["id"])["explanation"], "It changed.")

    def test_answer_checks(self):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["qcae"]})
        sid = xs["session_id"]
        st, out = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "qcae", "item": "1", "answer": 9})
        self.assertEqual(st, 400)
        st, out = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "qcae", "item": "99", "answer": 1})
        self.assertEqual(st, 400)
        st, out = self.call("POST", "/api/exam-sessions", {"exams": ["nope"]})
        self.assertEqual(st, 400)
        st, out = self.call("GET", "/api/exam-sessions/xs-unknown")
        self.assertEqual(st, 404)

    def test_retake_is_a_new_take(self):
        self.run_session(["soir"])
        self.run_session(["soir"], answer=lambda q, n: pick(q, n + 3))
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(len(ex["profile"]["modules"]["soir"]["history"]), 1)
        self.assertEqual(ex["profile"]["modules"]["soir"]["observation"]["retake_count"], 1)

    def test_other_accounts_sessions_hidden(self):
        sid, _, _ = self.run_session(["soir"], finish=False)
        st, out = self.app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "other"}', "application/json")
        st, x = self.app.dispatch("GET", "/api/exam-sessions/" + sid, {}, {"Authorization": "Bearer " + out["token"]}, b"", None)
        self.assertEqual(st, 404)


if __name__ == "__main__":
    unittest.main()


class PromptWords(unittest.TestCase):
    def test_scale_percentages_become_words(self):
        from examrunner.runner import PCT_RE, _pct_words
        t = "1. QCAE: your answers place you at 12% of that scale's range."
        self.assertEqual(PCT_RE.sub(_pct_words, t), "1. QCAE: your answers place you toward the low end of that scale's range.")
