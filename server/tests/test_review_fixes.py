"""Code-review findings on the exam runner (PR #2): birth data re-entry, explanations, finish
retries and races, ptarousal across sessions, PAS entries the scorer leaves empty, offset rounding,
the uncertainty field, and booleans as answers.
Run from server/: python -m unittest discover -s tests -t . -v"""
import datetime as dt
import itertools
import json
import threading
import unittest
from unittest import mock

from tests import helpers as H
from tests.test_e2e import pick
from tests.test_geonames import build_fixture_db
from examrunner import birthtime
from examrunner.app import App
from examrunner.db import loads

BIRTH_KEYS = {"date": "date", "time": "time", "time_uncertainty_min": "time_uncertainty_min", "place": "place_name",
              "lat": "lat", "lon": "lon", "tz": "tz", "geonameid": "geonameid", "utc": "utc",
              "utc_offset": "utc_offset", "offset_source": "offset_source", "time_check": "time_check"}
PARIS_TX = 4717560
KOLKATA = 1275004


class Base(unittest.TestCase):
    def make_app(self, cfg):
        self.app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        st, out = self.call("POST", "/api/auth/dev", {"subject": "review"})
        self.token = out["token"]

    def call(self, method, path, body=None, query=None):
        headers = {"Authorization": "Bearer " + self.token} if getattr(self, "token", None) else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    def uid(self):
        return self.app.db.q("SELECT subject_uid FROM account ORDER BY id DESC LIMIT 1")[0][0]

    def modules(self, strict=False):
        return self.app.store.snapshot(self.uid(), strict=strict)["modules"]

    def start(self, exams, answer=pick):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": exams})
        self.assertEqual(st, 201, xs)
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"], "answer": answer(q, n)}
            if q.get("part_b"):
                body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual(st, 200, (q, nxt))
            n += 1
        return sid

    def finish(self, sid):
        return self.call("POST", "/api/exam-sessions/%s/finish" % sid)


# ---- 1: re-entered birth data replaces every subject.birth.* key and the Jyotish take -------------
class BirthReentry(Base):
    def setUp(self):
        tmp = H.tempdir(self)
        cfg = H.config(tmp)
        cfg.geocoder, cfg.geonames_db, cfg.geonames_build = "geonames", build_fixture_db(tmp), False
        cfg.timezone_provider = "timezonefinder"
        self.make_app(cfg)
        self.addCleanup(self.app.geo.close)

    def put(self, body):
        st, out = self.call("PUT", "/api/me/birth", body)
        self.assertEqual(st, 200, out)
        return out

    def assert_birth_keys_match_record(self):
        st, rec = self.call("GET", "/api/me/birth")
        self.assertEqual(st, 200, rec)
        v = self.modules()["subject"]["values"]
        got = {k: v.get("subject.birth." + k) for k in BIRTH_KEYS}
        want = {k: rec[c] for k, c in BIRTH_KEYS.items()}
        self.assertEqual(got, want)
        return rec

    SEATTLE_PIN = {"name": "pin", "lat": 47.6, "lon": -122.3}  # a chart the Jyotish stub driver has recorded

    def first(self):
        b = self.put({"date": "1990-01-01", "time": "12:00", "place": self.SEATTLE_PIN})
        self.assertEqual(b["jyotish"], "computed")
        self.assert_birth_keys_match_record()
        jy = self.modules()["jyotish"]
        self.assertTrue(jy["values"])
        return jy["observation"]

    def assert_jyotish_cleared(self, old):
        jy = self.modules()["jyotish"]
        self.assertNotEqual(jy["observation"], old)
        self.assertEqual(jy["values"], {})

    def assert_outputs_still_render(self):
        for path in ("/api/me/profile", "/api/me/scene", "/api/me/insights", "/api/me/writeup", "/api/me/export"):
            st, out = self.call("GET", path)
            self.assertEqual(st, 200, (path, out))

    def test_cleared_time_and_changed_place(self):
        # Paris (Texas) with a time: geonameid, utc and offset stored (the stub driver has no chart for it)
        b = self.put({"date": "1990-05-01", "time": "10:00", "place": {"geonameid": PARIS_TX}})
        self.assertTrue(b["jyotish"].startswith("failed"), b)
        rec = self.assert_birth_keys_match_record()
        self.assertEqual((rec["geonameid"], rec["utc"]), (PARIS_TX, "1990-05-01T15:00Z"))
        # a map pin with a time: the geonameid goes, the chart is computed
        old = self.first()
        # Paris again, time unknown: utc, offset and the chart go
        b = self.put({"date": "1990-01-01", "time": None, "place": {"geonameid": PARIS_TX}})
        self.assertTrue(b["jyotish"].startswith("not run"), b)
        rec = self.assert_birth_keys_match_record()
        self.assertEqual((rec["geonameid"], rec["utc"], rec["utc_offset"], rec["time"]), (PARIS_TX, None, None, None))
        self.assert_jyotish_cleared(old)
        self.assert_outputs_still_render()
        # a map pin, time unknown: the geonameid goes too
        self.put({"date": "1990-01-01", "time": None, "place": self.SEATTLE_PIN})
        rec = self.assert_birth_keys_match_record()
        self.assertIsNone(rec["geonameid"])
        self.assert_jyotish_cleared(old)

    def test_engine_failure(self):
        old = self.first()
        with mock.patch("jyotish.jyotish.main", side_effect=RuntimeError("engine down")):
            b = self.put({"date": "1945-06-01", "time": "12:00", "time_uncertainty_min": 30, "place": {"geonameid": KOLKATA}})
        self.assertTrue(b["jyotish"].startswith("failed"), b)
        rec = self.assert_birth_keys_match_record()
        self.assertEqual((rec["geonameid"], rec["utc"]), (KOLKATA, "1945-06-01T05:30Z"))
        self.assert_jyotish_cleared(old)
        self.assert_outputs_still_render()
        # computed again afterwards (a minute later, so it is not the first chart's content again): current
        later = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=1)).replace(microsecond=0)
        with mock.patch("examrunner.pipeline.now_iso", lambda: later.isoformat().replace("+00:00", "Z")):
            self.first()

    def test_key_observations_of_earlier_versions_do_not_outlive_new_data(self):
        self.put({"date": "1990-05-01", "time": "10:00", "place": {"geonameid": PARIS_TX}})
        at = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=1)).replace(microsecond=0)
        at = at.isoformat().replace("+00:00", "Z")
        self.app.store.append_keys(self.uid(), "subject", [  # as the earlier server stored them
            ("subject.birth." + k, v, {"observation_id": "legacy-%s" % k, "observed_at": at, "rater": "self",
                                       "source": "in_app", "instrument": "birth data"})
            for k, v in (("geonameid", PARIS_TX), ("utc", "1990-05-01T15:00Z"), ("tz", "America/Chicago"))])
        self.put({"date": "1990-05-01", "time": None, "place": self.SEATTLE_PIN})
        rec = self.assert_birth_keys_match_record()
        self.assertEqual((rec["geonameid"], rec["utc"], rec["tz"]), (None, None, "America/Los_Angeles"))
        from uprofile.export import validate
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        self.assertEqual(validate(ex["profile"]), [])
        vals = ex["profile"]["modules"]["subject"]["values"]
        self.assertNotIn("subject.birth.geonameid", vals)
        self.assertNotIn("subject.birth.utc", vals)

    def test_strict_export_is_valid_after_clearing(self):
        from uprofile.export import validate
        self.first()
        self.put({"date": "1990-01-01", "time": None, "place": self.SEATTLE_PIN})
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        self.assertEqual(validate(ex["profile"]), [])


# ---- 8: time_uncertainty_min is checked before anything is stored ----------------------------------
class BirthUncertainty(Base):
    def setUp(self):
        self.make_app(H.config(H.tempdir(self)))

    def test_rejected_before_storing(self):
        for bad in ("abc", -5, True, [15], {"min": 15}):
            st, out = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": bad,
                                                         "place": {"query": "Seattle"}})
            self.assertEqual(st, 400, (bad, out))
        st, out = self.call("GET", "/api/me/birth")
        self.assertEqual(st, 404, out)
        self.assertFalse(self.app.store.has_subject(self.uid()))
        for ok in (None, 0, 15, 7.5):
            st, out = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": ok,
                                                         "place": {"query": "Seattle"}})
            self.assertEqual((st, out.get("time_uncertainty_min")), (200, ok), out)


# ---- 2, 3, 4, 6, 9: sessions ------------------------------------------------------------------------
class Sessions(Base):
    def setUp(self):
        self.make_app(H.config(H.tempdir(self)))

    def test_re_explaining_a_divergence(self):
        def ans(q, n):
            opts = q["response"].get("options") or []
            if q["exam"] == "qcae":
                return 4
            if q["exam"] == "raadsr" and opts and opts[0]["value"] == "now_and_young":
                return "now_and_young"
            return pick(q, n)
        sid = self.start(["qcae", "raadsr"], ans)
        st, fin = self.finish(sid)
        self.assertEqual(st, 200, fin)
        f = fin["follow_ups"][0]
        for text in ("It changed.", "On reflection, it changed after school."):
            st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": text})
            self.assertEqual(st, 200, out)
            self.assertEqual(next(x for x in out["follow_ups"] if x["id"] == f["id"])["explanation"], text)
        divs = self.modules()["consistency"]["values"]["consistency.divergences"]
        self.assertEqual(next(d for d in divs if d["id"] == f["id"])["explanation"], text)

    def clock(self):
        """A clock that moves a second per call, so a retry is not saved by landing in the same second."""
        t0 = dt.datetime(2026, 12, 10, 12, 0, 0, tzinfo=dt.timezone.utc)
        n = itertools.count()
        return lambda: (t0 + dt.timedelta(seconds=next(n))).isoformat().replace("+00:00", "Z")

    def test_interrupted_finish_can_be_retried(self):
        class Interrupted(BaseException):
            pass
        sid = self.start(["qcae", "raadsr", "soir"])
        clock = self.clock()
        with mock.patch("examrunner.pipeline.now_iso", clock), mock.patch("examrunner.app.now_iso", clock):
            with mock.patch("examrunner.pipeline.score_soir", side_effect=Interrupted()):
                with self.assertRaises(Interrupted):
                    self.finish(sid)
            # consistency, qcae and raadsr were stored before the interruption
            self.assertIn("qcae", self.modules())
            st, out = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": "soir", "item": "1", "answer": 1})
            self.assertEqual(st, 400, out)  # answers are closed once a finish has started
            st, fin = self.finish(sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(fin["not_scored"], {})
        self.assertEqual(sorted(fin["scored_modules"]), ["qcae", "raadsr", "soir"])
        self.assertEqual(fin["status"], "scored")
        mods = self.modules()
        for m in ("consistency", "qcae", "raadsr", "soir"):
            self.assertEqual(mods[m]["observation"]["observation_id"], "%s-%s" % (m, sid))
            self.assertNotIn("history", mods[m])
        st, again = self.finish(sid)
        self.assertEqual(st, 409, again)

    def test_concurrent_finishes(self):
        sid = self.start(["qcae", "soir"])
        import examrunner.pipeline as P
        real, entered, go, calls = P.score_qcae, threading.Event(), threading.Event(), []

        def slow(*a, **k):
            calls.append(1)
            if len(calls) == 1:
                entered.set()
                go.wait(10)
            return real(*a, **k)
        results = []
        with mock.patch("examrunner.pipeline.score_qcae", slow):
            t = threading.Thread(target=lambda: results.append(self.finish(sid)))
            t.start()
            self.assertTrue(entered.wait(10))
            results.append(self.finish(sid))
            go.set()
            t.join(20)
        self.assertEqual(sorted(st for st, _ in results), [200, 409], results)
        self.assertEqual(len(calls), 1)
        ok = next(out for st, out in results if st == 200)
        self.assertEqual(ok["not_scored"], {})
        row = self.app.db.one("SELECT status, scored FROM exam_session WHERE id = ?", (sid,))
        self.assertEqual((row["status"], loads(row["scored"])["errors"]), ("scored", {}))

    def test_ptarousal_answered_before_qcae_reaches_the_profile(self):
        self.finish(self.start(["borderline_pas"]))[1]
        self.assertNotIn("qcae", self.modules())
        st, fin = self.finish(self.start(["qcae"]))
        self.assertEqual(st, 200, fin)
        qcae = self.modules()["qcae"]
        extra = qcae.get("extra") or {}
        # the take names the observation it carried the six answers over from and keeps no copy of them (X21, statement
        # 28); the reading made from them is worked out when the vessel is opened
        self.assertNotIn("ptarousal_responses", extra)
        carried = (qcae["observation"].get("carried_over") or [])
        self.assertEqual([c["instrument"] for c in carried], ["QCAE:ptarousal_responses"], carried)
        self.assertTrue(carried[0]["from"])
        st, ex = self.call("GET", "/api/me/export")
        self.assertIn("qcae.perspective_taking_stability", ex["readings"])
        self.assertIn("ptarousal", (extra.get("proposed") or {}))

    def test_ptarousal_in_the_same_session_wins(self):
        def first(q, n):
            return 1 if q["item"].startswith("ptarousal.") else pick(q, n)

        def second(q, n):
            return 4 if q["item"].startswith("ptarousal.") else pick(q, n)
        self.finish(self.start(["borderline_pas"], first))
        self.finish(self.start(["qcae", "borderline_pas"], second))
        extra = self.modules()["qcae"]["extra"]
        self.assertEqual(set(extra["ptarousal_responses"].values()), {4})

    def test_pas_entry_the_scorer_leaves_empty_does_not_lose_wechsler(self):
        import pas.observe
        real = pas.observe.score

        def score(inp, *a, **k):
            return None if inp.get("kind") == "pasq" else real(inp, *a, **k)
        sid = self.start(["pasq", "pas_wechsler"])
        with mock.patch.object(pas.observe, "score", score):
            st, fin = self.finish(sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(fin["not_scored"], {})
        self.assertIn("pas", fin["scored_modules"])
        p = self.modules()["pas"]
        self.assertEqual(p["observation"]["observation_id"], "pas-%s" % sid)
        # the Wechsler take is the current take: its Normal Level is worked out when the take is opened (group 5)
        self.assertNotIn("pas.normal_level", p["values"])
        st, ex = self.call("GET", "/api/me/export")
        self.assertTrue(ex["readings"]["pas.normal_level"]["worked_out"])

    def test_boolean_is_not_an_option(self):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": ["qcae"]})
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        q = nxt["question"]
        self.assertIn(1, [o["value"] for o in q["response"]["options"]])
        for v in (True, False):
            st, out = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": q["exam"], "item": q["item"], "answer": v})
            self.assertEqual(st, 400, (v, out))
        st, out = self.call("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": q["exam"], "item": q["item"], "answer": 1})
        self.assertEqual(st, 200, out)


# ---- 7: offsets with seconds round the same way on both sides of UTC, and the engine agrees --------
class OffsetRounding(unittest.TestCase):
    def test_symmetric(self):
        for s in (1050, 1172, 4772, 17762, 19800, 30):
            pos, neg = birthtime.fmt_offset(dt.timedelta(seconds=s)), birthtime.fmt_offset(dt.timedelta(seconds=-s))
            self.assertEqual(neg[1:], pos[1:], s)
        self.assertEqual(birthtime.fmt_offset(dt.timedelta(seconds=-17762)), "-04:56")  # New York LMT
        self.assertEqual(birthtime.fmt_offset(dt.timedelta(seconds=4772)), "+01:20")    # Amsterdam

    def test_engine_reads_the_stored_instant(self):
        cases = [("1883-11-18", "12:01", "America/New_York", 0),   # LMT -4:56:02 / EST, clocks moved back
                 ("1937-07-01", "00:00", "Europe/Amsterdam", None),  # +1:19:32 -> +1:20, clocks moved forward
                 ("1880-01-01", "12:00", "America/New_York", None)]  # plain LMT reading
        for date, time, tz, fold in cases:
            conv = birthtime.to_utc(date, time, tz, fold=fold)
            local = dt.datetime.strptime("%s %s" % (date, time), "%Y-%m-%d %H:%M")
            from jyotish.jyotish import parse_tz, resolve_local
            zone = parse_tz(birthtime.engine_tz(tz, conv))
            if conv.get("time_check") == "nonexistent":  # the engine is given the offset in force before
                self.assertTrue(birthtime.engine_tz(tz, conv).startswith("UTC"))
            r = resolve_local(local, zone)
            self.assertEqual(r["status"], "ok", (date, tz))
            self.assertEqual(r["candidates"][0]["utc"].strftime("%Y-%m-%dT%H:%MZ"), conv["utc"], (date, tz, conv))
            self.assertEqual(r["candidates"][0]["utc"].second, 0, (date, tz))
            off = birthtime.parse_offset(conv["utc_offset"])
            self.assertEqual((local - off).strftime("%Y-%m-%dT%H:%MZ"), conv["utc"], (date, tz, conv))


if __name__ == "__main__":
    unittest.main()
