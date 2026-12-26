"""POOL, the Yesod gather's step (resolutions T1 and T5 of docs/OPEN-ITEMS.md; modules/descent/pool.py): the positions equal
modules/polar score.py on the same answers, a share a closed gate withheld is named, and nothing is stored."""
import unittest

from descent import descend, passage, pool
from polar import home, score as S
from raadsr import key as raadsr_key

AS_OF = "2026-12-10"


def take(oid, day, answers):
    return {"observation": {"observation_id": oid, "observed_at": "2026-06-%02dT10:00:00Z" % day, "readings_version": "1"},
            "values": {}, "answers": answers}


def line_rows(module, line):
    """The instrument and question codes `module` owns on `line` (read from the item list)."""
    r = next(r for r in home.keys(module) if r["line"] == line and r["kind"] == "share")
    inst = next(iter(r["instruments"]))
    return inst, r["instruments"][inst]


class Pool(unittest.TestCase):
    def snapshot(self):
        """A person with a QCAE take and a RAADS-R take, each answering every question it owns on READ and FEEL."""
        qcae = {str(i): 1 + i % 4 for i in range(1, 32)}
        raads = {str(i): raadsr_key.OPTIONS[i % 4] for i in range(1, 81)}
        return {"as_of": AS_OF, "modules": {"qcae": take("q-1", 1, {"QCAE": qcae}), "raadsr": take("r-1", 2, {"RAADS-R": raads})}}

    def rows(self, snap):
        m = home.load()
        out = []
        for mod, b in snap["modules"].items():
            for inst, rr in passage.take_answers(mod, b, snap).items():
                for code, v in rr.items():
                    k = m.to_polar.get((inst, str(code)))
                    if k:
                        out.append({"exam": k[0], "item": k[1], "answer": v, "answered_at": b["observation"]["observed_at"]})
        return out

    def test_a_pooled_position_equals_score_py_on_the_same_answers(self):
        snap = self.snapshot()
        got = pool.of_modules(passage.open_snapshot(snap, AS_OF)["modules"])
        want = S.score(self.rows(snap), home.load().data, behind=False)["lines"]
        self.assertEqual(len(got), len({r["line"] for r in home.keys() if r["kind"] == "share" and r["home"] in ("qcae", "raadsr")}))
        for k, rec in got.items():
            line = k.split(".", 1)[1].upper()
            self.assertEqual((rec["position"], rec["answered"]), (want[line]["position"], want[line]["answered"]), k)
            # no gate is closed (a sphere not taken only shows its items): the whole record is score.py's (X30)
            self.assertEqual({f: rec[f] for f in home.LINE_FIELDS if f in rec}, {f: want[line][f] for f in home.LINE_FIELDS if f in want[line]}, k)

    def test_an_ask_once_answer_is_counted_where_it_was_given(self):
        """QCAE 25 filled from QCAE 24 (the pair qcae24-25 asks once): the pointer is another record's answer, so the share and the
        position count item 24 only, as score.py counts a row filled `via` another item."""
        first = take("q-1", 1, {"QCAE": {str(i): 1 + i % 4 for i in range(1, 32)}})
        pointed = {str(i): 1 + i % 4 for i in range(1, 32) if i != 25}
        pointed["25"] = {passage.POINTER: {"observation_id": "q-1", "instrument": "QCAE", "item": "24", "via": "qcae24-25"}}
        second = take("q-2", 2, {"QCAE": pointed})
        snap = {"as_of": AS_OF, "modules": {"qcae": second, "qcae_first": first}}
        snap["modules"]["qcae_first"]["observation"]["observation_id"] = "q-1"
        got = pool.of_modules(passage.open_snapshot(snap, AS_OF)["modules"])["polar.feel"]
        m = home.load()
        rows = [{"exam": "qcae", "item": str(i), "answer": 1 + i % 4, "answered_at": "2026-06-02"} for i in range(1, 32)]
        rows[24]["via"] = "qcae24-25"
        want = S.score(rows, m.data, behind=False)["lines"]["FEEL"]
        self.assertEqual((got["position"], got["answered"]), (want["position"], want["answered"]))
        self.assertEqual(got["pooled_from"], ["qcae.polar_share.FEEL"])

    def test_a_closed_gate_leaves_a_sphere_out_and_the_record_names_it(self):
        snap = self.snapshot()
        both = descend(snap, daat={})
        gated = descend(snap, daat={"clarity.gate.raadsr": False})
        a, b = both.get("polar.read"), gated.get("polar.read")
        self.assertEqual((a["pooled_from"], b["pooled_from"]), (["qcae.polar_share.READ", "raadsr.polar_share.READ"], ["qcae.polar_share.READ"]))
        self.assertIn("raadsr", b["missing_sphere"])  # its gate is closed
        self.assertIn("pas", b["missing_sphere"])     # it has no vessel
        self.assertNotIn("raadsr", a["missing_sphere"])
        self.assertLess(b["answered"], a["answered"])
        # the withheld sphere's items still count as shown, its answers do not (X30)
        self.assertEqual(b["shown"], a["shown"])
        self.assertEqual(b["placed"], b["answered"] >= max(-(-b["shown"] // 2), 3))
        for k in both.keys:
            if k.startswith("polar."):
                g = both.keys[k]
                self.assertEqual((g.station, g.route, g.namespace), ("yesod", (10,), "polar"), k)

    def test_nothing_that_arrived_means_no_record(self):
        self.assertEqual(pool.pool({}), {})


if __name__ == "__main__":
    unittest.main()
