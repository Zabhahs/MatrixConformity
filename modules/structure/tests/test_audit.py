"""Tests for modules/structure/audit.py: the real tree passes, corrupted copies fail.

    python -m unittest discover -s modules/structure/tests -v      (from the repository root)
"""
import copy, io, json, os, sys, tempfile, unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import audit  # noqa: E402

with open(os.path.join(os.path.dirname(HERE), "tree.json"), encoding="utf-8") as _f:
    TREE = json.load(_f)


def design(t):
    return audit.verify_design(t)


class RealTree(unittest.TestCase):
    def test_integrity_and_design_pass(self):
        self.assertEqual(audit.integrity(TREE), [])
        self.assertEqual(design(TREE), [])

    def test_main_exit_code_zero(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(audit.main([os.path.join(os.path.dirname(HERE), "tree.json")]), 0)

    def test_route_for_key(self):
        self.assertEqual(audit.route_for_key(TREE, "qcae.cognitive"), ("chesed", [17, 9, 10], ["Lamed", "Resh", "Tav"]))
        self.assertEqual(audit.route_for_key(TREE, "intake.evidence.raadsr.language")[1], [22, 10])
        self.assertEqual(audit.route_for_key(TREE, "anima_animus.polarity.gap")[1], [10])
        self.assertIsNone(audit.route_for_key(TREE, "insights.active"))
        self.assertIsNone(audit.route_for_key(TREE, "nosuch.key"))


class ModuleListAndGraph(unittest.TestCase):
    """docs/audit/data-chain/review.md 13: a namespace registered at a station is drawn in the graph."""

    def test_aacs_and_about_you_are_drawn(self):
        nodes = {n["id"]: n for n in TREE["graph"]["nodes"]}
        self.assertEqual(nodes["aacs"]["station"], "yesod")
        self.assertEqual((nodes["about_you"]["station"], nodes["about_you"]["namespace"]), ("keter", "subject"))
        froms = {(e["from"], e["to"]) for e in TREE["graph"]["edges"]}
        for e in (("aacs", "profile"), ("aacs", "insights"), ("aacs", "fidelity"), ("about_you", "soir")):
            self.assertIn(e, froms)
        self.assertIn(("aacs", "yesod.gather"), {(e["from"], e["to"]) for e in TREE["ruling"]["design_edges"]})

    def test_a_registered_module_without_a_node_fails(self):
        t = copy.deepcopy(TREE)
        t["graph"]["nodes"] = [n for n in t["graph"]["nodes"] if n["id"] != "aacs"]
        t["graph"]["edges"] = [e for e in t["graph"]["edges"] if "aacs" not in (e["from"], e["to"])]
        self.assertIn("namespace aacs (yesod) has no graph node", audit.integrity(t))

    def test_a_node_at_the_wrong_station_fails(self):
        t = copy.deepcopy(TREE)
        next(n for n in t["graph"]["nodes"] if n["id"] == "aacs")["station"] = "hod"
        self.assertTrue(any(x.startswith("namespace aacs: graph node at hod") for x in audit.integrity(t)))

    def test_a_pooled_namespace_sits_at_the_inlet_station_and_has_no_node(self):
        """T1: `polar` is made at the Yesod gather, held by no vessel, so it needs no node; it must sit at the inlet station."""
        self.assertIn("polar", TREE["ruling"]["pooled_namespaces"])
        self.assertEqual(audit.route_for_key(TREE, "polar.read")[:2], ("yesod", [10]))
        t = copy.deepcopy(TREE)
        t["ruling"]["namespace_stations"]["polar"] = "hod"
        self.assertTrue(any(x.startswith("pooled namespace polar") for x in audit.integrity(t)))


class Worlds(unittest.TestCase):
    def test_worlds_out_of_order_fail(self):
        t = copy.deepcopy(TREE)
        t["ruling"]["worlds"]["stages"].reverse()
        self.assertTrue(any("ruling.worlds" in x for x in audit.integrity(t)))

    def test_world_missing_a_station_fails(self):
        t = copy.deepcopy(TREE)
        t["ruling"]["worlds"]["stages"][1]["stations"].remove("hod")
        self.assertTrue(any("ruling.worlds.beriah" in x for x in audit.integrity(t)))


class CorruptedDesign(unittest.TestCase):
    def mutate(self, fn):
        t = copy.deepcopy(TREE)
        fn(t["ruling"])
        return design(t)

    def edges(self, r):
        return r["design_edges"]

    def test_direct_read_into_malkhut_fails(self):
        p = self.mutate(lambda r: r["design_edges"].append({"from": "pas", "to": "writeup", "path": "off-path", "kind": "line"}))
        self.assertTrue(any("inlet" in x or "outside yesod" in x for x in p), p)

    def test_wrong_channel_fails(self):
        def f(r):
            for e in r["design_edges"]:
                if e["from"] == "jyotish": e["path"] = 16
        p = self.mutate(f)
        self.assertTrue(any("channel 16 joins" in x for x in p), p)

    def test_station_skipping_relay_fails(self):
        def f(r):
            for e in r["design_edges"]:
                if e["from"] == "qcae": e["to"] = "yesod.gather"
        p = self.mutate(f)
        self.assertTrue(p, p)

    def test_missing_gather_inlet_fails(self):
        p = self.mutate(lambda r: r.__setitem__("design_edges", [e for e in r["design_edges"] if e["to"] != "insights" or e["kind"] != "line"]))
        self.assertTrue(any("insights has no inlet" in x for x in p), p)

    def test_uncovered_reader_fails(self):
        p = self.mutate(lambda r: r.__setitem__("design_edges", [e for e in r["design_edges"] if e["from"] != "soir"]))
        self.assertTrue(any("as-found reader soir" in x for x in p), p)

    def test_provenance_from_a_station_fails(self):
        p = self.mutate(lambda r: r["design_edges"].append({"from": "jyotish", "to": "writeup", "path": "vessel read", "kind": "provenance"}))
        self.assertTrue(any("provenance read from chokhmah" in x for x in p), p)

    def test_malkhut_as_source_fails(self):
        p = self.mutate(lambda r: r["design_edges"].append({"from": "insights", "to": "tiferet.relay", "path": "off-path", "kind": "line"}))
        self.assertTrue(any("Malkhut is read as a source" in x for x in p), p)

    def test_broken_route_fails(self):
        p = self.mutate(lambda r: r["routes"].__setitem__("chesed", [18, 9]))
        self.assertTrue(any("routes.chesed" in x for x in p), p)

    def test_relay_must_use_resh(self):
        def f(r):
            for e in r["design_edges"]:
                if e["from"] == "tiferet.relay": e["path"] = 10
        self.assertTrue(self.mutate(f))

    def test_proposals_must_cover_every_empty_path(self):
        p = self.mutate(lambda r: r["proposals"]["empty_paths"]["verdicts"].pop())
        self.assertTrue(any("empty_paths covers" in x for x in p), p)

    def test_bad_input_route_fails(self):
        p = self.mutate(lambda r: r["proposals"]["input_routes"]["routes"].__setitem__("qcae", [4, 18]))
        self.assertTrue(any("input_routes.qcae" in x for x in p), p)

    def test_main_exits_nonzero_on_bad_design(self):
        t = copy.deepcopy(TREE)
        t["ruling"]["design_edges"].append({"from": "raadsr", "to": "vis.form", "path": "off-path", "kind": "line"})
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False)
        try:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main([path]), 1)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
