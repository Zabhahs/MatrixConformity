"""The card faces and the plain controls in headless Chromium (tests/browser/cards.js), by touch at 360 and 320 px.

The questions are real ones: one per response format of the exam definitions, in the shape Runner.present
returns, plus a question with a second part (qcae 19, which also answers raadsr 6) and one with a prefill.
Skipped when Node or its `playwright` package is not available. MC_SHOTS=<dir> saves screenshots.
Run from server/: python -m unittest tests.test_cards_browser -v"""
import json
import os
import subprocess
import tempfile
import threading
import unittest

from tests import helpers as H
from tests.test_exam_flow_browser import NODE, WHY
from examrunner.app import App, serve
from examrunner.runner import Runner
from exams.loader import exam_ids, load
from exams.sequence import administration

SCRIPT = os.path.join(H.HERE, "browser", "cards.js")
CHECKS = ("face_table", "same_value", "keyboard", "plain_formats", "early_release", "ways_of_answering", "edge_swipe",
          "reduced_motion", "contract_instruction", "chosen_contrast", "tall_card", "number_keys", "layout", "suits", "fits", "no_page_errors")


def questions():
    """([{format, question, row}], [question]): the longest question of each response format, and one of each block."""
    runner = Runner(None, profile_values=lambda account_id: {"pas.ei.primitive": "I"})
    best, blocks = {}, {}

    def keep(name, q):
        shown = runner.present("a", {k: v for k, v in q.items() if k != "fills"})
        size = len(shown["text"]) + sum(len(o.get("label") or "") for o in shown["response"]["options"] or [])
        if name not in best or size > best[name]["size"]:
            best[name] = {"format": name, "question": shown, "row": q, "size": size}

    for exam in exam_ids():
        formats = {i["id"]: i["response_format"] for i in load(exam)["items"]}
        for q in administration([exam])["sequence"]:
            if q["asked"] and q["respondent"] == "subject":
                blocks.setdefault((exam, q["block"]), runner.present("a", {k: v for k, v in q.items() if k != "fills"}))
                keep("prefill" if q.get("prefill") and q["item"] == "primd1" else formats[q["item"]], q)
    for q in administration(["qcae", "raadsr"], {"qcae19-raadsr6": "ask_once"})["sequence"]:
        if (q.get("merged") or {}).get("part_b"):
            best["part_b"] = {"format": "qcae4", "question": runner.present("a", q), "row": q, "size": 0}
    return list(best.values()), list(blocks.values())


@unittest.skipIf(NODE is None, WHY or "")
class CardsBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())
        cls.app.quiet = True
        cls.srv = serve(cls.app, "127.0.0.1", 0)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.questions, blocks = questions()
        path = os.path.join(cls.tmp.name, "questions.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"formats": [{"format": x["format"], "question": x["question"]} for x in cls.questions], "blocks": blocks}, f)
        r = subprocess.run([NODE, SCRIPT, "http://127.0.0.1:%d" % cls.srv.server_address[1], path],
                           capture_output=True, text=True, timeout=900, cwd=H.HERE)
        cls.out, cls.err = r.stdout, r.stderr
        cls.results = {rec["check"]: rec for rec in map(json.loads, r.stdout.splitlines())}

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.app.db.close()
        cls.tmp.cleanup()

    def test_checks(self):
        for name in CHECKS:
            with self.subTest(check=name):
                rec = self.results.get(name)
                self.assertIsNotNone(rec, "check %s did not report:\n%s" % (name, self.err[-2000:]))
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])

    def test_only_typed_and_routing_formats_are_plain(self):
        faces = self.results["face_table"]["detail"]
        self.assertEqual({f for f, face in faces.items() if face == "plain"},
                         {"sex", "gender_identity", "orientation", "presentation7", "test_form", "weighted_score", "text", "date",
                          "number", "unspecified", "unspecified_choice", "education_class", "speech_onset", "pole_RF", "pole_AU"})

    def test_the_server_takes_what_the_cards_save(self):
        rows = {x["format"]: x["row"] for x in self.questions}
        saved = self.results["same_value"]["detail"]
        self.assertTrue(any(s.get("before_16") for s in saved))
        for s in saved:
            self.assertEqual(self.app.runner.check_answer(rows[s["format"]], s["answer"]), s["answer"])
            self.assertIn(s.get("before_16"), (None, "Yes", "No"))


if __name__ == "__main__":
    unittest.main()
