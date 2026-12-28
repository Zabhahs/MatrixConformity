"""The soul's rise and the Tree of Life sheet in headless Chromium (tests/browser/tree_flow.js).

Starts the app on a free port with the development login, stores the sample profile for one subject, runs
`node tests/browser/tree_flow.js <base_url> <login.json>` and asserts on its JSON lines, one per check.
Skipped when Node or its `playwright` package is not available (nothing is installed here).
MC_SHOTS=<dir> passes through to save screenshots.
Run from server/: python -m unittest tests.test_tree_browser -v"""
import json
import os
import subprocess
import tempfile
import threading
import unittest

from tests import helpers as H
from tests.test_e2e import Client
from tests.test_exam_flow_browser import NODE, WHY
from tests.test_tree import SAMPLE
from examrunner.app import App, serve

SCRIPT = os.path.join(H.HERE, "browser", "tree_flow.js")
CHECKS = ("rise_and_sphere", "figure_opens_yesod", "path_names_both", "tap_beside_returns", "keyboard", "no_scores", "phone", "flat_view", "reduced_motion")


@unittest.skipIf(NODE is None, WHY or "")
class TreeBrowser(unittest.TestCase):
    def test_checks(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app = App(H.config(tmp.name), http=H.FakeHTTP())
        app.quiet = True
        self.addCleanup(app.db.close)
        srv = serve(app, "127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        base = "http://127.0.0.1:%d" % srv.server_address[1]
        st, login = Client(base)("POST", "/api/auth/dev", {"subject": "tree-browser"})
        self.assertEqual(st, 200, login)
        with open(SAMPLE, encoding="utf-8") as f, app.store.open() as s:
            s.ingest(json.load(f), subject_id=login["account"]["subject_id"])
        path = os.path.join(tmp.name, "login.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(login, f)
        r = subprocess.run([NODE, SCRIPT, base, path], capture_output=True, text=True, timeout=900, cwd=H.HERE)
        results = {}
        for line in r.stdout.splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            results[rec["check"]] = rec
        self.assertTrue(results, "no results from tree_flow.js:\n%s\n%s" % (r.stdout[-2000:], r.stderr[-2000:]))
        for name in CHECKS:
            with self.subTest(check=name):
                rec = results.get(name)
                self.assertIsNotNone(rec, "check %s did not report" % name)
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])


if __name__ == "__main__":
    unittest.main()
