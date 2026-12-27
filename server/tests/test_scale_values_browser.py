"""Numbered scales on the live page show and key the stored value (tests/browser/scale_values.js).
Skipped when Node or its `playwright` package is not available.
Run from server/: python -m unittest tests.test_scale_values_browser -v"""
import json
import os
import subprocess
import tempfile
import threading
import unittest

from tests import helpers as H
from tests.test_exam_flow_browser import NODE, WHY
from examrunner.app import App, serve


@unittest.skipIf(NODE is None, WHY or "")
class ScaleValuesBrowser(unittest.TestCase):
    def test_scale_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = App(H.config(tmp), http=H.FakeHTTP())
            app.quiet = True
            srv = serve(app, "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                r = subprocess.run([NODE, os.path.join(H.HERE, "browser", "scale_values.js"), "http://127.0.0.1:%d" % srv.server_address[1]],
                                   capture_output=True, text=True, timeout=120, cwd=H.HERE)
            finally:
                srv.shutdown()
                srv.server_close()
                app.db.close()
        self.assertTrue(r.stdout.strip(), r.stderr[-2000:])
        rec = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertTrue(rec["ok"], json.dumps(rec["detail"], indent=1))


if __name__ == "__main__":
    unittest.main()
