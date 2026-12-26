"""GET /api/me/tree[/{station}]: the Tree of Life in words. Run from server/: python -m unittest tests.test_tree -v"""
import json
import os
import re
import threading
import unittest

from tests import helpers as H
from tests.test_e2e import Client
from examrunner.app import App, serve
from examrunner.runner import PCT_RE, _pct_words
from structure.spheres import table
from writeup.engine import INSIGHTS_SECTION, load_templates

SAMPLE = os.path.join(H.REPO, "modules", "visualizer", "samples", "sample_full.json")
BIRTH = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}
STATES = {"dark", "kindled", "revealed", "whole", "deepened"}
SCORES = {"strength", "rank", "fidelity", "inputs", "routes", "basis", "value", "magnitude", "score"}


def keys_of(x):
    if isinstance(x, dict):
        return set(x) | {k for v in x.values() for k in keys_of(v)}
    return {k for v in x for k in keys_of(v)} if isinstance(x, list) else set()


def numbers_in(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return [x]
    values = x.values() if isinstance(x, dict) else x if isinstance(x, list) else []
    return [n for v in values for n in numbers_in(v)]


class Tree(unittest.TestCase):
    def setUp(self):
        self.app = App(H.config(H.tempdir(self), jyotish=True), http=H.FakeHTTP())
        self.app.quiet = True
        self.srv = serve(self.app, "127.0.0.1", 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self._stop)
        self.c = Client("http://127.0.0.1:%d" % self.srv.server_address[1])
        st, out = self.c("POST", "/api/auth/dev", {"subject": "tree-%s" % id(self)})
        self.assertEqual(st, 200, out)
        self.c.token = out["token"]
        self.subject = out["account"]["subject_id"]

    def _stop(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.app.db.close()

    def get(self, path, status=200):
        st, out = self.c("GET", path)
        self.assertEqual(st, status, out)
        return out

    def states(self):
        return {s["id"]: s["state"] for s in self.get("/api/me/tree")["stations"]}

    def test_empty_profile_is_dark_and_daat_hidden(self):
        tree = self.get("/api/me/tree")
        self.assertEqual(set(self.states().values()), {"dark"})
        self.assertEqual(len(tree["stations"]), 10)
        self.assertEqual(len(tree["paths"]), 22)
        self.get("/api/me/tree/daat", 404)
        self.get("/api/me/tree/nowhere", 404)
        yesod = self.get("/api/me/tree/yesod")
        self.assertEqual((yesod["insights"], yesod["writeup"], yesod["cards"], yesod["group_insights"]), ([], [], [], []))
        self.assertEqual({r["how"] for r in yesod["reveal_more"]}, {"take"})

    def test_birth_data_lights_its_stations(self):
        st, out = self.c("PUT", "/api/me/birth", BIRTH)
        self.assertEqual(st, 200, out)
        states = self.states()
        self.assertEqual(states["keter"], "whole")
        self.assertNotEqual(states["chokhmah"], "dark")
        self.assertEqual(states["chesed"], "dark")
        self.assertEqual(states["malkhut"], "kindled")
        self.assertNotIn("daat", states)
        self.assertTrue(self.get("/api/me/tree/chokhmah")["writeup"])
        self.assertIn("NEXT-EXAM", [i["id"] for i in self.get("/api/me/tree/malkhut")["insights"]])

    def test_full_profile(self):
        with open(SAMPLE, encoding="utf-8") as f:
            doc = json.load(f)
        # the sample's divergences carry no prompt; a session's do (consistency/check.py)
        doc["modules"]["consistency"]["values"]["consistency.divergences"][0]["prompt"] = {
            "text": "Empathy: your answers place you at 80% of that scale's range.", "ready": True, "input": "short_text"}
        with self.app.store.open() as s:
            s.ingest(doc, subject_id=self.subject)
        tree = self.get("/api/me/tree")
        stations = {s["id"]: s for s in tree["stations"]}
        self.assertEqual(len(stations), 11)  # the sample compares QCAE with RAADS-R, so Da'at is shown
        self.assertTrue({s["state"] for s in stations.values()} <= STATES)
        self.assertEqual(stations["chesed"]["state"], "deepened")
        self.assertEqual(stations["hod"]["state"], "revealed")  # no chat intake
        self.assertEqual(numbers_in(tree["stations"]), [])
        insights = []
        for sid, s in stations.items():
            one = self.get("/api/me/tree/" + sid)
            self.assertFalse(keys_of(one) & SCORES, sid)
            self.assertEqual(numbers_in(one), [], sid)
            self.assertEqual(one["state"], s["state"])
            modules = {m["module"] for m in one["modules"]} | ({"insights"} if sid == "malkhut" else set())
            for i in one["insights"]:
                self.assertTrue(set(i["modules"]) & modules, (sid, i["id"]))
            insights += one["insights"]
        self.assertTrue(insights)
        self.assertEqual([x["id"] for x in self.get("/api/me/tree/chesed")["writeup"]], ["qcae"])
        self.assertEqual([x["id"] for x in self.get("/api/me/tree/yesod")["writeup"]], ["anima"])
        prompts = self.get("/api/me/tree/daat")["prompts"]
        self.assertTrue(prompts)
        self.assertNotIn("%", json.dumps(prompts))
        # the same states in the scene
        scene = self.get("/api/me/scene")["tree"]
        self.assertEqual({s["id"]: s["state"] for s in scene["spheres"]}, self.states())
        self.assertEqual(scene["figure"], {"name": "anima", "familiar": True, "form": True, "opens": "yesod"})

    def test_every_writeup_section_in_the_table_exists(self):
        real = {s["section"] for s in load_templates()[0]} | {INSIGHTS_SECTION["id"]}
        named = {i for ids in table()["writeup_sections"].values() for i in ids}
        self.assertEqual(named - real, set())

    def test_a_scale_prompt_loses_its_percentage(self):
        text = "1. Empathy: your answers place you at 80% of that scale's range."
        self.assertEqual(PCT_RE.sub(_pct_words, text),
                         "1. Empathy: your answers place you toward the high end of that scale's range.")


if __name__ == "__main__":
    unittest.main()
