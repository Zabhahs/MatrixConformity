"""pasqbs and pasqc through the runner, the PAS scorer and the profile store into the export
(docs/modules/pas-scorer.md, PASQ supplements). Run from server/: python -m unittest discover -s tests -t . -v"""
import time
import unittest

from tests.test_e2e import pick
from tests import test_pipeline

DIMS = ("ei", "rf", "au")
# pasqc: E-I strongly modified, R-F unmodified, A-U strongly unmodified, contact breaks under stress
PASQC = dict(zip(["pasqc.%d" % i for i in range(1, 16)], [5, 5, 4, 1, 2, 2, 2, 4, 1, 1, 1, 5, 5, 5, 1]))
# pasqbs: awareness low, defended tension high on every dimension -> repressed where compensated
PASQBS = dict(zip(["pasqbs.%d" % i for i in range(1, 13)], [1, 2, 5, 4] * 3))


def answers(q, n):
    if q["exam"] == "borderline_pas" and q["item"] in PASQC:
        return PASQC[q["item"]]
    if q["exam"] == "borderline_pas" and q["item"] in PASQBS:
        return PASQBS[q["item"]]
    return pick(q, n)


class PasSupplement(unittest.TestCase):
    setUp, call, run_session = (test_pipeline.Battery.setUp, test_pipeline.Battery.call,
                                  test_pipeline.Battery.run_session)

    def pas(self):
        from uprofile.export import validate
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(st, 200, ex)
        self.assertEqual(validate(ex["profile"]), [])
        # a new take stores no reading (group 5b): the profile as shown is the stored values and the export's readings block
        block = ex["profile"]["modules"]["pas"]
        # (the polar shares of group 7 are PAS's too, and are not PAS's scoring: these tests follow the scorer's keys)
        return dict(block, values=dict(block["values"], **{k: r["value"] for k, r in ex["readings"].items()
                                                              if r["home"] == "pas" and ".polar_share." not in k}))

    def test_after_pasq_the_supplements_add_keys_and_keep_the_take(self):
        self.run_session(["pasq", "pasqb"])
        before = self.pas()
        poles = {d: before["values"].get("pas.%s.primitive" % d) for d in DIMS}
        lettered = [d for d in DIMS if poles[d] and poles[d][0] not in "XYZ"]
        self.assertTrue(lettered, poles)
        sid, seen, fin = self.run_session(["borderline_pas"], answers)
        self.assertEqual(fin["not_scored"], {})
        self.assertIn("pas", fin["scored_modules"])
        shown = {q["item"]: q["text"] for q in seen if q["item"].startswith("pasqbs.")}
        self.assertTrue(shown and not any("{" in t for t in shown.values()), shown)
        p = self.pas()
        v = p["values"]
        # the PASQ take is still the current one; the supplement keys are key observations
        self.assertEqual(p["observation"]["observation_id"], before["observation"]["observation_id"])
        for d in DIMS:
            self.assertEqual(v.get("pas.%s.primitive" % d), poles[d])
        self.assertEqual(v["pas.ei.modification"], "c+")
        self.assertEqual(v["pas.rf.modification"], "u")
        self.assertEqual(v["pas.au.modification"], "u+")
        self.assertEqual(v["pas.contact_stability"], 0.0)
        for d in lettered:
            comp = v.get("pas.%s.compensation" % d)
            if comp is None:
                continue
            want = "none" if comp in ("u", "u+") else "repressed"
            self.assertEqual(v["pas.%s.compensation_state" % d], want, (d, comp))
        self.assertTrue(any("pas.%s.compensation_state" % d in v for d in lettered), v)
        # the formula carries the Contact level when only the PASQ is in the profile
        self.assertIn("c+", v["pas.formula"])
        self.assertTrue(v["pas.formula"].startswith("("), v["pas.formula"])
        km = p["key_meta"]
        for k in ("pas.ei.modification", "pas.contact_stability", "pas.formula"):
            self.assertEqual(km[k]["derived_from"], "PASQ", k)
            self.assertLess(km[k]["confidence"], 0.8)
        self.assertEqual(km["pas.ei.modification"]["block"], "pasqc")
        # the PAS readings Borderline's coordinate reads are PAS's own keys, from the new values in the same
        # session; nothing of them is copied into borderline.* (docs/VISION.md, sixteenth statement)
        st, ex = self.call("GET", "/api/me/export")
        self.assertEqual(ex["profile"]["modules"]["pas"]["values"]["pas.contact_instability"], 1.0)  # 1 - stability 0
        bv = ex["profile"]["modules"]["borderline"]["values"]
        self.assertEqual(bv["borderline.feeds.pas.contact.state"], "on")
        self.assertFalse([k for k in bv if k.endswith(".value")])
        # the write-up and insights read the gathered keys without showing a score
        st, wu = self.call("GET", "/api/me/writeup", query={"format": "md"})
        self.assertEqual(st, 200)
        self.assertIn("tends to give way", wu["_text"])
        if any(v.get("pas.%s.compensation_state" % d) == "repressed" for d in DIMS):
            self.assertIn("held as a repressed compensation", wu["_text"])
        st, ins = self.call("GET", "/api/me/insights")
        self.assertEqual(st, 200, ins)

    def test_pasqc_alone_in_the_first_session(self):
        sid, seen, fin = self.run_session(["borderline_pas"], answers)
        self.assertEqual(fin["not_scored"], {})
        self.assertFalse(any(q["item"].startswith("pasqbs.") for q in seen))  # no primitive pole yet
        v = self.pas()["values"]
        self.assertEqual(v["pas.ei.modification"], "c+")
        self.assertEqual(v["pas.contact_stability"], 0.0)
        self.assertNotIn("pas.ei.compensation_state", v)

    def test_wechsler_keeps_its_modification(self):
        self.run_session(["pas_wechsler"])
        time.sleep(1.1)  # the sessions finish in distinct seconds, as they do for a person (the clock drops microseconds)
        before = self.pas()["values"]
        sid, seen, fin = self.run_session(["borderline_pas"], answers)
        self.assertEqual(fin["not_scored"], {})
        v = self.pas()["values"]
        for d in DIMS:
            self.assertEqual(v["pas.%s.modification" % d], before["pas.%s.modification" % d])
        self.assertEqual(v["pas.formula"], before["pas.formula"])
        self.assertEqual(v["pas.contact_stability"], 0.0)
        self.assertTrue(any("pas.%s.compensation_state" % d in v for d in DIMS), v)


if __name__ == "__main__":
    unittest.main()
