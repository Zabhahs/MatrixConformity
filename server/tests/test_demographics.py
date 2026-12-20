"""Demographics asked once (docs/modules/server.md, Demographics; docs/audit/instrument-council/resolution.md
B): PUT /api/me/demographics, the account columns and the subject.* keys, the items that leave the path
(profile_fill), the filled Anima / Animus inputs, the RAADS-R cover derived through the ask-once overlaps,
the SOI-R norm row, the in-session fallback with write-back, and open sessions keeping their answers.
Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import unittest

from tests import test_pipeline
from tests.test_e2e import pick

ABOUT = {"sex_at_birth": "female", "gender_identity": "woman"}
FILLED = {("anima_animus", "sex_at_birth"), ("anima_animus", "sex_now"), ("anima_animus", "gender_identity"),
          ("raadsr", "cover.gender"), ("raadsr", "cover.age")}


class Demographics(unittest.TestCase):
    setUp = test_pipeline.Battery.setUp
    call = test_pipeline.Battery.call
    run_session = test_pipeline.Battery.run_session

    def birth(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1995-03-01", "time": None, "place": None})
        self.assertEqual(st, 200, b)

    def export(self):
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        return ex

    def test_validation_and_me(self):
        st, me = self.call("GET", "/api/me")
        self.assertEqual((me["sex_at_birth"], me["gender_identity"], me["demographics"]), (None, None, False))
        for bad in ({}, {"sex_at_birth": "female"}, {"sex_at_birth": "f", "gender_identity": "woman"},
                    {"sex_at_birth": "female", "gender_identity": "female"}, {"sex_at_birth": 1, "gender_identity": "man"}):
            st, out = self.call("PUT", "/api/me/demographics", bad)
            self.assertEqual(st, 400, bad)
        st, me = self.call("PUT", "/api/me/demographics", {"sex_at_birth": "unknown", "gender_identity": "non-binary"})
        self.assertEqual(st, 200, me)
        self.assertEqual((me["sex_at_birth"], me["gender_identity"], me["demographics"]), ("unknown", "non-binary", True))
        # one store: the profile's subject.* keys; the account holds no second copy
        v = self.export()["profile"]["modules"]["subject"]["values"]
        self.assertEqual((v["subject.sex_at_birth"], v["subject.gender_identity"]), ("unknown", "non-binary"))
        row = self.app.db.one("SELECT sex_at_birth, gender_identity, demographics_at FROM account")
        self.assertEqual(tuple(row), (None, None, None))

    def test_keys_beside_the_birth_take(self):
        self.birth()
        self.call("PUT", "/api/me/demographics", ABOUT)
        self.birth()  # a later birth take keeps the demographic keys
        v = self.export()["profile"]["modules"]["subject"]["values"]
        self.assertEqual((v["subject.sex_at_birth"], v["subject.gender_identity"]), ("female", "woman"))
        self.assertEqual(v["subject.birth.date"], "1995-03-01")

    def test_asked_once(self):
        self.birth()
        self.call("PUT", "/api/me/demographics", ABOUT)
        sid, seen, fin = self.run_session(["anima_animus", "raadsr", "soir"])
        asked = {(q["exam"], q["item"]) for q in seen}
        self.assertFalse(asked & FILLED, asked & FILLED)
        self.assertEqual(fin["not_scored"], {})
        ex = self.export()
        aa = ex["profile"]["modules"]["anima_animus"]["values"]
        # the two routing answers "About you" holds are pointers to it, no stored value (group 4: both are removed keys)
        self.assertNotIn("anima_animus.input.sex_at_birth", aa)
        self.assertNotIn("anima_animus.input.gender_identity", aa)
        rows = ex["profile"]["modules"]["anima_animus"]["answers"]["anima_animus"]
        from descent import passage
        self.assertEqual((passage.resolve_pointer(ex["profile"], rows["sex_at_birth"]["pointer"]),
                          passage.resolve_pointer(ex["profile"], rows["gender_identity"]["pointer"])),
                         ("female", "woman"))
        # sex now was not asked (the identity answers it): no row, no stored value, and the reading is "unknown" (X21)
        self.assertNotIn("anima_animus.input.sex_now", aa)
        self.assertEqual(ex["readings"]["anima_animus.input.sex_now"]["value"], "unknown")
        # RAADS-R cover: gender from the identity, age from the birth date (ask-once overlaps)
        filled = self.app.runner.consistency_responses(self.app.db.one("SELECT id FROM account")["id"], sid)
        self.assertEqual(filled["anima_animus"]["gender_identity"]["answer"], "woman")
        self.assertEqual(filled["jyotish"]["birth_date"]["answer"], "1995-03-01")
        derived = {(d["exam"], d["item"]): d for d in
                   ex["profile"]["modules"]["consistency"]["values"]["consistency.asked_once"]}
        self.assertIn(("raadsr", "cover.gender"), derived)
        self.assertIn(("raadsr", "cover.age"), derived)
        # SOI-R: the norm row from the identity, worked out from the answers the take points to (T8 of
        # docs/OPEN-ITEMS.md); which key chose the row is provenance
        soir = ex["profile"]["modules"]["soir"]
        self.assertNotIn("soir.norm.sex", soir["values"])
        self.assertEqual(ex["readings"]["soir.norm.sex"]["value"], "female")
        self.assertEqual(set(soir["observation"]["about_you_from"]),
                         {"subject.birth.date", "subject.gender_identity", "subject.sex_at_birth"})
        self.assertEqual(soir["extra"]["norm_source"]["sex_from"], "subject.gender_identity")
        self.assertNotIn("norm", soir["extra"])

    def test_norm_row_from_sex_at_birth(self):
        self.birth()
        self.call("PUT", "/api/me/demographics", {"sex_at_birth": "male", "gender_identity": "non-binary"})
        self.run_session(["soir"])
        ex = self.export()
        soir = ex["profile"]["modules"]["soir"]
        self.assertEqual((ex["readings"]["soir.norm.sex"]["value"], soir["extra"]["norm_source"]["sex_from"]),
                         ("male", "subject.sex_at_birth"))

    def test_in_session_answer_is_scored_forward_only(self):
        """Without "About you", the routing form asks in the session; the answer feeds that session's scoring
        and is not written back into the subject's intake (account or subject.*)."""
        def ans(q, n):
            return {"sex_at_birth": "male", "gender_identity": "man"}.get(q["item"], pick(q, n)) \
                if q["exam"] == "anima_animus" else pick(q, n)
        sid, seen, fin = self.run_session(["anima_animus"], ans)
        asked = {(q["exam"], q["item"]) for q in seen}
        self.assertTrue({("anima_animus", "sex_at_birth"), ("anima_animus", "gender_identity")} <= asked)
        block = self.export()["profile"]["modules"]["anima_animus"]
        # the take stores the two answers as given (answer rows; group 4: neither is a stored value)
        self.assertNotIn("anima_animus.input.sex_at_birth", block["values"])
        self.assertNotIn("anima_animus.input.gender_identity", block["values"])
        rows = block["answers"]["anima_animus"]
        self.assertEqual((rows["sex_at_birth"], rows["gender_identity"]), ("male", "man"))
        st, me = self.call("GET", "/api/me")
        self.assertEqual((me["sex_at_birth"], me["gender_identity"], me["demographics"]), (None, None, False))
        self.assertNotIn("subject", self.export()["profile"]["modules"])
        sid2, seen2, _ = self.run_session(["anima_animus"])
        self.assertTrue({("anima_animus", "sex_at_birth"), ("anima_animus", "gender_identity")}
                        <= {(q["exam"], q["item"]) for q in seen2})  # still asked: About you is the place

    def test_open_session_keeps_its_answers(self):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["anima_animus"]})
        sid = xs["session_id"]
        st, out = self.call("PUT", "/api/exam-sessions/%s/answers/anima_animus/sex_at_birth" % sid, {"answer": "intersex"})
        self.assertEqual(st, 200, out)
        self.call("PUT", "/api/me/demographics", ABOUT)
        st, script = self.call("GET", "/api/exam-sessions/%s/script" % sid)
        items = {(i["exam"], i["item"]): i for i in script["items"]}
        self.assertEqual(items[("anima_animus", "sex_at_birth")]["state"]["answer"], "intersex")  # kept
        self.assertNotIn(("anima_animus", "gender_identity"), items)  # unanswered: off the path now
        self.assertNotIn(("anima_animus", "sex_now"), items)
        aid = self.app.db.one("SELECT id FROM account")["id"]
        by = self.app.runner.by_exam(aid, sid)["anima_animus"]
        self.assertEqual(by["sex_at_birth"]["answer"], "intersex")  # the session's own answer stands
        self.assertEqual(by["gender_identity"]["answer"], "woman")  # filled from the profile


class ReviewFindings(unittest.TestCase):
    """Regressions for the code review of the demographics and AACS work."""
    setUp = test_pipeline.Battery.setUp
    call = test_pipeline.Battery.call
    run_session = test_pipeline.Battery.run_session
    birth = Demographics.birth
    export = Demographics.export

    def aid(self):
        return self.app.db.one("SELECT id FROM account")["id"]

    def test_profile_answers_do_not_count_as_exams_taken(self):  # 1
        self.birth()
        self.call("PUT", "/api/me/demographics", ABOUT)
        sid, _, _ = self.run_session(["qcae"])
        resp = self.app.runner.consistency_responses(self.aid(), sid)
        self.assertEqual(set(resp), {"qcae"})  # nothing in a QCAE-only session reads them
        obs = self.export()["profile"]["modules"]["consistency"]["observation"]
        self.assertEqual((obs["confidence"], obs["items_answered"], obs["items_total"]), (1.0, 31, 31))
        sid, _, _ = self.run_session(["raadsr"])
        resp = self.app.runner.consistency_responses(self.aid(), sid)
        self.assertTrue(resp["jyotish"]["birth_date"]["profile"])
        self.assertNotIn("sex_at_birth", resp.get("anima_animus", {}))
        obs = self.export()["profile"]["modules"]["consistency"]["observation"]
        self.assertEqual(obs["items_total"], 92)  # the RAADS-R alone

    def test_skipped_row_is_filled_from_the_profile(self):  # 3
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["anima_animus"]})
        sid = xs["session_id"]
        self.call("PUT", "/api/exam-sessions/%s/answers/anima_animus/gender_identity" % sid, {"skip": True})
        self.call("PUT", "/api/me/demographics", ABOUT)
        by = self.app.runner.by_exam(self.aid(), sid)["anima_animus"]
        self.assertEqual(by["gender_identity"]["answer"], "woman")

    def test_short_aacs_take_keeps_the_earlier_reading(self):  # 4
        self.run_session(["aacs"], lambda q, n: 8)
        before_readings = self.export()["readings"]
        sid, seen, fin = self.run_session(["aacs"], lambda q, n: 2)  # answered whole, to set up a retake
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["aacs"]})
        sid = xs["session_id"]
        for i in ("1", "2", "3", "4"):
            self.call("PUT", "/api/exam-sessions/%s/answers/aacs/%s" % (sid, i), {"answer": 10})
        for i in ("5", "6"):
            self.call("PUT", "/api/exam-sessions/%s/answers/aacs/%s" % (sid, i), {"skip": True})
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        self.assertNotIn("aacs", fin["scored_modules"])
        # not dropped without a trace: the finish says why it was not scored (no score shown)
        self.assertIn("fewer than 5 of the 6 items", fin["not_scored"]["aacs"])
        row = self.app.db.one("SELECT scored FROM exam_session WHERE id = ?", (sid,))
        self.assertIn("aacs", json.loads(row["scored"])["errors"])
        ex = self.export()
        cur = ex["profile"]["modules"]["aacs"]
        self.assertEqual(ex["readings"]["aacs.continuum"]["value"], 0.2)  # the whole take before, not wiped
        self.assertNotEqual(cur["observation"]["observation_id"], "aacs-" + sid)
        self.assertEqual(before_readings["aacs.continuum"]["value"], 0.8)

    def test_prefer_not_to_say_and_non_binary_are_still_asked(self):  # 5
        self.call("PUT", "/api/me/demographics", {"sex_at_birth": "unknown", "gender_identity": "non-binary"})
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["anima_animus"]})
        st, script = self.call("GET", "/api/exam-sessions/%s/script" % xs["session_id"])
        items = {i["item"] for i in script["items"]}
        self.assertIn("sex_at_birth", items)  # "unknown" is not a given answer
        self.assertIn("sex_now", items)  # identity non-binary: sex now still routes
        self.assertNotIn("gender_identity", items)
        self.call("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
        st, script = self.call("GET", "/api/exam-sessions/%s/script" % xs["session_id"])
        items = {i["item"] for i in script["items"]}
        self.assertFalse({"sex_at_birth", "sex_now", "gender_identity"} & items)

    def test_one_store_so_me_and_runner_agree(self):  # 6, data-chain review 7
        from unittest import mock
        with mock.patch.object(self.app.store, "append_keys", side_effect=RuntimeError("profile down")):
            st, out = self.call("PUT", "/api/me/demographics", ABOUT)
        self.assertEqual(st, 500)
        st, me = self.call("GET", "/api/me")
        self.assertEqual((me["sex_at_birth"], me["demographics"]), (None, False))
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["anima_animus"]})
        st, script = self.call("GET", "/api/exam-sessions/%s/script" % xs["session_id"])
        self.assertIn("sex_at_birth", {i["item"] for i in script["items"]})  # the runner agrees: not given
        # a value that reaches the profile by any route is what /api/me shows (no account copy to repair)
        self.app.store.append_keys(self.app.db.one("SELECT subject_uid FROM account")[0], "subject", [
            ("subject." + f, v, {"observation_id": "t-" + f, "observed_at": "2026-12-12T00:00:00Z", "rater": "self",
                                 "source": "in_app", "instrument": "about you"}) for f, v in ABOUT.items()])
        st, me = self.call("GET", "/api/me")
        self.assertEqual((me["sex_at_birth"], me["gender_identity"], me["demographics"]), ("female", "woman", True))
        st, script = self.call("GET", "/api/exam-sessions/%s/script" % xs["session_id"])
        self.assertNotIn("sex_at_birth", {i["item"] for i in script["items"]})

    def test_columns_of_an_earlier_store_move_to_the_profile_once(self):
        from examrunner.app import App
        from tests import helpers as H
        self.app.db.x("UPDATE account SET sex_at_birth = 'female', gender_identity = 'woman', demographics_at = 'x' "
                      "WHERE id = ?", (self.aid(),))
        app2 = App(self.app.cfg, http=H.FakeHTTP())
        self.addCleanup(app2.db.close)
        self.assertEqual(tuple(app2.db.one("SELECT sex_at_birth, gender_identity, demographics_at FROM account")),
                         (None, None, None))
        v = self.export()["profile"]["modules"]["subject"]["values"]
        self.assertEqual((v["subject.sex_at_birth"], v["subject.gender_identity"]), ("female", "woman"))

    def test_put_birth_rejects_a_future_date(self):  # follow-up 7: a negative age cannot arise
        import datetime as dt
        future = (dt.date.today() + dt.timedelta(days=3)).isoformat()
        st, out = self.call("PUT", "/api/me/birth", {"date": future, "time": None, "place": None})
        self.assertEqual(st, 400, out)
        st, out = self.call("GET", "/api/me/birth")
        self.assertEqual(st, 404, out)
        st, out = self.call("PUT", "/api/me/birth", {"date": dt.date.today().isoformat(), "time": None, "place": None})
        self.assertEqual(st, 200, out)


if __name__ == "__main__":
    unittest.main()
