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
        v, notes = jyotish_at({"jyotish.mahadasha": "Saturn"}, x, "2026-12-10")
        self.assertEqual(v["jyotish.mahadasha"], "Saturn")
        self.assertEqual(notes, [])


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

    def test_jyotish_extra_is_gathered_and_extra_is_not(self):
        g = descend(load(FULL))
        self.assertTrue(g.has("jyotish.extra.*"))
        self.assertEqual(g.get("jyotish.extra.ayanamsa_deg"), 23.7174)
        self.assertEqual(g.get("jyotish.extra.current.pratyantardasha_window"), ["2026-12-04", "2027-02-06"])
        self.assertEqual(g.route("jyotish.extra.ayanamsa_deg"), (14, 9, 10))
        self.assertFalse(hasattr(g, "extra"))
        self.assertFalse(any(k.startswith("extra") for k in g.keys))
        self.assertFalse(any(".extra." in k and not k.startswith("jyotish.extra.") for k in g.keys))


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


def full_with_babylonian():
    """sample_full (a Jyotish reading with a lagna) plus the date-only Babylonian reading stored before it."""
    s = load(FULL)
    b = copy.deepcopy(load(BABYLONIAN_ONLY)["modules"]["babylonian"])
    b["observation"]["observed_at"] = "2026-01-01T00:00:00Z"
    s["modules"]["babylonian"] = b
    return s


class Babylonian(unittest.TestCase):
    """The Babylonian reading (babylonian.*, Chokhmah) and its supersession by a Jyotish reading."""

    def test_relayed_with_its_route_and_extra(self):
        g = descend(load(BABYLONIAN_ONLY))
        self.assertEqual(g.get("babylonian.sun_sign"), "Pabilsag")
        self.assertTrue(g.get("babylonian.moon_sign_uncertain"))
        self.assertEqual(g.route("babylonian.moon_sign"), (14, 9, 10))
        self.assertEqual(g.keys["babylonian.moon_sign"].station, "chokhmah")
        self.assertEqual(g.get("babylonian.extra.zodiac.sid_mode"), 38)
        self.assertEqual(g.get("babylonian.extra.frame.frame_known"), "date")
        self.assertEqual(g.get("babylonian.extra.positions.Moon.signs"), ["GoatFish", "GreatOne"])
        self.assertEqual(g.route("babylonian.extra.frame.frame_known"), (14, 9, 10))
        self.assertEqual(g.measure["babylonian"]["input_level"], "date")
        self.assertEqual(g.provenance().of("babylonian")["confidence"], 0.35)
        self.assertEqual(g.superseded, {})
        self.assertEqual(g.unresolved, [])
        p = descend(load(BABYLONIAN_PLACE))
        self.assertEqual(p.get("babylonian.extra.frame.frame_known"), "place")
        self.assertEqual(p.measure["babylonian"]["input_level"], "date_place")

    def test_superseded_by_a_jyotish_reading(self):
        s = full_with_babylonian()
        g = descend(s)
        self.assertEqual(g.get("jyotish.lagna"), "Meena")
        self.assertFalse(any(k.startswith("babylonian.") for k in g.keys))
        self.assertFalse(g.has("babylonian.*"))
        self.assertEqual(g.superseded["babylonian"]["by"], "jyotish.lagna")
        self.assertGreater(g.superseded["babylonian"]["keys_left_out"], 20)
        self.assertTrue(any(n.startswith("babylonian: superseded by jyotish.lagna") for n in g.notes))
        self.assertNotIn("babylonian", g.measure)
        self.assertNotIn("babylonian", g.history)
        self.assertNotIn("babylonian", g.provenance().namespaces())
        self.assertNotIn("babylonian", g.closed)
        # everything else gathers as without the Babylonian block
        base = descend(load(FULL))
        self.assertEqual(g.values(), base.values())
        self.assertEqual(g.measure, base.measure)

    def test_superseded_also_when_its_gate_is_closed(self):
        g = descend(full_with_babylonian(), daat={"clarity.gate.babylonian": False})
        self.assertIn("babylonian", g.superseded)
        self.assertNotIn("babylonian", g.closed)
        self.assertFalse(any(k.startswith("babylonian.") for k in g.keys))

    def test_kept_while_jyotish_has_no_lagna(self):
        s = full_with_babylonian()
        s["modules"]["jyotish"]["values"].pop("jyotish.lagna")
        g = descend(s)
        self.assertEqual(g.superseded, {})
        self.assertEqual(g.get("babylonian.sun_sign"), "Pabilsag")
        self.assertTrue(g.has("babylonian.extra.*"))

    def test_superseded_survives_json_round_trip(self):
        g = descend(full_with_babylonian())
        h = Gather.from_json(json.loads(json.dumps(g.to_json(), default=str)))
        self.assertEqual(h.superseded, g.superseded)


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
