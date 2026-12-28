import io
import json
import os
import re
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

import jsonschema

from soir import cli, config, observe

HERE = os.path.dirname(__file__)
FIX = os.path.join(HERE, "fixtures", "sample_9point.json")
NO_RULINGS = os.path.join(HERE, "fixtures", "no-such-rulings.json")
with open(observe.SCHEMA_PATH) as _fh:
    SCHEMA = json.load(_fh)


def load(p=FIX):
    with open(p) as fh:
        return json.load(fh)


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def write_rulings(obj):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump(obj, fh)
    return path


class Config(unittest.TestCase):
    def test_proposed_default(self):
        c = config.resolve(rulings_path=NO_RULINGS)
        self.assertEqual((c["aggregation"], c["form"], c["status"]), ("average", "9-point", "proposed"))

    def test_council_structured(self):
        p = write_rulings({"rulings": [{"id": "soir-scoring", "aggregation": "sum", "form": "5-point"},
                                       {"id": "qcae-x", "aggregation": "average"}]})
        try:
            c = config.resolve(rulings_path=p)
            self.assertEqual((c["aggregation"], c["form"], c["status"]), ("sum", "5-point", "council"))
        finally:
            os.remove(p)

    def test_council_text_and_keyed(self):
        p = write_rulings({"SOI-R": {"ruling": "Facets are summed on the 9-point version."}})
        try:
            c = config.resolve(rulings_path=p)
            self.assertEqual((c["aggregation"], c["form"]), ("sum", "9-point"))
        finally:
            os.remove(p)

    def test_unrelated_rulings_ignored(self):
        p = write_rulings({"rows": [{"id": "qcae7-raadsr68", "ruling": "keep-both", "aggregation": "sum"}]})
        try:
            self.assertEqual(config.resolve(rulings_path=p)["aggregation_basis"], "proposed")
        finally:
            os.remove(p)

    def test_explicit_beats_council(self):
        p = write_rulings({"soir": {"aggregation": "sum"}})
        try:
            c = config.resolve("average", None, rulings_path=p)
            self.assertEqual((c["aggregation"], c["aggregation_basis"]), ("average", "explicit"))
        finally:
            os.remove(p)


class Observation(unittest.TestCase):
    def test_metadata_records_aggregation_and_form(self):
        for agg in ("sum", "average"):
            b = observe.build(load(), aggregation=agg, rulings_path=NO_RULINGS)
            self.assertEqual(b["observation"]["aggregation"], agg)
            self.assertEqual(b["observation"]["form"], "9-point")
            self.assertEqual(b["observation"]["confidence"], 0.83)

    def test_form_conflict(self):
        with self.assertRaises(Exception):
            observe.build(load(), form="5-point", rulings_path=NO_RULINGS)

    def test_snapshot_valid_against_profile_schema(self):
        for agg in ("sum", "average"):
            snap = observe.snapshot(observe.build(load(), aggregation=agg, rulings_path=NO_RULINGS))
            jsonschema.validate(snap, SCHEMA)

    def test_five_point_valid(self):
        inp = {"form": "5-point", "behavior_format": "count",
               "responses": {"1": 3, "2": 0, "3": 12, "4": 2, "5": 4, "6": 1, "7": 5, "8": 3, "9": 2}}
        b = observe.build(inp, rulings_path=NO_RULINGS)
        self.assertEqual(b["extra"]["item_codes"]["1"], 3)
        self.assertEqual(b["extra"]["item_codes"]["3"], 5)
        self.assertEqual(b["extra"]["item_codes"]["6"], 5)
        jsonschema.validate(observe.snapshot(b), SCHEMA)

    def test_gap_goes_to_values_once_schema_admits_it(self):
        schema = json.loads(json.dumps(SCHEMA))
        vals = schema["properties"]["modules"]["properties"]["soir"]["properties"]["values"]
        vals["properties"]["soir.desire_behavior_gap"] = {"type": "number"}
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as fh:
            json.dump(schema, fh)
        try:
            b = observe.build(load(), rulings_path=NO_RULINGS, schema_path=path)
            self.assertEqual(b["values"]["soir.desire_behavior_gap"], -2.0)
            self.assertNotIn("held_values", b["extra"])
            jsonschema.validate(observe.snapshot(b), schema)
        finally:
            os.remove(path)


class KeysConsumersRead(unittest.TestCase):
    """The scorer emits exactly the soir.* profile keys the insights rules and visualizer maps read."""

    def consumer_keys(self):
        root = os.path.join(config.REPO_ROOT, "modules")
        keys = set()
        for sub in ("insights/rules", "visualizer/maps"):
            for dirpath, _, files in os.walk(os.path.join(root, sub)):
                for f in files:
                    if f.endswith(".json") and f != "groups.json":  # group readings are the course's, not the scorer's
                        with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                            text = fh.read()
                        # soir.<name>, not a longer key such as clarity.components.soir.coverage
                        keys.update(re.findall(r"(?<![\w.])soir\.[a-z_]+\b", text))
        return keys

    def test_keys_match(self):
        b = observe.build(load(), rulings_path=NO_RULINGS)
        emitted = set(b["values"]) | set(b["extra"].get("held_values", {}))
        self.assertEqual(emitted, self.consumer_keys())


class CLI(unittest.TestCase):
    def test_score(self):
        code, out, _ = run(["score", FIX, "--rulings", NO_RULINGS, "--aggregation", "sum"])
        self.assertEqual(code, 0)
        b = json.loads(out)
        self.assertEqual(b["values"]["soir.global"], 41.0)
        self.assertEqual(b["observation"]["scoring"]["status"], "explicit")

    def test_snapshot(self):
        code, out, _ = run(["score", FIX, "--rulings", NO_RULINGS, "--snapshot"])
        self.assertEqual(code, 0)
        jsonschema.validate(json.loads(out), SCHEMA)

    def test_error_exit(self):
        code, out, err = run(["score", FIX, "--rulings", NO_RULINGS, "--form", "5-point"])
        self.assertEqual(code, 2)
        self.assertIn("error", err)

    def test_config(self):
        code, out, _ = run(["config", "--rulings", NO_RULINGS])
        self.assertEqual(json.loads(out)["status"], "proposed")


if __name__ == "__main__":
    unittest.main()


class NormBlock(unittest.TestCase):
    """The norm position is a set of soir.norm.* keys of the take (docs/VISION.md, fifteenth statement): the row's
    group, z and the group's mean per scale; where the row was found is provenance in extra.norm_source."""

    def test_norm_keys_on_the_take(self):
        inp = dict(load(), observed_at="2026-06-01T10:00:00Z",
                   profile_values={"subject.birth.date": "2000-01-01", "subject.sex_at_birth": "female"})
        b = observe.build(inp, rulings_path=NO_RULINGS)
        v = b["values"]
        self.assertEqual(v["soir.norm.sex"], "female")
        self.assertEqual({k for k in v if k.startswith("soir.norm.z.")},
                         {"soir.norm.z.behavior", "soir.norm.z.attitude", "soir.norm.z.desire", "soir.norm.z.global"})
        self.assertEqual((b["extra"]["norm_source"]["sex_from"], b["extra"]["norm_source"]["age"]),
                         ("subject.sex_at_birth", 26))
        self.assertNotIn("norm", b["extra"])
        self.assertEqual(observe.norm_block(v)["row"]["sex"], "female")
        jsonschema.validate(observe.snapshot(b), SCHEMA)

    def test_no_birth_date_no_norm(self):
        b = observe.build(dict(load(), profile_values={}), rulings_path=NO_RULINGS)
        self.assertFalse([k for k in b["values"] if k.startswith("soir.norm.")])
        self.assertNotIn("norm_source", b["extra"])

    def test_a_refusal_is_kept_with_its_reason(self):
        # docs/audit/data-chain/review.md 6: the take is the one computation, so the outputs read its
        # refusal too instead of recomputing one
        inp = dict(load(), observed_at="2026-06-01T10:00:00Z", profile_values={"subject.birth.date": "2027-01-01"})
        b = observe.build(inp, rulings_path=NO_RULINGS)
        self.assertNotIn("soir.norm.sex", b["values"])
        self.assertIn("negative", b["values"]["soir.norm.refused"])
        jsonschema.validate(observe.snapshot(b), SCHEMA)

    def test_the_take_stores_no_gap_restatement(self):
        """Statement 19: sex area, sexual avoidance and the gap's direction are not stored."""
        b = observe.build(load(), rulings_path=NO_RULINGS)
        self.assertFalse({"soir.sex_area", "soir.sexual_avoidance", "soir.gap_direction"} & set(b["values"]))
        self.assertNotIn("desire_behavior_gap", b["extra"])

    def test_item_counts_come_from_the_facets(self):
        from soir import scoring
        b = observe.build(load(), rulings_path=NO_RULINGS)
        self.assertEqual(b["observation"]["items_total"], len(scoring.FACETS["soir.global"]))
