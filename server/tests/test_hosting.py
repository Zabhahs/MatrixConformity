"""The server behind a host (docs/DEPLOY.md, docs/modules/server.md section 11): the port from the environment,
the public origin, no cookies, the client address behind a proxy, the health check, and no caching of the
redirects. The defaults leave the local and Codespaces runs as they were.
Run from server/: python -m unittest tests.test_hosting -v"""
import http.client
import json
import os
import threading
import unittest
from unittest import mock

from tests import helpers as H
from examrunner import owner
from examrunner.app import App, serve
from examrunner.config import Config

HOSTED = "https://matrix-poc.vercel.app"  # an example address; nothing is contacted


def env(**kw):
    """os.environ without any MC_*/PORT/provider setting, plus kw."""
    base = {k: v for k, v in os.environ.items()
            if not k.startswith(("MC_", "GOOGLE_", "APPLE_")) and k != "PORT"}
    base.update(kw)
    return mock.patch.dict(os.environ, base, clear=True)


class Settings(unittest.TestCase):
    def test_port_defaults_to_8750(self):
        with env():
            c = Config.from_env()
        self.assertEqual((c.host, c.port, c.public_url), ("127.0.0.1", 8750, "http://127.0.0.1:8750"))
        self.assertEqual(c.ui_url, "http://127.0.0.1:8750/ui/prototype/live.html")
        self.assertFalse(c.trust_proxy)

    def test_port_from_the_host(self):
        """A container host says where to listen in PORT; MC_PORT, when set, wins."""
        with env(PORT="9000", MC_HOST="0.0.0.0"):
            c = Config.from_env()
        self.assertEqual((c.host, c.port), ("0.0.0.0", 9000))
        with env(PORT="9000", MC_PORT="8750"):
            self.assertEqual(Config.from_env().port, 8750)
        with env(PORT=""):
            self.assertEqual(Config.from_env().port, 8750)

    def test_public_origin(self):
        """MC_PUBLIC_URL (the page's address on Vercel) is where sign-ins come back to and where OAuth
        providers send the browser; the API answers on the same origin through the /api route."""
        with env(MC_PUBLIC_URL=HOSTED + "/", PORT="8080", GOOGLE_CLIENT_ID="cid", APPLE_CLIENT_ID="aid"):
            c = Config.from_env()
        self.assertEqual(c.public_url, HOSTED)
        self.assertEqual(c.ui_url, HOSTED + "/ui/prototype/live.html")
        self.assertEqual(c.providers["google"].redirect_uri, HOSTED + "/api/auth/google/callback")
        self.assertEqual(c.providers["apple"].redirect_uri, HOSTED + "/api/auth/apple/callback")
        self.assertEqual(c.cors_origins, ())  # same origin: no CORS needed

    def test_run_sh_pins_the_local_port(self):
        """server/run.sh sets MC_PORT=8750 unless it is set, so a PORT left in a shell does not move the local
        app (.devcontainer/start.sh sets MC_PORT itself)."""
        with open(os.path.join(H.SERVER, "run.sh"), encoding="utf-8") as f:
            self.assertIn('export MC_PORT="${MC_PORT:-8750}"', f.read())
        with open(os.path.join(H.REPO, ".devcontainer", "start.sh"), encoding="utf-8") as f:
            self.assertIn('export MC_PORT="${MC_PORT:-8750}"', f.read())


class ProfileStoreOnSQLite(unittest.TestCase):
    def test_sqlite_still_opens_a_connection_for_each_use(self):
        """The kept connection is for PostgreSQL only (examrunner/pipeline.py ProfileStore): on SQLite every use
        opens and closes its own file connection, as before."""
        from examrunner.pipeline import ProfileStore
        store = ProfileStore(os.path.join(H.tempdir(self), "profile.sqlite"))
        for _ in range(4):
            self.assertFalse(store.has_subject("nobody"))
        self.assertEqual((store.opens, store.connections_opened), (4, 4))


class OverHTTP(unittest.TestCase):
    PASS = "owner passphrase for the hosting test"

    def start(self, trust_proxy=False, rate=(1, 900)):
        tmp = H.tempdir(self)
        self.http = H.FakeHTTP()
        self.gkeys = H.Keys("g1")
        self.http.jwks[H.GOOGLE_JWKS] = [self.gkeys.jwk]
        cfg = H.config(tmp, dev_login=False)
        cfg.guest_login, cfg.trust_proxy, cfg.owner_rate = True, trust_proxy, rate
        cfg.owner_pass_hash = owner.make_hash(self.PASS, iterations=1000)
        cfg.public_url, cfg.ui_url = HOSTED, HOSTED + "/ui/prototype/live.html"
        self.app = App(cfg, http=self.http)
        self.app.quiet = True
        self.srv = serve(self.app, "127.0.0.1", 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.app.db.close)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.port = self.srv.server_address[1]

    def req(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        h = dict(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        c.request(method, path, body=data, headers=h)
        r = c.getresponse()
        raw = r.read()
        c.close()
        try:
            out = json.loads(raw) if raw else None
        except ValueError:
            out = raw
        return r.status, r.headers, out

    def test_no_cookies_anywhere(self):
        """Sign-in is a bearer token the page keeps (Authorization header), never a cookie: no Set-Cookie on
        any sign-in, including the OAuth callback's redirect, so no SameSite or Secure flags are involved."""
        self.start()
        seen = []
        st, h, out = self.req("POST", "/api/auth/guest", {})
        self.assertEqual(st, 200)
        seen.append(h)
        tok = out["token"]
        st, h, out = self.req("POST", "/api/auth/owner", {"passphrase": self.PASS})
        self.assertEqual(st, 200, out)
        seen.append(h)
        st, h, _ = self.req("GET", "/api/me", headers={"Authorization": "Bearer " + tok})
        self.assertEqual(st, 200)
        seen.append(h)
        st, h, s = self.req("POST", "/api/auth/google/start", {})
        self.assertEqual(st, 200)
        self.http.codes["c1"] = self.gkeys.token(H.claims("accounts.google.com", "google-client", s["nonce"]))
        st, h, _ = self.req("GET", "/api/auth/google/callback?code=c1&state=" + s["state"])
        self.assertEqual(st, 303)
        self.assertTrue(h["Location"].startswith(HOSTED + "/ui/prototype/live.html#token="))
        seen.append(h)
        for hh in seen:
            self.assertIsNone(hh.get("Set-Cookie"))

    def test_redirects_are_not_cached(self):
        """External rewrites are cached by default on new Vercel projects when the origin allows it: the
        token-carrying 303 and the static 302 say no-store, like every API answer."""
        self.start()
        st, h, s = self.req("POST", "/api/auth/google/start", {})
        self.assertEqual(h["Cache-Control"], "no-store")
        self.http.codes["c2"] = self.gkeys.token(H.claims("accounts.google.com", "google-client", s["nonce"]))
        st, h, _ = self.req("GET", "/api/auth/google/callback?code=c2&state=" + s["state"])
        self.assertEqual((st, h["Cache-Control"]), (303, "no-store"))
        st, h, _ = self.req("GET", "/")
        self.assertEqual((st, h["Location"], h["Cache-Control"]), (302, "/ui/prototype/live.html", "no-store"))
        for path in ("/healthz", "/api/health", "/api/auth/providers"):
            st, h, _ = self.req("GET", path)
            self.assertEqual((path, st, h["Cache-Control"]), (path, 200, "no-store"))

    def test_client_address_behind_a_proxy(self):
        """MC_TRUST_PROXY=1: the owner rate limit counts per client address from X-Forwarded-For (its first
        entry, which Vercel sets to the visitor's address); off (the default), the header is ignored and every
        request counts as the connecting address."""
        self.start(trust_proxy=True)
        a, b = {"X-Forwarded-For": "203.0.113.7, 10.0.0.1"}, {"X-Forwarded-For": "198.51.100.9"}
        self.assertEqual(self.req("POST", "/api/auth/owner", {"passphrase": "wrong"}, a)[0], 401)
        self.assertEqual(self.req("POST", "/api/auth/owner", {"passphrase": "wrong"}, a)[0], 429)
        self.assertEqual(self.req("POST", "/api/auth/owner", {"passphrase": "wrong"}, b)[0], 401)

    def test_proxy_header_ignored_by_default(self):
        self.start(trust_proxy=False)
        a, b = {"X-Forwarded-For": "203.0.113.7"}, {"X-Forwarded-For": "198.51.100.9"}
        self.assertEqual(self.req("POST", "/api/auth/owner", {"passphrase": "wrong"}, a)[0], 401)
        st, h, out = self.req("POST", "/api/auth/owner", {"passphrase": "wrong"}, b)
        self.assertEqual(st, 429)
        self.assertTrue(int(h["Retry-After"]) > 0)

    def test_health_check(self):
        """/healthz answers 200 while both stores answer a query and 503 when one does not (a host restarts
        the container on repeated 503s)."""
        self.start()
        st, h, out = self.req("GET", "/healthz")
        self.assertEqual((st, out), (200, {"ok": True, "db": "ok", "profile_db": "ok"}))
        with mock.patch.object(self.app.db, "one", side_effect=ConnectionError("down")):  # the runner store stops answering
            st, h, out = self.req("GET", "/healthz")
        self.assertEqual(st, 503)
        self.assertEqual(out, {"ok": False, "db": "ConnectionError", "profile_db": "ok"})


if __name__ == "__main__":
    unittest.main()
