"""The hand of cards in headless Chromium (tests/browser/hand.js): touch, keyboard and plain-list runs at 360 px.

The seven questions are real ones of mixed formats, in the shape Runner.present returns with the fields of
docs/design/daily-loop-api.md section 4.2; the script answers the hand's routes itself.
Skipped when Node or its `playwright` package is not available. MC_SHOTS=<dir> saves screenshots.
Run from server/: python -m unittest tests.test_hand_browser -v"""
import json
import os
import subprocess
import tempfile
import threading
import unittest

from tests import helpers as H
from tests.test_cards_browser import questions
from tests.test_exam_flow_browser import NODE, WHY
from examrunner.app import App, serve

SCRIPT = os.path.join(H.HERE, "browser", "hand.js")
CHECKS = ("touch", "keyboard", "plain_list", "same_values", "back", "set_aside_and_skip", "offline", "sign_in_ends", "refused", "end_of_hand",
          "paths", "fits", "no_page_errors")
FORMATS = ("pasq_ab", "qcae4", "agree5", "raadsr4", "polarity7", "freq9")


def cards():
    """An instruction card and seven questions, one per format, the last with a second part."""
    qs, _ = questions()
    dealt = [next(x["question"] for x in qs if x["format"] == f and not x["question"].get("part_b")) for f in FORMATS]
    dealt.append(next(x["question"] for x in qs if x["question"].get("part_b")))
    first = dict({k: dealt[0][k] for k in ("exam", "exam_title", "block", "block_title", "instructions")}, kind="instruction")
    return [first] + [dict(q, kind="question", group="g%d" % n, position=n, saved=None) for n, q in enumerate(dealt, 1)]


@unittest.skipIf(NODE is None, WHY or "")
class HandBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())
        cls.app.quiet = True
        cls.srv = serve(cls.app, "127.0.0.1", 0)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        path = os.path.join(cls.tmp.name, "cards.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cards(), f)
        r = subprocess.run([NODE, SCRIPT, "http://127.0.0.1:%d" % cls.srv.server_address[1], path],
                           capture_output=True, text=True, timeout=600, cwd=H.HERE)
        cls.err = r.stderr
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


if __name__ == "__main__":
    unittest.main()
