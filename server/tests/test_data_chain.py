"""Regressions for the data-chain review (docs/audit/data-chain/review.md): one source per fact, and data
that moves forward only. Each test names the finding it covers.
Run from server/: python -m unittest discover -s tests -t . -v"""
import json
import unittest
from unittest import mock

from tests import test_pipeline
from tests.test_e2e import pick

ITEM_PARTS = ("borderline.dsm.", "borderline.icd11.", "borderline.bollas.")


class DataChain(unittest.TestCase):
    call = test_pipeline.Battery.call

    def setUp(self):
        # a clock that moves a second per call, from today's midnight UTC, so the order of writes is the order
        # of the calls (not a tie within one second)
        import datetime as dt
        import itertools
        t0 = dt.datetime.combine(dt.datetime.now(dt.timezone.utc).date(), dt.time(), dt.timezone.utc)
        n = itertools.count()
        self.clock = lambda: (t0 + dt.timedelta(seconds=next(n))).isoformat().replace("+00:00", "Z")
        for mod in ("examrunner.runner", "examrunner.app", "examrunner.pipeline"):
            p = mock.patch(mod + ".now_iso", self.clock)
            p.start()
            self.addCleanup(p.stop)
        test_pipeline.Battery.setUp(self)
    run_session = test_pipeline.Battery.run_session

    def aid(self):
        return self.app.db.one("SELECT id FROM account")["id"]

    def uid(self):
        return self.app.db.one("SELECT subject_uid FROM account")["subject_uid"]

    def mods(self):
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        return ex["profile"]["modules"]

    def opened(self, module):
        """A module's values as its readers get them: the export's profile opened by the gather's as-of view
        (descent/passage.py open_take works out the readings a take no longer stores, Build plan group 1)."""
        from descent import as_of_view
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        return as_of_view(ex["profile_loose"])["blocks"][module]["values"]

    def answer_all(self, sid, answer=pick, skip=lambda q: False):
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"]}
            body.update({"skip": True} if skip(q) else {"answer": answer(q, n)})
            if q.get("part_b") and not skip(q):
                body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual(st, 200, nxt)
            n += 1

    # ---- 1: a Borderline re-score keeps the item-derived values ----------------------------------------
    def test_borderline_rescore_keeps_item_parts(self):
        self.run_session(["borderline_pas"])
        # the readings of a Borderline take are worked out when it is opened (Build plan group 6: the take stores none), so
        # the item-derived values are read from the opened view; the removed icd11 and Bollas total keys are not shown
        before = {k: v for k, v in self.opened("borderline").items() if k.startswith(ITEM_PARTS)}
        self.assertIsNotNone(before.get("borderline.dsm.1"))
        self.assertEqual({k for k in self.mods()["borderline"]["values"] if k.startswith(ITEM_PARTS)}, set())  # stored: none
        sid, _, fin = self.run_session(["qcae"])
        self.assertIn("borderline", fin["scored_modules"])  # re-scored (borderline_auto)
        bl = self.mods()["borderline"]
        self.assertEqual(bl["observation"]["observation_id"], "borderline-" + sid)
        after = {k: v for k, v in self.opened("borderline").items() if k.startswith(ITEM_PARTS)}
        self.assertEqual(after, before)

    # ---- 2: consistency combines the sessions; an explanation does not re-date a session ----------------
    def test_consistency_is_the_subjects_not_the_last_sessions(self):
        def contradict(q, n):
            opts = q["response"].get("options") or []
            if q["exam"] == "qcae":
                return 4
            if q["exam"] == "raadsr" and opts and opts[0]["value"] == "now_and_young":
                return "now_and_young"
            return pick(q, n)
        sid_a, _, fin_a = self.run_session(["anima_animus", "raadsr"], contradict)
        # since group 1 the combined take stores the comparisons, divergences and ask-once record; the scores and
        # counts are worked out from them when the vessel is opened
        va = self.opened("consistency")
        self.assertIsNotNone(va.get("consistency.score.raadsr"))
        self.assertIsNotNone(va.get("consistency.score.anima_animus"))
        self.run_session(["soir"])
        vb = self.opened("consistency")
        for e in ("raadsr", "anima_animus"):  # a later session that did not compare them leaves them
            self.assertEqual(vb.get("consistency.score." + e), va["consistency.score." + e], e)
        self.assertIsNotNone(vb.get("consistency.score.soir"))
        a_divs = {d["id"] for d in va["consistency.divergences"]}
        self.assertTrue(a_divs <= {d["id"] for d in vb["consistency.divergences"]})
        # explaining a divergence of A afterwards keeps B's scores current
        self.assertTrue(fin_a["follow_ups"], fin_a)
        f = fin_a["follow_ups"][0]
        st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid_a, {"id": f["id"], "text": "It changed."})
        self.assertEqual(st, 200, out)
        vc = self.opened("consistency")
        self.assertEqual(vc.get("consistency.score.soir"), vb["consistency.score.soir"])
        self.assertEqual(next(d for d in vc["consistency.divergences"] if d["id"] == f["id"])["explanation"],
                         "It changed.")
        self.assertEqual(vc["consistency.unexplained"], vb["consistency.unexplained"] - 1)

    # ---- 4: earlier answers come from finished sessions; a newer partial set does not hide a complete one --
    def test_earlier_answers_only_from_finished_complete_sets(self):
        sid_a, _, _ = self.run_session(["paibor"], lambda q, n: int(q["item"]) % 4)
        # the PAI-BOR's raw total is a removed key (nothing reads it, group 6): the 24 features, worked out from the
        # answers as given, say what was carried over
        feats = lambda v: {k: x for k, x in v.items() if k.startswith("borderline.features.")}
        total = feats(self.opened("borderline"))
        self.assertEqual(len(total), 24)
        # an abandoned session with one PAI-BOR item answered (still open)
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["paibor"]})
        self.call("PUT", "/api/exam-sessions/%s/answers/paibor/1" % xs["session_id"], {"answer": 3})
        # a finished retake with every item but one skipped
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["paibor"]})
        self.answer_all(xs["session_id"], lambda q, n: 3, skip=lambda q: q["item"] != "1")
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % xs["session_id"])
        self.assertEqual(st, 200, fin)
        self.run_session(["qcae"])  # re-scores Borderline from the earlier answers
        v = self.opened("borderline")
        self.assertEqual(feats(v), total)
        self.assertNotIn("borderline.paibor.total", v)
        groups = (("paibor", ("",)),)
        got = self.app.runner.earlier_answers(self.aid(), "xs-none", groups)
        self.assertEqual(len(got["paibor"]), 24)

    # ---- 5: a failing consistency check does not strand the session --------------------------------------
    def test_check_failure_does_not_stop_the_scorers(self):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["qcae", "soir", "aacs"]})
        sid = xs["session_id"]
        self.answer_all(sid)
        with mock.patch("examrunner.pipeline.ccheck.run", side_effect=KeyError("registry id gone")):
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(fin["status"], "scored")
        self.assertIn("consistency", fin["not_scored"])
        for m in ("qcae", "soir", "aacs"):
            self.assertIn(m, fin["scored_modules"])

    # ---- 8: the profile is the one store of the birth data, written first ---------------------------------
    def test_birth_data_one_store_written_first(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "place": {"query": "Seattle"}})
        self.assertEqual((st, b["babylonian"]), (200, "computed"), b)
        bab = self.mods()["babylonian"]["observation"]
        from uprofile.store import Store
        real = Store.append

        def refuse(s, subject, namespace, doc):
            if namespace == "subject":
                raise RuntimeError("store locked")
            return real(s, subject, namespace, doc)
        with mock.patch.object(Store, "append", refuse):
            st, out = self.call("PUT", "/api/me/birth", {"date": "1991-05-05", "time": None, "place": None})
        self.assertEqual(st, 503, out)
        st, rec = self.call("GET", "/api/me/birth")
        self.assertEqual(rec["date"], "1990-01-01")
        self.assertEqual(self.app.db.one("SELECT date FROM birth")["date"], "1990-01-01")
        m = self.mods()
        self.assertEqual(m["babylonian"]["observation"], bab)  # the reading of 1990 stands, for 1990
        self.assertTrue(m["babylonian"]["values"])
        self.assertEqual(m["subject"]["values"]["subject.birth.date"], "1990-01-01")
        # every reader reads the profile: a table that disagrees is not read
        self.app.db.x("UPDATE birth SET date = '1970-01-01'")
        st, rec = self.call("GET", "/api/me/birth")
        self.assertEqual(rec["date"], "1990-01-01")
        self.assertEqual(self.app._birth(self.aid())["date"], "1990-01-01")  # the chart sphere's input

    # ---- 9: a session is shown and scored by the definition it was created with ----------------------------
    def test_frozen_sequence_is_read_not_the_live_definitions(self):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["pasqb", "anima_animus"]})
        sid = xs["session_id"]
        self.answer_all(sid)

        def gone(*a, **k):
            raise KeyError("definition changed")
        with mock.patch("examrunner.runner.load", gone), mock.patch("exams.load", gone):
            st, nxt = self.call("GET", "/api/exam-sessions/%s/script" % sid)
            self.assertEqual(st, 200, nxt)
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(fin["not_scored"], {})
        self.assertTrue({"pas", "anima_animus"} <= set(fin["scored_modules"]))

    # ---- 11: the answers given once are injected from the session's own profile_fill rows ------------------
    def test_profile_injection_follows_the_session_sequence(self):
        self.call("PUT", "/api/me/birth", {"date": "1995-03-01", "time": None, "place": None})
        self.call("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["raadsr"]})
        sid = xs["session_id"]
        self.answer_all(sid)
        resp = self.app.runner.consistency_responses(self.aid(), sid)
        self.assertEqual(resp["jyotish"]["birth_date"], {"answer": "1995-03-01", "at": mock.ANY, "profile": True})
        self.assertEqual(resp["anima_animus"]["gender_identity"]["answer"], "woman")
        row = self.app.db.one("SELECT sequence FROM exam_session WHERE id = ?", (sid,))
        seq = json.loads(row["sequence"])
        for q in seq:
            if q["item"] == "cover.age":
                q["profile_fill"].pop("from")
        self.app.db.x("UPDATE exam_session SET sequence = ? WHERE id = ?", (json.dumps(seq), sid))
        resp = self.app.runner.consistency_responses(self.aid(), sid)
        self.assertNotIn("jyotish", resp)  # nothing injected that the session's rows do not name
        self.assertIn("gender_identity", resp["anima_animus"])

    # ---- 14: pasqbs is scored with the pole the subject saw --------------------------------------------------
    def test_pasqbs_scored_with_the_pole_shown(self):
        self.run_session(["pasq"])
        prim = {d: self.opened("pas").get("pas.%s.primitive" % d) for d in ("ei", "rf", "au")}  # a take stores none (group 5b)
        self.assertTrue(all(prim.values()), prim)
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["borderline_pas"]})
        sid = xs["session_id"]
        self.answer_all(sid)
        flip = {"E": "I", "I": "E", "R": "F", "F": "R", "A": "U", "U": "A"}
        other = flip[str(prim["ei"]).rstrip("+")[:1]]
        self.app.store.append_keys(self.uid(), "pas", [("pas.ei.primitive", other, {
            "observation_id": "t-flip", "observed_at": self.clock(), "rater": "self", "source": "in_app",
            "instrument": "test"})])
        self.assertEqual(self.opened("pas")["pas.ei.primitive"], other)  # the profile's pole changed
        import pas.observe
        seen, real = [], pas.observe.score

        def spy(inp, *a, **k):
            seen.append(inp)
            return real(inp, *a, **k)
        with mock.patch.object(pas.observe, "score", spy):
            st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        poles = next(i["pasqbs"]["primitive_poles"] for i in seen if "pasqbs" in i)
        self.assertEqual(poles["ei"], prim["ei"])


if __name__ == "__main__":
    unittest.main()
