"""Unit tests of the comparison's differ and its allowed-difference rules.
Run from the repository root: python3 -m unittest discover -s tools/compare -p 'test_*.py'"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jsondiff as J  # noqa: E402


def out(value, kind="json"):
    return {"kind": kind, "value": value}


class Match(unittest.TestCase):
    def test_globs_and_captures(self):
        self.assertEqual(J.match("a/*/c", ("a", "b", "c")), ["b"])
        self.assertIsNone(J.match("a/*/c", ("a", "b", "x", "c")))
        self.assertEqual(J.match("a/**/c", ("a", "b", "x", "c")), ["b/x"])
        self.assertEqual(J.match("**/snapshot_id", ("snapshot_id",)), [""])
        self.assertEqual(J.match("values/qcae.*", ("values", "qcae.total")), ["qcae.total"])
        self.assertTrue(J.under("a/b", ("a", "b", "c")))
        self.assertFalse(J.under("a/b", ("a", "x")))


class Rules(unittest.TestCase):
    def test_no_rules_every_difference(self):
        lines, allowed = J.compare_output(out({"a": 1, "b": [1, 2]}), out({"a": 2, "b": [1]}), [])
        self.assertEqual(lines, ["a: old 1, new 2", "b/1: old 2, new (absent)"])
        self.assertEqual(allowed, [])

    def test_ignore(self):
        r = [{"name": "ids", "kind": "ignore", "paths": ["**/snapshot_id"]}]
        lines, allowed = J.compare_output(out({"x": {"snapshot_id": "s1"}}), out({"x": {"snapshot_id": "s2"}}), r)
        self.assertEqual(lines, [])
        self.assertEqual(allowed, [("ids", "x/snapshot_id")])

    def test_removed_only_when_absent_in_new(self):
        r = [{"name": "gone", "kind": "removed", "paths": ["keys/qcae.total"]}]
        self.assertEqual(J.compare_output(out({"keys": {"qcae.total": 1}}), out({"keys": {}}), r)[0], [])
        lines, _ = J.compare_output(out({"keys": {"qcae.total": 1}}), out({"keys": {"qcae.total": 2}}), r)
        self.assertEqual(len(lines), 1)  # a changed value is not a removal

    def test_removed_whole_only_when_every_leaf_is_named(self):
        r = [{"name": "gone", "kind": "removed", "paths": ["m/meta/a", "m/meta/b"], "whole": ["m/meta"]}]
        old = {"m": {"meta": {"a": 1, "b": 2}}}
        self.assertEqual(J.compare_output(out(old), out({"m": {}}), r)[0], [])  # the whole object, all named
        self.assertEqual(J.compare_output(out(old), out({"m": {"meta": {"b": 2}}}), r)[0], [])  # one named key
        two = r + [{"name": "other", "kind": "removed", "paths": ["m/meta/c"]}]  # a leaf another removal names also counts
        self.assertEqual(J.compare_output(out({"m": {"meta": {"a": 1, "c": 3}}}), out({"m": {}}), two)[0], [])
        other = {"m": {"meta": {"a": 1, "c": 3}}}
        self.assertEqual(len(J.compare_output(out(other), out({"m": {}}), r)[0]), 1)  # holds a key not named
        self.assertEqual(len(J.compare_output(out(other), out({"m": {"meta": {"a": 1}}}), r)[0]), 1)

    def test_added(self):
        r = [{"name": "new", "kind": "added", "paths": ["readings"]}]
        self.assertEqual(J.compare_output(out({}), out({"readings": {"k": 1}}), r)[0], [])
        self.assertEqual(len(J.compare_output(out({"readings": 1}), out({}), r)[0]), 1)

    def test_changed_only_from_the_old_value_to_the_new(self):
        r = [{"name": "format 2", "kind": "changed", "paths": ["body/format"], "old": "x/1", "new": "x/2"}]
        self.assertEqual(J.compare_output(out({"body": {"format": "x/1"}}), out({"body": {"format": "x/2"}}), r)[0], [])
        self.assertEqual(len(J.compare_output(out({"body": {"format": "x/1"}}), out({"body": {"format": "x/3"}}), r)[0]), 1)
        self.assertEqual(len(J.compare_output(out({"body": {"format": "x/1"}}), out({"body": {}}), r)[0]), 1)

    def test_changed_each_only_the_listed_paths_with_their_own_values(self):
        r = [{"name": "two", "kind": "changed_each", "values": {"k/a": [1, 2], "k/b": [3, 4]}}]
        old = out({"k": {"a": 1, "b": 3, "c": 1}})
        self.assertEqual(J.compare_output(old, out({"k": {"a": 2, "b": 4, "c": 1}}), r)[0], [])
        self.assertEqual(J.compare_output(old, out({"k": {"a": 4, "b": 4, "c": 1}}), r)[0], ["k/a: old 1, new 4"])
        self.assertEqual(J.compare_output(old, out({"k": {"a": 2, "b": 4, "c": 2}}), r)[0], ["k/c: old 1, new 2"])

    def test_moved_needs_the_same_value(self):
        r = [{"name": "to readings", "kind": "moved", "from": "modules/*/values/*", "to": "readings/{1}"}]
        old = {"modules": {"qcae": {"values": {"qcae.cognitive": 40}}}}
        self.assertEqual(J.compare_output(out(old), out({"modules": {"qcae": {"values": {}}}, "readings": {"qcae.cognitive": 40}}), r)[0], [])
        lines, _ = J.compare_output(out(old), out({"modules": {"qcae": {"values": {}}}, "readings": {"qcae.cognitive": 41}}), r)
        self.assertEqual(len(lines), 2)

    def test_rules_by_check_and_output(self):
        r = [{"name": "a", "kind": "ignore", "paths": ["x"], "checks": [3], "outputs": "e2e/*/export"}]
        self.assertEqual(len(J.rules_for(r, 3, "e2e/end/export")), 1)
        self.assertEqual(J.rules_for(r, 1, "e2e/end/export"), [])
        self.assertEqual(J.rules_for(r, 3, "e2e/end/scene"), [])


class Texts(unittest.TestCase):
    def test_wire_texts_compared_as_json_when_bytes_differ(self):
        lines, _ = J.compare_output(out('200\n{"a": 1}', "text"), out('200\n{"a": 2}', "text"), [])
        self.assertEqual(lines, ["body/a: old 1, new 2"])

    def test_same_content_other_bytes_is_a_difference(self):
        lines, _ = J.compare_output(out('200\n{"a": 1, "b": 2}', "text"), out('200\n{"b": 2, "a": 1}', "text"), [])
        self.assertEqual(lines, ["same content, different bytes (key order or number format)"])

    def test_plain_text_diff_and_text_rule(self):
        lines, _ = J.compare_output(out("one\ntwo", "text"), out("one\nthree", "text"), [])
        self.assertIn("-two", lines)
        r = [{"name": "t", "kind": "text", "pattern": "t(wo|hree)", "replace": "N"}]
        self.assertEqual(J.compare_output(out("one\ntwo", "text"), out("one\nthree", "text"), r)[0], [])

    def test_missing_output(self):
        self.assertEqual(J.compare_output(None, out(1), [])[0], ["produced by the working tree only"])


if __name__ == "__main__":
    unittest.main()
