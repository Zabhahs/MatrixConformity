import json
import os
import re
import unittest

from consistency import extract
from consistency.registry import DECISIONS, RELATIONS, STATUSES
from consistency.tests.helpers import ITEMS, OVERLAPS, registry


def squash(s):
    return re.sub(r"\s+", " ", s)


class ItemRegistry(unittest.TestCase):
    def test_items_json_is_current(self):
        self.assertEqual(json.loads(json.dumps(extract.build())), ITEMS,
                         "registry/items.json is stale: run python3 -m consistency build")

    def test_every_text_is_verbatim_from_its_source(self):
        cache = {}
        for it in ITEMS["items"]:
            if it["text"] is None:
                continue
            path = it["source"].rsplit(":", 1)[0]
            if path not in cache:
                with open(os.path.join(extract.ROOT, path), encoding="utf-8") as f:
                    cache[path] = squash(f.read().replace("\\*", "*"))
            self.assertIn(squash(it["text"]), cache[path], f"{it['exam']}.{it['item']}")
            for opt in (it.get("options") or {}).values():
                self.assertIn(squash(opt), cache[path])

    def test_counts(self):
        c = {}
        for it in ITEMS["items"]:
            c[it["exam"]] = c.get(it["exam"], 0) + 1
        self.assertEqual(c, {"qcae": 31, "raadsr": 92, "soir": 9, "pasq": 70, "anima_animus": 6,
                             "jyotish": 5, "aacs": 6, "paibor": 24})
        numbered = [it for it in ITEMS["items"] if it["exam"] == "raadsr" and it["item"].isdigit()]
        self.assertEqual(len(numbered), 80)

    def test_keys_match_documents(self):
        by = {(i["exam"], i["item"]): i for i in ITEMS["items"]}
        self.assertEqual(sorted(int(i) for (e, i), it in by.items() if e == "qcae" and it["reverse_keyed"]),
                         [17, 24, 25, 27])
        self.assertEqual(sorted(int(i) for (e, i), it in by.items()
                                if e == "raadsr" and i.isdigit() and it["reverse_keyed"]),
                         [1, 6, 11, 18, 23, 26, 33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77])
        subs = {}
        for (e, i), it in by.items():
            if e == "raadsr" and i.isdigit():
                subs[it["scoring"]["subscale"]] = subs.get(it["scoring"]["subscale"], 0) + 1
        self.assertEqual(subs, {"Social Relatedness": 39, "Circumscribed Interests": 14, "Language": 7,
                                "Sensory Motor": 20})
        self.assertTrue(by[("soir", "6")]["reverse_keyed"])
        self.assertEqual(by[("soir", "1")]["time_frame"], "the past 12 months")
        self.assertEqual(sorted(int(i) for (e, i), it in by.items() if e == "paibor" and it["reverse_keyed"]),
                         [7, 12, 14, 19, 20, 24])

    def test_missing_text_instruments(self):
        self.assertTrue(all(it["text"] is None for it in ITEMS["items"] if it["exam"] in ("aacs", "paibor")))
        names = " ".join(i["instrument"] for i in ITEMS["instruments_without_items"])
        for n in ("SL-TDI", "stage item bank", "PASQ basic level"):
            self.assertIn(n, names)


class OverlapRegistry(unittest.TestCase):
    def test_valid(self):
        reg = registry()
        self.assertEqual(len(reg.overlaps), len(OVERLAPS["overlaps"]))
        for o in reg.overlaps:
            self.assertIn(o["relation"], RELATIONS)
            self.assertIn(o["status"], STATUSES)
            self.assertTrue(o["basis"])
            self.assertIn(o["decision"], DECISIONS)

    def test_council_rulings_applied(self):
        reg = registry()
        rulings = {}
        for o in reg.overlaps:
            c = o["council"]
            self.assertEqual(set(c["verdicts"]), {"psychometric", "linguistic", "construct"})
            for k in ("lexical_gap", "semantic_gap", "member_ranks", "rank", "ruling", "reason"):
                self.assertIn(k, c)
            rulings[c["ruling"]] = rulings.get(c["ruling"], 0) + 1
            if c["ruling"] == "merge":
                self.assertEqual(o["decision"], "ask_once")
                self.assertTrue(o["ask_once"]["wording"])
            elif c["ruling"] == "drop-overlap":
                self.assertEqual((o["status"], o["decision"]), ("dropped", "ask_both"))
            else:
                self.assertEqual(o["decision"], "ask_both")
        self.assertEqual(rulings, {"merge": 2, "keep-both": 92, "drop-overlap": 4})
        self.assertEqual(sorted(o["council"]["rank"] for o in reg.overlaps), list(range(1, 99)))

    def test_decisions_council_rulings_applied(self):
        """docs/audit/decisions-council/resolution.md section 2: A-F."""
        reg = registry()
        dc = {o["id"]: o["decisions_council"]["ruling"] for o in reg.overlaps if "decisions_council" in o}
        kept = {"qcae7-raadsr68", "qcae8-raadsr44", "qcae19-raadsr6", "qcae24-25", "qcae21-23",
                "pasq22-29-57", "pasq30-52", "qcae3-raadsr3", "qcae17-raadsr6", "raadsr26-21",
                "pasq35-raadsr76", "qcae17-19", "qcae26-raadsr38"}
        dropped = {"raadsr62-4", "pasq52-raadsr69", "pasq62-raadsr21", "pasq33-qcae29", "paibor10-pasq47"}
        self.assertEqual(set(dc), kept | dropped)
        for gid in kept:
            o = reg.by_id[gid]
            self.assertEqual((dc[gid], o["status"], o["decision"]), ("keep-both", "proposed", "ask_both"), gid)
        for gid in dropped:
            self.assertEqual((dc[gid], reg.by_id[gid]["status"]), ("drop-overlap", "dropped"), gid)
        self.assertFalse([o["id"] for o in reg.overlaps if "open" in o["council"]])
        self.assertEqual(sum(o["status"] == "dropped" for o in reg.overlaps), 8)

    def test_pasq57_time_frame(self):
        self.assertEqual(registry().item("pasq", "57")["time_frame"], "school years / growing up")

    def test_relation_corrections(self):
        reg = registry()
        fixed = {o["id"] for o in reg.overlaps if "relation_corrected" in o["council"]}
        self.assertEqual(fixed, {"qcae17-raadsr6", "raadsr26-21", "pasq35-raadsr76", "qcae17-19",
                                 "qcae26-raadsr38"})
        self.assertTrue(all(reg.by_id[g]["relation"] == "same construct" for g in fixed))

    def test_levels(self):
        reg = registry()
        self.assertEqual(reg.level(reg.by_id["qcae7-raadsr68"]), "wording")
        self.assertEqual(reg.level(reg.by_id["paibor1-7"]), "construct")
        self.assertEqual(reg.level(reg.by_id["anima_presentation-aacs_self"]), "construct")
        self.assertEqual(reg.level(reg.by_id["qcae_cognitive-raadsr_social_relatedness"]), "scale")

    def test_not_comparable(self):
        reg = registry()
        self.assertIn("not administered", reg.not_comparable_reason(reg.by_id["paibor13-21"]))
        self.assertIsNotNone(reg.not_comparable_reason(reg.by_id["anima_presentation-aacs_self"]))
        self.assertIsNone(reg.not_comparable_reason(reg.by_id["qcae7-raadsr68"]))

    def test_ask_once_effects(self):
        reg = registry()
        e = reg.ask_once_effects(reg.by_id["qcae19-raadsr6"])[0]
        self.assertTrue(e["derivable"])
        self.assertIn("only_now", e["rule"])
        self.assertTrue(any("cut points" in s for s in e["scoring_effect"]))
        e = reg.ask_once_effects(reg.by_id["raadsr_cover_gender-anima_gender_identity"])[0]
        self.assertEqual(e["member"], "raadsr.cover.gender")
        self.assertIn("no RAADS-R score changes", e["scoring_effect"][0])
        e = reg.ask_once_effects(reg.by_id["qcae_cognitive-raadsr_social_relatedness"])[0]
        self.assertFalse(e["derivable"])
        e = reg.ask_once_effects(reg.by_id["qcae24-26"])[0]
        self.assertTrue(any("same instrument" in s for s in e["scoring_effect"]))

    def test_bad_decision_rejected(self):
        with self.assertRaises(ValueError):
            registry(decisions={"qcae7-raadsr68": "skip"})
        with self.assertRaises(ValueError):
            registry(decisions={"no-such-id": "ask_once"})


if __name__ == "__main__":
    unittest.main()
