"""Engine: skipping and unlock reporting, ranking, templates, timing windows, output formats."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date

from insights import engine, expr, profile

from .helpers import (CROSS, MANIFEST, MODULES, SAMPLE_FULL, SAMPLE_JYOTISH, ctx_for, fired, load_json, rules, run,
                      with_intake)


class TestSkipAndUnlock(unittest.TestCase):
    def setUp(self):
        self.res = run(SAMPLE_JYOTISH)

    def test_rules_with_absent_keys_are_skipped_not_fired(self):
        ids = fired(self.res)
        self.assertNotIn("PAS-EI-E", ids)
        skipped = {s["id"]: s for s in self.res["skipped"]}
        self.assertIn("PAS-EI-E", skipped)
        self.assertEqual(skipped["PAS-EI-E"]["missing"], ["pas.ei.primitive"])
        self.assertEqual(skipped["PAS-EI-E"]["unlocked_by"], ["PAS (weighted Wechsler subtest scores)"])

    def test_cross_rule_reports_only_the_missing_exam(self):
        skipped = {s["id"]: s for s in self.res["skipped"]}
        self.assertEqual(skipped["X-DS-LOW-SADE-SATI"]["missing"], ["pas.digit_symbol"])

    def test_unlock_map_counts_rules_per_exam_descending(self):
        counts = [u["count"] for u in self.res["unlock"]]
        self.assertEqual(counts, sorted(counts, reverse=True))
        top = self.res["unlock"][0]
        self.assertGreater(top["count"], 0)
        self.assertEqual(len(top["rules"]), top["count"])

    def test_next_exam_names_the_top_unlock(self):
        ids = fired(self.res)
        self.assertIn("NEXT-EXAM", ids)
        self.assertIn(self.res["unlock"][0]["exam"].split(" (")[0], ids["NEXT-EXAM"]["text"])

    def test_blocked_rules_are_reported_not_skipped(self):
        blocked = {b["id"]: b for b in self.res["blocked"]}
        self.assertEqual(blocked["PAS-INDIRECT"]["kind"], "until_defined")
        self.assertIn("PAS", blocked["PAS-INDIRECT"]["by"])
        self.assertEqual(blocked["JOURNAL-CONTENT"]["kind"], "until_defined")
        skipped_ids = {s["id"] for s in self.res["skipped"]}
        self.assertNotIn("PAS-INDIRECT", skipped_ids)
        self.assertNotIn("PAS-INDIRECT", {i for u in self.res["unlock"] for i in u["rules"]})

    def test_runtime_block_when_metadata_absent(self):
        data = load_json(SAMPLE_FULL)
        data["modules"]["soir"]["observation"].pop("aggregation", None)
        res = engine.run(profile.Snapshot(data), *rules())
        blocked = {b["id"]: b for b in res["blocked"]}
        self.assertEqual(blocked["SOIR-DESIRE-OVER-BEHAVIOR"]["kind"], "runtime")
        self.assertIn("SOIR-RECORD-SCORING", fired(res))


class TestRanking(unittest.TestCase):
    def setUp(self):
        self.res = run(CROSS)
        self.items = list(fired(self.res).values())

    def test_rank_is_strength_times_fidelity_times_status(self):
        for a in self.items:
            w = engine.STATUS_WEIGHT[a["status"]]
            self.assertAlmostEqual(a["rank"], a["strength"] * a["fidelity"] * w, delta=0.002, msg=a["id"])

    def test_groups_sorted_by_rank(self):
        for g in engine.GROUPS:
            ranks = [a["rank"] for a in self.res["groups"][g]]
            self.assertEqual(ranks, sorted(ranks, reverse=True), g)

    def test_fidelity_is_daats_the_scene_reads(self):
        # docs/audit/data-chain/review.md 10: one fidelity formula (Da'at), read by the insights from the
        # gather; the scene shows the same number for the same vessel
        from visualizer.resolver.resolve import resolve
        data = load_json(CROSS)
        snap = profile.Snapshot(data)
        scene = resolve(data)
        for k in ("raadsr.total", "qcae.cognitive", "soir.desire", "pas.ei.primitive"):
            m = k.split(".")[0]
            if m not in scene["clarity"]:
                continue
            self.assertAlmostEqual(engine.key_fidelity(snap, k), scene["clarity"][m], places=6, msg=k)
        self.assertIsNone(engine.key_fidelity(snap, "subject.birth.date"))

    def test_an_unexplained_divergence_lowers_the_rank_as_it_dims_the_scene(self):
        data = load_json(CROSS)
        before = engine.key_fidelity(profile.Snapshot(data), "raadsr.total")
        data["modules"]["consistency"] = {
            "observation": {"instrument": "consistency", "observed_at": "2026-12-01T00:00:00Z"},
            "values": {"consistency.score.raadsr": 0.2, "consistency.score.total": 0.2,
                       "consistency.divergences": [{"items": [{"exam": "raadsr", "item": "1"},
                                                              {"exam": "raadsr", "item": "2"}],
                                                    "magnitude": 6.0, "severity": 1.0}]}}
        after = engine.key_fidelity(profile.Snapshot(data), "raadsr.total")
        self.assertLess(after, before)

    def test_same_strength_higher_fidelity_ranks_higher(self):
        data = load_json(CROSS)
        data["modules"]["raadsr"]["observation"]["confidence"] = 0.3
        low = fired(engine.run(profile.Snapshot(data), *rules()))["RAADSR-SR"]
        high = fired(self.res)["RAADSR-SR"]
        self.assertEqual(low["strength"], high["strength"])
        self.assertLess(low["rank"], high["rank"])

    def test_top_limits_output(self):
        res = run(CROSS, top=5)
        shown = [a for g in engine.GROUPS for a in res["groups"][g]]
        self.assertEqual(len(shown), 5)
        best = sorted(self.items, key=lambda a: (-a["rank"], a["id"]))[:5]
        self.assertEqual({a["id"] for a in shown}, {a["id"] for a in best})


class TestTemplates(unittest.TestCase):
    def setUp(self):
        self.snap = profile.load(CROSS)
        self.ctx = ctx_for(self.snap)

    def test_key_slot(self):
        self.assertEqual(engine.fill("SR {raadsr.social_relatedness}", self.ctx), "SR 60")

    def test_expression_slot(self):
        self.assertEqual(engine.fill("{=pct(frac(qcae.affective))}", self.ctx), "78%")
        self.assertEqual(engine.fill("{=lookup('pas_pole_name', 'I')}", self.ctx), "Internalizer")

    def test_timing_slot(self):
        w = self.snap.window("pratyantardasha")
        self.assertEqual(engine.fill("{timing.label} ends {timing.end}", self.ctx, w), "Venus ends 20 March 2027")
        self.assertEqual(engine.fill("{timing.left}", self.ctx, w), "19 days")
        with self.assertRaises(expr.Undefined):
            engine.fill("{timing.end}", self.ctx, None)

    def test_missing_key_in_template(self):
        with self.assertRaises(expr.Missing):
            engine.fill("{soir.nothing}", self.ctx)

    def test_number_formatting(self):
        self.assertEqual(engine.fmt(3.0), "3")
        self.assertEqual(engine.fmt(0.4567), "0.46")
        self.assertEqual(engine.fmt(["a", "b"]), "a, b")
        self.assertEqual(engine.fmt(True), "yes")

    def test_fired_texts_have_no_open_slots(self):
        for path in (CROSS, SAMPLE_FULL, SAMPLE_JYOTISH):
            for a in fired(run(path)).values():
                for t in [a["text"]] + a["actions"]:
                    self.assertNotIn("{", t, (path, a["id"]))
                    self.assertNotIn("}", t, (path, a["id"]))


class TestTiming(unittest.TestCase):
    def test_windows_from_period_lists(self):
        s = profile.load(CROSS)
        md = s.window("mahadasha")
        self.assertEqual((md["label"], md["end"], md["next"]), ("Saturn", "2027-05-01", "Mercury"))
        self.assertEqual(md["days_left"], (date(2027, 5, 1) - date(2027, 3, 1)).days)
        ad = s.window("antardasha")
        self.assertEqual((ad["label"], ad["end"]), ("Jupiter", "2027-05-01"))
        pd = s.window("pratyantardasha")
        self.assertEqual((pd["label"], pd["days_left"], pd["next"]), ("Venus", 19, "Sun"))
        ss = s.window("sade_sati_phase")
        self.assertEqual((ss["label"], ss["start"], ss["end"]), ("peak (1st)", "2025-03-29", "2027-06-03"))
        self.assertIsNone(s.window("dhaiya"))
        nxt = s.window("next_sade_sati")
        self.assertEqual(nxt["start"], "2051-03-01")

    def test_last_sub_period_successor_follows_fixed_order(self):
        s = profile.load(CROSS)
        self.assertEqual(s.window("antardasha")["next"], "Saturn")  # Jupiter -> Saturn in Vimshottari order

    def test_sample_without_lists_falls_back(self):
        s = profile.load(SAMPLE_FULL)
        self.assertIsNone(s.window("antardasha"))
        pd = s.window("pratyantardasha")
        self.assertEqual((pd["start"], pd["end"]), ("2026-12-04", "2027-02-06"))
        ss = s.window("sade_sati_phase")
        self.assertEqual((ss["start"], ss["end"]), ("2020-01-24", "2028-02-23"))

    def test_asof_moves_windows_and_values(self):
        s = profile.load(CROSS, "2027-07-01")
        self.assertEqual(s.values["jyotish.mahadasha"], "Mercury")
        self.assertEqual(s.values["jyotish.sade_sati_phase"], "setting (2nd)")
        self.assertTrue(s.notes)
        s = profile.load(CROSS, "2033-01-01")
        self.assertEqual(s.values["jyotish.sade_sati_phase"], "none")
        self.assertEqual(s.values["jyotish.dhaiya"], "dhaiya (4th)")

    def test_window_rules_fire_by_date(self):
        ids = fired(run(CROSS))
        self.assertIn("JY-PD-ENDS-SOON", ids)
        self.assertIn("JY-MD-ENDS", ids)
        self.assertNotIn("JY-AD-ENDS-SOON", ids)  # 61 days left
        ids = fired(run(CROSS, "2027-04-10"))
        self.assertIn("JY-AD-ENDS-SOON", ids)
        self.assertIn("X-RETAKE-AFTER-PERIOD-CHANGE", ids)
        self.assertEqual(ids["JY-AD-ENDS-SOON"]["timing"]["days_left"], 21)
        ids = fired(run(CROSS, "2033-01-01"))
        self.assertIn("JY-DHAIYA", ids)
        self.assertNotIn("JY-SS-PHASE", ids)

    def test_required_window_absent_skips(self):
        skipped = {s["id"]: s for s in run(SAMPLE_FULL)["skipped"]}
        self.assertIn("JY-AD-ENDS-SOON", skipped)

    def test_birth_time_shift(self):
        a = fired(run(CROSS))["JY-BIRTH-TIME"]
        # 30 min * 13.176 deg/day / 1440 / (40/3 deg) * 19 years * 365.25
        days = 30 * 13.176 / 1440 / (40.0 / 3) * 19 * 365.25
        self.assertAlmostEqual(days, 143, delta=1)
        self.assertIn("about " + engine.duration_words(days, date(2027, 3, 1)), a["text"])
        self.assertIn("30 minutes", a["text"])


class TestCrossModule(unittest.TestCase):
    def test_fixture_fires_cross_rules(self):
        ids = fired(run(CROSS))
        for rid in ("X-AUTISTIC-SIGNATURE-CONFIRMED", "X-PT-LOW-SR", "X-BORDERLINE-EMPATHY-SIGNATURE",
                    "X-BEHAVIOR-AHEAD-DS-EXTREME", "X-BEHAVIOR-AHEAD-CONTAGION", "X-NEGATIVE-FACE-CRITERIA",
                    "X-SLTDI-PAS-EI", "X-REPRESSION-CRITERIA", "X-CRITERIA-IN-SADE-SATI", "X-DS-LOW-SADE-SATI",
                    "X-BORDERLINE-OR-AUTISTIC-SOCIAL", "X-PAS-I-SOCIAL", "X-POLARITY-GAP-DIVERGENCES",
                    "X-DS-EXTREME-MOOD", "X-CONTAGION-PAS-F"):
            self.assertIn(rid, ids, rid)
        self.assertNotIn("X-AUTISTIC-SIGNATURE-UNCONFIRMED", ids)
        self.assertNotIn("X-SPLIT-COG-PAS-R", ids)

    def test_unconfirmed_when_raadsr_below_cut(self):
        data = load_json(CROSS)
        data["modules"]["raadsr"]["values"]["raadsr.social_relatedness"] = 20
        ids = fired(engine.run(profile.Snapshot(data), *rules()))
        self.assertIn("X-AUTISTIC-SIGNATURE-UNCONFIRMED", ids)
        self.assertNotIn("X-AUTISTIC-SIGNATURE-CONFIRMED", ids)

    def test_intake_observation(self):
        s = profile.Snapshot(with_intake(CROSS))
        self.assertEqual(s.values["intake.messages"], 4200)
        self.assertEqual(s.values["intake.span_days"], 365)
        self.assertEqual(s.route("intake.messages"), [22, 10])
        ids = fired(run(CROSS, manifest=MANIFEST))
        self.assertIn("INTAKE-VOLUME", ids)
        self.assertIn("INTAKE-SAMPLE", ids)
        self.assertIn("WRITING-BOTH", ids)
        self.assertNotIn("INTAKE-VOLUME", fired(run(CROSS)))


class TestOutput(unittest.TestCase):
    def test_observation_shape(self):
        obs = engine.observation(run(CROSS))
        act = obs["values"]["insights.active"]
        self.assertTrue(act)
        for a in act:
            for f in ("id", "strength", "inputs", "text", "actions"):
                self.assertIn(f, a)
        self.assertEqual(obs["observation"]["instrument"], "insights")
        self.assertIn("JOURNAL-CONTENT", obs["values"]["insights.blocked"])

    def test_symbols_resolved_from_lexicon(self):
        a = fired(run(CROSS))["JY-SS-PHASE"]
        self.assertEqual({s["id"] for s in a["symbols"]} >= {"nigredo", "putrefactio", "mortificatio"}, True)
        for s in a["symbols"]:
            self.assertTrue(s["name"] and s["means"])

    def test_cli_json_md_and_observation(self):
        env = dict(os.environ, PYTHONPATH=MODULES)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "obs.json")
            p = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", CROSS, "--format", "json",
                                "--top", "3", "--observation", out], cwd=MODULES, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            res = json.loads(p.stdout)
            self.assertEqual(res["summary"]["shown"], 3)
            self.assertEqual(len(load_json(out)["values"]["insights.active"]), 3)
        p = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", SAMPLE_FULL, "--format", "md"],
                           cwd=MODULES, env=env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(p.stdout.startswith("# Insights"))
        self.assertIn("## Timing", p.stdout)


class TestGathered(unittest.TestCase):
    """The engine reads the gathered snapshot (docs/audit/architecture-council/resolution.md 3.2)."""

    def test_routes_beside_inputs_and_in_the_observation(self):
        res = run(CROSS)
        for a in fired(res).values():
            self.assertEqual(set(a["routes"]), set(a["inputs"]), a["id"])
            for k, r in a["routes"].items():
                self.assertEqual(r[-1], 10, (a["id"], k))
        a = fired(res)["X-AUTISTIC-SIGNATURE-CONFIRMED"]
        self.assertEqual(a["routes"]["qcae.cognitive"], [17, 9, 10])
        self.assertEqual(a["routes"]["raadsr.social_relatedness"], [18, 9, 10])
        for item in engine.observation(res)["values"]["insights.active"]:
            for k, v in item["inputs"].items():
                self.assertEqual(set(v), {"value", "route"}, (item["id"], k))

    def test_jyotish_lists_read_as_keys(self):
        """The engine's period lists are keys (docs/VISION.md, fifteenth statement); the fixture stores them
        in the older extra form, read forward by the gather."""
        s = profile.load(CROSS)
        self.assertTrue(s.has("jyotish.periods.*"))
        self.assertFalse(s.has("jyotish.extra.*"))
        self.assertFalse(hasattr(s, "extra"))
        self.assertEqual(s.route("jyotish.periods.mahadasha"), [14, 9, 10])

    def test_scale_fields_from_measure_metadata_from_provenance(self):
        s = profile.load(SAMPLE_FULL)
        self.assertEqual(s.module_meta("soir")["aggregation"], "average")
        self.assertEqual(s.measure["soir"]["aggregation"], "average")
        self.assertEqual(s.module_meta("qcae")["retake_count"], 2)
        self.assertEqual(s.meta("anima_animus.polarity.observer")["rater"], "observer")

    def test_route_check(self):
        from insights import keys
        bad = [{"id": "T-NO-ROUTE", "requires": ["nowhere.key", "insights.active", "qcae.cognitive"]}]
        probs = keys.route_problems(bad)
        self.assertEqual(len(probs), 2)
        self.assertIn("requires nowhere.key, which has no route to Yesod", probs[0])
        self.assertEqual(keys.route_problems(rules()[0]), [])

    def test_cli_gathered_file(self):
        env = dict(os.environ, PYTHONPATH=MODULES)
        with tempfile.TemporaryDirectory() as d:
            g = os.path.join(d, "g.json")
            p = subprocess.run([sys.executable, "-m", "descent", "gather", "--profile", CROSS], cwd=MODULES, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(g, "w", encoding="utf-8") as f:
                f.write(p.stdout)
            a = subprocess.run([sys.executable, "-m", "insights", "run", "--gathered", g], cwd=MODULES, env=env,
                               capture_output=True, text=True)
            b = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", CROSS], cwd=MODULES, env=env,
                               capture_output=True, text=True)
            self.assertEqual(a.returncode, 0, a.stderr)
            self.assertEqual(json.loads(a.stdout), json.loads(b.stdout))

    def test_cli_refuses_an_earlier_asof(self):
        env = dict(os.environ, PYTHONPATH=MODULES)
        p = subprocess.run([sys.executable, "-m", "insights", "run", "--profile", CROSS, "--asof", "2026-01-01"],
                           cwd=MODULES, env=env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("after the gather's as-of", p.stderr)


if __name__ == "__main__":
    unittest.main()


class WindowReadsTheGather(unittest.TestCase):
    """docs/audit/data-chain/review.md 3: the running period is re-dated once, in the gather
    (descent/asof.py); the timing window reads that value and the same period lists."""

    def data(self):
        extra = {"current": {"as_of": "2025-01-01"},
                 "mahadashas": [{"lord": "Venus", "start": "2005-06-01", "end": "2025-06-01"},
                                {"lord": "Sun", "start": "2025-06-01", "end": "2031-06-01"}],
                 "antardashas_in_current_md": [{"lord": "Ketu", "start": "2023-06-01", "end": "2025-06-01"}]}
        obs = {"instrument": "jyotish", "observed_at": "2025-01-01T00:00:00Z", "as_of": "2025-01-01"}
        return {"as_of": "2026-12-10", "modules": {"jyotish": {"observation": obs, "extra": extra, "values": {
            "jyotish.mahadasha": "Venus", "jyotish.antardasha": "Ketu"}}}}

    def test_window_and_value_agree_after_the_entry_date(self):
        snap = profile.Snapshot(self.data())
        self.assertEqual(snap.values["jyotish.mahadasha"], "Sun")
        for kind in ("mahadasha", "antardasha"):
            w = snap.window(kind)
            self.assertIsNotNone(w, kind)
            self.assertEqual(w["label"], snap.values["jyotish." + kind], kind)
            self.assertLessEqual(w["start"], "2026-12-10")
            self.assertGreater(w["end"], "2026-12-10")
