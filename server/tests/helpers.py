"""Test helpers: locally generated signing keys, a fake network, an app on a temporary directory."""
import json
import os
import tempfile
import time
import urllib.parse

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa

import examrunner  # noqa: F401  (sets sys.path)
from examrunner.config import Config, Provider

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.dirname(HERE)
REPO = os.path.dirname(SERVER)
PLACES = os.path.join(HERE, "fixtures", "places.json")
STUB_DRV = os.path.join(REPO, "modules", "jyotish", "stub", "drv_stub.py")
# The headless Astrolog for the chart sphere (modules/visualizer/astrofait/build.sh), when it is built.
_BUILT = os.path.join(REPO, "modules", "visualizer", "astrofait", "build", "astrolog")
ASTROLOG = os.environ.get("MC_ASTROLOG") or (_BUILT if os.path.isfile(_BUILT) else None)
NO_ASTROLOG = ("headless Astrolog not built: run modules/visualizer/astrofait/build.sh (or set MC_ASTROLOG) "
               "to check the real chart sphere in the scene")
SPHERE_SAMPLE = os.path.join(REPO, "modules", "visualizer", "astrofait", "sphere.sample.json")
BAB_STUB_DRV = os.path.join(REPO, "modules", "babylonian", "stub", "drv_stub.py")
GOOGLE_JWKS = "https://keys.test/google"
APPLE_JWKS = "https://keys.test/apple"


class Keys:
    def __init__(self, kid="k1"):
        self.kid = kid
        self.private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.private.public_key()))
        self.jwk = dict(jwk, kid=kid, use="sig", alg="RS256")

    def token(self, claims, headers=None, alg="RS256", key=None):
        return jwt.encode(claims, key or self.private, algorithm=alg, headers=dict({"kid": self.kid}, **(headers or {})))


def claims(iss, aud, nonce, sub="1234567890", **kw):
    now = int(time.time())
    c = {"iss": iss, "aud": aud, "sub": sub, "iat": now, "exp": now + 600, "nonce": nonce,
         "email": "person@example.test", "email_verified": True}
    c.update(kw)
    return c


class FakeHTTP:
    """JWKS documents by URL, and a token endpoint that returns the id_token queued for a code."""

    def __init__(self):
        self.jwks = {}
        self.codes = {}
        self.posts = []
        self.gets = []

    def get_json(self, url, headers=None):
        self.gets.append(url)
        if url in self.jwks:
            return {"keys": list(self.jwks[url])}
        raise AssertionError("unexpected GET %s" % url)

    def post_form(self, url, data):
        self.posts.append((url, dict(data)))
        tok = self.codes.pop(data.get("code"), None)
        if tok is None:
            from examrunner.oidc import AuthError
            raise AuthError("invalid_grant")
        return {"id_token": tok, "access_token": "x", "token_type": "Bearer"}


def apple_private_pem():
    k = ec.generate_private_key(ec.SECP256R1())
    return k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                           serialization.NoEncryption()).decode()


PG = os.environ.get("UPROFILE_TEST_PG")
# UPROFILE_TEST_PG_ALL=1 (with UPROFILE_TEST_PG): every app the tests build keeps both stores in a fresh
# PostgreSQL database instead of SQLite files, dropped when the test process ends.
PG_ALL = bool(PG) and os.environ.get("UPROFILE_TEST_PG_ALL") == "1"
_PG_DBS = []


def pg_url(base, dbname):
    """base's URL with its database name replaced (keeps ?sslmode=... and other parameters)."""
    p = urllib.parse.urlsplit(base)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, "/" + dbname, p.query, p.fragment))


def pg_database(prefix="examrunner_test"):
    """A new, empty database on UPROFILE_TEST_PG; returns its URL. Dropped at exit."""
    import atexit
    import uuid
    import psycopg
    name = "%s_%s" % (prefix, uuid.uuid4().hex[:10])
    with psycopg.connect(PG, autocommit=True) as c:
        c.execute('CREATE DATABASE "%s"' % name)
    if not _PG_DBS:
        atexit.register(_drop_pg_databases)
    _PG_DBS.append(name)
    return pg_url(PG, name)


def _drop_pg_databases():
    import psycopg
    with psycopg.connect(PG, autocommit=True) as c:
        for name in _PG_DBS:
            c.execute('DROP DATABASE IF EXISTS "%s" WITH (FORCE)' % name)


def config(tmp, dev_login=True, jyotish=True, babylonian=True):
    c = Config(db_path=os.path.join(tmp, "runner.sqlite"), profile_db_path=os.path.join(tmp, "profile.sqlite"),
               dev_login=dev_login, geocoder="static", timezone_provider="static", static_places_file=PLACES,
               public_url="http://test.local")
    if PG_ALL:  # both stores in one database, as on a hosted PostgreSQL
        c.db_path = c.profile_db_path = pg_database()
    if jyotish:
        c.jyotish_drv, c.jyotish_ephe = STUB_DRV, "unused"
    c.astrolog = ASTROLOG  # None: scene.armillary is null
    c.sphere_cache = os.path.join(tmp, "spheres")
    if babylonian:  # replays the driver calls recorded for Seattle 1990-01-01, Sydney 1985-07-13, Mumbai 2001-03-21
        c.babylonian_drv, c.babylonian_ephe = BAB_STUB_DRV, "unused"
    c.providers["google"] = Provider(
        id="google", name="Google", client_id="google-client", client_secret="google-secret",
        issuer=("https://accounts.google.com", "accounts.google.com"), jwks_uri=GOOGLE_JWKS,
        authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
        token_endpoint="https://oauth2.googleapis.com/token", redirect_uri="http://test.local/api/auth/google/callback",
        pkce=True)
    c.providers["apple"] = Provider(
        id="apple", name="Apple", client_id="com.example.web", team_id="TEAM123456", key_id="KEY1234567",
        private_key=apple_private_pem(), issuer=("https://appleid.apple.com",), jwks_uri=APPLE_JWKS,
        authorization_endpoint="https://appleid.apple.com/auth/authorize", token_endpoint="https://appleid.apple.com/auth/token",
        redirect_uri="http://test.local/api/auth/apple/callback", extra_auth_params={"response_mode": "form_post"})
    return c


def query_of(url):
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))


def tempdir(test):
    d = tempfile.TemporaryDirectory()
    test.addCleanup(d.cleanup)
    return d.name
