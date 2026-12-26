"""Tests for the descent (docs/audit/architecture-council/resolution.md section 2.4).

Run from modules/:  python3 -m unittest discover -s descent/tests -t .
"""
import copy
import json
import os
import tempfile
import unittest

from descent import (DescentError, Gather, Provenance, ProvenanceError, as_of_view, descend, load_tree,
                     tiferet_relay, yesod_gather)
from descent.asof import jyotish_at
from structure.audit import route_for_key

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.abspath(os.path.join(HERE, "..", ".."))
SAMPLES = os.path.join(MODULES, "visualizer", "samples")
FULL = os.path.join(SAMPLES, "sample_full.json")
JYOTISH_ONLY = os.path.join(SAMPLES, "sample_jyotish_only.json")
GOLDEN = os.path.join(HERE, "fixtures", "gathered_routes.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def full_with_lower():
    """sample_full plus a subject and an intake vessel, so every namespace with a station is present."""
    s = load(FULL)
    s["modules"]["subject"] = {"observation": {"observed_at": "2026-01-01T00:00:00Z", "confidence": 1.0,
                                               "retake_count": 0, "rater": "self", "source": "in_app"},
                               "values": {"subject.birth.date": "1990-01-01"}}
    s["modules"]["intake"] = {"observation": {"observation_id": "obs-intake-1", "instrument": "intake-analysis",
                                              "observed_at": "2026-11-01T00:00:00Z", "confidence": 0.6,
                                              "retake_count": 0, "rater": "computed", "source": "computed",
                                              "coverage": "sample", "model": "claude-opus-5-5"},
                              "values": {"intake.messages": 4200, "intake.coverage": "sample"}}
    return s


class Routes(unittest.TestCase):
    def test_every_namespace_arrives_with_its_route(self):
        tree = load_tree()
        g = descend(full_with_lower(), tree, daat={"clarity.total": 0.6, "clarity.gate.qcae": True,
                                                    "clarity.qcae": 0.7})
        seen = set()
        for k, item in g.keys.items():
            if k == "symbol.active":
                continue
            st, route, letters = route_for_key(tree, k)
            self.assertEqual(item.station, st, k)
            self.assertEqual(list(item.route), route, k)
            self.assertEqual(list(item.letters), letters, k)
            self.assertEqual(item.route[-1], 10, k)
            seen.add(item.namespace)
        want = {"subject", "consistency", "clarity", "jyotish", "pas", "qcae", "raadsr", "borderline", "soir",
                "intake", "journal", "anima_animus"}
        self.assertEqual(want - seen, set())
        self.assertEqual(g.route("qcae.cognitive"), (17, 9, 10))
        self.assertEqual(g.route("soir.global"), (21, 10))
        self.assertEqual(g.route("intake.messages"), (22, 10))
        self.assertEqual(g.route("anima_animus.polarity.self"), (10,))
        self.assertEqual(g.route("subject.birth.date"), (4, 9, 10))
        self.assertEqual(g.keys["qcae.cognitive"].letters, ("Lamed", "Resh", "Tav"))

    def test_symbols_carry_the_route_of_their_key(self):
        g = descend(load(FULL))
        sa = g.keys["symbol.active"]
        self.assertEqual(len(sa.via_routes), len(sa.value))
        for s, r in zip(sa.value, sa.via_routes):
            k = s["via"].get("key") or s["via"]["dimension"]
            if k.startswith("pas."):
                self.assertEqual(r, (16, 9, 10))
            if k.startswith("anima_animus."):
                self.assertEqual(r, (10,))

    def test_surround_keys_marked(self):
        g = descend(load(FULL), daat={"clarity.total": 0.5, "clarity.gate.pas": True, "clarity.pas": 0.4,
                                      "clarity.emergence_stage": 2})
        self.assertTrue(g.keys["clarity.total"].surround)
        self.assertTrue(g.keys["clarity.gate.pas"].surround)
        self.assertTrue(g.keys["clarity.pas"].surround)
        self.assertFalse(g.keys["clarity.emergence_stage"].surround)


class Gates(unittest.TestCase):
    def test_closed_gate_removes_a_namespace(self):
        g = descend(load(FULL), daat={"clarity.gate.qcae": False, "clarity.gate.pas": True})
        self.assertIn("qcae", g.closed)
        self.assertFalse(g.has("qcae.*"))
        self.assertNotIn("qcae", g.measure)
        self.assertTrue(g.has("pas.*"))
        self.assertTrue(g.has("clarity.gate.qcae"))  # the surround key itself stays

    def test_closed_gate_on_a_lower_station(self):
        g = descend(load(FULL), daat={"clarity.gate.soir": False})
        self.assertFalse(g.has("soir.*"))
        self.assertIn("soir", g.closed)


class AsOf(unittest.TestCase):
    def test_observation_after_as_of_is_dropped(self):
        s = load(FULL)
        s["as_of"] = "2026-12-10"
        s["modules"]["qcae"]["observation"]["observed_at"] = "2026-12-20T00:00:00Z"
        g = descend(s, as_of="2026-12-31")
        self.assertTrue(g.has("qcae.cognitive"))
        g2 = descend(s)  # as of 2026-12-10: the latest take is left out, the one before it is main
        hist = s["modules"]["qcae"]["history"][-1]["values"]
        self.assertEqual(g2.get("qcae.cognitive"), hist["qcae.cognitive"])
        self.assertEqual(len(g2.history["qcae"]), len(s["modules"]["qcae"]["history"]) - 1)
        self.assertTrue(any("qcae" in n for n in g2.notes))

    def test_key_observed_after_as_of_is_dropped(self):
        s = load(FULL)
        s["modules"]["anima_animus"]["key_meta"]["anima_animus.polarity.observer"]["observed_at"] = "2027-01-01T00:00:00Z"
        g = descend(s)
        self.assertFalse(g.has("anima_animus.polarity.observer"))
        self.assertTrue(g.has("anima_animus.polarity.self"))

    def test_refuses_a_snapshot_dated_after_the_gather(self):
        with self.assertRaises(DescentError):
            descend(load(FULL), as_of="2026-01-01")

    def test_jyotish_values_descend_dated(self):
        s = load(FULL)
        x = s["modules"]["jyotish"]["extra"]
        x["mahadashas"] = [{"lord": "Saturn", "start": "2016-01-01", "end": "2035-01-01"},
                           {"lord": "Mercury", "start": "2035-01-01", "end": "2052-01-01"}]
        g = descend(s, as_of="2036-06-01")
        self.assertEqual(g.get("jyotish.mahadasha"), "Mercury")
        self.assertEqual(g.get("jyotish.sade_sati_phase"), "none")
        self.assertTrue(g.notes)
        v, notes = jyotish_at({"jyotish.mahadasha": "Saturn", "jyotish.periods.mahadasha": x["mahadashas"]}, "2026-12-10")
        self.assertEqual(v["jyotish.mahadasha"], "Saturn")
        self.assertEqual(notes, [])

    def test_running_periods_read_for_the_gather_date_not_the_entry_date(self):
        """data-chain review 3: the server exports and gathers on the same day, so the take's own as-of (the
        day birth data was entered) decides whether the periods are re-read; the sub-periods of a mahadasha
        the engine's lists do not cover are laid out from it."""
        s = load(FULL)
        s["as_of"] = "2026-12-12"
        jy = s["modules"]["jyotish"]
        jy["observation"]["as_of"] = "2025-01-01"
        jy["values"].update({"jyotish.mahadasha": "Venus", "jyotish.antardasha": "Ketu",
                             "jyotish.pratyantardasha": "Ketu"})
        jy["extra"]["mahadashas"] = [{"lord": "Venus", "start": "2005-06-01", "end": "2025-06-01"},
                                     {"lord": "Sun", "start": "2025-06-01", "end": "2031-06-02"}]
        jy["extra"]["antardashas_in_current_md"] = [{"lord": "Ketu", "start": "2023-08-01", "end": "2025-06-01"}]
        jy["extra"]["pratyantardashas_in_current_ad"] = [{"lord": "Ketu", "start": "2024-11-01", "end": "2025-01-10"}]
        g = descend(s, as_of="2026-12-12")
        self.assertEqual((g.get("jyotish.mahadasha"), g.get("jyotish.antardasha"), g.get("jyotish.pratyantardasha")),
                         ("Sun", "Rahu", "Saturn"))
        jy["observation"]["as_of"] = "2026-12-12"  # computed for the gather's day: read as stored
        self.assertEqual(descend(s, as_of="2026-12-12").get("jyotish.mahadasha"), "Venus")


class Refusals(unittest.TestCase):
    def test_malkhut_namespace_is_unresolved(self):
        s = load(FULL)
        s["modules"]["insights"] = {"values": {"insights.active": []}}
        s["modules"]["qcae"]["values"]["mystery.key"] = 1
        g = descend(s)
        self.assertFalse(g.has("insights.active"))
        reasons = {u["key"]: u["reason"] for u in g.unresolved}
        self.assertIn("insights.active", reasons)
        self.assertIn("mystery.key", reasons)
        self.assertNotIn("mystery.key", g.keys)

    def test_engine_readings_are_keys_and_nothing_is_named_extra(self):
        """docs/VISION.md, fifteenth statement: every reading is a registered key; nothing in the gather is
        named extra. sample_full stores its engine blocks in the older form; they are read forward."""
        g = descend(load(FULL))
        self.assertEqual(g.get("jyotish.ayanamsa_deg"), 23.7174)
        self.assertEqual(g.get("jyotish.pratyantardasha_window"), ["2026-12-04", "2027-02-06"])
        self.assertEqual(g.route("jyotish.ayanamsa_deg"), (14, 9, 10))
        self.assertTrue(g.has("jyotish.saturn.sade_sati_cycles"))
        self.assertFalse(hasattr(g, "extra"))
        self.assertFalse([k for k in g.keys if ".extra" in k or k.startswith("extra")])
        self.assertEqual(g.get("babylonian.frame.known"), "full")
        self.assertEqual(g.get("babylonian.positions.Moon")["lat"], 1.8582)
        self.assertNotIn("norm", g.measure.get("soir", {}))
        # every gathered profile key is registered (clarity.* and symbol.active are Da'at's and the letters')
        self.assertEqual(sorted(k for k in g.keys if k.split(".")[0] not in ("clarity", "symbol") and not registered(k)), [])


def registered(key):
    """key is in modules/profile/uprofile/registry/axes.json, by name or by a family pattern."""
    import fnmatch
    reg = load(os.path.join(MODULES, "profile", "uprofile", "registry", "axes.json"))
    return key in {a["key"] for a in reg["axes"]} or any(fnmatch.fnmatchcase(key, f["pattern"]) for f in reg["families"])


class ReadForward(unittest.TestCase):
    """A take stored before its readings were keys still gathers: its extra is read forward at read time
    (descent.legacy), the stored take is not rewritten, and keys that are no longer readings of the namespace
    (copied feed values, rising-feed switches, moved readings) are left out (docs/VISION.md, fifteenth to
    seventeenth statements)."""

    def old_store(self):
        s = load(FULL)
        s["modules"]["soir"]["extra"] = {"norm": {
            "row": {"sex": "male", "sex_from": "subject.sex_at_birth", "age": 36, "group": "30-39",
                    "age_outside_table": False, "table": "T2", "page": 1, "file": "norms.json", "form": "9-point"},
            "z": {"soir.behavior": -0.4, "soir.attitude": 0.1, "soir.desire": 0.2, "soir.global": 0.0},
            "m": {"soir.behavior": 3.9, "soir.attitude": 4.8, "soir.desire": 4.2, "soir.global": 4.3},
            "sd": {"soir.behavior": 2.0, "soir.attitude": 2.1, "soir.desire": 1.9, "soir.global": 1.7}}}
        s["modules"]["qcae"]["extra"] = {"proposed": {"ptarousal": {"qcae.perspective_taking_stability": 0.4}}}
        s["modules"]["anima_animus"]["extra"] = {"stage": {"anima": {"raw_means": {"1": 2.0, "2": 4.0}, "face_score": 1.5}},
                                                 "integration": {"value": 0.6, "components": {"stage": 0.5}}}
        # a Borderline take of the earlier form: copied feed values, the rising feeds' switches, the moved readings
        s["modules"]["borderline"]["values"].update({
            "borderline.feeds.pas.regression.value": 0.2, "borderline.feeds.soir.behavior.state": "on",
            "borderline.feeds.soir.behavior.value": 3.33, "borderline.feeds.anima_animus.stage.state": "on",
            "borderline.sexual_avoidance": 0.125, "borderline.states.autistic_overlap": 0.2})
        return s

    def test_an_older_take_gathers_its_readings_as_keys(self):
        s = self.old_store()
        before = copy.deepcopy(s)
        g = descend(s)
        self.assertEqual(s, before)  # nothing stored is rewritten
        self.assertEqual(g.get("soir.norm.sex"), "male")
        self.assertEqual(g.get("soir.norm.z.behavior"), -0.4)
        self.assertEqual(g.get("soir.norm.mean.desire"), 4.2)
        self.assertIsNone(g.get("soir.norm.sd.behavior"))  # provenance now, not a key
        self.assertEqual(g.get("qcae.perspective_taking_stability"), 0.4)
        # the stage means and the face score are removed keys since group 4: no reading of them is gathered, from a
        # take stored before or after
        self.assertIsNone(g.get("anima_animus.anima.stage_mean.2"))
        self.assertIsNone(g.get("anima_animus.anima.face_score"))
        self.assertIsNone(g.get("anima_animus.integration.value"))  # reduced (nineteenth statement)
        self.assertEqual(g.get("jyotish.saturn.sade_sati_cycles")[0]["start"], "1990-03-21")
        # the home modules' 0-1 readings are made from the older takes' own values
        self.assertIsNotNone(g.get("raadsr.autistic_overlap"))
        self.assertIsNotNone(g.get("pas.regression"))

    def test_copied_feed_values_and_moved_keys_are_ignored(self):
        g = descend(self.old_store())
        bl = [k for k in g.keys if k.startswith("borderline.")]
        self.assertTrue(bl)
        self.assertFalse([k for k in bl if k.endswith(".value")])
        self.assertFalse([k for k in bl if k.startswith(("borderline.feeds.soir.", "borderline.feeds.anima_animus."))])
        self.assertNotIn("borderline.sexual_avoidance", g.keys)
        self.assertNotIn("borderline.states.autistic_overlap", g.keys)
        self.assertEqual(g.get("borderline.feeds.pas.contact.state"), "on")


class ProvenanceView(unittest.TestCase):
    def test_provenance_fields_only(self):
        g = descend(load(FULL))
        p = Provenance(g)
        q = p.of("qcae")
        self.assertEqual(q["observed_at"], "2026-11-20T19:00:00Z")
        self.assertEqual(q["retake_count"], 2)
        self.assertEqual(q["route"], [17, 9, 10])
        allowed = set(load_tree()["ruling"]["provenance_fields"])
        self.assertLessEqual(set(q), allowed)
        self.assertNotIn("aggregation", p.of("soir"))  # a scale field is measure, not provenance
        self.assertEqual(g.measure["soir"]["aggregation"], "average")
        self.assertEqual(p.of("anima_animus", "anima_animus.polarity.observer")["rater"], "observer")
        self.assertEqual(len(p.history("qcae")), 2)

    def test_provenance_raises_on_a_value_field(self):
        p = descend(load(FULL)).provenance()
        for name in ("values", "qcae", "value", "extra"):
            with self.assertRaises(ProvenanceError):
                getattr(p, name)
        with self.assertRaises(ProvenanceError):
            p["qcae.cognitive"]
        with self.assertRaises(ProvenanceError):
            p.values = {}


class Steps(unittest.TestCase):
    def test_relay_forwards_intact_and_only_its_namespaces(self):
        s = load(FULL)
        r = tiferet_relay(s, {}, load_tree())
        self.assertEqual(r["qcae.cognitive"].value, s["modules"]["qcae"]["values"]["qcae.cognitive"])
        self.assertEqual(r["qcae.cognitive"].route, (17, 9, 10))
        self.assertFalse(any(k.startswith(("soir.", "anima_animus.", "journal.")) for k in r))
        g = yesod_gather(r, s, {}, None, load_tree())
        self.assertTrue(g.has("soir.global"))

    def test_flat_key_object(self):
        g = descend({"qcae.cognitive": 50, "soir.global": 4.0, "as_of": "2026-01-01"})
        self.assertEqual(g.get("qcae.cognitive"), 50)
        self.assertEqual(g.route("soir.global"), (21, 10))

    def test_json_round_trip(self):
        g = descend(load(FULL))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "g.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(g.to_json(), f, default=str)
            with open(p, encoding="utf-8") as f:
                h = Gather.from_json(json.load(f))
        self.assertEqual(h.values(), json.loads(json.dumps(g.values())))
        self.assertEqual(h.route("pas.formula"), g.route("pas.formula"))
        self.assertEqual(h.provenance().of("qcae"), g.provenance().of("qcae"))

    def test_input_not_mutated(self):
        s = load(FULL)
        before = copy.deepcopy(s)
        descend(s, as_of="2027-06-01")
        self.assertEqual(s, before)


BABYLONIAN_ONLY = os.path.join(SAMPLES, "sample_babylonian_only.json")
BABYLONIAN_PLACE = os.path.join(SAMPLES, "sample_babylonian_place.json")


def without_babylonian(s):
    s = copy.deepcopy(s)
    s["modules"].pop("babylonian", None)
    return s


def full_with_babylonian():
    """sample_full (a Jyotish reading with a lagna) with its own full Babylonian reading replaced by the
    date-only Babylonian reading stored before it. The two complement each other (implementation_plan.md
    D7): both are gathered."""
    s = load(FULL)
    b = copy.deepcopy(load(BABYLONIAN_ONLY)["modules"]["babylonian"])
    b["observation"]["observed_at"] = "2026-01-01T00:00:00Z"
    s["modules"]["babylonian"] = b
    return s


class Babylonian(unittest.TestCase):
    """The Babylonian reading (babylonian.*, Hod), gathered beside a Jyotish reading (D7: complement)."""

    def test_gathered_with_its_route_and_extra(self):
        g = descend(load(BABYLONIAN_ONLY))
        self.assertEqual(g.get("babylonian.sun_sign"), "Pabilsag")
        self.assertTrue(g.get("babylonian.moon_sign_uncertain"))
        self.assertEqual(g.route("babylonian.moon_sign"), (22, 10))
        self.assertEqual(g.keys["babylonian.moon_sign"].station, "hod")
        self.assertIsNone(g.get("babylonian.extra.zodiac.sid_mode"))  # provenance: not gathered
        self.assertEqual(g.get("babylonian.frame.known"), "date")
        self.assertEqual(g.get("babylonian.positions.Moon")["signs"], ["GoatFish", "GreatOne"])
        self.assertEqual(g.route("babylonian.frame.known"), (22, 10))
        self.assertEqual(g.measure["babylonian"]["input_level"], "date")
        self.assertEqual(g.provenance().of("babylonian")["confidence"], 0.4)
        self.assertEqual(g.unresolved, [])
        p = descend(load(BABYLONIAN_PLACE))
        self.assertEqual(p.get("babylonian.frame.known"), "place")
        self.assertEqual(p.measure["babylonian"]["input_level"], "date_place")

    def test_complements_a_jyotish_reading(self):
        """A Jyotish reading with a lagna and a Babylonian reading: both namespaces are gathered
        (jyotish.* by the relay, babylonian.* with the lower stations)."""
        s = full_with_babylonian()
        g = descend(s)
        self.assertEqual(g.get("jyotish.lagna"), "Meena")
        self.assertEqual(g.get("babylonian.sun_sign"), "Pabilsag")
        self.assertTrue(g.has("babylonian.*"))
        self.assertTrue(g.has("babylonian.frame.*"))
        self.assertEqual(g.keys["babylonian.moon_sign"].station, "hod")
        self.assertIn("babylonian", g.measure)
        self.assertIn("babylonian", g.provenance().namespaces())
        self.assertFalse(any("supersed" in n for n in g.notes))
        # the Jyotish keys gather as without the Babylonian block
        base = descend(without_babylonian(load(FULL)))
        jy = {k: v for k, v in g.values().items() if not k.startswith("babylonian.")}
        self.assertEqual(jy, base.values())
        self.assertEqual({k: v for k, v in g.measure.items() if k != "babylonian"}, base.measure)

    def test_closed_gate_still_closes_it(self):
        g = descend(full_with_babylonian(), daat={"clarity.gate.babylonian": False})
        self.assertIn("babylonian", g.closed)
        self.assertFalse(any(k.startswith("babylonian.") for k in g.keys))
        self.assertEqual(g.get("jyotish.lagna"), "Meena")

    def test_complement_survives_json_round_trip(self):
        g = descend(full_with_babylonian())
        h = Gather.from_json(json.loads(json.dumps(g.to_json(), default=str)))
        self.assertEqual(h.values(), g.values())
        self.assertEqual(h.measure, g.measure)
        self.assertNotIn("superseded", g.to_json())

def summary(g):
    return {"as_of": str(g.as_of), "closed": g.closed, "unresolved": g.unresolved,
            "measure": g.measure, "notes": g.notes,
            "keys": {k: [v.station, list(v.route) if v.route else None] for k, v in sorted(g.keys.items())},
            "values": json.loads(json.dumps(g.values(), sort_keys=True))}


class Samples(unittest.TestCase):
    """The gather's output for the two samples in modules/visualizer/samples/ is stable.
    Regenerate after an intended change: python3 -m descent.tests.test_descent --write-golden"""

    def test_samples_stable(self):
        golden = load(GOLDEN)
        for name, path in (("sample_full", FULL), ("sample_jyotish_only", JYOTISH_ONLY)):
            a, b = summary(descend(load(path))), summary(descend(load(path)))
            self.assertEqual(a, b)
            self.assertEqual(a, golden[name], name)


class StoreExport(unittest.TestCase):
    """The descent reads what the Universal Profile store exports (modules/profile, snapshot(as_of))."""

    def test_store_snapshot_descends(self):
        try:
            import sys
            sys.path.insert(0, os.path.join(MODULES, "profile"))
            from uprofile import db, export, ingest
            from uprofile.registry import Registry
        except Exception as e:  # the store is built by another package; skip when it does not import
            self.skipTest("profile store not importable: %s" % e)
        try:
            with tempfile.TemporaryDirectory() as d:
                conn = db.open_store(os.path.join(d, "p.sqlite"))
                reg = Registry(conn)
                ingest.ingest(conn, reg, load(FULL), kind="snapshot")
                conn.commit()
                snap, report = export.export(conn, "A", "2026-12-10")
        except Exception as e:
            self.skipTest("profile store round trip unavailable: %s: %s" % (type(e).__name__, e))
        g = descend(snap)
        self.assertTrue(g.has("qcae.cognitive"))
        self.assertEqual(g.route("pas.formula"), (16, 9, 10))
        self.assertEqual(g.unresolved, [])

    def _store(self):
        try:
            import sys
            sys.path.insert(0, os.path.join(MODULES, "profile"))
            from uprofile import db, export, ingest
            from uprofile.registry import Registry
        except Exception as e:
            self.skipTest("profile store not importable: %s" % e)
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d))
        conn = db.open_store(os.path.join(d, "p.sqlite"))
        self.addCleanup(conn.close)
        return conn, Registry(conn), export, ingest

    @staticmethod
    def _obs(oid, day, instrument="PAS", rater="self"):
        return {"observation_id": oid, "instrument": instrument, "observed_at": "2026-01-%02dT00:00:00Z" % day,
                "confidence": 0.8, "retake_count": 0, "rater": rater, "source": "in_app"}

    def _take(self, conn, reg, ingest, oid, day, values):
        ingest.ingest(conn, reg, {"observation": self._obs(oid, day), "values": values}, "observation", "K",
                      module="pas")

    def _key(self, conn, reg, ingest, oid, day, key, value):
        ing = ingest.Ingestor(conn, reg)
        ing.store("K", "pas", self._obs(oid, day, "pasqbs"), {key: value}, role="key")
        conn.commit()

    def _export(self, export, conn, as_of="2026-01-31"):
        """The store's export, undated so the gather may read it at an earlier as-of (as it reads a
        snapshot whose observations postdate its as_of)."""
        snap, report = export.export(conn, "K", as_of)
        self.assertEqual(report["schema_errors"], [])
        del snap["as_of"]
        return snap

    def test_key_observation_after_as_of_restores_the_take_value(self):
        """Finding 5: a PAS take on day 1, a pasqbs key observation on day 5; descend at day 3."""
        conn, reg, export, ingest = self._store()
        self._take(conn, reg, ingest, "obs-pas-d1", 1, {"pas.ei.primitive": "E", "pas.normal_level": 15})
        self._key(conn, reg, ingest, "obs-pasqbs-d5", 5, "pas.ei.primitive", "I")
        snap = self._export(export, conn)
        self.assertEqual(descend(snap).get("pas.ei.primitive"), "I")
        g = descend(snap, as_of="2026-01-03")
        self.assertEqual(g.get("pas.ei.primitive"), "E")
        self.assertEqual(g.keys["pas.ei.primitive"].observation_id, "obs-pas-d1")
        self.assertEqual(g.get("pas.normal_level"), 15)
        self.assertNotIn("pas.ei.primitive", g.provenance_data["pas"]["key_meta"])

    def test_earlier_key_observation_restored(self):
        conn, reg, export, ingest = self._store()
        self._take(conn, reg, ingest, "obs-pas-d1", 1, {"pas.ei.primitive": "E"})
        self._key(conn, reg, ingest, "obs-pasqbs-d3", 3, "pas.ei.primitive", "I")
        self._key(conn, reg, ingest, "obs-pasqbs-d5", 5, "pas.ei.primitive", "X")
        snap = self._export(export, conn)
        for day, want, oid in ((2, "E", "obs-pas-d1"), (4, "I", "obs-pasqbs-d3"), (6, "X", "obs-pasqbs-d5")):
            g = descend(snap, as_of="2026-01-%02d" % day)
            self.assertEqual(g.get("pas.ei.primitive"), want, day)
            self.assertEqual(g.keys["pas.ei.primitive"].observation_id, oid, day)

    def test_key_observation_between_takes(self):
        """A key observation the latest take overrides still stands between the two takes."""
        conn, reg, export, ingest = self._store()
        self._take(conn, reg, ingest, "obs-pas-d1", 1, {"pas.ei.primitive": "E"})
        self._key(conn, reg, ingest, "obs-pasqbs-d3", 3, "pas.ei.primitive", "I")
        self._take(conn, reg, ingest, "obs-pas-d5", 5, {"pas.ei.primitive": "X"})
        snap = self._export(export, conn)
        for day, want in ((2, "E"), (4, "I"), (6, "X")):
            self.assertEqual(descend(snap, as_of="2026-01-%02d" % day).get("pas.ei.primitive"), want, day)

    def test_history_take_after_key_observation_wins(self):
        """A key observation older than the take that is main at the as-of does not override it."""
        conn, reg, export, ingest = self._store()
        self._key(conn, reg, ingest, "obs-pasqbs-d1", 1, "pas.ei.primitive", "I")
        self._take(conn, reg, ingest, "obs-pas-d3", 3, {"pas.ei.primitive": "E"})
        self._take(conn, reg, ingest, "obs-pas-d5", 5, {"pas.normal_level": 15})
        snap = self._export(export, conn)
        self.assertEqual(descend(snap).get("pas.ei.primitive"), "I")
        self.assertEqual(descend(snap, as_of="2026-01-04").get("pas.ei.primitive"), "E")
        self.assertEqual(descend(snap, as_of="2026-01-02").get("pas.ei.primitive"), "I")


def write_golden():
    out = {"sample_full": summary(descend(load(FULL))), "sample_jyotish_only": summary(descend(load(JYOTISH_ONLY)))}
    os.makedirs(os.path.dirname(GOLDEN), exist_ok=True)
    with open(GOLDEN, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    import sys
    if "--write-golden" in sys.argv:
        write_golden()
    else:
        unittest.main()
