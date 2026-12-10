"""ID token checks for Google and Apple with locally generated keys. Run from server/:
python -m unittest discover -s tests -t . -v"""
import time
import unittest

import jwt

from tests import helpers as H
from examrunner.app import App


class OIDCBase(unittest.TestCase):
    def setUp(self):
        self.tmp = H.tempdir(self)
        self.http = H.FakeHTTP()
        self.gkeys, self.akeys = H.Keys("g1"), H.Keys("a1")
        self.http.jwks[H.GOOGLE_JWKS] = [self.gkeys.jwk]
        self.http.jwks[H.APPLE_JWKS] = [self.akeys.jwk]
        self.app = App(H.config(self.tmp), http=self.http)
        self.addCleanup(self.app.db.close)
        self.oidc = self.app.oidc

    def call(self, method, path, body=None, token=None, query=None, form=None):
        import json
        headers = {"Authorization": "Bearer " + token} if token else {}
        if form is not None:
            import urllib.parse
            raw, ctype = urllib.parse.urlencode(form).encode(), "application/x-www-form-urlencoded"
        else:
            raw, ctype = (json.dumps(body).encode() if body is not None else b""), "application/json"
        return self.app.dispatch(method, path, query or {}, headers, raw, ctype)


class Google(OIDCBase):
    def start(self):
        s = self.oidc.start("google")
        q = H.query_of(s["authorization_url"])
        self.assertEqual(q["client_id"], "google-client")
        self.assertEqual(q["nonce"], s["nonce"])
        self.assertEqual(q["code_challenge_method"], "S256")
        return s

    def test_id_token_accepted(self):
        s = self.start()
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "google-client", s["nonce"]))
        c = self.oidc.finish_with_id_token("google", s["state"], tok)
        self.assertEqual(c["sub"], "1234567890")

    def test_wrong_audience(self):
        s = self.start()
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "someone-else", s["nonce"]))
        with self.assertRaisesRegex(Exception, "(?i)audience"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_wrong_issuer(self):
        s = self.start()
        tok = self.gkeys.token(H.claims("https://evil.example", "google-client", s["nonce"]))
        with self.assertRaisesRegex(Exception, "(?i)issuer"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_wrong_nonce(self):
        s = self.start()
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "google-client", "not-the-nonce"))
        with self.assertRaisesRegex(Exception, "nonce"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_expired(self):
        s = self.start()
        now = int(time.time())
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "google-client", s["nonce"], iat=now - 7200, exp=now - 3600))
        with self.assertRaisesRegex(Exception, "(?i)expired"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_signed_by_another_key(self):
        s = self.start()
        other = H.Keys("g1")  # same kid, different key
        tok = other.token(H.claims("https://accounts.google.com", "google-client", s["nonce"]))
        with self.assertRaisesRegex(Exception, "(?i)signature"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_alg_none_and_hs256_refused(self):
        s = self.start()
        c = H.claims("https://accounts.google.com", "google-client", s["nonce"])
        none_tok = jwt.encode(c, None, algorithm="none", headers={"kid": "g1"})
        with self.assertRaisesRegex(Exception, "algorithm"):
            self.oidc.finish_with_id_token("google", s["state"], none_tok)
        s = self.start()
        hs = jwt.encode(c, "a-shared-secret-of-sufficient-length-123", algorithm="HS256", headers={"kid": "g1"})
        with self.assertRaisesRegex(Exception, "algorithm"):
            self.oidc.finish_with_id_token("google", s["state"], hs)

    def test_state_single_use(self):
        s = self.start()
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "google-client", s["nonce"]))
        self.oidc.finish_with_id_token("google", s["state"], tok)
        with self.assertRaisesRegex(Exception, "state"):
            self.oidc.finish_with_id_token("google", s["state"], tok)

    def test_key_rotation(self):
        s = self.start()
        self.oidc.jwks.key(H.GOOGLE_JWKS, "g1")  # cache the old set
        new = H.Keys("g2")
        self.http.jwks[H.GOOGLE_JWKS] = [self.gkeys.jwk, new.jwk]
        self.oidc.jwks.fetched[H.GOOGLE_JWKS] -= 3600
        tok = new.token(H.claims("https://accounts.google.com", "google-client", s["nonce"]))
        self.assertEqual(self.oidc.finish_with_id_token("google", s["state"], tok)["sub"], "1234567890")

    def test_code_flow_over_http(self):
        st, s = self.call("POST", "/api/auth/google/start", {})
        self.assertEqual(st, 200)
        self.http.codes["the-code"] = self.gkeys.token(H.claims("accounts.google.com", "google-client", s["nonce"], sub="g-77"))
        st, out = self.call("GET", "/api/auth/google/callback", query={"code": "the-code", "state": s["state"]})
        self.assertEqual(st, 200, out)
        url, data = self.http.posts[-1]
        self.assertEqual(data["client_secret"], "google-secret")
        self.assertTrue(data["code_verifier"])
        st, me = self.call("GET", "/api/me", token=out["token"])
        self.assertEqual(me["providers"], ["google"])
        # the same Google account signs in to the same profile
        st, s2 = self.call("POST", "/api/auth/google/start", {})
        self.http.codes["c2"] = self.gkeys.token(H.claims("accounts.google.com", "google-client", s2["nonce"], sub="g-77"))
        st, out2 = self.call("GET", "/api/auth/google/callback", query={"code": "c2", "state": s2["state"]})
        self.assertEqual(out2["account"]["subject_id"], out["account"]["subject_id"])


class Apple(OIDCBase):
    def test_form_post_callback_and_client_secret(self):
        st, s = self.call("POST", "/api/auth/apple/start", {})
        self.assertEqual(H.query_of(s["authorization_url"])["response_mode"], "form_post")
        self.http.codes["apple-code"] = self.akeys.token(H.claims("https://appleid.apple.com", "com.example.web", s["nonce"], sub="000123.abc"))
        st, out = self.call("POST", "/api/auth/apple/callback", form={"code": "apple-code", "state": s["state"]})
        self.assertEqual(st, 200, out)
        url, data = self.http.posts[-1]
        secret = jwt.decode(data["client_secret"], options={"verify_signature": False})
        self.assertEqual((secret["iss"], secret["sub"], secret["aud"]), ("TEAM123456", "com.example.web", "https://appleid.apple.com"))
        self.assertEqual(jwt.get_unverified_header(data["client_secret"])["kid"], "KEY1234567")

    def test_google_token_refused_for_apple(self):
        s = self.oidc.start("apple")
        tok = self.gkeys.token(H.claims("https://accounts.google.com", "com.example.web", s["nonce"]))
        with self.assertRaises(Exception):
            self.oidc.finish_with_id_token("apple", s["state"], tok)


class DevLogin(OIDCBase):
    def test_dev_login_only_with_flag(self):
        st, out = self.call("POST", "/api/auth/dev", {"subject": "tester"})
        self.assertEqual(st, 200)
        app = App(H.config(H.tempdir(self), dev_login=False), http=self.http)
        self.addCleanup(app.db.close)
        st, out = app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "tester"}', "application/json")
        self.assertEqual(st, 404)
        st, prov = app.dispatch("GET", "/api/auth/providers", {}, {}, b"", None)
        self.assertNotIn("dev", [p["id"] for p in prov["providers"]])

    def test_auth_required(self):
        st, _ = self.call("GET", "/api/me")
        self.assertEqual(st, 401)
        st, _ = self.call("GET", "/api/me", token="forged")
        self.assertEqual(st, 401)


if __name__ == "__main__":
    unittest.main()
