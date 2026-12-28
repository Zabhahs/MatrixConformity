"""The axis registry covers every key the system names, with types, stations and routes that agree
with the schema, tree.json and the clarity tables."""
import fnmatch
import json
import os
import sqlite3
import sys
import unittest
from unittest import mock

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

    def test_every_thematic_group_reading_registered(self):
        """`<module>.groups.<group id>`: a family per module (a band in words), and allowed by the schema."""
        from uprofile.export import schema_allows
        fams = {f["pattern"]: f for f in DATA["families"]}
        for g in load(os.path.join(MODULES, "exams", "groups.json"))["groups"]:
            key = "%s.groups.%s" % (g["module"], g["id"])
            self.assertEqual(fams[g["module"] + ".groups.*"]["type"], "text", key)
            self.assertTrue(schema_allows(SCHEMA, g["module"], key), key)
            self.assertFalse(schema_allows(SCHEMA, g["module"], key + ".x"), key)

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


class SettingsFileRead(unittest.TestCase):
    def test_read_once_and_picked_up_when_the_file_changes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "axes.json")
            for text in ('{"axes": []}', '{"axes": [{"key": "x.y"}]}'):
                with open(p, "w") as f:
                    f.write(text)
                got = registry.load_data(p)
                self.assertEqual(got, json.loads(text))
                self.assertIs(registry.load_data(p), got)  # the file is not read again while it is the same

    def test_every_loader_picks_up_a_rewrite_of_the_same_size(self):
        import tempfile
        from uprofile import export
        with tempfile.TemporaryDirectory() as d:
            for read in (registry.load_data, registry.load_tree, export.load_schema):
                p = os.path.join(d, read.__name__)
                for n in (1, 2):
                    with open(p, "w") as f:
                        json.dump({"n": n}, f)
                    os.utime(p, (n, n))
                    self.assertEqual(read(p), {"n": n}, read.__name__)


class _Cleared(dict):
    """A cache another thread clears between the look for a key and the read of it."""

    def __contains__(self, key):
        found = super().__contains__(key)
        self.clear()
        return found


class SharedObjects(StoreCase):
    def test_a_cache_cleared_by_another_thread_is_made_again(self):
        from uprofile import views
        row = self.conn.execute("SELECT * FROM axis").fetchone()
        digest = lambda: registry._sync_digest(registry.load_data(), *registry.tree_ruling())
        for module, name, call in ((registry, "_AXES", lambda: registry._axis_of(row).key),
                                   (registry, "_DIGESTS", digest),
                                   (views, "_PIVOTS", lambda: views.pivot_sql(self.conn))):
            with mock.patch.object(module, name, _Cleared()):
                self.assertEqual(call(), call(), name)

    def test_a_sync_an_ingest_and_an_export_change_nothing_that_is_shared(self):
        from uprofile import export
        registry.sync(self.conn, force=True)
        self.ingest(sample("sample_full.json"))
        self.conn.commit()
        export.export(self.conn, "A", "2026-12-10")
        self.assertEqual(registry.load_data(), load(registry.AXES_JSON))
        self.assertEqual(registry.load_tree(), load(registry.TREE_JSON))
        self.assertEqual(export.load_schema(), SCHEMA)
        for r in self.conn.execute("SELECT * FROM axis"):
            shared, new = registry._axis_of(r), Axis(r)
            self.assertEqual([getattr(shared, f) for f in Axis.__slots__], [getattr(new, f) for f in Axis.__slots__])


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

    def test_a_module_moved_in_tree_json_moves_every_axis(self):
        # moving a module to another station is a change of tree.json alone (the fourth tree council's move)
        ns, routes = registry.tree_ruling()
        moved = dict(ns, babylonian="hod")
        with mock.patch.object(registry, "tree_ruling", return_value=(moved, routes)):
            registry.sync(self.conn)
        reg = Registry(self.conn)
        self.assertEqual(reg.modules["babylonian"]["station"], "hod")
        axes = [a for a in reg.by_key.values() if a.module == "babylonian"]
        self.assertTrue(axes)
        for a in axes:
            self.assertEqual(a.station, "hod", a.key)
        registry.sync(self.conn)  # back as tree.json has it

    def test_sync_is_idempotent_and_keeps_ids(self):
        before = {r["key"]: r["id"] for r in self.conn.execute("SELECT key, id FROM axis")}
        registry.sync(self.conn, force=True)
        after = {r["key"]: r["id"] for r in self.conn.execute("SELECT key, id FROM axis")}
        self.assertEqual(before, after)

    def test_an_unchanged_registry_is_not_written_again(self):
        """Every open of the store syncs; with axes.json and the ruling as last synced, it writes nothing
        (a hash in store_meta), so an open costs a few statements instead of some 400."""
        key = next(iter(self.reg.by_key))
        self.conn.execute("UPDATE axis SET unit = 'changed by hand' WHERE key = ?", (key,))
        self.conn.commit()
        registry.sync(self.conn)
        self.assertEqual(self.conn.execute("SELECT unit FROM axis WHERE key = ?", (key,)).fetchone()[0], "changed by hand")
        registry.sync(self.conn, force=True)
        self.assertNotEqual(self.conn.execute("SELECT unit FROM axis WHERE key = ?", (key,)).fetchone()[0], "changed by hand")
        self.assertTrue(self.conn.execute("SELECT value FROM store_meta WHERE key = 'registry'").fetchone()[0])

    def test_an_unchanged_registry_still_rebuilds_a_missing_view(self):
        """The skip covers the registry rows only: the pivot views keep their own hash and are checked on every open."""
        from uprofile import views
        names = [n for n in (self.conn.views() if hasattr(self.conn, "views") else
                             [r[0] for r in self.conn.execute("SELECT name FROM sqlite_master WHERE type = 'view'")])
                 if n.startswith(views.PREFIX)]
        self.assertTrue(names)
        self.conn.execute("DROP VIEW %s" % names[0])
        self.conn.commit()
        registry.sync(self.conn)  # registry unchanged: no row is written, the view is back
        again = (self.conn.views() if hasattr(self.conn, "views") else
                 [r[0] for r in self.conn.execute("SELECT name FROM sqlite_master WHERE type = 'view'")])
        self.assertIn(names[0], again)

    def test_a_registry_changed_in_place_is_synced_again(self):
        """The digest is remembered for the registry's own object only, never for one a caller made."""
        data = json.loads(json.dumps(DATA))
        for unit in ("first", "second"):
            data["axes"][0]["unit"] = unit
            registry.sync(self.conn, data)
            self.assertEqual(self.conn.execute("SELECT unit FROM axis WHERE key = ?", (data["axes"][0]["key"],)).fetchone()[0], unit)

    def test_a_change_of_the_groups_done_is_in_the_digest(self):
        digest = lambda: self.conn.execute("SELECT value FROM store_meta WHERE key = 'registry'").fetchone()[0]
        before = digest()
        with mock.patch.object(registry, "drop_removed", return_value=["qcae"]):
            registry.sync(self.conn)
        self.assertNotEqual(digest(), before)

    def test_a_new_axis_gets_its_pivot_column(self):
        from uprofile import views
        views.refresh(self.conn)
        self.reg.get("qcae.a_new_key", 1)
        self.assertIn('"a_new_key"', views.pivot_sql(self.conn)["pivot_qcae"])

    def test_a_new_sync_version_syncs_once_more(self):
        key = next(iter(self.reg.by_key))
        self.conn.execute("UPDATE axis SET unit = 'changed by hand' WHERE key = ?", (key,))
        self.conn.commit()
        with mock.patch.object(registry, "SYNC_VERSION", registry.SYNC_VERSION + 1):
            registry.sync(self.conn)
        self.assertNotEqual(self.conn.execute("SELECT unit FROM axis WHERE key = ?", (key,)).fetchone()[0], "changed by hand")

    def test_a_store_synced_at_an_older_registry_is_synced_again_at_a_changed_one(self):
        """The hash covers the whole of axes.json and the ruling, so any change the sync writes (a unit, a bound,
        a level added at the end, a station) is written at the next open; a change to `held` or `passages`, which
        the sync does not write, also changes it (one sync more, nothing different written)."""
        def rows():
            return ([tuple(r) for r in self.conn.execute("SELECT key, station, value_type, levels, unit, min_value, max_value, status FROM axis ORDER BY key")],
                    [tuple(r) for r in self.conn.execute("SELECT * FROM axis_level ORDER BY 1, 2")])
        now = rows()
        old = json.loads(json.dumps(DATA))
        graded = next(a for a in old["axes"] if a.get("levels") and len(a["levels"]) > 1)
        short = graded["levels"][:-1]                     # the level the new registry added at the end
        united = next(a for a in old["axes"] if a.get("unit"))
        united["unit"] = "an older unit"
        held = next(a for a in old["axes"] if a.get("held"))
        held["held"] = "stored" if held["held"] != "stored" else "passage"   # not written by the sync
        registry.sync(self.conn, old)
        self.conn.execute("DELETE FROM axis_level WHERE axis_id = (SELECT id FROM axis WHERE key = ?) AND idx = ?",
                          (graded["key"], len(short)))
        self.conn.execute("UPDATE axis SET levels = ? WHERE key = ?", (json.dumps(short), graded["key"]))
        self.conn.commit()
        self.assertEqual(self.conn.execute("SELECT unit FROM axis WHERE key = ?", (united["key"],)).fetchone()[0], "an older unit")
        registry.sync(self.conn)                          # the current registry: the hash differs, so it is written
        self.assertEqual(rows(), now)
        registry.sync(self.conn)                          # and now it is skipped
        self.assertEqual(rows(), now)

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


class HeldAndPassages(unittest.TestCase):
    """axes[].held and the passages list (docs/design/essence.md sections 4.1 and 4.2) agree with the audit's
    table (tests/fixtures/derived_keys_table.json)."""
    TABLE = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "derived_keys_table.json"))["keys"]
    HELD = {"ESSENCE": "stored", "MADE WHERE SPHERES MEET": "stored", "BOOKKEEPING": "stored", "DOUBTFUL": "stored",
            "WORK OUT AT THE PASSAGE": "passage", "REMOVE": "removed", "MADE AT THE GATHER": "pooled"}

    def test_every_entry_held_as_the_table_says(self):
        held = registry.held(DATA)
        self.assertEqual(set(held), set(self.TABLE))
        for key, action in self.TABLE.items():
            self.assertEqual(held[key], self.HELD[action], key)
        self.assertEqual(sorted(set(held.values())), sorted(registry.HELD))

    def test_paibor_score_named(self):
        self.assertIn("consistency.score.paibor", KEYS)

    def test_passages_one_row_per_passage_key(self):
        rows = registry.passages(DATA)
        keys = [r["key"] for r in rows]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(set(keys), {k for k, a in self.TABLE.items() if a == "WORK OUT AT THE PASSAGE"})
        # 172, and journal.entries_count and journal.words (T11), less babylonian.omens (held stored, X13), and the
        # 7 SOI-R norm keys T8 moves to the passage, and the four routing answers of Anima / Animus (X21), and the 46 polar
        # readings of group 7: 6 one-sphere lines (X4) and 40 shares of the lines that draw on several spheres (T1)
        self.assertEqual(len(rows), 230)
        tree = load(os.path.join(MODULES, "structure", "tree.json"))
        for r in rows:
            self.assertEqual(r["home"], r["key"].split(".", 1)[0], r["key"])
            self.assertEqual(r["station"], tree["ruling"]["namespace_stations"][r["home"]], r["key"])
            self.assertTrue(r["made_from"] and r["function"].endswith(".readings.work_out") and r["version"], r["key"])
            route = tree["ruling"]["routes"][r["station"]]
            inlet = tree["ruling"]["malkhut_inlet"]["path"]
            self.assertEqual(r["passage"]["path"], route[0] if route else inlet, r["key"])  # Yesod: inside, then Tav

    def test_station_and_passage_come_from_the_tree(self):
        """The loader takes each row's station and passage from tree.json; axes.json keeps no copy of either,
        and no axis keeps a copy of its module's station."""
        tree = load(os.path.join(MODULES, "structure", "tree.json"))
        for r in DATA["passages"]:
            self.assertNotIn("station", r, r["key"])
            self.assertNotIn("passage", r, r["key"])
        for a in DATA["axes"]:
            self.assertNotIn("station", a, a["key"])
        for r in registry.passages(DATA, tree):
            self.assertEqual({"station": r["station"], "passage": r["passage"]}, registry.passage_of(r["home"], tree),
                             r["key"])
        moved = json.loads(json.dumps(tree))
        moved["ruling"]["namespace_stations"]["aacs"] = "hod"
        row = next(r for r in registry.passages(DATA, moved) if r["key"] == "aacs.continuum")
        self.assertEqual((row["station"], row["passage"]["path"], row["passage"]["letter"]), ("hod", 22, "Qof"))
        self.assertEqual(registry.passage_of("consistency", tree)["passage"]["made"],
                         "Bet, from Da'at's place on the Keter-Tiferet line")
        self.assertIsNone(registry.passage_of("symbol", tree))

    def test_made_from_names_what_the_function_reads(self):
        # pas/readings.py files the PASQB answers by the definitions' order codes and show_if conditions
        for r in DATA["passages"]:
            if {"answers": "pasqb"} in r["made_from"]:
                self.assertIn("modules/exams/defs/pasqb.json", [m.get("from") for m in r["made_from"]], r["key"])
        # babylonian.omens had the one row whose function did not make the reading: since X13 of docs/OPEN-ITEMS.md
        # (decided by delegation) it is held stored, essence by essence.md section 1.4 (b), and has no row
        self.assertEqual(registry.held(DATA)["babylonian.omens"], "stored")
        self.assertNotIn("babylonian.omens", [r["key"] for r in DATA["passages"]])
        self.assertFalse([r["key"] for r in DATA["passages"] if r.get("not_made")])

    def test_counts(self):
        from collections import Counter
        # the audit's 118 / 172 / 71, then T11 (docs/OPEN-ITEMS.md): of the 15 journal counts stored, 2 are worked
        # out and 13 removed; then X13: babylonian.omens held stored; then T8: 7 SOI-R norm keys stored to passage; then X21:
        # the four Anima / Animus routing answers stored to passage; then group 7: 46 new polar keys held passage; then group 8: the 15 pooled positions held pooled
        self.assertEqual(Counter(registry.held(DATA).values()), {"stored": 93, "passage": 230, "removed": 84, "pooled": 15})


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
