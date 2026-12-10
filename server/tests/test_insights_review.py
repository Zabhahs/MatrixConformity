"""Insights review on a profile built end to end (docs/modules/insights.md 11.4): every exam through
the runner and the scorers into the profile store, birth data through the Jyotish stub, the export
read through the Yesod gather. Checks which rules are still blocked, that the in-app battery carries
the values the review found, and that a marked self-harm item is raised in the analysis.
Run from server/: python -m unittest discover -s tests -t . -v"""
import unittest

from tests import test_pipeline
from tests.test_pipeline import ALL
from examrunner import outputs

STILL_BLOCKED = {"SOIR-BEHAVIOR-NORM", "SOIR-ATTITUDE-NORM", "SOIR-DESIRE-NORM", "SOIR-GLOBAL-NORM",
                 "JOURNAL-CONTENT", "INTAKE-CONTENT", "PAS-INDIRECT"}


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
        self.assertEqual({x["id"] for x in res["blocked"]}, STILL_BLOCKED)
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
        # the Jyotish positions are profile values, for the visualizer's metals and sky
        jv = snap["modules"]["jyotish"]["values"]
        for p in ("Mars", "Jupiter", "Saturn", "RahuMean", "KetuMean"):
            self.assertIn("jyotish.positions." + p, jv)
        for k in ("subject.birth.lon", "subject.birth.lat", "subject.birth.tz"):
            self.assertIn(k, snap["modules"]["subject"]["values"])


if __name__ == "__main__":
    unittest.main()
