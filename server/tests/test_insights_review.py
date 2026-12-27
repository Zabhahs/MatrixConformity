"""Insights review on a profile built end to end (docs/modules/insights.md 11.4): every exam through
the runner and the scorers into the profile store, birth data through the Jyotish stub, the export
read through the Yesod gather. Checks which rules are still blocked, that the in-app battery carries
the values the review found, and that a marked self-harm item is raised in the analysis.
Run from server/: python -m unittest discover -s tests -t . -v"""
import unittest

from tests import helpers as H
from tests import test_pipeline
from tests.test_pipeline import ALL
from examrunner import outputs

STILL_BLOCKED = {"JOURNAL-CONTENT", "INTAKE-CONTENT", "PAS-INDIRECT"}
SOIR_NORM = "SOIR-NORM-POSITION"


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
        H.once(self, "review", lambda: self.run_session(ALL, high))
        st, ex = self.call("GET", "/api/me/export")
        ex_first = ex
        snap = ex["profile"]
        res = outputs.insights_full(outputs.gathered(snap))
        self.assertEqual({x["id"] for x in res["blocked"] if x["kind"] == "until_defined"}, STILL_BLOCKED)
        # "About you" was not answered (the session's own routing answers are not written back to
        # subject.*): the SOI-R norm position reads the pooled row of both sexes, with no cut-off, so
        # nothing is blocked at run time
        self.assertEqual({x["id"] for x in res["blocked"] if x["kind"] == "runtime"}, set())
        self.assertNotIn("subject.gender_identity", snap["modules"]["subject"]["values"])
        fired = {a["id"]: a for g in res["groups"].values() for a in g}
        self.assertIn("men and women together", fired[SOIR_NORM]["text"])
        sv = ex["readings"]  # the norm position is worked out from the answers the take points to (T8)
        self.assertEqual((sv["soir.norm.sex"]["value"], sv["soir.norm.group"]["value"]), ("pooled", "36-40"))
        # the self-harm flag is raised in the analysis, in words, with nothing added
        sh = fired["BL-SELF-HARM-MARKED"]
        self.assertIn("ending your life", sh["text"])
        for word in ("988", "Samaritans", "helpline", "hotline", "crisis"):
            self.assertNotIn(word, sh["text"] + " ".join(sh["actions"]))
        # a Wechsler take in the session is the current PAS take, so the Digit Symbol reaches the rules
        # (a new take stores no Digit Symbol since group 5: it is worked out when the take is opened)
        self.assertNotIn("pas.digit_symbol", snap["modules"]["pas"]["values"])
        self.assertEqual((ex["readings"]["pas.digit_symbol"]["worked_out"], ex["readings"]["pas.digit_symbol"]["home"]),
                         (True, "pas"))
        # thresholds set in the review (proposed) now evaluate on the scorers' ranges
        for rid in ("BL-COORDINATE-HIGH", "BL-DSM-1-HIGH", "BL-FEATURE-4"):
            self.assertIn(rid, fired)
        # the related states come from screeners this session did not give; the autistic overlap that filled
        # them is raadsr.autistic_overlap since docs/VISION.md, seventeenth statement
        self.assertNotIn("BL-STATE-TOP", fired)
        self.assertIn("raadsr.autistic_overlap", ex_first["readings"])  # worked out when the vessel is opened (group 3)
        # with an identity recorded before a SOI-R take, its row is that sex's (born 1990, aged 36 at the take:
        # 36-40); the norm position is the take's (extra.norm), so it moves forward with the next take
        self.call("PUT", "/api/me/demographics", {"sex_at_birth": "male", "gender_identity": "man"})
        self.run_session(["soir"], high)
        st, ex = self.call("GET", "/api/me/export")
        res = outputs.insights_full(outputs.gathered(ex["profile"]))
        fired_norm = {a["id"]: a for g in res["groups"].values() for a in g}
        self.assertIn("people of your sex and age group", fired_norm[SOIR_NORM]["text"])
        self.assertRegex(fired_norm[SOIR_NORM]["text"], r"(Behavior|Attitude|Desire) sits furthest from the group, (above|below)")
        # the Jyotish positions are profile values, for the visualizer's metals and sky; the mean Ketu is worked out
        # from the mean Rahu when the vessel is opened (Build plan group 2), so the gather has it, the take does not
        jv = snap["modules"]["jyotish"]["values"]
        for p in ("Mars", "Jupiter", "Saturn", "RahuMean"):
            self.assertIn("jyotish.positions." + p, jv)
        self.assertNotIn("jyotish.positions.KetuMean", jv)
        self.assertIn("jyotish.positions.KetuMean", outputs.gathered(snap).keys)
        for k in ("subject.birth.lon", "subject.birth.lat", "subject.birth.tz"):
            self.assertIn(k, snap["modules"]["subject"]["values"])


if __name__ == "__main__":
    unittest.main()
