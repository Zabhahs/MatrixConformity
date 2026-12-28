"""Every reading worked out at the passage equals what the scorer stored for the same take (docs/design/essence.md
section 3.1, "Tests"; Build plan, step 0a). The battery (every exam, with birth data) is run through the app; each
take's essence is then built as the change keeps it: its stored keys without the readings (registry `held`
"passage" or "removed"), its side block, and its answers, filed as the profile registry's item list files them
(modules/profile/uprofile/registry/items.json). Its home module's `readings.work_out` must return exactly the
stored value of every reading the take holds. Run from server/: python -m unittest tests.test_passage"""
import copy
import json
import os
import time
import unittest
from unittest import mock

from tests import helpers as H
from tests.test_e2e import pick
from tests.test_pipeline import ALL
from examrunner.app import App
from examrunner.db import dumps

from consistency import readings as creadings
from descent import as_of_view, passage

REGISTRY = os.path.join(H.REPO, "modules", "profile", "uprofile", "registry")


def _load(name):
    with open(os.path.join(REGISTRY, name), encoding="utf-8") as f:
        return json.load(f)


AXES = _load("axes.json")
HELD = {a["key"]: a["held"] for a in AXES["axes"]}
# readings whose passages row says the function does not make them yet: the scorer keeps storing them
NOT_MADE = {r["key"] for r in AXES["passages"] if r.get("not_made")}
KEPT_STORED = {r["key"] for r in AXES["passages"] if r.get("kept_stored")}  # the 12 PAS readings a supplements-only session stores as key observations (group 5b)
ITEMS = {(r["exam"], r["item"]): r for r in _load("items.json")["rows"] if r["kind"] in ("item", "observer")}
# Answers each PAS take of a session is scored from (pipeline.score_pas: the PASQ take first, then the Wechsler
# take, which the supplements are folded into).
PAS_TAKE_OF = {"pasq": 0, "pasqb": 0, "pas_wechsler": -1, "pasqc": -1, "pasqbs": -1}


def last_pick(q, n):
    """Another deterministic answer: the options taken from the other end, numbers from the top."""
    r = q["response"]
    if r.get("options"):
        return r["options"][-1 - (n * 3) % len(r["options"])]["value"]
    if r["type"] in ("integer", "number", "unanchored"):
        lo, hi = r.get("min", 0), r.get("max", 20)
        return int(hi - (n * 5) % (hi - lo + 1))
    return pick(q, n)


class AppCase(unittest.TestCase):
    """The app with a signed-in account, and the battery run through it."""

    def setUp(self):
        # the combined consistency each finish made, every value included (Pipeline.store_consistency returns it;
        # the take it stores keeps only what is not worked out, Build plan group 1)
        from examrunner import pipeline as P
        self.combined_docs = []
        real = P.Pipeline.store_consistency

        def spy(pl, *a, **kw):
            doc = real(pl, *a, **kw)
            self.combined_docs.append(copy.deepcopy(doc))
            return doc
        patch = mock.patch.object(P.Pipeline, "store_consistency", spy)
        patch.start()
        self.addCleanup(patch.stop)
        # the values each chart engine's document gave, before the store left out the readings worked out on opening
        # (uprofile.ingest._essence_only, Build plan group 2)
        from uprofile import ingest as I
        self.engine_values = {}
        real_essence = I._essence_only

        def essence_spy(module, take, view=None):
            self.engine_values[module] = copy.deepcopy(take.get("values") or {})
            return real_essence(module, take, view)
        patch = mock.patch.object(I, "_essence_only", essence_spy)
        patch.start()
        self.addCleanup(patch.stop)
        # the values each questionnaire scorer gave, before the pipeline left out the readings worked out on opening
        # (Pipeline.essence_only, Build plan group 3); the last take of each module
        self.scorer_docs = {}
        self.pas_entries = []  # every PAS entry the scorer made, in the order stored: (entry, keys only)
        real_only = P.Pipeline.essence_only

        def only_spy(pl, module, entry, *a, **kw):
            self.scorer_docs[module] = copy.deepcopy(entry.get("values") or {})
            if module == "pas":
                self.pas_entries.append((copy.deepcopy(entry), False))
            return real_only(pl, module, entry, *a, **kw)
        patch = mock.patch.object(P.Pipeline, "essence_only", only_spy)
        patch.start()
        self.addCleanup(patch.stop)
        real_keys = P.Pipeline._append_keys

        def keys_spy(pl, subject, module, sid, entry, *a, **kw):
            if module == "pas":
                self.pas_entries.append((copy.deepcopy(entry), True))
            return real_keys(pl, subject, module, sid, entry, *a, **kw)
        patch = mock.patch.object(P.Pipeline, "_append_keys", keys_spy)
        patch.start()
        self.addCleanup(patch.stop)
        self.app = App(H.config(H.tempdir(self)), http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        st, out = self.call("POST", "/api/auth/dev", {"subject": "passage"})
        self.token = out["token"]

    def call(self, method, path, body=None):
        headers = {"Authorization": "Bearer " + self.token} if getattr(self, "token", None) else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, {}, headers, raw, "application/json")

    def run_battery(self, answer, exams=ALL, birth=True, skip=None):
        if birth:
            st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00",
                                                       "time_uncertainty_min": 15, "place": {"query": "Seattle"}})
            self.assertEqual(st, 200, b)
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": exams})
        self.assertEqual(st, 201, xs)
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"], "answer": answer(q, n)}
            if skip and skip(q, n):
                body = {"exam": q["exam"], "item": q["item"], "skip": True}
            elif q.get("part_b"):
                body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual(st, 200, nxt)
            n += 1
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200)
        return ex

    @staticmethod
    def answer_rows(ex, n=0):
        """{module: {instrument: {code: answer}}} of a session's answers, filed by the item list; and the pole
        each pasqbs dimension was worded from."""
        out, poles = {}, {}
        for a in ex["exam_sessions"][n]["answers"]:
            row = ITEMS.get((a["exam"], a["item"]))
            if row is None or not row["stored"] or a.get("skipped") or a.get("answer") is None:
                continue
            out.setdefault(row["module"], {}).setdefault(row["instrument"], {})[row["code"]] = a["answer"]
            sh = a.get("shown") or {}
            if row["instrument"] == "pasqbs" and sh.get("pole") and str(sh.get("by", "")).startswith("pas."):
                poles.setdefault(sh["by"].split(".")[1], sh["pole"])
        return out, poles

    @staticmethod
    def essence_keys(values):
        return {k: v for k, v in values.items() if HELD.get(k) not in ("passage", "removed")}

    def check(self, module, essence, stored, as_of=None):
        got = passage.work_out(module, essence, as_of)
        want = {k: v for k, v in stored.items() if HELD.get(k) == "passage" and v is not None and k not in NOT_MADE}
        # the polar lines and shares (group 7) are readings no scorer stores: they are held to modules/polar's score.py instead
        # (polar_proof), not to a stored value
        got = {k: v for k, v in got.items() if HELD.get(k) == "passage" and k not in passage.polar_keys()}
        self.assertEqual(got, want, module)
        return got

    def polar_proof(self, subject, as_of=None):
        """The polar readings of one person's opened profile against modules/polar score.py on the answers the home modules hold:
        each module's current take (PAS: every take and supplement set its replay reads). Each one-sphere line must equal score.py's
        record for the line; the shares of each line, added as the gather's pooling step adds them (descent.pool), must give
        its position and number answered. A PAS block that holds key observations only (the supplements given alone) has its share too (X27). -> {"lines": n, "pooled": n} checked."""
        from polar import home, score as S
        snap = self.app.store.snapshot(subject, as_of, strict=False)
        view = passage.open_snapshot(snap, as_of)
        vals = {k: v for b in view["modules"].values() for k, v in (b.get("values") or {}).items()}
        m = home.load()
        rows = []
        for mod, b in snap["modules"].items():
            takes = list(b.get("history") or []) + [{"observation": b.get("observation"), "values": b.get("values") or {},
                                                      "answers": b.get("answers") or {}, "extra": b.get("extra") or {}}]
            use = takes + list(b.get("answer_sets") or []) if mod == "pas" else takes[-1:]
            for t in use:
                o = t.get("observation") or {}
                if not o.get("observation_id") or o.get("rater") == "observer":
                    continue
                for inst, rr in passage.take_answers(mod, t, snap).items():
                    for code, v in rr.items():
                        k = m.to_polar.get((inst, str(code)))
                        if k and v is not None:
                            rows.append({"exam": k[0], "item": k[1], "answer": v, "answered_at": o.get("observed_at") or "0"})
        want = S.score(sorted(rows, key=lambda r: r["answered_at"]), m.data, behind=False)["lines"]
        done = {"lines": 0, "pooled": 0}
        for r in home.keys():
            if r["kind"] == "line" and r["key"] in vals:
                self.assertEqual(vals[r["key"]], {f: want[r["line"]][f] for f in home.LINE_FIELDS if f in want[r["line"]]}, r["key"])
                done["lines"] += 1
        for lid in {r["line"] for r in home.keys() if r["kind"] == "share"}:
            have = [r for r in home.keys() if r["line"] == lid and r["kind"] == "share" and r["key"] in vals]
            if have:
                got = home.pooled([vals[r["key"]] for r in have], lid)
                self.assertEqual((got["position"], got["answered"]), (want[lid]["position"], want[lid]["answered"]), lid)
                done["pooled"] += 1
        return done

    def check_battery(self, name, answer, skip=None, exams=ALL):
        ex = H.once(self, name, lambda: self.run_battery(answer, exams=exams, skip=skip))
        mods = ex["profile_loose"]["modules"]
        rows, poles = self.answer_rows(ex)
        checked = []
        for module, block in sorted(mods.items()):
            if passage.readings_module(module) is None:
                continue
            take = {"observation": block["observation"], "values": block["values"], "extra": block.get("extra") or {}}
            if module == "pas":
                takes = [{"observation": h["observation"], "values": h["values"]} for h in block.get("history") or []]
                takes.append(take)
                essences = [passage.essence_of("pas", t, values=self.essence_keys(t["values"])) for t in takes]
                for inst, ans in rows.get("pas", {}).items():
                    essences[PAS_TAKE_OF[inst]].answers[inst] = ans
                essences[-1].extra["pasqbs_poles"] = poles
                essences[-1].history = essences[:-1]
                ess = essences[-1]
            else:
                # a chart take's pointer to the birth observation is followed in the profile, as the opening does
                obs = block["observation"]
                view = ex["profile_loose"] if obs.get("birth_observation") or obs.get(passage.FACTS_FROM) else None
                ess = passage.essence_of(module, take, values=self.essence_keys(block["values"]), view=view)
                for inst, ans in rows.get(module, {}).items():
                    ess.answers.setdefault(inst, ans)
            stored = block["values"]
            if module in passage.DROP_REMOVED:
                # a module whose group is done stores no reading on a new take (Build plan group 1): the reading
                # is then checked against the scorer's own computation, made again here from what it was made from
                # PAS: the block's values hold, besides a take's, the key observations of a session that gave the supplements alone
                # (the readings its passages rows mark kept_stored), never a removed key
                allowed = KEPT_STORED if module == "pas" else set()
                self.assertFalse([k for k in stored if HELD.get(k) in ("passage", "removed")
                                  and k not in NOT_MADE and k not in allowed], module)
                stored = self.scorer_values(module)
            got = self.check(module, ess, stored, ex["profile_loose"]["as_of"])
            checked.append((module, len(got)))
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        self.polar = self.polar_proof(subject)  # group 7: the polar lines and shares of the same people, against score.py
        return dict(checked)

    def scorer_values(self, module):
        """What the scorer computed for a module whose take no longer stores its readings. Da'at: the combined
        consistency the last finish made (Pipeline.store_consistency's result, every value included, as the take
        stored it before group 1), which must also equal the combination of the subject's session records made again
        here (consistency.readings.combined, today's check.combine). A chart: the values the engine's document gave
        (every reading included, as the take stored them before group 2). A questionnaire: the values its scorer gave
        (every reading included, as the take stored them before group 3 and, for Anima / Animus, before group 4, for
        Borderline before group 6; PAS: before group 5, the block the profile showed)."""
        from consistency import readings as creadings
        if module in ("jyotish", "babylonian"):
            self.assertIn(module, self.engine_values)
            return self.engine_values[module]
        if module in ("qcae", "raadsr", "soir", "aacs", "anima_animus", "borderline"):
            self.assertIn(module, self.scorer_docs)
            return self.scorer_docs[module]
        if module == "pas":
            # the block the profile showed after each entry the scorer made (the store's folding of takes and key
            # observations, pas.readings.fold), every reading and removed key included, as stored before group 5
            from pas import readings as preadings
            self.assertTrue(self.pas_entries)
            block = None
            for entry, keys_only in self.pas_entries:
                block = preadings.fold(block, entry, keys_only)
            return block["values"]
        self.assertEqual(module, "consistency")
        self.assertTrue(self.combined_docs)
        made = self.combined_docs[-1]["values"]
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        recs = creadings.latest_per_session(self.app.store.records(subject, "consistency"))
        self.assertTrue(recs)
        self.assertEqual(creadings.combined(recs)["values"], made)
        return made



class Battery(AppCase):
    def test_every_reading_equals_the_stored_value(self):
        checked = self.check_battery("battery", pick)
        for m in ("qcae", "raadsr", "soir", "aacs", "pas", "anima_animus", "borderline", "consistency", "jyotish",
                  "babylonian"):
            self.assertGreater(checked.get(m, 0), 0, m)
        # group 7: the six one-sphere lines and the 15 lines the shares make, all equal to score.py on the same answers
        self.assertEqual(self.polar, {"lines": 6, "pooled": 15})

    def test_pas_replayed_across_sessions(self):
        """A PASQ session, a Wechsler session, then the supplements alone (stored as an answer set and key
        observations): the replay of section 5, rule 6 gives the block the profile showed when the
        scorer's readings were stored (pas.readings.fold of the entries it made)."""
        def build():
            for exams in (["pasq", "pasqb"], ["pas_wechsler"], ["borderline_pas"]):
                ex = self.run_battery(pick, exams, birth=False)
                time.sleep(1.1)  # the sessions finish in distinct seconds, as they do for a person
            return ex
        ex = H.once(self, "pas-replayed", build)
        block = ex["profile_loose"]["modules"]["pas"]
        order = {s["session_id"]: i for i, s in enumerate(sorted(ex["exam_sessions"], key=lambda s: s["created_at"]))}
        sessions = sorted(ex["exam_sessions"], key=lambda s: order[s["session_id"]])
        takes = [{"observation": h["observation"], "values": h["values"]} for h in block.get("history") or []]
        takes.append({"observation": block["observation"], "values": block["values"], "extra": block.get("extra")})
        self.assertEqual(len(takes), 2)
        essences = [passage.essence_of("pas", t, values=self.essence_keys(t["values"])) for t in takes]
        n = {s["session_id"]: i for i, s in enumerate(ex["exam_sessions"])}
        for ess, s in zip(essences, sessions[:2]):
            rows, _ = self.answer_rows(ex, n[s["session_id"]])
            ess.answers = rows.get("pas", {})
        rows, poles = self.answer_rows(ex, n[sessions[2]["session_id"]])
        ans = rows.get("pas", {})
        self.assertTrue(ans.get("pasqc") and ans.get("pasqbs"))
        essences[-1].history = essences[:-1]
        # the supplements are an answer set (no PAS take in their session), at the time the session finished
        sets = block["answer_sets"]
        self.assertEqual(len(sets), 1)
        essences[-1].answer_sets = [{"observation": {"observation_id": "pas-supplements", "role": "responses",
                                                     "observed_at": sets[0]["observation"]["observed_at"]},
                                     "answers": ans, "extra": {"pasqbs_poles": poles}}]
        # the readings of the supplements stay key observations (a later one covers an earlier), never a removed key
        self.assertTrue(block.get("key_meta"))
        self.assertEqual({k for k in block["key_meta"] if HELD.get(k) == "removed"}, set())
        self.check("pas", essences[-1], self.scorer_values("pas"))

    def test_with_other_answers(self):
        checked = self.check_battery("battery-other-answers", last_pick)
        self.assertGreater(checked.get("pas", 0), 0)

    def test_borderline_with_the_pai_bor(self):
        """Group 6: the PAI-BOR's 24 answers as given (the battery's exams do not ask it) give the 24 features and the
        draft's readings, equal to what the scorer made; the removed PAI-BOR keys (the total and four subscales) are
        never stored."""
        checked = self.check_battery("battery-paibor", pick, exams=["borderline_pas", "paibor"])
        self.assertEqual(checked["borderline"], 44)  # dsm 10, features 24, bollas 9, the self-harm flag
        values = self.scorer_docs["borderline"]
        self.assertEqual({k for k in values if k.startswith("borderline.features.")}, {"borderline.features.%d" % i for i in range(1, 25)})
        self.assertIn("borderline.paibor.total", values)  # the scorer made them; the take did not keep them
        takes = self.app.store.records(self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"],
                                       "borderline", "take")
        self.assertEqual({k for k in takes[-1]["values"] if HELD.get(k) in ("passage", "removed")}, set())

    def test_with_items_skipped(self):
        """Partial answers (every fifth question skipped, as the comparison's battery_partial does): a reading
        whose items are not all answered is left out by the function as by the scorer."""
        checked = self.check_battery("battery-skipped", pick, skip=lambda q, n: n % 5 == 2)
        for m in ("qcae", "raadsr", "soir", "anima_animus", "borderline"):
            self.assertIn(m, checked)


if __name__ == "__main__":
    unittest.main()


def drop_readings_version(conn, oid):
    """An observation as a store written before step 0b keeps it: no readings_version in its meta (SQLite's
    json_remove; PostgreSQL's jsonb minus, the column being text there)."""
    if getattr(conn, "dialect", "sqlite") == "postgres":
        sql = "UPDATE observation SET meta = (meta::jsonb - 'readings_version')::text WHERE id = ?"
    else:
        sql = "UPDATE observation SET meta = json_remove(meta, '$.readings_version') WHERE id = ?"
    conn.execute(sql, (oid,))


def contradict(q, n):
    """Contradictory answers on items the consistency registry compares (as test_pipeline does)."""
    opts = q["response"].get("options") or []
    if q["exam"] == "qcae":
        return 4
    if q["exam"] == "raadsr" and opts and opts[0]["value"] == "now_and_young":
        return "now_and_young"
    return pick(q, n)


class DaatSessionRecords(AppCase):
    """Da'at's session records in the profile (essence.md section 5, C20): the finish, the explanations and the
    follow-up prompts read them there, not the runner's copy; a record keeps no copy of the answers (TC3-12)."""

    def session(self, exams, answer=contradict):
        st, xs = self.call("POST", "/api/exam-sessions", {"exams": exams})
        sid = xs["session_id"]
        st, nxt = self.call("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            body = {"exam": q["exam"], "item": q["item"], "answer": answer(q, n)}
            if q.get("part_b"):
                body[q["part_b"].get("key", "before_16")] = q["part_b"]["options"][0]["value"]
            st, nxt = self.call("POST", "/api/exam-sessions/%s/answers" % sid, body)
            n += 1
        st, fin = self.call("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        return sid, fin

    def records(self):
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        return self.app.store.records(subject, "consistency")

    def test_each_finished_session_stores_its_record(self):
        sid, fin = self.session(["qcae", "raadsr"])
        recs = self.records()
        self.assertEqual([r["observation"]["observation_id"] for r in recs], ["consistency-record-" + sid])
        r = recs[0]
        self.assertEqual(r["observation"]["session"], sid)
        self.assertEqual(set(r["values"]), {"consistency.comparisons", "consistency.divergences", "consistency.asked_once"})
        self.assertNotIn("filled_responses", r["extra"])
        st, ex = self.call("GET", "/api/me/export")
        c = ex["profile"]["modules"]["consistency"]
        self.assertEqual(c["observation"]["observation_id"], "consistency-" + sid)  # the combined take, as before
        self.assertNotIn("filled_responses", c["extra"])
        self.assertEqual(c["extra"]["sources"][r["values"]["consistency.comparisons"][0]["id"]], "consistency-" + sid)
        # X21 (statement 28): a new finish leaves the runner's copy of Da'at's comparisons empty
        row = self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))
        self.assertIsNone(row["consistency"])

    def test_the_runner_copy_is_not_read(self):
        sid, fin = self.session(["qcae", "raadsr"])
        self.assertTrue(fin["follow_ups"])
        self.assertIsNone(self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"])
        # the runner's copy is written history only, and empty for a new session: the follow-ups and an explanation work
        st, state = self.call("GET", "/api/exam-sessions/%s" % sid)
        self.assertEqual(state["follow_ups"], fin["follow_ups"])
        f = state["follow_ups"][0]
        st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": "It changed."})
        self.assertEqual(st, 200, out)
        self.assertEqual(next(x for x in out["follow_ups"] if x["id"] == f["id"])["explanation"], "It changed.")
        # the explanation is not written back into the runner's copy
        self.assertIsNone(self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"])
        recs = self.records()
        self.assertEqual(len(recs), 2)
        self.assertTrue(recs[1]["observation"]["observation_id"].startswith("consistency-record-%s-x1-" % sid))
        st, ex = self.call("GET", "/api/me/export")
        divs = ex["profile"]["modules"]["consistency"]["values"]["consistency.divergences"]
        self.assertEqual(next(d for d in divs if d["id"] == f["id"])["explanation"], "It changed.")

    def test_a_later_session_is_combined_from_the_records(self):
        s1, _ = self.session(["qcae", "raadsr"])
        time.sleep(1.1)  # the sessions finish in distinct seconds, as they do for a person (the clock drops microseconds)
        s2, _ = self.session(["anima_animus", "raadsr"])
        st, ex = self.call("GET", "/api/me/export")
        c = ex["profile"]["modules"]["consistency"]
        self.assertEqual(c["observation"]["observation_id"], "consistency-" + s2)
        self.assertIn("consistency-" + s1, set(c["extra"]["sources"].values()))  # s1's comparisons still count

    def test_a_session_finished_before_the_records_reads_its_runner_copy(self):
        # a session finished before the records were kept holds the runner's copy as the app wrote it then: the whole
        # check, written through the app when the profile keeps no record of the session
        real = self.app.pipeline.store_session_record

        def refuse(*a, **kw):
            raise RuntimeError("the profile store refused")
        self.app.pipeline.store_session_record = refuse
        sid, fin = self.session(["qcae", "raadsr"])
        self.app.pipeline.store_session_record = real
        self.assertTrue(self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"])
        self.assertEqual(self.records(), [])
        st, state = self.call("GET", "/api/exam-sessions/%s" % sid)
        self.assertEqual(state["follow_ups"], fin["follow_ups"])
        f = state["follow_ups"][0]
        copy_before = self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"]
        st, out = self.call("POST", "/api/exam-sessions/%s/explanations" % sid, {"id": f["id"], "text": "It changed."})
        self.assertEqual(st, 200, out)
        self.assertEqual([r["observation"]["session"] for r in self.records()], [sid])  # its record from now on
        self.assertEqual(self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"],
                         copy_before)  # the runner's copy stays as written
        st, state = self.call("GET", "/api/exam-sessions/%s" % sid)
        self.assertEqual(next(x for x in state["follow_ups"] if x["id"] == f["id"])["explanation"], "It changed.")


    def test_the_runner_keeps_a_copy_only_when_the_profile_kept_no_record(self):
        """A finish whose session record could not be stored keeps the runner's copy: it is then the only one."""
        def refuse(*a, **kw):
            raise RuntimeError("the profile store refused")
        self.app.pipeline.store_session_record = refuse
        sid, fin = self.session(["qcae", "raadsr"])
        self.assertEqual(self.records(), [])
        copy = self.app.db.one("SELECT consistency FROM exam_session WHERE id = ?", (sid,))["consistency"]
        self.assertIn("consistency.divergences", json.loads(copy)["values"])
        st, state = self.call("GET", "/api/exam-sessions/%s" % sid)
        self.assertEqual(state["follow_ups"], fin["follow_ups"])


def strip(snapshot):
    """The snapshot as it will be once no reading is stored (the Build plan's groups done): every key the registry
    marks `passage` taken out of every take, the earlier ones too, and every key observation of one. A take stored
    before step 0b (it records no readings_version) keeps its readings: they are its one source (section 6)."""
    snap = copy.deepcopy(snapshot)
    keep = lambda vals: {k: v for k, v in (vals or {}).items() if HELD.get(k) != "passage" or k in NOT_MADE}
    new = lambda t: (t.get("observation") or {}).get("readings_version") is not None
    for b in (snap.get("modules") or {}).values():
        if not new(b) and not any(new(h) for h in b.get("history") or []) and b.get("observation"):
            continue
        # the key observations an old take's entry gave are old too: they stay (nothing stored is rewritten)
        old = max([str(t["observation"].get("observed_at")) for t in [b] + list(b.get("history") or [])
                   if t.get("observation") and not new(t)] or [""])
        gone = lambda k, m: HELD.get(k) == "passage" and k not in NOT_MADE and str((m or {}).get("observed_at")) > old
        if b.get("key_meta"):
            for k in [k for k, m in b["key_meta"].items() if gone(k, m)]:
                del b["key_meta"][k]
                b["values"].pop(k, None)
        if new(b):
            b["values"] = {k: v for k, v in b["values"].items()
                           if HELD.get(k) != "passage" or k in NOT_MADE or k in (b.get("key_meta") or {})}
        sup = (b.get("observation") or {}).get("superseded_values")
        if sup:
            b["observation"]["superseded_values"] = {
                k: [e for e in es if (e.get("role") == "key" and not gone(k, e.get("observation")))
                    or (e.get("role") == "take" and not (new(b) and HELD.get(k) == "passage" and k not in NOT_MADE))]
                for k, es in sup.items()}
        for h in b.get("history") or []:
            if new(h):
                h["values"] = keep(h.get("values"))
        # a take that keeps its answers as answer rows is read from them alone: the copy RAADS-R's side block still
        # keeps beside them (extra.items) is taken out too (a take of the exam runner no longer writes it, X21; a take
        # stored before does)
        for t in [b] + list(b.get("history") or []):
            if (t.get("answers") or {}).get("RAADS-R") and (t.get("extra") or {}).get("items"):
                t["extra"] = {k: v for k, v in t["extra"].items() if k != "items"}
    return snap


def opened(snapshot, as_of=None):
    """{module: [values of each take the gather keeps, earlier ones first]}: descent.gather.as_of_view, which opens
    every take through descent/passage.py open_take."""
    view = as_of_view(snapshot, as_of)
    out = {}
    for m, b in view["blocks"].items():
        out[m] = [dict(h["values"]) for h in b.get("history") or []] + [dict(b["values"])]
    return out


class SequenceCase(AppCase):
    """Sessions through the app on a clock the test sets (a day per session), and the check that a profile with
    every `passage` key stripped opens to what was stored."""

    def setUp(self):
        super().setUp()
        self.clock = ["2026-12-01T10:00:00Z"]
        tick = lambda: self.clock[0]
        for mod in ("examrunner.app", "examrunner.runner", "examrunner.pipeline"):
            p = mock.patch(mod + ".now_iso", tick)
            p.start()
            self.addCleanup(p.stop)

    def at(self, day):
        self.clock[0] = "2026-12-%02dT10:00:00Z" % day

    def session(self, exams, answer=pick, skip=None, day=None, birth=False):
        if day is not None:
            self.at(day)
        return self.run_battery(answer, exams, birth=birth, skip=skip)

    def snapshot(self, as_of=None):
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        return self.app.store.snapshot(subject, as_of, strict=False), subject

    def assert_enough(self, as_of=None, expect=()):
        snap, _ = self.snapshot(as_of)
        self.assert_same(opened(strip(snap), as_of), opened(snap, as_of))
        stripped = sum(1 for b in snap["modules"].values() for k in b.get("values") or {} if HELD.get(k) == "passage")
        self.stripped_by = {m: sum(1 for k in b.get("values") or {} if HELD.get(k) == "passage")
                            for m, b in snap["modules"].items() if any(HELD.get(k) == "passage" for k in b.get("values") or {})}
        for m in expect:
            self.assertIn(m, snap["modules"])
        return stripped

    def assert_same(self, got, want):
        self.assertEqual(sorted(got), sorted(want))
        for m in sorted(want):
            self.assertEqual(len(got[m]), len(want[m]), m)
            for i, (g, w) in enumerate(zip(got[m], want[m])):
                if g != w:
                    diff = {k: (g.get(k, "<absent>"), w.get(k, "<absent>")) for k in set(g) | set(w)
                            if g.get(k, "<absent>") != w.get(k, "<absent>")}
                    self.fail("%s take %d: worked out != stored: %s" % (m, i, diff))

class EssenceIsEnough(SequenceCase):
    """Step 0b (Build plan): every observation stores its answers, so a take whose readings are taken out opens to
    exactly the values that were stored. Each sequence runs through the app; the profile is then read as stored
    and with every `passage` key stripped from every take and key observation; both are opened by the gather's
    as-of view and must agree, module by module and take by take (the sequences of section 10, check 4)."""

    def test_full_battery_with_birth_data_and_about_you(self):
        self.at(1)
        st, _ = self.call("PUT", "/api/me/demographics", {"sex_at_birth": "male", "gender_identity": "man"})
        self.assertEqual(st, 200)
        ex = H.once(self, "full-battery", lambda: self.session(ALL, birth=True, day=2))
        aa = ex["profile_loose"]["modules"]["anima_animus"]
        # the routing answers given once on "About you" are pointers to it, never a copy (TC3-11)
        p = aa["answers"]["anima_animus"]["gender_identity"]["pointer"]
        self.assertEqual((p["item"], p["via"]), ("subject.gender_identity", "About you"))
        # the RAADS-R cover's gender points to the Anima / Animus row, which points to "About you": one answer
        cover = ex["profile_loose"]["modules"]["raadsr"]["answers"]["RAADS-R"]["cover.gender"]["pointer"]
        self.assertEqual(cover["observation_id"], aa["observation"]["observation_id"])
        self.assertEqual(passage.resolve_pointer(ex["profile_loose"], cover), "man")
        # the registry's pointer rows say where the pipeline points (essence.md section 4.3)
        rows = {r["item"]: r for r in _load("items.json")["rows"] if r["kind"] == "pointer" and r.get("exam") == "raadsr"}
        self.assertEqual(rows["cover.gender"]["points_to"], {"exam": "anima_animus", "item": "gender_identity"})
        self.assertEqual(cover["item"], rows["cover.gender"]["points_to"]["item"])
        age = ex["profile_loose"]["modules"]["raadsr"]["answers"]["RAADS-R"]["cover.age"]["pointer"]
        self.assertEqual(age["item"], rows["cover.age"]["points_to"]["key"])
        subj = ex["profile_loose"]["modules"]["subject"]
        self.assertEqual(passage.resolve_pointer(ex["profile_loose"], age), subj["values"]["subject.birth.date"])
        self.assertEqual(len([k for k in ex["profile_loose"]["modules"]["raadsr"]["answers"]["RAADS-R"]
                              if k.isdigit()]), 80)
        # The count is the readings still stored in the profile's blocks. It was 16 (PAS's, kept on a new take for the key
        # observations that could cover them) before group 5b (X22 (ii)), 40 before group 6 stopped Borderline storing its 24
        # readings, 42 before group 5 stopped PAS storing the two Wechsler readings and its removed keys, 74 before group 4
        # (Anima / Animus 32) and 99 before group 3. This session gives every exam at once, so the supplements are folded into
        # the PAS take and no key observation is stored; a session that gives the supplements alone stores 12 (see
        # test_pas_sequences, and the registry's passages rows marked kept_stored).
        self.assertEqual(self.assert_enough(expect=("qcae", "raadsr", "soir", "aacs", "pas", "anima_animus",
                                                    "borderline", "consistency", "jyotish")), 0)
        self.assertEqual(self.stripped_by, {})

    def test_partial_and_other_answers(self):
        H.once(self, "partial", lambda: self.session(ALL, birth=True, day=2, skip=lambda q, n: n % 5 == 2))
        self.assert_enough()
        H.once(self, "partial-then-other-answers", lambda: self.session(ALL, answer=last_pick, day=4))
        self.assert_enough()
        self.assert_enough(as_of="2026-12-03")

    def test_qcae_retakes_and_aacs(self):
        self.session(["qcae", "aacs"], day=2)
        self.session(["qcae", "aacs"], answer=lambda q, n: pick(q, n + 1), day=4,
                     skip=lambda q, n: (q["exam"], q["item"]) in (("qcae", "5"), ("aacs", "6")))
        self.assert_enough()
        self.assert_enough(as_of="2026-12-03")

    def test_pas_sequences(self):
        supplements = lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith(("pasqbs.", "pasqc."))

        def two():
            self.session(["pas_wechsler"], day=2)
            self.session(["pasq"], day=4)
        H.once(self, "pas-sequence-2", two)
        self.assert_enough()
        H.once(self, "pas-sequence-3", lambda: self.session(
            ["borderline_pas"], day=6, skip=lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith("pasqc.")))
        self.assert_enough()

        def five():
            self.session(["pasq", "pasqb", "pas_wechsler"], day=8)
            self.session(["borderline_pas"], day=10, skip=supplements)
        H.once(self, "pas-sequence-5", five)
        snap, subject = self.snapshot()
        sets = snap["modules"]["pas"].get("answer_sets") or []
        self.assertTrue(sets and all(s["observation"].get("session") for s in sets))  # supplements on answer sets
        self.assert_enough()
        self.assert_enough(as_of="2026-12-07")

    def test_a_take_later_than_a_stored_key_observation_stands_over_it(self):
        """X22 (ii), group 5b: a session that gave the supplements alone stored key observations; a Wechsler take after it stores
        no reading, and its own modification (the take's value, dated by the take) must stand over the older key observation, as
        its stored value did. The key observations a PASQ take would have given are not stored, and a stored key observation older
        than a reading the replay gives for its key (the later take's, or a later take's key observation) is covered by it."""
        self.session(["borderline_pas"], skip=lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith("pasqc."), day=2)
        key_obs = self.snapshot()[0]["modules"]["pas"]
        mods = {k: v for k, v in key_obs["values"].items() if k.endswith(".modification")}
        self.assertTrue(mods)  # stored by the supplements-only session
        ex = self.session(["pas_wechsler"], day=4)
        take = next(e for e, keys_only in self.pas_entries if not keys_only)
        wech = {k: v for k, v in take["values"].items() if k.endswith(".modification")}
        self.assertTrue(wech and wech != mods)
        b = ex["profile_loose"]["modules"]["pas"]
        self.assertEqual({k for k in b["values"] if k.endswith(".modification")}, set(mods))  # the older key observations are what is stored
        got = as_of_view(ex["profile_loose"])["blocks"]["pas"]
        self.assertEqual({k: v for k, v in got["values"].items() if k.endswith(".modification")}, wech)
        self.assertFalse({k for k in got["key_meta"] if k.endswith(".modification")})  # covered: no key record stands
        self.assertEqual({k: v for k, v in ex["readings"].items() if k.endswith(".modification")}.keys(), wech.keys())

    def test_tiferet_takes_in_the_profile_opened_at_the_finish_for_the_spheres_that_reach_it(self):
        """M2 (essence.md section 2.2; X24 of docs/OPEN-ITEMS.md): at a finish the Borderline scorer is handed the document
        passage.open_snapshot builds at the finish date for the spheres that reach Tiferet, read from tree.json and the registry
        (passage.reaching): Chokhmah, Binah, Chesed, Gevurah and Tiferet. SOI-R, Anima / Animus and Da'at are not in it, and each
        reading in it is the one the opened view gives for that date (Jyotish's running periods are those of the finish date, not
        of the day the chart was entered). Fails when the pipeline hands the scorer the stored profile instead."""
        from examrunner import pipeline as P
        from jyotish.readings import DATED
        seen = []
        real = P.score_borderline

        def spy(ans, snap, at, earlier=None):
            seen.append((copy.deepcopy(snap), at))
            return real(ans, snap, at, earlier)
        def build():
            with mock.patch.object(P, "score_borderline", spy):
                return self.session(ALL + ["paibor"], birth=True, day=2), seen
        ex, seen = H.once(self, "tiferet", build)
        self.assertTrue(seen)
        doc, at = seen[-1]
        reach = passage.reaching("borderline")
        self.assertEqual(reach, {"jyotish", "pas", "qcae", "raadsr", "borderline"})
        self.assertEqual(set(doc["modules"]), reach - {"borderline"})  # no Borderline take yet in this profile
        self.assertTrue({"soir", "anima_animus", "consistency", "subject"} & set(doc["modules"]) == set())
        self.assertEqual(doc["as_of"], at[:10])
        opened = as_of_view(dict(ex["profile_loose"], as_of=at[:10]), at[:10])["blocks"]
        for m in doc["modules"]:
            self.assertEqual(doc["modules"][m]["values"], {k: v for k, v in opened[m]["values"].items() if k not in passage.polar_keys()}, m)
            self.assertFalse(set(doc["modules"][m]["values"]) & passage.polar_keys(), m)  # the scorer is not handed the polar readings
        # a later finish: the chart's running periods are those of the finish date
        self.clock[0] = "2029-03-01T10:00:00Z"
        seen.clear()
        with mock.patch.object(P, "score_borderline", spy):
            ex = self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 1))
        doc, at = seen[-1]
        self.assertEqual(at[:10], "2029-03-01")
        later = as_of_view(dict(ex["profile_loose"], as_of="2029-03-01"), "2029-03-01")["blocks"]["jyotish"]["values"]
        self.assertEqual({k: doc["modules"]["jyotish"]["values"].get(k) for k in DATED}, {k: later.get(k) for k in DATED})
        self.assertNotEqual({k: later.get(k) for k in DATED}, {k: self.engine_values["jyotish"].get(k) for k in DATED})
        self.assertIn("borderline", doc["modules"])  # Tiferet's own take, opened, is in the document

    def test_borderline_carry_over_and_rescore(self):
        no_dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.")
        def build():
            self.session(["borderline_pas", "paibor"], day=2)
            return self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 1), skip=no_dcs, day=4)
        ex = H.once(self, "carried", build)
        b = ex["profile_loose"]["modules"]["borderline"]
        carried = b["observation"]["carried_over"]
        self.assertIn({"instrument": "borderline_pas", "items": "dcs.",
                       "from": b["history"][0]["observation"]["observation_id"]}, carried)
        self.assertFalse(any(k.startswith("dcs.") for k in b["answers"]["borderline_pas"]))  # no copy of them
        self.assert_enough()

        def later():
            self.session(ALL, birth=True, day=6)
            self.session(["pasq"], answer=lambda q, n: pick(q, n + 1), day=8)  # a re-score after a PAS retake
        H.once(self, "carried-then-all", later)
        self.assert_enough()

    def test_perspective_under_arousal_without_qcae(self):
        self.session(["borderline_pas"], day=2)
        snap, subject = self.snapshot()
        sets = self.app.store.records(subject, "qcae", "responses")
        self.assertEqual(len(sets), 1)
        self.assertIn("QCAE:ptarousal_responses", sets[0]["answers"])
        ex = self.session(["qcae"], day=4)
        q = ex["profile_loose"]["modules"]["qcae"]
        self.assertEqual(q["observation"]["carried_over"][0]["from"], sets[0]["observation"]["observation_id"])
        self.assertNotIn("qcae.perspective_taking_stability", q["values"])  # worked out from the carried rows
        self.assertNotIn("ptarousal_responses", q["extra"])  # the take names where they are and keeps no copy (X21)
        self.assertIn("qcae.perspective_taking_stability", ex["readings"])
        self.assertEqual(ex["readings"]["qcae.perspective_taking_stability"]["worked_out"], True)
        self.assert_enough()

    def test_observer_rating(self):
        from anima_animus.scorer import score
        H.once(self, "observer", lambda: self.session(ALL, day=2))
        with open(os.path.join(H.REPO, "modules", "anima_animus", "tests", "fixtures", "straight_man.json")) as f:
            doc = json.load(f)
        doc["observed_at"] = "2026-12-04T10:00:00Z"
        doc["observers"] = [{"observer_id": "observer_%d" % i, "observed_at": doc["observed_at"],
                             "answers": {"aa_pol_obs_%d" % k: (k + i) % 5 + 1 for k in range(1, 7)}} for i in (1, 2)]
        entry = score(doc)
        entry["observation"]["observation_id"] = "anima_animus-seed-observed"
        snap, subject = self.snapshot()
        self.app.store.append(subject, "anima_animus", entry)
        snap, _ = self.snapshot()
        sets = snap["modules"]["anima_animus"]["answer_sets"]
        self.assertEqual([s["observation"]["rater"] for s in sets], ["observer", "observer"])
        self.assertEqual({s["observation"]["take"] for s in sets}, {"anima_animus-seed-observed"})
        self.assertIn("anima_animus.polarity.observer", snap["modules"]["anima_animus"]["values"])
        self.assert_enough()

    def test_an_export_read_back_keeps_the_essence(self):
        """An export read back into an empty store (check 5): the answers, answer sets, pointers and carried-over
        groups come back with their links, and the stripped profile still opens to what was stored."""
        from uprofile.store import Store
        no_dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.")

        def build():
            self.at(1)
            self.call("PUT", "/api/me/demographics", {"sex_at_birth": "female", "gender_identity": "woman"})
            self.session(["borderline_pas"], day=2)
            self.session(ALL, birth=True, day=4, skip=no_dcs)
            return self.session(["qcae", "raadsr", "pasq", "anima_animus"], answer=last_pick, day=6)
        ex = H.once(self, "export-read-back", build)
        snap, subject = self.snapshot()
        store = Store(os.path.join(H.tempdir(self), "readback.sqlite"))
        self.addCleanup(store.close)
        store.ingest(json.loads(json.dumps(ex["profile"])), kind="snapshot")
        back = store.snapshot(subject, None, strict=False)
        self.assert_same(opened(back), opened(snap))
        self.assert_same(opened(strip(back)), opened(snap))

    def test_an_old_pas_take_then_a_pasqb_only_session(self):
        """TC3-14: an old PAS take holds only its readings; a new PASQB-only session adds answers. The old take
        enters the replay as its stored block."""
        self.session(["pasq", "pas_wechsler"], day=2)
        with self.app.store.open() as st:  # the PAS takes as a store written before step 0b keeps them
            for (oid,) in st.conn.execute("SELECT id FROM observation WHERE module = 'pas'").fetchall():
                st.conn.execute("DELETE FROM response WHERE observation_id = ?", (oid,))
                drop_readings_version(st.conn, oid)
            st.conn.commit()
        self.session(["pasqb"], day=4)
        snap, _ = self.snapshot()
        self.assertEqual(len(snap["modules"]["pas"]["history"]), 2)
        self.assert_enough()

    def test_the_scorer_is_handed_the_stored_pas_block_after_a_session_the_replay_did_not_reproduce(self):
        """An old PAS take, a PASQB-only session, then a supplement session: the scorer is handed the profile's PAS block as the
        profile shows it (the stored block, with the readings a new take no longer stores worked out), every key the stored
        block holds as it holds it. A replay that cannot run leaves the stored block."""
        from examrunner import pipeline as P
        def old():
            with mock.patch.object(passage, "DROP_REMOVED", frozenset(passage.DROP_REMOVED) - {"pas"}):  # a take stored with its readings
                self.session(["pasq", "pas_wechsler"], day=2)
            with self.app.store.open() as st:
                for (oid,) in st.conn.execute("SELECT id FROM observation WHERE module = 'pas'").fetchall():
                    st.conn.execute("DELETE FROM response WHERE observation_id = ?", (oid,))
                    drop_readings_version(st.conn, oid)
                st.conn.commit()
            self.session(["pasqb"], day=4)
        H.once(self, "stored-pas-block", old)
        snap, _ = self.snapshot()
        stored = snap["modules"]["pas"]
        priors = []
        real = P.score_pas

        def spy(ans, filled, at, prior, seq):
            priors.append(copy.deepcopy(prior))
            return real(ans, filled, at, prior, seq)

        def supplements():
            with mock.patch.object(P, "score_pas", spy):
                self.session(["borderline_pas"], day=6)
                after, _ = self.snapshot()
                with mock.patch.object(passage, "shown_block", side_effect=RuntimeError("definition missing")):
                    self.session(["borderline_pas"], day=8)
            return after, priors
        after, priors = H.once(self, "stored-pas-block-then-supplements", supplements)
        self.assertEqual(len(priors), 2)
        prior = priors[0]
        shown = {k: v for k, v in opened(snap)["pas"][-1].items() if k not in passage.polar_keys()}  # the profile as shown after the PASQB-only session (the polar shares are not PAS scoring and are not handed to the scorer, group 7)
        self.assertEqual({k: v for k, v in prior["values"].items() if k in shown}, shown)
        self.assertEqual({k: v for k, v in prior["values"].items() if k in stored["values"]}, stored["values"])
        self.assertLessEqual({k for k in prior["values"] if k not in shown and HELD.get(k) != "removed"}, set(stored["values"]))
        self.assertEqual({k: prior["key_meta"][k] for k in stored["key_meta"]}, stored["key_meta"])
        self.assertEqual(priors[1]["values"], after["modules"]["pas"]["values"])  # no replay: the stored block

    def test_the_scorer_is_handed_what_it_was_handed_before_for_every_kind_of_prior_take(self):
        """X22 (ii), group 5b: a new take stores none of its PAS readings, so the block the scorer is handed (Pipeline._pas_prior)
        must be the block the profile showed when every reading was stored: the fold of the entries the scorer made so far
        (pas.readings.fold, as the store folds takes and key observations). Each kind of take the profile may hold before the
        session: new takes (a PASQ take, a Wechsler take, a PASQB take, a supplements-only session), a take stored as group 5
        stored it (19 readings kept on it), and an old take that holds its readings and no answers. Compared on every key the
        scorer reads: the values (but not a removed key, which no scorer reads) and the keys that outlive a take (key_meta)."""
        from examrunner import pipeline as P
        from pas import readings as preadings
        self.maxDiff = None
        priors = []
        real = P.score_pas

        def spy(ans, filled, at, prior, seq):
            priors.append((copy.deepcopy(prior), len(self.pas_entries)))
            return real(ans, filled, at, prior, seq)

        def reference(upto):
            block = None
            for entry, keys_only in self.pas_entries[:upto]:
                block = preadings.fold(block, entry, keys_only)
            return block

        def check(label):
            for n, (prior, upto) in enumerate(priors):
                want = reference(upto)
                if want is None:
                    self.assertFalse(prior and prior.get("values"), label)
                    continue
                keep = lambda d: {k: v for k, v in d.items() if HELD.get(k) != "removed"}
                self.assertEqual(keep(prior["values"]), keep(want["values"]), "%s, call %d" % (label, n))
                self.assertEqual(sorted(keep(prior["key_meta"])), sorted(keep(want["key_meta"])), "%s, call %d" % (label, n))
            del priors[:]
        supplements = lambda q, n: q["exam"] == "borderline_pas" and not q["item"].startswith(("pasqbs.", "pasqc."))
        with mock.patch.object(P, "score_pas", spy):
            # an old take that holds its readings and no answers (stored while PAS was not a finished group), then new sessions
            def old():
                with mock.patch.object(passage, "DROP_REMOVED", frozenset(passage.DROP_REMOVED) - {"pas"}):
                    self.session(["pasq", "pas_wechsler"], day=2)
                with self.app.store.open() as st:
                    for (oid,) in st.conn.execute("SELECT id FROM observation WHERE module = 'pas'").fetchall():
                        st.conn.execute("DELETE FROM response WHERE observation_id = ?", (oid,))
                        drop_readings_version(st.conn, oid)
                    st.conn.commit()
                self.session(["pasqb"], day=3)
                self.session(["borderline_pas"], skip=supplements, day=4)
                return list(priors)
            priors[:] = H.once(self, "handed-old-takes", old)
            check("old takes")

            # new takes, one session after another
            def new():
                for exams, skip in ((["pasq"], None), (["pas_wechsler"], None), (["pasq", "pasqb"], None),
                                    (["borderline_pas"], supplements), (["pasq", "pasqb", "pas_wechsler"], None),
                                    (["borderline_pas"], supplements)):
                    self.session(exams, skip=skip, day=len(priors) + 5)
                return list(priors)
            priors[:] = H.once(self, "handed-new-takes", new)
            check("new takes")
            # the profile holds takes stored as group 5 stored them (19 readings kept on the take, a key observation where a part
            # gave key metadata): the next session is handed the same block
            group5 = {"pas.digit_symbol", "pas.normal_level"}

            def after_group_5():
                with mock.patch.object(passage, "worked_out_key", lambda module, key: module == "pas" and key in group5):
                    self.session(["pasq", "pasqb"], day=12)
                    self.session(["pas_wechsler"], day=13)
                del priors[:]
                self.session(["borderline_pas"], skip=supplements, day=14)
                self.session(["pasq"], answer=lambda q, n: pick(q, n + 1), day=15)
                return list(priors)
            priors[:] = H.once(self, "handed-group-5-takes", after_group_5)
            check("takes stored as group 5 stored them")

    def test_consistency_explanations(self):
        s1 = self.session(["anima_animus", "raadsr"], answer=contradict, day=2)
        self.session(["qcae", "raadsr"], answer=contradict, day=4)
        self.assert_enough()


class CarryOverFromTheProfile(SequenceCase):
    """The answers a session lacks are carried over from the profile (section 5, rule 4), by today's rule (the
    latest complete set, else the latest with any answer); a session whose answers the profile does not keep
    (finished before step 0b) is read from the runner's copy, as before."""

    def subject(self):
        return self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]

    def borderline(self):
        return self.app.store.records(self.subject(), "borderline", "take")

    def test_a_newer_partial_set_does_not_hide_a_complete_older_one(self):
        dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.")
        some_dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.") and n % 3 == 0
        self.session(["borderline_pas"], day=2)
        self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 2), skip=some_dcs, day=4)
        self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 1), skip=dcs, day=6)
        takes = self.borderline()
        self.assertTrue(takes[1]["observation"]["unanswered"]["borderline_pas"])
        c = {x["items"]: x["from"] for x in takes[2]["observation"]["carried_over"]}
        self.assertEqual(c["dcs."], takes[0]["observation"]["observation_id"])  # the complete one
        self.assert_enough()

    def test_a_session_finished_before_step_0b_is_read_from_the_runner(self):
        dcs = lambda q, n: q["exam"] == "borderline_pas" and q["item"].startswith("dcs.")
        self.session(["borderline_pas"], day=2)
        ex = self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 1), skip=dcs, day=4)
        first, second = self.borderline()
        # the second take stores no reading (group 6): the profile opens them from its answers and the first take's
        opened = {k: r["value"] for k, r in ex["readings"].items() if k.startswith("borderline.dsm.")}
        with self.app.store.open() as st:  # as a store written before step 0b: no answer rows, no version
            oid = st.conn.execute("SELECT id FROM observation WHERE uid = ?",
                                  (first["observation"]["observation_id"],)).fetchone()[0]
            st.conn.execute("DELETE FROM response WHERE observation_id = ?", (oid,))
            drop_readings_version(st.conn, oid)
            st.conn.commit()
        self.session(["borderline_pas"], answer=lambda q, n: pick(q, n + 1), skip=dcs, day=6)
        third = self.borderline()[-1]
        c = {x["items"]: x["from"] for x in third["observation"]["carried_over"]}
        self.assertIsNone(c["dcs."])  # from the runner's copy: no observation in the profile to name
        dsm = lambda t: {k: v for k, v in t["values"].items() if k.startswith("borderline.dsm.")}
        self.assertEqual(dsm(second), {})
        self.assertTrue(dsm({"values": opened}))
        # the answers were carried over from the runner's copy, which no observation holds: the take cannot work its
        # readings out from the profile, so it keeps them stored, and they are the ones carried over before
        self.assertEqual(dsm(third), dsm({"values": opened}))


class Filing(unittest.TestCase):
    """How the pipeline files a session's answers (examrunner.pipeline, step 0b)."""

    def test_each_answer_under_its_own_item(self):
        from examrunner import pipeline as P
        subj = {"observation": {"observation_id": "subject-birth-1"}, "values": {"subject.birth.date": "1990-01-01"},
                "key_meta": {"subject.gender_identity": {"observation_id": "about-1"}}}
        ans = {"borderline_pas": {"icd11bp.1": {"answer": 3}, "dcs.1a": {"answer": 2}, "ptarousal.2": {"answer": 4},
                                  "pasqc.1": {"answer": 5}},
               "pas_wechsler": {"form": {"answer": "WAIS"}, "D": {"answer": 10}},
               "anima_animus": {"gender_identity": {"answer": "man", "via": "profile:subject.gender_identity"},
                                "tmf_1": {"answer": 3}},
               "paibor": {"1": {"answer": 0}, "2": {"answer": 1, "skipped": True}}}
        f = P.file_answers(ans, "xs-1", subj)
        # icd11bp.1 under its own item, not under its definition's profile_key (borderline.icd11.pattern.4)
        self.assertEqual(f["borderline"], {"borderline_pas": {"icd11bp.1": 3, "dcs.1a": 2}, "paibor": {"1": 0}})
        self.assertEqual(f["qcae"], {"QCAE:ptarousal_responses": {"2": 4}})
        self.assertEqual(f["pas"], {"pasqc": {"pasqc.1": 5}, "pas_wechsler": {"D": 10}})  # the form is not
        self.assertEqual(f["anima_animus"]["anima_animus"]["gender_identity"],
                         {"pointer": {"observation_id": "about-1", "item": "subject.gender_identity",
                                      "via": "About you"}})
        self.assertEqual(P.pas_home("pasqc", ans, "xs-1"), "pas-xs-1")
        self.assertEqual(P.pas_home("pasqc", {"pasq": {"1": {}}, "pas_wechsler": {"x": {}}}, "xs-1"), "pas-xs-1-1")
        self.assertEqual(P.pas_home("pasqc", {}, "xs-1"), "pas-xs-1-set")

    def test_carry_over_bookkeeping(self):
        from examrunner import pipeline as P
        seq = [{"exam": "borderline_pas", "item": "dcs.%d%s" % (i, h), "asked": True, "respondent": "subject"}
               for i in range(1, 10) for h in "ab"]
        ans = {"borderline_pas": {"dcs.1a": {"answer": 1}}}
        u = P.unanswered(seq, ans, [("borderline_pas", ("dcs.",))])
        self.assertEqual(len(u["borderline_pas"]), 17)
        earlier = {"paibor": {"1": {"answer": 2}}, "_sources": {"paibor:": "borderline-xs-0"}}
        self.assertEqual(P.carried([("paibor", ("",)), ("borderline_pas", ("dcs.",))], ans, earlier),
                         [{"instrument": "paibor", "items": "", "from": "borderline-xs-0"}])


class BirthPointerAndExport(AppCase):
    def test_chart_takes_point_to_the_birth_observation(self):
        ex = self.run_battery(pick, exams=["qcae"])
        mods = ex["profile"]["modules"]
        birth = mods["subject"]["observation"]["observation_id"]
        self.assertTrue(birth.startswith("subject-birth-"))
        for m in ("jyotish", "babylonian"):
            self.assertEqual(mods[m]["observation"]["birth_observation"], birth, m)

    def test_chart_takes_store_the_essence(self):
        """Group 2 of the Build plan: a new chart take stores the sky's first readings and its bookkeeping, no reading
        worked out on opening (registry held "passage"), the six dated Jyotish readings included (X17 of
        docs/OPEN-ITEMS.md). It points to the birth observation, so its side block keeps no copy of the birth input
        (X18). Opened, it gives back every reading the engine made, equal; the export's readings block lists them as
        worked out."""
        from jyotish.jyotish import BIRTH_INPUT as JY_BIRTH
        from babylonian.engine import BIRTH_INPUT as BAB_BIRTH
        ex = self.run_battery(pick, exams=["qcae"])
        mods = ex["profile"]["modules"]
        view = as_of_view(ex["profile_loose"])
        for m, birth_fields in (("jyotish", JY_BIRTH), ("babylonian", BAB_BIRTH)):
            b = mods[m]
            self.assertEqual(b["observation"]["readings_version"], "1", m)
            self.assertTrue(b["observation"]["birth_observation"], m)
            self.assertFalse([k for k in b["values"] if HELD.get(k) in ("passage", "removed")], m)
            self.assertTrue(birth_fields, m)
            self.assertEqual([k for k in birth_fields if k in (b.get("extra") or {})], [], m)
            made = {k: v for k, v in self.engine_values[m].items() if HELD.get(k) == "passage"}
            self.assertTrue(made, m)
            opened = view["blocks"][m]["values"]
            self.assertEqual({k: opened.get(k) for k in made}, made, m)
            for k, v in made.items():
                self.assertEqual((ex["readings"][k]["value"], ex["readings"][k]["worked_out"]), (v, True), k)
        self.assertIn("babylonian.omens", mods["babylonian"]["values"])  # held stored (X13 of docs/OPEN-ITEMS.md)
        from jyotish.readings import DATED
        self.assertEqual({k for k in DATED if k in self.engine_values["jyotish"]}, set(DATED))
        self.assertFalse(set(DATED) & set(mods["jyotish"]["values"]))

    def test_the_borderline_scorer_is_given_the_take_dated_readings(self):
        """X17: a Jyotish take stores none of its six dated readings, and the Borderline scorer at a finish is still
        given them: Tiferet takes in the profile opened at the finish date (M2, X24: pipeline calls passage.open_snapshot
        before score_borderline; here the finish falls on the chart's day, so the values are the take's own, and the 2029
        test below shows the finish date's). Fails when the pipeline hands the scorer the raw snapshot."""
        from examrunner import pipeline as P
        from jyotish.readings import DATED
        seen = []
        real = P.score_borderline

        def spy(ans, snap, at, earlier=None):
            seen.append(copy.deepcopy(snap))
            return real(ans, snap, at, earlier)
        with mock.patch.object(P, "score_borderline", spy):
            ex = self.run_battery(pick, exams=["qcae", "borderline_pas"])
        self.assertFalse(set(DATED) & set(ex["profile"]["modules"]["jyotish"]["values"]))
        self.assertTrue(seen)
        got = seen[-1]["modules"]["jyotish"]["values"]
        self.assertEqual({k: got.get(k) for k in DATED}, {k: self.engine_values["jyotish"][k] for k in DATED})

    def test_the_borderline_scorer_is_given_the_feed_readings_as_scored(self):
        """Group 3: a new QCAE or RAADS-R take stores no reading, and the Borderline scorer at a finish is still given
        each as its scorer made it (pipeline hands score_borderline passage.open_snapshot at the finish date, M2, X24):
        every key the feeds read, equal to what the scorer returned. Fails when the pipeline hands the scorer the raw
        snapshot."""
        from examrunner import pipeline as P
        seen = []
        real = P.score_borderline

        def spy(ans, snap, at, earlier=None):
            seen.append(copy.deepcopy(snap))
            return real(ans, snap, at, earlier)
        with mock.patch.object(P, "score_borderline", spy):
            ex = self.run_battery(pick, exams=["qcae", "raadsr", "borderline_pas"])
        for m in ("qcae", "raadsr"):
            self.assertEqual(ex["profile"]["modules"][m]["values"], {}, m)  # no reading stored
        self.assertTrue(seen)
        for m in ("qcae", "raadsr"):
            got = seen[-1]["modules"][m]["values"]
            made = {k: v for k, v in self.scorer_docs[m].items() if HELD.get(k) == "passage"}
            self.assertTrue(made, m)
            self.assertEqual(got, made, m)  # the scorer is handed what it was handed before group 7: the polar keys are left out (pipeline.without_polar)
        self.assertEqual(seen[-1]["modules"]["qcae"]["values"]["qcae.contagion_vs_perspective"],
                         self.scorer_docs["qcae"]["qcae.contagion_vs_perspective"])

    def test_the_borderline_scorer_is_given_the_wechsler_readings_a_pas_take_no_longer_stores(self):
        """Group 5: a new Wechsler take stores neither pas.digit_symbol nor pas.normal_level, and the Borderline scorer
        (its pas_episodic feed reads the Digit Symbol) is still given both as the PAS scorer made them: pipeline hands
        score_borderline passage.open_snapshot at the finish date (M2, X24). Fails when the pipeline hands the scorer the
        raw snapshot."""
        from examrunner import pipeline as P
        seen = []
        real = P.score_borderline

        def spy(ans, snap, at, earlier=None):
            seen.append(copy.deepcopy(snap))
            return real(ans, snap, at, earlier)
        with mock.patch.object(P, "score_borderline", spy):
            ex = self.run_battery(pick, exams=["pas_wechsler", "borderline_pas"], birth=False)
        b = ex["profile_loose"]["modules"]["pas"]
        for t in list(b.get("history") or []) + [b]:
            self.assertFalse({"pas.digit_symbol", "pas.normal_level"} & set(t["values"]))
        self.assertTrue(seen)
        got = seen[-1]["modules"]["pas"]["values"]
        made = next(e["values"] for e, keys_only in self.pas_entries if "pas.digit_symbol" in e["values"])
        for k in ("pas.digit_symbol", "pas.normal_level"):
            self.assertEqual(got[k], made[k], k)

    def test_borderline_feeds_are_equal_for_a_pas_take_stored_before_and_after_group_5(self):
        """Borderline reads PAS through the opened document (passage.open_snapshot, M2): the feeds it resolves, the coordinate and the feed switches are the same
        for a PAS take stored before group 5 (PAS not yet in DROP_REMOVED: every removed key and the two Wechsler readings
        stored, as the PAS scorer made them) and for the same answers stored after it (no removed key, no Wechsler reading)."""
        from borderline import feeds, scorer
        from examrunner import pipeline as P
        params = scorer.prepared()[0]
        seen, resolved, takes = [], {}, {}

        def spy(ans, snap, at, earlier=None):
            seen.append(copy.deepcopy(snap))
            return real(ans, snap, at, earlier)
        real = P.score_borderline
        exams = ["pasq", "pasqb", "pas_wechsler", "qcae", "raadsr", "borderline_pas"]
        for name, done in (("before", passage.DROP_REMOVED - {"pas"}), ("after", passage.DROP_REMOVED)):
            st, out = self.call("POST", "/api/auth/dev", {"subject": name})
            self.assertEqual(st, 200, out)
            self.token = out["token"]

            def build():
                with mock.patch.object(passage, "DROP_REMOVED", done), mock.patch.object(P, "score_borderline", spy):
                    return self.run_battery(pick, exams=exams, birth=False), seen
            ex, seen = H.once(self, "feeds-" + name, build)
            pas = ex["profile_loose"]["modules"]["pas"]["values"]
            self.assertEqual(bool({"pas.digit_symbol", "pas.normal_level"} & set(pas)), name == "before", name)
            resolved[name] = feeds.resolve(seen[-1], None, params)[0]
            sig = feeds.signals(resolved[name], {}, params, feeds.flatten(seen[-1])[0])
            takes[name] = (ex["profile_loose"]["modules"]["borderline"], sig)
        self.assertEqual(resolved["before"], resolved["after"])
        self.assertTrue(resolved["after"]["pas.digit_symbol"]["value"] is not None)
        self.assertTrue(resolved["after"]["pas.contact"]["value"])
        self.assertEqual(takes["before"][1], takes["after"][1])
        b, a = takes["before"][0], takes["after"][0]
        self.assertEqual(b["values"]["borderline.coordinate"], a["values"]["borderline.coordinate"])
        self.assertEqual({k: v for k, v in b["values"].items() if k.startswith("borderline.feeds.")},
                         {k: v for k, v in a["values"].items() if k.startswith("borderline.feeds.")})
        for field in ("formula", "feeds_mean"):
            self.assertEqual(b["extra"][field], a["extra"][field], field)

    def test_the_second_copies_of_an_answer_are_not_written(self):
        """X21 (statement 28): RAADS-R's side block no longer keeps its copy of the 80 answers (items, and derived) beside
        its answer rows, and the readings are the same without it. A QCAE take keeps its own perspective-under-arousal
        and item answers: they are its one home."""
        ex = self.run_battery(pick, exams=["qcae", "raadsr", "borderline_pas"])
        mods = ex["profile_loose"]["modules"]
        self.assertNotIn("items", mods["raadsr"]["extra"])
        self.assertNotIn("derived", mods["raadsr"]["extra"])
        self.assertIn("cover", mods["raadsr"]["extra"])  # the cover answers have no row: this is their home
        self.assertEqual(len([k for k in mods["raadsr"]["answers"]["RAADS-R"] if k.isdigit()]), 80)
        self.assertIn("ptarousal_responses", mods["qcae"]["extra"])
        self.assertIn("responses", mods["qcae"]["extra"])
        for k in ("raadsr.total", "raadsr.autistic_overlap"):
            self.assertIn(k, ex["readings"])
            self.assertTrue(ex["readings"][k]["worked_out"], k)

    def test_a_take_stored_with_the_copy_is_read_as_before(self):
        """A RAADS-R take stored with extra.items (before X21) and no answer rows gives the readings its side block
        gave: the opening reads the side block when the take has no rows."""
        from raadsr import readings as R
        items = {str(i): {"answer": "now_and_young", "score": 0, "subscale": "x", "normative": False, "derived": False}
                 for i in range(1, 81)}
        take = {"observation": {"observation_id": "raadsr-old"}, "values": {}, "extra": {"items": items}}
        got = passage.take_answers("raadsr", take)
        self.assertEqual(got["RAADS-R"]["7"], "now_and_young")
        self.assertEqual(len(R.points(got["RAADS-R"])), 80)

    def test_the_copy_stays_where_the_rows_do_not_give_the_same_answers(self):
        from examrunner.pipeline import Pipeline
        from raadsr import readings as R
        rows = {str(i): "never" for i in range(1, 81)}
        copy_ = {str(i): {"answer": "never", "score": 3} for i in range(1, 81)}
        entry = {"observation": {}, "answers": {"RAADS-R": dict(rows)}, "extra": {"items": copy_, "derived": []}}
        Pipeline._drop_copies("raadsr", entry)
        self.assertEqual(entry["extra"], {})  # the same answers: both copies go
        short = dict(rows)
        del short["68"]  # item 68 answered through ask-once only: it has no row of its own
        entry = {"observation": {}, "answers": {"RAADS-R": short},
                 "extra": {"items": dict(copy_), "derived": [{"item": "68"}]}}
        Pipeline._drop_copies("raadsr", entry)
        self.assertIn("items", entry["extra"])
        self.assertIn("derived", entry["extra"])
        other = dict(rows, **{"5": "only_now"})  # a row that differs from the copy
        entry = {"observation": {}, "answers": {"RAADS-R": other}, "extra": {"items": dict(copy_)}}
        Pipeline._drop_copies("raadsr", entry)
        self.assertIn("items", entry["extra"])
        self.assertFalse(R.same_answers("items", {}, rows))

    def test_anima_animus_takes_store_the_essence(self):
        """Group 4: a new Anima / Animus take stores its answers (the routing answers from "About you" as pointers),
        its bookkeeping and no reading: none of the 13 removed keys and none of the 34 readings its function works out.
        Opened, it gives back every reading the scorer made, equal; the export's readings block lists them as worked
        out, and none of the removed keys is worked out."""
        self.assertIn("anima_animus", passage.DROP_REMOVED)
        st, _ = self.call("PUT", "/api/me/demographics", {"sex_at_birth": "male", "gender_identity": "man"})
        self.assertEqual(st, 200)
        ex = self.run_battery(pick, exams=["anima_animus", "type_modes"], birth=False)
        b = ex["profile_loose"]["modules"]["anima_animus"]
        self.assertEqual(b["observation"]["readings_version"], "1")
        # what stays stored is what the registry holds stored: nothing here. The four routing answers (sex now,
        # orientation, presentation, partner's presentation) have one home, the answer rows (X21, statement 28); the
        # reading function makes them again from the rows
        self.assertEqual(b["values"], {})
        for k in ("sex_now", "orientation", "presentation", "partner_presentation"):
            self.assertNotIn("anima_animus.input." + k, b["values"])
            self.assertEqual(HELD["anima_animus.input." + k], "passage")
        self.assertTrue(b["answers"]["anima_animus"])
        # sex now is not asked once the identity is man or woman, and the partner's presentation only for some
        # orientations: no row, and the reading is "unknown", as the scorer made it
        self.assertTrue({"orientation", "presentation"} <= set(b["answers"]["anima_animus"]))
        for k in ("sex_now", "partner_presentation"):
            self.assertEqual((ex["readings"]["anima_animus.input." + k]["value"],
                              ex["readings"]["anima_animus.input." + k]["worked_out"]), ("unknown", True), k)
        made = {k: v for k, v in self.scorer_docs["anima_animus"].items() if HELD.get(k) == "passage"}
        removed = {k for k, h in HELD.items() if h == "removed" and k.startswith("anima_animus.")}
        self.assertEqual(len(removed), 13)
        self.assertTrue(self.scorer_docs["anima_animus"].keys() & removed)  # the scorer still makes them (12 here)
        self.assertEqual(set(b["values"]) & removed, set())  # and the take keeps none
        self.assertTrue(made)
        opened = as_of_view(ex["profile_loose"])["blocks"]["anima_animus"]["values"]
        self.assertEqual({k: opened.get(k) for k in made}, made)
        self.assertEqual(set(opened) & removed, set())
        for k, v in made.items():
            self.assertEqual((ex["readings"][k]["value"], ex["readings"][k]["worked_out"]), (v, True), k)
        self.assertEqual(set(ex["readings"]) & removed, set())

    def test_the_borderline_scorer_is_given_what_it_was_given_before_with_anima_animus_storing_no_reading(self):
        """Group 4, and M2: the Borderline scorer reads no Anima / Animus value (the feeds from Anima / Animus were removed,
        statements 16 and 17), and the document it is handed at a finish holds only the spheres that reach Tiferet
        (passage.reaching), not Anima / Animus. A finish scores Borderline the same whether the document holds Anima / Animus's
        readings (as the stored snapshot did before M2, with the readings given back) or not. If the scorer ever reads one of
        these values, this fails and the module must reach Tiferet in tree.json."""
        from examrunner import pipeline as P
        seen = []
        real = P.score_borderline

        def spy(ans, snap, at, earlier=None):
            out = real(ans, snap, at, earlier)
            seen.append((copy.deepcopy(ans), copy.deepcopy(snap), at, copy.deepcopy(earlier), copy.deepcopy(out)))
            return out
        with mock.patch.object(P, "score_borderline", spy):
            self.run_battery(pick, exams=["anima_animus", "type_modes", "borderline_pas"], birth=False)
        self.assertTrue(seen)
        ans, snap, at, earlier, out = seen[-1]
        self.assertNotIn("anima_animus", snap["modules"])
        self.assertNotIn("anima_animus", passage.reaching("borderline"))
        subject = self.app.authenticate({"Authorization": "Bearer " + self.token})["subject_uid"]
        stored = self.app.store.snapshot(subject, None, strict=False)
        self.assertEqual({k: HELD.get(k) for k in stored["modules"]["anima_animus"]["values"]},
                         {k: "stored" for k in stored["modules"]["anima_animus"]["values"]})  # no reading stored
        full = passage.open_snapshot(dict(stored, as_of=at[:10]), at[:10])  # every sphere opened, Anima / Animus among them
        self.assertEqual({k: v for k, v in full["modules"]["anima_animus"]["values"].items() if k not in passage.polar_keys()},
                         {k: v for k, v in self.scorer_docs["anima_animus"].items() if HELD.get(k) in ("stored", "passage")})
        again = real(ans, full, at, earlier)
        self.assertEqual(again["values"], out["values"])
        self.assertEqual(again.get("extra"), out.get("extra"))

    def test_pas_takes_store_the_essence_and_the_key_observations(self):
        """Group 5b (X22 (ii)): a new PAS take stores its answers, bookkeeping and no reading and no removed key. The readings
        its function works out come back on opening, equal to what the profile showed when the scorer stored them (the block
        the store folds from the entries). The key observations a take would have given (a PASQ part's, the supplements' folded
        into it) leave with the take, and their key metadata; the registry marks no row a take keeps. The side block repeats no
        symbol the take holds (X21)."""
        self.assertIn("pas", passage.DROP_REMOVED)
        ex = self.run_battery(pick, exams=["pasq", "pasqb", "pas_wechsler", "borderline_pas"], birth=False)
        b = ex["profile_loose"]["modules"]["pas"]
        removed = {k for k, h in HELD.items() if h == "removed" and k.startswith("pas.")}
        self.assertEqual(len(removed), 16)
        takes = list(b.get("history") or []) + [b]
        self.assertGreaterEqual(len(takes), 2)
        for t in takes:
            self.assertEqual(t["observation"]["readings_version"], "1")
            self.assertEqual({k for k in t["values"] if HELD.get(k) in ("passage", "removed")}, set())
            self.assertTrue(t["answers"])
        self.assertFalse(b.get("key_meta"))  # a take stores no key observation: no record of one in the export
        self.assertFalse((b["observation"]).get("superseded_values"))
        self.assertTrue(self.pas_entries and all(not keys_only for _, keys_only in self.pas_entries))
        shown = {k: v for k, v in self.scorer_values("pas").items() if HELD.get(k) == "passage"}
        self.assertTrue(any(k.endswith(".modification") for k in shown))  # the supplements were scored with the take
        opened = as_of_view(ex["profile_loose"])["blocks"]["pas"]["values"]
        self.assertEqual({k: opened.get(k) for k in shown}, shown)
        self.assertEqual(set(opened) & removed, set())
        for k, v in shown.items():
            self.assertEqual(ex["readings"][k]["value"], v, k)
            self.assertTrue(ex["readings"][k]["worked_out"], k)
        self.assertEqual(set(ex["readings"]) & removed, set())
        # the side block holds each symbol once: the take's value
        for t in takes:
            e = t.get("extra") or {}
            self.assertNotIn("symbols", e.get("primitive") or {})
            self.assertNotIn("symbols", e.get("basic") or {})
            self.assertNotIn("basic_primitive_poles", e)
        sup = (b.get("extra") or {}).get("supplement") or {}
        if sup.get("pasqbs"):
            self.assertTrue(all("state" not in s for s in sup["pasqbs"]["state"].values()))
            self.assertTrue(sup["pasqbs"]["primitive_poles"])  # the replay reads the poles the items were worded from

    def test_a_session_that_gives_the_supplements_alone_stores_the_kept_readings_as_key_observations(self):
        """What stays stored (X22 (ii), group 5b): a session that gives the supplements and no PAS take stores the registry's
        12 kept_stored readings as key observations, as the scorer made them, and no other reading and no removed key. With no
        take they give the profile its PAS block (its observation, whose scale fields the clarity reads): the opened view
        shows every reading, equal to the scorer's."""
        ex = self.run_battery(pick, exams=["borderline_pas"], birth=False)
        b = ex["profile_loose"]["modules"]["pas"]
        entry, keys_only = self.pas_entries[-1]
        self.assertTrue(keys_only)
        stored = {k for k in b["values"] if HELD.get(k) == "passage"}
        self.assertEqual(stored, {k for k in entry["values"] if k in KEPT_STORED and k in entry["key_meta"]})
        self.assertTrue(stored and stored <= KEPT_STORED)
        self.assertEqual(set(b["key_meta"]) & {k for k, h in HELD.items() if h == "removed"}, set())
        # each is a key observation with its record; the latest of them is the block's own observation (no key_meta of its own)
        self.assertTrue(set(b["key_meta"]) < stored and len(stored - set(b["key_meta"])) == 1)
        opened = as_of_view(ex["profile_loose"])["blocks"]["pas"]
        # the polar shares are readings no scorer made: the supplements' answers give a share too (X27), held to score.py by polar_proof
        self.assertEqual({k: v for k, v in opened["values"].items() if HELD.get(k) == "passage" and k not in passage.polar_keys()},
                         {k: v for k, v in self.scorer_values("pas").items() if HELD.get(k) == "passage"})
        self.assertEqual({k for k in opened["values"] if k in passage.polar_keys()}, {k for k in passage.polar_keys() if k.startswith("pas.polar_share.")})
        self.assertEqual(opened["observation"], b["observation"])

    def test_a_pas_session_the_replay_does_not_reproduce_is_stored_as_the_scorer_made_it(self):
        """The session is checked before it is stored (descent.passage.session_exact): when the replay over the stored
        takes and the session's answers does not give what the scorer made, every value is stored, as before group 5, so
        nothing is lost; the finish says so in the log."""
        with mock.patch.object(passage, "session_exact", return_value=False):
            ex = self.run_battery(pick, exams=["pas_wechsler"], birth=False)
        b = ex["profile_loose"]["modules"]["pas"]
        self.assertEqual(b["values"], self.scorer_docs["pas"])
        self.assertTrue(any(HELD.get(k) == "passage" for k in b["values"]))

    def test_pasqbs_is_still_worded_from_a_wechsler_take_primitive_pole(self):
        """The supplement items worded from a primitive pole are offered after a Wechsler take: the pole is a reading the
        take no longer stores (group 5b), so the runner reads it from the profile as it is opened (App._exam_profile_values)."""
        ex = self.run_battery(pick, exams=["pas_wechsler"], birth=False)
        b = ex["profile_loose"]["modules"]["pas"]
        self.assertFalse([k for k in b["values"] if k.endswith(".primitive")])  # stored on no take
        self.assertTrue([k for k in as_of_view(ex["profile_loose"])["blocks"]["pas"]["values"] if k.endswith(".primitive")])
        asked = []

        def answer(q, n):
            asked.append(q["item"])
            return pick(q, n)
        self.run_battery(answer, exams=["borderline_pas"], birth=False)
        self.assertTrue([i for i in asked if i.startswith("pasqbs.")], "no pasqbs item was offered")

    def test_a_supplement_after_a_wechsler_take_is_scored_against_the_take_it_follows(self):
        """The scorer is handed the profile's PAS block made again from the takes: a pasqc session after a Wechsler take
        holds back its modification readings (a Wechsler take is current, `pas.normal_level` is in the block) and
        stores the contact readings as key observations; the Wechsler readings stay the profile's."""
        import time
        self.run_battery(pick, exams=["pas_wechsler"], birth=False)
        time.sleep(1.1)
        before = len(self.pas_entries)
        ex = self.run_battery(pick, exams=["borderline_pas"], birth=False)
        entry, keys_only = self.pas_entries[before]
        self.assertTrue(keys_only)
        self.assertNotIn("pas.ei.modification", entry["values"])  # held back: a Wechsler take is current
        self.assertIn("pas.contact_stability", entry["values"])
        opened = as_of_view(ex["profile_loose"])["blocks"]["pas"]["values"]
        wech = self.pas_entries[0][0]["values"]
        self.assertEqual({k: opened[k] for k in wech if k.endswith(".modification")},
                         {k: wech[k] for k in wech if k.endswith(".modification")})
        self.assertEqual(opened["pas.normal_level"], wech["pas.normal_level"])
        # no removed key reaches a key observation
        self.assertFalse([k for k in ex["profile_loose"]["modules"]["pas"]["key_meta"] if HELD.get(k) == "removed"])
        # the kept readings stay stored as key observations even though a take exists (tried left out in group 5b: the
        # scorer's next prior then showed the take's pas.stress where the supplement's later one stands): the key observation
        # covers the take's value, with its own record
        stored = ex["profile_loose"]["modules"]["pas"]
        kept = {k for k in entry["values"] if k in KEPT_STORED}
        self.assertTrue(kept and kept <= set(stored["key_meta"]) | set(stored["values"]))
        self.assertTrue({"pas.contact_stability"} <= set(stored["key_meta"]))

    def test_export_format_2(self):
        self.run_battery(pick, exams=["qcae"])
        self.run_battery(lambda q, n: pick(q, n + 1), exams=["qcae"], birth=False)
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(ex["format"], "matrixconformity-export/2")
        self.assertEqual(ex["profile"]["schema_version"], "2")
        q = ex["profile"]["modules"]["qcae"]
        self.assertIn("QCAE", q["answers"])
        self.assertIn("QCAE", q["history"][0]["answers"])  # the earlier take's own answers and side block
        self.assertIn("responses", q["history"][0]["extra"])
        r = ex["readings"]["qcae.cognitive"]
        self.assertNotIn("qcae.cognitive", q["values"])  # a QCAE take stores its answers only (group 3)
        self.assertEqual(r["value"], self.scorer_docs["qcae"]["qcae.cognitive"])  # what the scorer made for the latest take
        self.assertEqual((r["home"], r["worked_out"]), ("qcae", True))
        self.assertEqual(r["route"][-1], 10)
        self.assertNotIn("qcae.total", ex["readings"])  # removed, not worked out
        self.assertTrue(all(HELD.get(k) in ("passage", "pooled") for k in ex["readings"]))
        pooled = {k: v for k, v in ex["readings"].items() if HELD.get(k) == "pooled"}  # the Yesod gather's positions (T1): listed, not stored
        self.assertTrue(pooled)
        self.assertEqual({(v["home"], v["station"], tuple(v["route"]), v["worked_out"]) for v in pooled.values()}, {("polar", "yesod", (10,), True)})
        self.assertFalse(set(pooled) & set(q["values"]))
