"""Rule files against the module documents and the symbol lexicon."""
import json
import os
import tempfile
import unittest

from insights import engine, expr, keys, profile

from .helpers import CROSS, SAMPLE_BAB, SAMPLE_FULL, fired, rules


class TestRuleFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, cls.tables, cls.thresholds = rules()
        cls.lexicon = engine.load_lexicon()
        cls.known = keys.doc_keys() | set(keys.OPEN_KEYS)

    def test_validate_reports_no_problems(self):
        self.assertEqual(keys.validate(self.rules, self.tables, self.thresholds, self.lexicon), [])

    def test_a_rewritten_file_is_read_again(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "rules.json")
            for n in (1, 2):  # the same size, another time
                with open(p, "w", encoding="utf-8") as f:
                    json.dump([{"id": "R%d" % n}], f)
                os.utime(p, (n, n))
                self.assertEqual([r["id"] for r in engine.load_rules(d)[0]], ["R%d" % n])

    def test_a_run_changes_no_rule(self):
        """The rule files are read once and shared: a run must leave them as they are on disk."""
        before = json.dumps(engine.load_rules())
        for path in (SAMPLE_FULL, SAMPLE_BAB, CROSS):
            engine.run(profile.load(path))
        self.assertEqual(json.dumps(engine.load_rules()), before)

    def test_at_least_sixty_rules_with_unique_ids(self):
        ids = [r["id"] for r in self.rules]
        self.assertGreaterEqual(len(ids), 60)
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_required_key_is_in_a_module_doc(self):
        for r in self.rules:
            for k in r["requires"]:
                ok = keys.key_known(k, self.known) or (r.get("blocked_until") and keys.key_known(k, set(keys.FUTURE_KEYS)))
                self.assertTrue(ok, "%s requires %s" % (r["id"], k))

    def test_doc_keys_cover_every_module(self):
        for ns in keys.NAMESPACES:
            self.assertTrue(any(k.startswith(ns + ".") for k in self.known), ns)

    def test_every_symbol_is_in_the_lexicon(self):
        for r in self.rules:
            for s in r["symbols"]:
                self.assertIn(s, self.lexicon, "%s symbol %s" % (r["id"], s))
            for sf in r.get("symbols_from", []):
                for ids in self.tables[sf["table"]].values():
                    for s in ids:
                        self.assertIn(s, self.lexicon, "%s table %s symbol %s" % (r["id"], sf["table"], s))

    def test_every_rule_has_basis_and_exact_condition(self):
        for r in self.rules:
            self.assertTrue(r["basis"].strip(), r["id"])
            self.assertTrue(r["when_text"].strip(), r["id"])
            expr.parse(r["when"])
            expr.parse(r["strength"])

    def test_keys_read_are_declared(self):
        for r in self.rules:
            read = set()
            for t in (r["when"], r["strength"]):
                read |= expr.keys_in(expr.parse(t))
            for k in read:
                self.assertTrue(any(k == q or (q.endswith(".*") and k.startswith(q[:-1])) for q in r["requires"]),
                                "%s reads %s" % (r["id"], k))

    def test_undefined_thresholds_name_who_defines_them(self):
        for name, t in self.thresholds.items():
            if t.get("value") is None:
                self.assertTrue(t.get("defined_by"), name)

    def test_cross_module_share(self):
        cross = [r for r in self.rules if len(set(r["modules"]) - {"insights"}) > 1]
        self.assertGreaterEqual(len(cross), 25)

    def test_one_rule_per_thematic_group(self):
        """modules/exams/groups.json and rules/groups.json hold the same read groups, under the same idea and insight."""
        from exams.loader import groups
        gs = {i: g for i, g in groups().items() if g.get("reading") is not False}
        mine = {r["id"]: r for r in self.rules if r["_file"] == "groups.json"}
        self.assertEqual(set(mine), {"GR-" + g.upper() for g in gs})
        for gid, g in gs.items():
            r, key = mine["GR-" + gid.upper()], "%s.groups.%s" % (g["module"], gid)
            self.assertEqual((r["title"], r["modules"], r["requires"]), (g["idea"], [g["module"]], [key]))
            self.assertIn("{%s}" % key, r["says"])
            self.assertIn(g["insight"], r["says"])
            self.assertIn("grouping %s: %s" % (g["basis"], g.get("source") or g.get("why")), r["basis"])

    def test_a_group_rule_runs_only_with_its_reading(self):
        def run(values):
            return engine.run(profile.Snapshot({"values": values}), self.rules, self.tables, self.thresholds, self.lexicon)
        band = "leaning toward being open to sex without commitment"
        r = run({"soir.groups.soir-attitude-casual": band})
        got = fired(r)["GR-SOIR-ATTITUDE-CASUAL"]
        self.assertIn("Your answers here are %s." % band, got["text"])
        self.assertEqual([i for i in fired(r) if i.startswith("GR-")], ["GR-SOIR-ATTITUDE-CASUAL"])
        r = run({"qcae.affective": 33})
        self.assertNotIn("GR-", repr((r["skipped"], r["unlock"], fired(r))))

    def test_groups_all_used(self):
        self.assertEqual({r["group"] for r in self.rules}, set(engine.GROUPS))


if __name__ == "__main__":
    unittest.main()
