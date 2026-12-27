"""The explorer export: from a runner store fixture (made here, in a temp dir, with the server's own
migrations), from GET /api/me/export files, and from the generator; the generator's determinism and
branching; the CLI.

Run from modules/:  python3 -m unittest discover -s polar/tests -t .
"""
import contextlib
import glob
import io
import json
import os
import sqlite3
import tempfile
import unittest

from polar import cli, score as S, synth, table

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RUNNER_MIGRATIONS = os.path.join(ROOT, "server", "examrunner", "migrations")
PROFILE_MIGRATIONS = os.path.join(ROOT, "modules", "profile", "uprofile", "migrations")
SPEC = os.path.join(ROOT, "docs", "design", "polar-spec.json")
D = S.load()
AS_OF = "2026-06-01T12:00:00Z"
T = "2026-02-01T09:30:00Z"


def _migrate(conn, directory):
    for path in sorted(glob.glob(os.path.join(directory, "*.sql"))):
        with open(path, encoding="utf-8") as f:
            sql = f.read()
        sql = sql.replace("{pk}", "INTEGER PRIMARY KEY").replace("{without_rowid}", " WITHOUT ROWID").replace(
            "{bigint}", "INTEGER").replace("{only_sqlite}", "").replace("{only_pg}", "--")
        conn.executescript(sql)


def _sequence(exams):
    """A frozen session sequence as exams.sequence writes it, for the fields the path reads."""
    seq = []
    for e in exams:
        x = D.defs[e]
        resp = {b["id"]: b["respondent"] for b in x["blocks"]}
        for it in x["items"]:
            q = {"exam": e, "item": str(it["id"]), "block": it["block"], "respondent": resp[it["block"]], "asked": True}
            for k in ("show_if", "fills", "profile_fill"):
                if it.get(k):
                    q[k] = it[k]
            seq.append(q)
    return seq


def make_runner_db(path):
    conn = sqlite3.connect(path)
    _migrate(conn, RUNNER_MIGRATIONS)
    conn.execute("INSERT INTO account(id, subject_uid, created_at) VALUES (1, 'subj-a', '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO account(id, subject_uid, created_at) VALUES (2, 'subj-b', '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO birth(account_id, date, time, time_uncertainty_min, place_name, lat, lon, updated_at) "
                 "VALUES (1, '1991-01-01', '08:30', 15, 'Cairo', 30.0444, 31.2357, '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO birth(account_id, date, updated_at) VALUES (2, '2000-02-29', '2026-01-01T00:00:00Z')")

    def session(sid, aid, exams, status, finished, answers):
        conn.execute("INSERT INTO exam_session(id, account_id, exams, sequence, status, created_at, finished_at) "
                     "VALUES (?,?,?,?,?,?,?)", (sid, aid, json.dumps(exams), json.dumps(_sequence(exams)), status,
                                                (finished or "2026-05-01T00:00:00Z")[:10] + "T08:00:00Z", finished))
        for exam, item, ans, at, extra in answers:
            conn.execute("INSERT INTO answer(session_id, exam, item, answer, before_16, skipped, via, answered_at) "
                         "VALUES (?,?,?,?,?,?,?,?)", (sid, exam, item, json.dumps(ans), json.dumps(extra.get("b16")),
                                                      1 if extra.get("skip") else 0, extra.get("via"), at))
    d1, d2, d3 = "2026-03-01T10:00:00Z", "2026-04-10T10:00:00Z", "2026-05-01T10:00:00Z"
    session("xs-1", 1, ["pasq", "type_modes", "raadsr", "pasqb", "anima_animus"], "scored", "2026-03-01T12:00:00Z", [
        ("pasq", "17", "b", d1, {}), ("pasq", "44", "a", d1, {}),
        ("type_modes", "aa_type_IF_2", 5, d1, {}), ("type_modes", "aa_type_EF_3", 4, d1, {}),
        ("raadsr", "43", "only_now", d1, {}), ("raadsr", "cover.education", "regular class", d1, {}),
        ("raadsr", "cover.name", None, d1, {"skip": True}),
        ("pasqb", "primd2", "F", d1, {}), ("pasqb", "F21", "b", d1, {}), ("pasqb", "F22", "b", d1, {}),
        ("pasqb", "F28", "b", d1, {}),
        ("pasqb", "R21", "a", d1, {}),  # stored, but its show_if (primd2 = R) is not met: hidden, not read
        ("anima_animus", "orientation", "bisexual", d1, {}), ("anima_animus", "partner_presentation", 3, d1, {}),
    ])
    session("xs-2", 1, ["pasq"], "scored", "2026-04-10T12:00:00Z", [("pasq", "17", "a", d2, {})])
    session("xs-3", 1, ["pasq"], "open", None, [("pasq", "44", "b", d3, {})])  # never finished: not read
    session("xs-4", 1, ["pasq"], "abandoned", None, [("pasq", "17", "b", d3, {})])
    conn.commit()
    conn.close()


def make_profile_db(path):
    conn = sqlite3.connect(path)
    _migrate(conn, PROFILE_MIGRATIONS)
    conn.execute("INSERT INTO station(code, name) VALUES ('keter', 'Keter')")
    conn.execute("INSERT INTO module(code, station) VALUES ('subject', 'keter')")
    conn.execute("INSERT INTO subject(id, uid, created_at) VALUES (1, 'subj-a', '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO observation(id, uid, subject_id, module, role, observed_at, content_hash, ingested_at) "
                 "VALUES (1, 'subject-1', 1, 'subject', 'key', '2026-01-01T00:00:00Z', 'h', '2026-01-01T00:00:00Z')")
    vals = [("subject.sex_at_birth", "female", None), ("subject.gender_identity", "woman", None),
            ("subject.birth.date", "1990-06-15", None), ("subject.birth.time", "08:30", None),
            ("subject.birth.place", "Cairo", None), ("subject.birth.lat", None, 30.0444),
            ("subject.birth.lon", None, 31.2357), ("subject.birth.time_uncertainty_min", None, 15)]
    for n, (k, txt, num) in enumerate(vals, 1):
        conn.execute("INSERT INTO axis(id, key, module, station, value_type, status) VALUES (?,?,?,?,?,?)",
                     (n, k, "subject", "keter", "text" if txt else "number", "sourced"))
        conn.execute("INSERT INTO value(observation_id, axis_id, num, txt) VALUES (1, ?, ?, ?)", (n, num, txt))
    conn.commit()
    conn.close()


class TestRunnerDb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.runner = os.path.join(cls.tmp.name, "examrunner.sqlite")
        cls.profile = os.path.join(cls.tmp.name, "profile.sqlite")
        make_runner_db(cls.runner)
        make_profile_db(cls.profile)
        cls.doc = table.build(table.from_runner_db(cls.runner, cls.profile), as_of=AS_OF, made_at=AS_OF)
        cls.a, cls.b = cls.doc["people"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_about_you_from_the_profile_store(self):
        ay = self.a["about_you"]
        self.assertEqual(ay["birth_date"], "1990-06-15")  # the profile's subject.* keys, not the runner's copy
        self.assertEqual((ay["sex_at_birth"], ay["gender_identity"]), ("female", "woman"))
        self.assertEqual(ay["birth_place"], {"name": "Cairo", "lat": 30.0444, "lon": 31.2357})
        self.assertEqual(ay["birth_time_uncertainty"], "15 min")
        self.assertEqual(self.b["about_you"]["birth_date"], "2000-02-29")  # no profile entry: the runner's birth table
        self.assertEqual(self.b["about_you"]["sex_at_birth"], "unknown")

    def test_filters_and_poles(self):
        f = self.a["filters"]
        self.assertEqual((f["orientation"], f["partner_presentation"]), ("bisexual", 3))
        self.assertEqual(f["raadsr_cover"]["education"], "regular class")
        self.assertEqual(dict(self.a["pasqb_poles"]), {"ei": None, "rf": "F", "au": None})

    def test_takes_per_finish_day_and_now(self):
        t = self.a["takes"]
        self.assertEqual([(x["kind"], x["as_of"]) for x in t],
                         [("take", "2026-03-01T23:59:59Z"), ("take", "2026-04-10T23:59:59Z"), ("now", AS_OF)])
        self.assertAlmostEqual(t[0]["age_at_take"], 35.71, places=2)
        o1, o2 = t[0]["lines"]["OPEN"], t[1]["lines"]["OPEN"]
        self.assertEqual((o1["answered"], o1["shown"]), (8, 8))
        self.assertAlmostEqual(o1["position"], -0.3958, places=4)
        self.assertAlmostEqual(o2["position"], round((-19 / 6 + 2) / 8, 4), places=4)  # PASQ 17 changed to (a)
        self.assertEqual(t[2]["lines"]["OPEN"]["position"], o2["position"])  # open and abandoned sessions unread
        self.assertEqual(o1["made_at"], "Yesod gather")  # pooled at the Yesod gather (resolution T1); was "Da'at"
        self.assertEqual(t[0]["lines"]["SEX"]["made_at"], "read time")
        behind = {(e["exam"], e["item"]): e for e in o1["answers_behind"]}
        self.assertNotIn(("pasqb", "R21"), behind)
        self.assertEqual(behind[("pasq", "17")]["answer"], "b")
        self.assertEqual(set(behind[("pasq", "17")]), {"exam", "item", "answer", "answered_at", "y", "d",
                                                       "contribution", "reverse_keyed"})

    def test_answers_are_the_finished_visible_ones(self):
        ids = {a["session_id"] for a in self.a["answers"]}
        self.assertEqual(ids, {"xs-1", "xs-2"})
        self.assertNotIn(("pasqb", "R21"), {(a["exam"], a["item"]) for a in self.a["answers"]})
        self.assertTrue(any(a["skipped"] for a in self.a["answers"]))
        self.assertEqual([s["session_id"] for s in self.a["sessions"]], ["xs-1", "xs-2"])

    def test_person_with_nothing(self):
        self.assertEqual(len(self.b["takes"]), 1)
        self.assertEqual(self.b["takes"][0]["sphere"]["lines_placed"], 0)
        self.assertAlmostEqual(self.b["takes"][0]["age_at_take"], 26.25, delta=0.006)

    def test_star_id(self):
        self.assertEqual(self.a["star_id"], table.star_id("subj-a"))
        self.assertNotEqual(table.star_id("subj-a"), table.star_id("subj-a", "other salt"))

    def test_stores_untouched(self):
        def state():
            return sorted((n, os.path.getsize(os.path.join(self.tmp.name, n)), os.path.getmtime(os.path.join(self.tmp.name, n)))
                          for n in os.listdir(self.tmp.name))
        before = state()
        table.from_runner_db(self.runner, self.profile)
        self.assertEqual(before, state())  # read from a private copy: no lock, no side files, nothing written

    def test_contract_shape(self):
        with open(SPEC, encoding="utf-8") as f:
            shape = json.load(f)["table_contract"]["shape"]
        doc = self.doc
        self.assertLessEqual(set(shape["export"]), set(doc["export"]))
        self.assertLessEqual(set(shape["key"]), set(doc["key"]))
        self.assertLessEqual(set(shape["frame"]), set(doc["frame"]))
        p = shape["people"][0]
        self.assertLessEqual(set(p), set(self.a))
        self.assertLessEqual(set(p["about_you"]), set(self.a["about_you"]))
        self.assertLessEqual(set(p["filters"]), set(self.a["filters"]))
        self.assertLessEqual(set(p["filters"]["raadsr_cover"]), set(self.a["filters"]["raadsr_cover"]))
        self.assertLessEqual(set(p["answers"][0]), set(self.a["answers"][0]))
        take = p["takes"][0]
        self.assertLessEqual(set(take), set(self.a["takes"][0]))
        self.assertLessEqual(set(take["lines"]["LINE"]), set(self.a["takes"][0]["lines"]["OPEN"]))
        self.assertLessEqual(set(take["sphere"]), set(self.a["takes"][0]["sphere"]))
        self.assertEqual(set(take["ghosts"]), set(self.a["takes"][0]["ghosts"]))
        item = doc["key"]["items"][0]
        for k in ("exam", "item", "line", "format", "wording", "options", "reverse_keyed"):
            self.assertIn(k, item)
        self.assertEqual(len(doc["key"]["items"]), 465)
        self.assertEqual(len(doc["frame"]["directions"]), 21)
        self.assertNotIn("nearest_lines", doc["key"]["lines"][0])
        self.assertIn("PAS", self.a["takes"][0]["views"])
        self.assertEqual(doc["views"][0]["id"], "PAS")
        self.assertFalse(doc["export"]["generated"])

    def test_behind_option(self):
        doc = table.build(table.from_runner_db(self.runner, self.profile), as_of=AS_OF, made_at=AS_OF, behind="now")
        t = doc["people"][0]["takes"]
        self.assertNotIn("answers_behind", t[0]["lines"]["OPEN"])
        self.assertIn("answers_behind", t[-1]["lines"]["OPEN"])


class TestExportFile(unittest.TestCase):
    def test_from_an_api_export(self):
        doc = {"format": "matrixconformity-export/1",
               "account": {"subject_id": "subj-x", "sex_at_birth": "male", "gender_identity": "man"},
               "birth": {"date": "1980-01-02", "time": None, "place_name": "Lagos", "lat": 6.5244, "lon": 3.3792},
               "exam_sessions": [
                   {"session_id": "xs-9", "exams": ["raadsr"], "status": "scored", "created_at": "2026-02-01T09:00:00Z",
                    "finished_at": "2026-02-01T10:00:00Z",
                    "answers": [{"exam": "raadsr", "item": k[1], "answer": "never", "before_16": None, "skipped": False,
                                 "via": None, "at": "2026-02-01T09:30:00Z"} for k in D.on_line["SENSES"]]},
                   {"session_id": "xs-10", "exams": ["raadsr"], "status": "open", "created_at": "2026-03-01T09:00:00Z",
                    "finished_at": None, "answers": [{"exam": "raadsr", "item": "10", "answer": "now_and_young",
                                                      "at": "2026-03-01T09:30:00Z"}]}]}
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "me.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            out = table.build(table.from_export_files([p]), as_of=AS_OF, made_at=AS_OF)
        person = out["people"][0]
        self.assertEqual(person["person_id"], "subj-x")
        self.assertEqual(person["about_you"]["sex_at_birth"], "male")
        s = person["takes"][-1]["lines"]["SENSES"]
        self.assertEqual((s["answered"], s["shown"], s["placed"]), (10, 10, True))
        self.assertAlmostEqual(s["position"], -0.8)  # nine toward pole_a, raadsr 59 (worded the other way) +1
        self.assertEqual(len(person["takes"]), 2)


class TestGathered(unittest.TestCase):
    """Resolution T7: a real person's takes carry the positions of their own gather, all 21 lines; a generated person's do not."""
    SNAP = {"as_of": "2026-06-10", "modules": {
        "qcae": {"observation": {"observation_id": "q-1", "observed_at": "2026-06-01T10:00:00Z", "readings_version": "1"},
                 "values": {}, "answers": {"QCAE": {str(i): 1 + i % 4 for i in range(1, 32)}}}}}

    def test_each_take_of_a_real_person_carries_its_gathered_positions(self):
        from descent import descend
        g = descend(dict(self.SNAP, as_of="2026-06-05"), as_of="2026-06-05")
        got = table.gathered_lines(D, self.SNAP, "2026-06-05T23:59:59Z")
        self.assertEqual(got["FEEL"], g.get("polar.feel"))
        self.assertTrue(got["FEEL"]["placed"])
        person = {"person_id": "r-1", "about_you": table.empty_about_you(), "sessions": [], "snapshot": self.SNAP}
        doc = table.build([person, dict(person, person_id="g-1", generated=True, snapshot=None)], as_of=AS_OF, made_at=AS_OF)
        self.assertEqual(doc["people"][0]["takes"][-1]["gathered"]["FEEL"]["position"], got["FEEL"]["position"])
        self.assertNotIn("snapshot", doc["people"][0])
        self.assertNotIn("gathered", doc["people"][1]["takes"][-1])

    def test_a_closed_gate_keeps_the_shown_count_loses_the_answers_and_names_the_sphere(self):
        import sys
        from unittest import mock
        import visualizer.resolver.resolve  # noqa: F401  (puts the module in sys.modules; the package name hides it)
        from raadsr import key as raadsr_key
        snap = {"as_of": "2026-06-10", "modules": dict(self.SNAP["modules"], raadsr={
            "observation": {"observation_id": "r-1", "observed_at": "2026-06-02T10:00:00Z", "readings_version": "1"},
            "values": {}, "answers": {"RAADS-R": {str(i): raadsr_key.OPTIONS[i % 4] for i in range(1, 81)}}})}
        R = sys.modules["visualizer.resolver.resolve"]
        phase = R.daat_phase

        def closed(*a, **k):
            p = phase(*a, **k)
            p["flat"]["clarity.gate.raadsr"] = False
            return p
        open_ = table.gathered_lines(D, snap, "2026-06-05T23:59:59Z")["READ"]
        with mock.patch.object(R, "daat_phase", closed):
            shut = table.gathered_lines(D, snap, "2026-06-05T23:59:59Z")["READ"]
        self.assertEqual(shut["shown"], open_["shown"])
        self.assertLess(shut["answered"], open_["answered"])
        self.assertIn("raadsr", shut["missing_sphere"])
        self.assertNotIn("raadsr", open_["missing_sphere"])


class TestSoirForm(unittest.TestCase):
    """Resolution X2: each SOI-R take carries its form, and a 5-point answer is scaled as a 5-point answer."""

    def person(self, meta=True):
        rows = [{"exam": "soir", "item": k[1], "answer": 5, "before_16": None, "skipped": False, "via": None,
                 "at": "2026-02-01T09:30:00Z"} for k in D.on_line["SEX"]]
        if meta:
            for r in rows:
                r["_meta"] = {"form": "5-point"}
        later = [dict(r, at="2026-05-01T09:30:00Z") for r in rows]
        for r in later:
            r.pop("_meta", None)  # a retake on the default (9-point) form
        return {"format": "matrixconformity-export/1", "account": {"subject_id": "subj-f"},
                "exam_sessions": [
                    {"session_id": "f-1", "exams": ["soir"], "status": "scored", "created_at": "2026-02-01T09:00:00Z",
                     "finished_at": "2026-02-01T10:00:00Z", "answers": rows},
                    {"session_id": "f-2", "exams": ["soir"], "status": "scored", "created_at": "2026-05-01T09:00:00Z",
                     "finished_at": "2026-05-01T10:00:00Z", "answers": later}]}

    def test_each_take_carries_its_form(self):
        doc = table.build([table.from_export(self.person())], as_of=AS_OF, made_at=AS_OF)
        p = doc["people"][0]
        t = p["takes"]
        self.assertEqual([x["soir_form"] for x in t], ["5-point", "9-point", "9-point"])
        # every answer 5: the middle of the 5-point scale (3) is 0, so 5 is the top: SEX +7/9 (one item worded the
        # other way); on the 9-point scale 5 is the middle: 0
        self.assertAlmostEqual(t[0]["lines"]["SEX"]["position"], 0.7778, places=4)
        self.assertEqual(t[1]["lines"]["SEX"]["position"], 0.0)
        self.assertEqual(p["answers"][0]["_meta"], {"form": "5-point"})
        self.assertNotIn("_meta", p["answers"][-1])
        same = S.score([a for a in p["answers"] if a["session_id"] == "f-1"], D)["lines"]["SEX"]["position"]
        self.assertEqual(same, t[0]["lines"]["SEX"]["position"])

    def test_the_form_comes_from_the_profile_take_when_the_answers_carry_none(self):
        doc = self.person(meta=False)
        doc["profile"] = {"modules": {"soir": {"observation": {"observation_id": "soir-f-2", "form": "9-point"},
                                                "history": [{"observation": {"observation_id": "soir-f-1", "form": "5-point"}}]}}}
        p = table.from_export(doc)
        self.assertEqual(p["sessions"][0]["answers"][0]["_meta"], {"form": "5-point"})
        self.assertEqual(p["sessions"][1]["answers"][0]["_meta"], {"form": "9-point"})
        t = table.build([p], as_of=AS_OF, made_at=AS_OF)["people"][0]["takes"]
        self.assertEqual([x["soir_form"] for x in t], ["5-point", "9-point", "9-point"])

    def test_no_soir_answers_no_form(self):
        self.assertIsNone(table.soir_form([{"exam": "aacs", "item": "2", "answer": 3, "answered_at": T}], AS_OF))
        self.assertEqual(table.soir_form([{"exam": "soir", "item": "1", "answer": 3, "answered_at": T},
                                          {"exam": "soir", "item": "2", "answer": 3, "answered_at": T,
                                           "_meta": {"form": "5-point"}}], AS_OF), "mixed")

    def test_the_key_names_each_items_other_forms(self):
        items = {(e["exam"], e["item"]): e for e in table.key_items(D)}
        self.assertEqual(items[("soir", "1")]["formats_by_form"], {"5-point": "soir_count5"})
        self.assertNotIn("formats_by_form", items[("aacs", "2")])
        self.assertEqual(sum(1 for e in items.values() if "formats_by_form" in e), 9)


class TestSynth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = synth.population(24, seed=786)

    def test_deterministic(self):
        again = synth.population(24, seed=786)
        self.assertEqual(json.dumps(self.people), json.dumps(again))
        a = table.dump(table.build(self.people, as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(24)))
        b = table.dump(table.build(again, as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(24)))
        self.assertEqual(a, b)
        self.assertNotEqual(json.dumps(synth.population(24, seed=787)), json.dumps(self.people))

    def test_marked_generated(self):
        doc = table.build(self.people[:3], as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(3))
        self.assertTrue(doc["export"]["generated"])
        self.assertIn("not real", doc["export"]["generator"]["note"])
        self.assertTrue(all(p["generated"] and p["person_id"].startswith("gen-") for p in doc["people"]))

    def test_branching_and_profile_fill(self):
        pasq_done = {}
        for p in self.people:
            about = p["about_you"]
            for s in p["sessions"]:
                here = {(a["exam"], a["item"]): a["answer"] for a in s["answers"]}
                for (e, i), v in here.items():
                    it = D.item_def[(e, i)]
                    cond = it.get("show_if")
                    if cond:
                        c = here.get((e, cond["item"]))
                        self.assertTrue(c == cond.get("equals") or c in cond.get("in", []), (p["person_id"], e, i, c))
                    if s.get("respondent") == "observer":  # the observer form, filled in by someone else
                        self.assertEqual(it.get("block"), "polarity_observer")
                    else:
                        self.assertNotIn(it.get("block"), ("polarity_observer",))
                    self.assertNotEqual(e, "pas_wechsler")
                    if e == "anima_animus" and i in ("sex_at_birth", "gender_identity"):
                        self.assertEqual(about[i], "unknown")  # asked only without the About-you answer
                if "pasqb" in s["exams"] and s["status"] == "scored":
                    self.assertIn(p["person_id"], pasq_done, "PASQB after a finished PASQ session")
                    self.assertLess(pasq_done[p["person_id"]], s["created_at"])
                if "pasq" in s["exams"] and s["status"] == "scored" and p["person_id"] not in pasq_done:
                    pasq_done[p["person_id"]] = s["finished_at"]

    def test_prior_diagnoses_filled_and_nothing_else_moves(self):
        rows = [a for p in self.people for s in p["sessions"] for a in s["answers"]
                if (a["exam"], a["item"]) == ("raadsr", "cover.prior_diagnoses")]
        given = [a["answer"] for a in rows if not a["skipped"]]
        self.assertTrue(given)
        self.assertTrue(set(given) <= {v for v, _ in synth.PRIOR_DIAGNOSES})
        self.assertTrue(any(a["skipped"] for a in rows))
        was = synth.PRIOR_DIAGNOSES_SHARE
        try:
            synth.PRIOR_DIAGNOSES_SHARE = 0.0
            plain = synth.population(24, seed=786)
        finally:
            synth.PRIOR_DIAGNOSES_SHARE = was
        strip = lambda ps: json.dumps([[[(a["exam"], a["item"], a["answered_at"]) if a["item"] == "cover.prior_diagnoses"
                                         else a for a in s["answers"]] for s in p["sessions"]] for p in ps])
        self.assertEqual(strip(plain), strip(self.people))
        doc = table.build(self.people, as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(24))
        self.assertTrue(any(p["filters"]["raadsr_cover"]["prior_diagnoses"] for p in doc["people"]))

    def test_shape_of_the_population(self):
        doc = table.build(self.people, as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(24))
        takes = [len(p["takes"]) for p in doc["people"]]
        self.assertGreater(max(takes), 2)  # trails exist
        placed = [p["takes"][-1]["sphere"]["lines_placed"] for p in doc["people"]]
        self.assertIn(21, placed)
        self.assertTrue(any(n < 21 for n in placed))  # some only partly answered


class TestCli(unittest.TestCase):
    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(list(argv))
        return code, out.getvalue()

    def test_size_note(self):
        self.assertIsNone(cli.size_note(50 * 1048576, "all", 313))
        n = cli.size_note(557 * 1048576, "now", 5000)
        self.assertIn("557 MB for 5000 people", n)
        self.assertIn("--behind none", n)
        self.assertIn("--behind now or --behind none", cli.size_note(900 * 1048576, "all", 5000))

    def test_observer_form(self):
        people = synth.population(60, seed=786)
        obs = [p for p in people if any(s.get("respondent") == "observer" for s in p["sessions"])]
        self.assertTrue(obs)
        for p in obs:
            s = [s for s in p["sessions"] if s.get("respondent") == "observer"][0]
            self.assertEqual(sorted(a["item"] for a in s["answers"]), ["aa_pol_obs_%d" % k for k in range(1, 7)])
        doc = table.build(obs[:1], as_of=AS_OF, made_at=AS_OF, generated=synth.generator_info(1))
        self.assertIsNotNone(doc["people"][0]["takes"][-1]["ghosts"]["observer_MF"])
        # the observer forms are drawn apart: everyone else is the same with or without them
        plain = [p for p in people if p not in obs]
        self.assertTrue(all(not any(s.get("respondent") for s in p["sessions"]) for p in plain))

    def test_check(self):
        code, out = self.run_cli("check")
        self.assertEqual(code, 0)
        self.assertIn("358 on one of the 21 lines", out)
        self.assertTrue(out.strip().endswith("ok"))

    def test_score_and_synth(self):
        with tempfile.TemporaryDirectory() as tmp:
            ans = os.path.join(tmp, "a.json")
            with open(ans, "w", encoding="utf-8") as f:
                json.dump([{"exam": "aacs", "item": "2", "answer": 10, "answered_at": "2026-01-01T00:00:00Z"}], f)
            code, out = self.run_cli("score", ans, "--line", "MF")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["result"]["position"], 1)
            js, js_path = os.path.join(tmp, "p.json"), os.path.join(tmp, "p.js")
            code, _ = self.run_cli("synth", "-n", "3", "-o", js, "--js", js_path)
            self.assertEqual(code, 0)
            with open(js, encoding="utf-8") as f:
                doc = json.load(f)
            with open(js_path, encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(len(doc["people"]), 3)
            self.assertEqual(doc["export"]["generator"]["seed"], 786)
            body = text.split("window.EXPLORER_SAMPLE = ", 1)[1].rstrip().rstrip(";")
            self.assertEqual(json.loads(body), doc)

    def test_js_head_names_no_file_beside_it(self):
        # the .js file is often kept apart from the JSON export (the bundled sample keeps no JSON)
        with tempfile.TemporaryDirectory() as tmp:
            js_path = os.path.join(tmp, "p.js")
            code, _ = self.run_cli("synth", "-n", "2", "--behind", "none", "-o", os.path.join(tmp, "p.json"), "--js", js_path)
            self.assertEqual(code, 0)
            with open(js_path, encoding="utf-8") as f:
                head = f.readline()
            self.assertEqual(head, cli.JS_HEAD)
            self.assertNotIn("beside", head)

    def test_missing_output_folders_are_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "new", "deeper", "population.json")
            js_path = os.path.join(tmp, "other", "sample.js")
            code, _ = self.run_cli("synth", "-n", "2", "--behind", "none", "-o", out, "--js", js_path)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(out) and os.path.isfile(js_path))
            p = os.path.join(tmp, "prints", "week.json")
            with contextlib.redirect_stderr(io.StringIO()):
                code, _ = self.run_cli("starmap", "--table", out, "--at", "2026-12-12T23:59:59Z", "-o", p)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(p))


if __name__ == "__main__":
    unittest.main()
