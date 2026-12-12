"""Insights review on a profile built end to end (docs/modules/insights.md 11.4): every exam through
the runner and the scorers into the profile store, birth data through the Jyotish stub, the export
read through the Yesod gather. Checks which rules are still blocked, that the in-app battery carries
the values the review found, and that a marked self-harm item is raised in the analysis.
Run from server/: python -m unittest discover -s tests -t . -v"""
import unittest

from tests import test_pipeline
from tests.test_pipeline import ALL
from examrunner import outputs

STILL_BLOCKED = {"JOURNAL-CONTENT", "INTAKE-CONTENT", "PAS-INDIRECT"}
SOIR_NORM = ("SOIR-BEHAVIOR-NORM", "SOIR-ATTITUDE-NORM", "SOIR-DESIRE-NORM", "SOIR-GLOBAL-NORM")


def high(q, n):
    """The top option of every item (the self-harm items included); numbers as the default picker."""
    from tests.test_e2e import pick
    opts = q["response"].get("options")
    return opts[-1]["value"] if opts else pick(q, n)


class Review(unittest.TestCase):
    setUp = test_pipeline.Battery.setUp
    call = test_pipeline.Battery.call
    run_session = test_pipeline.Battery.run_session

    def test_review(self):
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15,
                                                   "place": {"query": "Seattle"}})
        self.assertEqual(st, 200, b)
        self.run_session(ALL, high)
        st, ex = self.call("GET", "/api/me/export")
        snap = ex["profile"]
        res = outputs.insights_full(outputs.gathered(snap))
        self.assertEqual({x["id"] for x in res["blocked"] if x["kind"] == "until_defined"}, STILL_BLOCKED)
        # the top answer of the Anima / Animus sex questions is "unknown": the SOI-R norm tables give
        # male and female only, so the four norm rules are blocked at run time for this subject
        self.assertEqual({x["id"] for x in res["blocked"] if x["kind"] == "runtime"}, set(SOIR_NORM))
        fired = {a["id"]: a for g in res["groups"].values() for a in g}
        # the self-harm flag is raised in the analysis, in words, with nothing added
        sh = fired["BL-SELF-HARM-MARKED"]
        self.assertIn("ending your life", sh["text"])
        for word in ("988", "Samaritans", "helpline", "hotline", "crisis"):
            self.assertNotIn(word, sh["text"] + " ".join(sh["actions"]))
        # a Wechsler take in the session is the current PAS take, so the Digit Symbol reaches the rules
        self.assertIn("pas.digit_symbol", snap["modules"]["pas"]["values"])
        # thresholds set in the review (proposed) now evaluate on the scorers' ranges
        for rid in ("BL-COORDINATE-HIGH", "BL-DSM-1-HIGH", "BL-FEATURE-4", "BL-STATE-TOP"):
            self.assertIn(rid, fired)
        # the SOI-R norms (modules/soir/norms.json): with a sex recorded, the top answers lie above
        # the norm for the subject's sex and age group (born 1990, aged 36 at the take: 36-40)
        snap["modules"]["anima_animus"]["values"]["anima_animus.input.sex_now"] = "male"
        res = outputs.insights_full(outputs.gathered(snap))
        fired_norm = {a["id"] for g in res["groups"].values() for a in g}
        for rid in ("SOIR-BEHAVIOR-NORM", "SOIR-DESIRE-NORM", "SOIR-GLOBAL-NORM"):
            self.assertIn(rid, fired_norm)
        # Attitude is 6.33 (item 6 reversed), below the men's 36-40 mean of 6.49: evaluated, not fired
        self.assertNotIn("SOIR-ATTITUDE-NORM", fired_norm)
        self.assertNotIn("SOIR-ATTITUDE-NORM", {x["id"] for x in res["blocked"]})
        # the Jyotish positions are profile values, for the visualizer's metals and sky
        jv = snap["modules"]["jyotish"]["values"]
        for p in ("Mars", "Jupiter", "Saturn", "RahuMean", "KetuMean"):
            self.assertIn("jyotish.positions." + p, jv)
        for k in ("subject.birth.lon", "subject.birth.lat", "subject.birth.tz"):
            self.assertIn(k, snap["modules"]["subject"]["values"])


if __name__ == "__main__":
    unittest.main()
