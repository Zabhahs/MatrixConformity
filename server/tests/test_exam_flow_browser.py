"""The live test runner and phone shell in headless Chromium (tests/browser/exam_flow.js;
docs/research/daily-practice/exam-flow.md §5.2, ux-audit.md §7.2 row 24).

Starts the app on a free port with the development login and the stub drivers, runs
`node tests/browser/exam_flow.js <base_url>` and asserts on its JSON lines, one per check.
Skipped when Node or its `playwright` package is not available (nothing is installed here).
MC_SHOTS=<dir> (or 1) passes through to save screenshots.
Run from server/: python -m unittest tests.test_exam_flow_browser -v"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest

from tests import helpers as H
from examrunner.app import App, serve

SCRIPT = os.path.join(H.HERE, "browser", "exam_flow.js")
CHECKS = ("back_next", "offline", "killed_tab", "flaky", "double_tap", "auth_expiry", "branch_edit", "phone_layout",
          "landscape", "soft_keyboard", "keyboard", "reduced_motion", "finish_no_score", "shell")


def _node():
    node = shutil.which("node")
    if not node:
        return None, "node is not installed"
    try:
        r = subprocess.run([node, "-e", "require('playwright')"], capture_output=True, timeout=60, cwd=H.HERE)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "node could not run: %s" % e
    if r.returncode:
        return None, "the playwright package is not available to node"
    return node, None


NODE, WHY = _node()


@unittest.skipIf(NODE is None, WHY or "")
class ExamFlowBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())
        cls.app.quiet = True
        cls.srv = serve(cls.app, "127.0.0.1", 0)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        env = dict(os.environ, PLAYWRIGHT_TRACES="0")
        r = subprocess.run([NODE, SCRIPT, base], capture_output=True, text=True, timeout=900, cwd=H.HERE, env=env)
        cls.out, cls.err = r.stdout, r.stderr
        cls.results = {}
        for line in r.stdout.splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            cls.results[rec.get("check")] = rec

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.app.db.close()
        cls.tmp.cleanup()

    def test_checks(self):
        self.assertTrue(self.results, "no results from exam_flow.js:\n%s\n%s" % (self.out[-2000:], self.err[-2000:]))
        for name in CHECKS:
            with self.subTest(check=name):
                rec = self.results.get(name)
                self.assertIsNotNone(rec, "check %s did not report" % name)
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])


if __name__ == "__main__":
    unittest.main()
