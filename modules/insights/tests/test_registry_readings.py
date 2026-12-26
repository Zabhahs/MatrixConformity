"""The rules that read the readings which left the takes' extra blocks, and the readings SOI-R and Anima /
Animus give beside Borderline after the gather (docs/VISION.md, fifteenth, seventeenth and nineteenth
statements). Each is words only, proposed, with a continuous strength and no new threshold; combinations are
computed inside the rule from the keys it reads."""
import re
import unittest

from insights import engine, profile

from .helpers import rules

E = (1, 4, 7, 10, 13, 14, 17, 18, 21, 22, 23, 24)
I = (3, 6, 8, 9, 12, 15, 16, 20)
S = (2, 5, 11, 19)
NEW = ("BL-CORE-EMOTION", "BL-CORE-INTERPERSONAL", "BL-CORE-IDENTITY", "QCAE-PT-UNDER-AROUSAL",
       "X-DESIRE-AHEAD-CLOSENESS", "X-BEHAVIOR-AHEAD-IMPULSE", "X-POLARITY-GAP-CLOSENESS", "X-FIRST-STAGE-IDENTITY")


def features(high):
    """24 features: the group `high` at 0.8, the others at 0.2."""
    return {"borderline.features.%d" % n: (0.8 if n in high else 0.2) for n in range(1, 25)}


def run(modules):
    data = {"as_of": "2027-01-01", "modules": {}}
    for m, (obs, vals) in modules.items():
        data["modules"][m] = {"observation": dict({"observed_at": "2026-12-01T00:00:00Z"}, **obs), "values": vals}
    res = engine.run(profile.Snapshot(data), *rules())
    return {a["id"]: a for g in engine.GROUPS for a in res["groups"][g]}


class TheRules(unittest.TestCase):
    def test_new_rules_are_proposed_words_only(self):
        rs = {r["id"]: r for r in rules()[0]}
        for rid in NEW:
            r = rs[rid]
            self.assertEqual(r["status"], "proposed", rid)
            self.assertNotIn("T.", r["when"] + r["strength"], rid)  # no threshold
            self.assertIsNone(re.search(r"\d", r["says"].split("{")[0]), rid)

    def test_each_core_deficit_fires_when_it_weighs_most(self):
        for group, rid in ((E, "BL-CORE-EMOTION"), (I, "BL-CORE-INTERPERSONAL"), (S, "BL-CORE-IDENTITY")):
            f = run({"borderline": ({"value_range": [0, 1]}, features(group))})
            self.assertIn(rid, f, rid)
            others = {"BL-CORE-EMOTION", "BL-CORE-INTERPERSONAL", "BL-CORE-IDENTITY"} - {rid}
            self.assertFalse(others & set(f), rid)
            self.assertIsNone(re.search(r"\d", f[rid]["text"]))

    def test_perspective_taking_under_arousal_in_both_directions(self):
        low = run({"qcae": ({}, {"qcae.perspective_taking": 35, "qcae.perspective_taking_stability": 0.2})})
        high = run({"qcae": ({}, {"qcae.perspective_taking": 15, "qcae.perspective_taking_stability": 0.9})})
        self.assertIn("holds less well than", low["QCAE-PT-UNDER-AROUSAL"]["text"])
        self.assertIn("as well as, or better than", high["QCAE-PT-UNDER-AROUSAL"]["text"])
        self.assertGreater(low["QCAE-PT-UNDER-AROUSAL"]["strength"], 0.2)

    def test_soir_beside_borderline(self):
        soir_obs = {"aggregation": "average", "form": "9-point"}
        f = run({"soir": (soir_obs, {"soir.behavior": 2.0, "soir.desire": 6.0}),
                 "borderline": ({"value_range": [0, 1]}, features(I))})
        self.assertIn("X-DESIRE-AHEAD-CLOSENESS", f)
        dsm = {"borderline.dsm.%d" % k: (0.9 if k == 1 else 0.3) for k in range(1, 10)}
        f = run({"soir": (soir_obs, {"soir.behavior": 6.0, "soir.desire": 2.0}),
                 "borderline": ({"value_range": [0, 1]}, dsm)})
        self.assertIn("X-BEHAVIOR-AHEAD-IMPULSE", f)
        self.assertNotIn("X-BEHAVIOR-AHEAD-CRITERION-4", f)

    def test_anima_animus_beside_borderline(self):
        aa_obs = {"polarity_range": [0, 1], "polarity_feminine_high": True}
        f = run({"anima_animus": (aa_obs, {"anima_animus.polarity.gap": 0.3, "anima_animus.figure.operative": "anima",
                                           "anima_animus.anima.stage.1": 0.5, "anima_animus.anima.stage.2": 0.2,
                                           "anima_animus.anima.stage.3": 0.2, "anima_animus.anima.stage.4": 0.1}),
                 "borderline": ({"value_range": [0, 1]}, features(S))})
        self.assertIn("X-POLARITY-GAP-CLOSENESS", f)
        self.assertIn("X-FIRST-STAGE-IDENTITY", f)


if __name__ == "__main__":
    unittest.main()
