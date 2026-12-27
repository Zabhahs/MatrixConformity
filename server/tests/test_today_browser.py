"""Today and the daily sky on a 360 px phone in headless Chromium (tests/browser/today.js).

Starts the app on a free port with the development login and the stub drivers, the clock pinned to the day
they recorded (tests/test_daily.py), and asserts on the script's JSON lines, one per check.
Skipped when Node or its `playwright` package is not available. MC_SHOTS=<dir> saves screenshots.
Run from server/: python -m unittest tests.test_today_browser -v"""
import json
import os
import subprocess
import tempfile
import threading
import unittest

from examrunner.app import App, serve
from tests import helpers as H
from tests.test_daily import NOW
from tests.test_exam_flow_browser import NODE, WHY

SCRIPT = os.path.join(H.HERE, "browser", "today.js")
CHECKS = ("landing", "today_call", "babylonian", "jyotish", "back", "no_page_errors", "no_birth_data",
          "unknown_zone")


@unittest.skipIf(NODE is None, WHY or "")
class TodayBrowser(unittest.TestCase):
    def test_checks(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app = App(H.config(tmp.name), http=H.FakeHTTP())
        app.quiet = True
        app.clock = lambda: NOW
        app.tz.zone = lambda place: "UTC"  # the static lookup names no zone for bare coordinates
        srv = serve(app, "127.0.0.1", 0)
        self.addCleanup(app.db.close)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        r = subprocess.run([NODE, SCRIPT, "http://127.0.0.1:%d" % srv.server_address[1]], capture_output=True,
                           text=True, timeout=300, cwd=H.HERE, env=dict(os.environ, PLAYWRIGHT_TRACES="0"))
        results = {}
        for line in r.stdout.splitlines():
            rec = json.loads(line)
            results[rec["check"]] = rec
        for name in CHECKS + tuple(set(results) - set(CHECKS)):
            with self.subTest(check=name):
                rec = results.get(name)
                self.assertIsNotNone(rec, "check %s did not report:\n%s" % (name, r.stderr[-1500:]))
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])


if __name__ == "__main__":
    unittest.main()
