"""Google and Apple sign-in (OpenID Connect): authorization URL, code exchange and ID token checks.

An ID token is accepted only when its signature verifies against the provider's published JWKS
(the key named by the token's `kid`, with an algorithm the provider uses), `iss` is the provider's
issuer, `aud` is our client id, `exp` / `iat` are present and current, and `nonce` equals the nonce
this server issued for the login (single use). Network access goes through `http`, an object with
`get_json(url)` and `post_form(url, data)`, so tests run on local keys without the network.
"""
import base64
import hashlib
import hmac
import json
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import jwt

LEEWAY_S = 60
STATE_TTL_S = 600
JWKS_MIN_REFRESH_S = 60
APPLE_SECRET_TTL_S = 3600


class AuthError(Exception):
    pass


class UrllibHTTP:
    """The real network: urllib with a timeout."""

    def __init__(self, timeout=10):
        self.timeout = timeout

    def get_json(self, url, headers=None):
        req = urllib.request.Request(url, headers=dict({"Accept": "application/json"}, **(headers or {})))
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def post_form(self, url, data):
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/x-www-form-urlencoded",
                                                              "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise AuthError("token endpoint answered %s: %s" % (e.code, e.read()[:300].decode("utf-8", "replace")))


class JWKSCache:
    def __init__(self, http):
        self.http = http
        self.keys = {}       # uri -> {kid: PyJWK}
        self.fetched = {}    # uri -> time
        self.lock = threading.Lock()

    def _fetch(self, uri):
        data = self.http.get_json(uri)
        keys = {}
        for k in data.get("keys", []):
            try:
                keys[k.get("kid")] = jwt.PyJWK(k)
            except jwt.PyJWKError:
                continue
        self.keys[uri], self.fetched[uri] = keys, time.time()

    def key(self, uri, kid):
        with self.lock:
            if uri not in self.keys:
                self._fetch(uri)
            if kid not in self.keys[uri] and time.time() - self.fetched[uri] > JWKS_MIN_REFRESH_S:
                self._fetch(uri)  # the provider rotated its keys
            k = self.keys[uri].get(kid)
        if k is None:
            raise AuthError("no key %r in %s" % (kid, uri))
        return k


def pkce_challenge(verifier):
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()


class OIDC:
    def __init__(self, providers, db, http=None, now=time.time):
        self.providers = providers
        self.db = db
        self.http = http or UrllibHTTP()
        self.jwks = JWKSCache(self.http)
        self.now = now

    def provider(self, pid):
        p = self.providers.get(pid)
        if p is None:
            raise AuthError("sign-in provider %r is not configured" % pid)
        return p

    # ---- login state -------------------------------------------------------------------------
    def start(self, pid, redirect_uri=None):
        """A new login: state and nonce stored here; -> {authorization_url, state, nonce}."""
        p = self.provider(pid)
        state, nonce = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        verifier = secrets.token_urlsafe(48) if p.pkce else None
        redirect = redirect_uri or p.redirect_uri
        self.db.x("DELETE FROM login_state WHERE created_at < ?", (self.now() - STATE_TTL_S,))
        self.db.x("INSERT INTO login_state(state, provider, nonce, code_verifier, redirect_uri, created_at) "
                  "VALUES (?,?,?,?,?,?)", (state, pid, nonce, verifier, redirect, self.now()))
        q = {"client_id": p.client_id, "response_type": "code", "scope": p.scope, "redirect_uri": redirect,
             "state": state, "nonce": nonce}
        if verifier:
            q.update(code_challenge=pkce_challenge(verifier), code_challenge_method="S256")
        q.update(p.extra_auth_params)
        return {"authorization_url": p.authorization_endpoint + "?" + urllib.parse.urlencode(q),
                "state": state, "nonce": nonce}

    def _take_state(self, pid, state):
        row = self.db.one("SELECT * FROM login_state WHERE state = ? AND provider = ?", (state or "", pid))
        if row is None:
            raise AuthError("unknown or used login state")
        self.db.x("DELETE FROM login_state WHERE state = ?", (state,))
        if self.now() - float(row["created_at"]) > STATE_TTL_S:
            raise AuthError("login state expired")
        return row

    # ---- ID token ----------------------------------------------------------------------------
    def verify_id_token(self, pid, token, nonce):
        p = self.provider(pid)
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as e:
            raise AuthError("malformed ID token: %s" % e)
        if header.get("alg") not in p.algorithms:
            raise AuthError("ID token algorithm %r not accepted for %s" % (header.get("alg"), pid))
        key = self.jwks.key(p.jwks_uri, header.get("kid"))
        try:
            claims = jwt.decode(token, key.key, algorithms=list(p.algorithms), audience=p.client_id,
                                issuer=list(p.issuer), leeway=LEEWAY_S,
                                options={"require": ["iss", "aud", "exp", "iat", "sub"]})
        except jwt.PyJWTError as e:
            raise AuthError("ID token rejected: %s" % e)
        if not nonce or not hmac.compare_digest(str(claims.get("nonce", "")), str(nonce)):
            raise AuthError("ID token nonce does not match this login")
        if claims.get("email") and claims.get("email_verified") in (False, "false"):
            claims = dict(claims, email=None)
        return claims

    def finish_with_id_token(self, pid, state, id_token):
        """Client-side sign-in (Google Identity Services, Sign in with Apple JS): the client got the
        nonce from start() and returns the ID token with the state."""
        row = self._take_state(pid, state)
        return self.verify_id_token(pid, id_token, row["nonce"])

    def finish_with_code(self, pid, state, code):
        """Authorization code flow: exchange the code at the token endpoint, check the ID token."""
        row = self._take_state(pid, state)
        p = self.provider(pid)
        data = {"grant_type": "authorization_code", "code": code, "redirect_uri": row["redirect_uri"],
                "client_id": p.client_id, "client_secret": self.client_secret(p)}
        if row["code_verifier"]:
            data["code_verifier"] = row["code_verifier"]
        tok = self.http.post_form(p.token_endpoint, data)
        if not tok.get("id_token"):
            raise AuthError("token endpoint returned no id_token")
        return self.verify_id_token(pid, tok["id_token"], row["nonce"])

    def client_secret(self, p):
        if p.id != "apple":
            return p.client_secret
        if not (p.team_id and p.key_id and p.private_key):
            raise AuthError("Apple sign-in needs APPLE_TEAM_ID, APPLE_KEY_ID and APPLE_PRIVATE_KEY")
        now = int(self.now())
        return jwt.encode({"iss": p.team_id, "iat": now, "exp": now + APPLE_SECRET_TTL_S,
                           "aud": "https://appleid.apple.com", "sub": p.client_id},
                          p.private_key, algorithm="ES256", headers={"kid": p.key_id})
