"""The scoring key against its sources: docs/modules/raads-r.md, the consistency item registry,
the insights thresholds and the profile schema."""
import json
import os
import re
import unittest

from raadsr import key

MODULES = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.dirname(MODULES)
DOC = os.path.join(ROOT, "docs", "modules", "raads-r.md")
NAMES = {"Social Relatedness": "social_relatedness", "Circumscribed Interests": "circumscribed_interests",
         "Language": "language", "Sensory Motor": "sensory_motor"}
THRESHOLD_NAMES = {"raadsr.social_relatedness": "raadsr_sr_cut", "raadsr.circumscribed_interests": "raadsr_ci_cut",
                   "raadsr.language": "raadsr_lang_cut", "raadsr.sensory_motor": "raadsr_sm_cut",
                   "raadsr.total": "raadsr_total_cut"}


def _load(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f) if p[-1].endswith(".json") else f.read()


class TestKeyAgainstDocument(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = _load(DOC)

    def test_subscale_table(self):
        rows = re.findall(r"^\| (Social Relatedness|Circumscribed Interests|Language|Sensory Motor) \| ([\d, ]+) \| "
                          r"(\d+) \| (\d+) \| (\d+) \|", self.doc, re.M)
        self.assertEqual(len(rows), 4)
        for name, items, count, cut, mx in rows:
            sub = NAMES[name]
            self.assertEqual(key.SUBSCALES[sub], tuple(int(x) for x in items.split(",")), sub)
            self.assertEqual(len(key.SUBSCALES[sub]), int(count))
            self.assertEqual(key.CUT["raadsr." + sub], int(cut))
            self.assertEqual(key.MAX["raadsr." + sub], int(mx))
        total = re.search(r"^\| \*\*Total\*\* \| 1–80 \| 80 \| (\d+) \| (\d+) \|", self.doc, re.M)
        self.assertEqual((key.CUT["raadsr.total"], key.MAX["raadsr.total"]), (int(total[1]), int(total[2])))

    def test_normative_items(self):
        line = re.search(r"asterisk:\n([\d, ]+)\.", self.doc)[1]
        self.assertEqual(key.NORMATIVE, {int(x) for x in line.split(",")})
        starred = {int(n) for n in re.findall(r"^(\d+)\. \\\*", self.doc, re.M)}
        self.assertEqual(key.NORMATIVE, starred)

    def test_partition(self):
        allitems = [i for its in key.SUBSCALES.values() for i in its]
        self.assertEqual(sorted(allitems), list(range(1, 81)))

    def test_profile_dimensions(self):
        sec = self.doc.split("## Profile dimensions", 1)[1]
        # the five scales, then the 0-1 reading of the take (raadsr.signals; docs/VISION.md, sixteenth statement)
        from raadsr import signals
        self.assertEqual(tuple(re.findall(r"`(raadsr\.[a-z_]+)`", sec)), key.KEYS + tuple(signals.RANGES))

    def test_option_scores(self):
        self.assertEqual([key.SYMPTOM_SCORE[o] for o in key.OPTIONS], [3, 2, 1, 0])
        self.assertEqual([key.NORMATIVE_SCORE[o] for o in key.OPTIONS], [0, 1, 2, 3])


class TestKeyAgainstOtherModules(unittest.TestCase):
    def test_consistency_registry(self):
        items = {it["item"]: it for it in _load(MODULES, "consistency", "registry", "items.json")["items"]
                 if it["exam"] == "raadsr" and not it["item"].startswith("cover.")}
        self.assertEqual(len(items), 80)
        for i in range(1, 81):
            it = items[str(i)]
            self.assertEqual(it["reverse_keyed"], i in key.NORMATIVE, i)
            self.assertEqual(NAMES[it["scoring"]["subscale"]], key.SUBSCALE_OF[i], i)
            self.assertEqual([a[0] for a in it["response_scale"]["anchors"]], list(key.OPTIONS))

    def test_insights_thresholds(self):
        # docs/audit/data-chain/review.md 12: the cut points live in key.CUT only; the insights thresholds
        # and the resolver's clarity tables read them from there
        from unittest import mock
        from insights import engine
        from visualizer.resolver.resolve import load_maps
        t = _load(MODULES, "insights", "rules", "thresholds.json")
        for k, name in THRESHOLD_NAMES.items():
            self.assertIsNone(t[name]["value"], k)
            self.assertEqual(t[name]["value_from"], "raadsr.key:CUT:%s" % k)
        self.assertNotIn("raadsr.total", _load(MODULES, "visualizer", "maps", "clarity.json")["tables"]["cut_points"])
        with mock.patch.dict(key.CUT, {"raadsr.language": 5}):
            _, _, thr = engine.load_rules()
            self.assertEqual(thr["raadsr_lang_cut"]["value"], 5)
            maps, _ = load_maps()
            self.assertEqual(maps["clarity"]["tables"]["cut_points"]["raadsr.language"], 5)
        _, _, thr = engine.load_rules()
        for k, name in THRESHOLD_NAMES.items():
            self.assertEqual(thr[name]["value"], key.CUT[k], k)

    def test_ranges_are_read_from_the_key(self):
        from insights import engine
        from visualizer.resolver.resolve import load_maps
        maps, _ = load_maps()
        for k in key.KEYS:
            self.assertEqual(engine.RANGES[k], (0, key.MAX[k], key.ITEMS_IN[k]), k)
            self.assertEqual(maps["clarity"]["tables"]["key_ranges"][k], [0, key.MAX[k]], k)

    def test_profile_schema(self):
        s = _load(MODULES, "visualizer", "schema", "profile.schema.json")
        vals = s["properties"]["modules"]["properties"]["raadsr"]["properties"]["values"]["properties"]
        self.assertEqual(set(vals), set(key.KEYS) | {"raadsr.autistic_overlap"})
        for k in key.KEYS:
            self.assertEqual((vals[k]["minimum"], vals[k]["maximum"]), (0, key.MAX[k]), k)


if __name__ == "__main__":
    unittest.main()
