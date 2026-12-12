"""The axis registry covers every key the system names, with types, stations and routes that agree
with the schema, tree.json and the clarity tables."""
import fnmatch
import json
import os
import sqlite3
import sys
import unittest

from uprofile import db, registry
from uprofile.registry import Axis, Registry, RegistryError

from .helpers import MODULES, REPO, StoreCase, load, sample

SCHEMA = load(os.path.join(MODULES, "visualizer", "schema", "profile.schema.json"))
DATA = registry.load_data()
KEYS = {a["key"] for a in DATA["axes"]}
ALIASES = {a["alias"]: a["key"] for a in DATA["aliases"]}
FAMILIES = [f["pattern"] for f in DATA["families"]]


def known(key):
    key = ALIASES.get(key, key)
    if key in KEYS:
        return True
    if key.endswith(".*"):
        return any(k.startswith(key[:-1]) for k in KEYS) or key in FAMILIES
    return any(fnmatch.fnmatchcase(key, f) for f in FAMILIES)


class RegistryData(unittest.TestCase):
    def test_axes_well_formed(self):
        types = set(DATA["types"])
        mods = {m["code"] for m in DATA["modules"]}
        seen = set()
        for a in DATA["axes"]:
            self.assertNotIn(a["key"], seen, a["key"])
            seen.add(a["key"])
            self.assertIn(a["type"], types, a["key"])
            self.assertIn(a["key"].split(".", 1)[0], mods, a["key"])
            self.assertIn(a["retest"], DATA["retest"], a["key"])
            self.assertIn(a["status"], ("sourced", "proposed"), a["key"])
            self.assertTrue(a.get("unit") and a.get("aggregation") and a.get("source"), a["key"])
            if a["type"] in ("ordinal", "categorical"):
                self.assertTrue(a.get("levels"), a["key"])
        for al in DATA["aliases"]:
            self.assertIn(al["key"], KEYS)
            self.assertNotIn(al["alias"], KEYS)

    def test_every_schema_key_registered_with_matching_levels(self):
        for module, mdef in SCHEMA["properties"]["modules"]["properties"].items():
            vals = (mdef.get("properties") or {}).get("values") or {}
            for key, kdef in (vals.get("properties") or {}).items():
                self.assertTrue(known(key), "schema key %s not in the registry" % key)
                enum = kdef.get("enum")
                a = next((x for x in DATA["axes"] if x["key"] == ALIASES.get(key, key)), None)
                if enum and a and a.get("levels"):
                    self.assertEqual(set(a["levels"]), {e for e in enum if e is not None}, key)

    def test_every_document_and_rule_key_registered(self):
        sys.path.insert(0, MODULES)
        try:
            from insights.engine import load_rules
            from insights.keys import doc_keys
        finally:
            sys.path.remove(MODULES)
        for k in sorted(doc_keys(REPO)):
            if k.startswith("borderline.feeds.*"):
                continue
            self.assertTrue(known(k), "module document key %s not in the registry" % k)
        rules, _, _ = load_rules()
        for r in rules:
            if r.get("blocked_until"):
                continue
            for k in r["requires"]:
                self.assertTrue(known(k), "rule %s requires %s, not in the registry" % (r["id"], k))

    def test_every_sample_key_registered(self):
        for name in ("sample_full.json", "sample_jyotish_only.json", "sample_babylonian_only.json",
                     "sample_babylonian_place.json"):
            for block in sample(name)["modules"].values():
                for k in list(block.get("values") or {}) + [k for t in block.get("history") or [] for k in t["values"]]:
                    self.assertTrue(known(k), "%s: %s" % (name, k))

    def test_draft_instrument_keys_registered(self):
        for f in ("jungian.json", "borderline_pas.json"):
            d = load(os.path.join(MODULES, "instruments", f))
            for it in d["items"] + d.get("adopted_items", []):
                if it.get("profile_key"):
                    self.assertTrue(known(it["profile_key"]), "%s: %s" % (f, it["profile_key"]))

    def test_aacs_module_and_demographic_keys(self):
        """docs/audit/instrument-council/resolution.md B and C: the AACS module at Yesod and the two
        demographic subject keys, with the Anima / Animus routing enums as their levels."""
        sys.path.insert(0, MODULES)
        try:
            from anima_animus.routing import ENUMS
        finally:
            sys.path.remove(MODULES)
        mods = {m["code"]: m for m in DATA["modules"]}
        self.assertEqual((mods["aacs"]["station"], mods["aacs"]["items_total"]), ("yesod", 6))
        by = {a["key"]: a for a in DATA["axes"]}
        self.assertEqual((by["aacs.continuum"]["min"], by["aacs.continuum"]["max"]), (0, 1))
        for f in ("sex_at_birth", "gender_identity"):
            a = by["subject." + f]
            self.assertEqual((a["type"], tuple(a["levels"])), ("categorical", ENUMS[f]))

    def test_module_parameters_match_clarity_tables(self):
        t = load(os.path.join(MODULES, "visualizer", "maps", "clarity.json"))["tables"]
        for m in DATA["modules"]:
            c = m["code"]
            if c in t["retake"]["min_interval_days"]:
                self.assertEqual(m["retest_interval_days"], t["retake"]["min_interval_days"][c], c)
            if c in t["recency_half_life_days"]:
                self.assertEqual(m["half_life_days"], t["recency_half_life_days"][c], c)
            if c in t["reliability"]:
                self.assertEqual(m["default_confidence"], t["reliability"][c], c)
            if c in t["items_total"]:
                self.assertEqual(m["items_total"], t["items_total"][c], c)

    def test_council_renames_applied(self):
        rulings = load(os.path.join(REPO, "docs", "audit", "decisions-council", "rulings.json"))
        for old, new in rulings["key_renames"].items():
            if old == "about":
                continue
            self.assertIn(new, KEYS, new)
            self.assertEqual(ALIASES.get(old), new, old)


class RegistryStore(StoreCase):
    def test_stations_and_routes_follow_tree_json(self):
        ruling = load(os.path.join(MODULES, "structure", "tree.json"))["ruling"]
        for m, st in ruling["namespace_stations"].items():
            if m not in self.reg.modules:
                continue
            self.assertEqual(self.reg.modules[m]["station"], st, m)
            r = ruling["routes"].get(st)
            if isinstance(r, list):
                self.assertEqual(self.reg.modules[m]["route"], " ".join(map(str, r + [10])), m)
        for m in self.reg.modules:
            if m in ruling["namespace_stations"]:
                continue
            self.fail("module %s has no station in tree.json ruling.namespace_stations" % m)

    def test_every_axis_has_its_modules_station(self):
        for a in self.reg.by_key.values():
            self.assertEqual(a.station, self.reg.modules[a.module]["station"], a.key)

    def test_sync_is_idempotent_and_keeps_ids(self):
        before = {r["key"]: r["id"] for r in self.conn.execute("SELECT key, id FROM axis")}
        registry.sync(self.conn)
        after = {r["key"]: r["id"] for r in self.conn.execute("SELECT key, id FROM axis")}
        self.assertEqual(before, after)

    def test_level_reorder_refused(self):
        data = json.loads(json.dumps(DATA))
        a = next(x for x in data["axes"] if x["key"] == "pas.ei.primitive")
        a["levels"] = list(reversed(a["levels"]))
        with self.assertRaises(RegistryError):
            registry.sync(self.conn, data)
        a["levels"] = list(reversed(a["levels"])) + ["X"]  # growing at the end is allowed
        registry.sync(self.conn, data)

    def test_family_and_unregistered_keys(self):
        a = self.reg.get("borderline.states.new_state", 0.2)
        self.assertEqual((a.type, a.status), ("number", "proposed"))
        b = self.reg.get("pas.something_new", "x")
        self.assertEqual((b.type, b.status), ("text", "unregistered"))
        with self.assertRaises(RegistryError):
            self.reg.get("nosuchmodule.key", 1)

    def test_encode_decode(self):
        cases = [("pas.ei.primitive", "I+"), ("pas.digit_symbol", "u"), ("qcae.total", 89), ("soir.global", 4.4444),
                 ("anima_animus.input.presentation", "unknown"), ("anima_animus.input.presentation", 3),
                 ("anima_animus.figure.step.1", None), ("anima_animus.figure.divergent", False),
                 ("anima_animus.figure.divergent_steps", [2, 3]), ("borderline.feeds.pas.contact.value", {"ei": "c"}),
                 ("borderline.feeds.soir.behavior.value", 3.33), ("borderline.feeds.pas.digit_symbol.value", "m"),
                 ("journal.span_days", 310.0), ("jyotish.positions.Sun", {"lon": 1.5, "pada": 2, "retro": False})]
        for key, v in cases:
            a = self.reg.get(key)
            enc = a.encode(v)
            self.assertEqual(sum(x is not None for x in enc), 0 if v is None else 1, key)
            got = a.decode(*enc)
            self.assertEqual(got, v, key)
            self.assertEqual(type(got) is bool, type(v) is bool, key)
        self.assertEqual(self.reg.get("pas.ei.primitive").encode("E+"), (0, None, None))


class Postgres(unittest.TestCase):
    def test_postgres_ddl_has_no_sqlite_clauses(self):
        sql = db.schema_sql("postgres")
        self.assertNotIn("WITHOUT ROWID", sql)
        self.assertNotIn("{", sql)
        self.assertIn("GENERATED BY DEFAULT AS IDENTITY", sql)

    def test_sqlite_ddl_applies_twice(self):
        conn = sqlite3.connect(":memory:")
        self.assertTrue(db.migrate(conn))
        self.assertEqual(db.migrate(conn), [])
        conn.close()


if __name__ == "__main__":
    unittest.main()
