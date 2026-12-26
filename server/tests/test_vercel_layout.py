"""The hosted layout, locally: the static site and the vercel.json /api route (tools/vercel_standin.py) in front
of the server, driven in headless Chromium through sign-in as a guest, birth data, one SOI-R exam, insights,
the write-up, the soul and the export (tests/browser/vercel_layout.js). docs/DEPLOY.md.

The server runs as it would on the container host: guest sign-in on, the development login off,
MC_PUBLIC_URL set to the site's address, MC_TRUST_PROXY on; stub chart drivers and the fixture places.
With UPROFILE_TEST_PG set, the same run is repeated with both stores in one PostgreSQL database.
MC_TEST_API_ORIGIN=http://host:port runs the browser checks against a server that is already running there
instead (the container image, for example; it needs MC_GUEST_LOGIN=1 and the fixture places,
MC_GEOCODER=static MC_STATIC_PLACES=/app/server/tests/fixtures/places.json MC_TIMEZONE=static).
Skipped when Node or its playwright package is not available.
Run from server/: python -m unittest tests.test_vercel_layout -v"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from tests import helpers as H
from tests.test_exam_flow_browser import NODE, WHY
from examrunner.app import App, serve

sys.path.insert(0, os.path.join(H.REPO, "tools"))
import vercel_standin  # noqa: E402

SCRIPT = os.path.join(H.HERE, "browser", "vercel_layout.js")
EXTERNAL = os.environ.get("MC_TEST_API_ORIGIN", "").rstrip("/")
CHECKS = ("redirect", "guest_signin", "birth", "exam", "insights", "writeup", "soul", "export",
          "no_score_on_screen", "same_origin_api", "no_page_errors")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


@unittest.skipIf(NODE is None, WHY or "")
class VercelLayout(unittest.TestCase):
    pg = False

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        site = vercel_standin.build_site(os.path.join(cls.tmp.name, "_site"))
        cls.front = vercel_standin.serve(site, 0)  # bound first: the server needs the site's address
        base = "http://127.0.0.1:%d" % cls.front.server_address[1]
        cls.app = cls.srv = None
        if EXTERNAL:
            origin = EXTERNAL
        else:
            cfg = H.config(cls.tmp.name, dev_login=False)
            if cls.pg:
                cfg.db_path = cfg.profile_db_path = H.pg_database()
            cfg.guest_login, cfg.trust_proxy = True, True
            cfg.public_url = base
            cfg.ui_url = base + "/ui/prototype/live.html"
            cls.app = App(cfg, http=H.FakeHTTP())
            cls.app.quiet = True
            cls.srv = serve(cls.app, "127.0.0.1", 0)
            threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
            origin = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        cls.old_origin = os.environ.get("MC_API_ORIGIN")
        os.environ["MC_API_ORIGIN"] = origin
        threading.Thread(target=cls.front.serve_forever, daemon=True).start()
        cls.base = base
        r = subprocess.run([NODE, SCRIPT, base], capture_output=True, text=True, timeout=600, cwd=H.HERE,
                           env=dict(os.environ, PLAYWRIGHT_TRACES="0"))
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
        cls.front.shutdown()
        cls.front.server_close()
        if cls.srv is not None:
            cls.srv.shutdown()
            cls.srv.server_close()
            cls.app.db.close()
        if cls.old_origin is None:
            os.environ.pop("MC_API_ORIGIN", None)
        else:
            os.environ["MC_API_ORIGIN"] = cls.old_origin
        cls.tmp.cleanup()

    def test_browser_checks(self):
        self.assertTrue(self.results, "no results from vercel_layout.js:\n%s\n%s" % (self.out[-2000:], self.err[-2000:]))
        for name in CHECKS:
            with self.subTest(check=name):
                rec = self.results.get(name)
                self.assertIsNotNone(rec, "check %s did not report:\n%s" % (name, self.err[-1500:]))
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])

    def test_api_through_the_route(self):
        """/api/health answers through the route, uncached; / redirects; the server itself is not published."""
        with urllib.request.urlopen(self.base + "/api/health", timeout=10) as r:
            self.assertEqual(json.loads(r.read()), {"ok": True})
            self.assertEqual(r.headers["Cache-Control"], "no-store")
            self.assertEqual(r.headers["x-vercel-enable-rewrite-caching"], "0")
        opener = urllib.request.build_opener(_NoRedirect)
        with self.assertRaises(urllib.error.HTTPError) as e:
            opener.open(self.base + "/", timeout=10)
        self.assertEqual(e.exception.code, 307)
        self.assertEqual(e.exception.headers["Location"], "/ui/prototype/live.html")
        for path in ("/server/examrunner/app.py", "/docs/VISION.md", "/healthz"):
            with self.subTest(path=path), self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(self.base + path, timeout=10)
            self.assertEqual(e.exception.code, 404)


@unittest.skipIf(NODE is None, WHY or "")
@unittest.skipUnless(H.PG, "UPROFILE_TEST_PG is not set (a PostgreSQL server URL)")
@unittest.skipIf(EXTERNAL, "MC_TEST_API_ORIGIN is set: the stores are that server's")
class VercelLayoutPostgres(VercelLayout):
    pg = True


if __name__ == "__main__":
    unittest.main()
