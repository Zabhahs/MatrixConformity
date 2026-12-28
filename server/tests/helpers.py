"""Test helpers: locally generated signing keys, a fake network, an app on a temporary directory, people built once."""
import itertools
import json
import os
import pickle
import shutil
import tempfile
import time
import urllib.parse

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa

import examrunner  # noqa: F401  (sets sys.path)
from examrunner.config import Config, Provider
from uprofile.tests import kept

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


def _rsa_pem(folder):
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with open(os.path.join(folder, "pem"), "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))


class Keys:
    """An RSA key pair, one of eight kept ones in turn: no two of the last eight made are the same key."""
    _turn = itertools.cycle(range(8))

    def __init__(self, kid="k1"):
        self.kid = kid
        with open(os.path.join(kept.folder("rsa-%d" % next(self._turn), _rsa_pem), "pem"), "rb") as f:
            self.private = serialization.load_pem_private_key(f.read(), None, unsafe_skip_rsa_key_validation=True)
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


# what a test case remembers of the people it built, beside the stores (test_passage.AppCase, test_readings_table)
KEPT_ATTRS = ("token", "people", "clock", "combined_docs", "engine_values", "scorer_docs", "pas_entries")


def once(test, name, build, shared=False):
    """build() answers through test.app (test: a case, or a class in its setUpClass). The first test process that asks for
    `name` runs it; every caller, that one too, then goes on with its own copy of the stores it left, a new App on them,
    what the test remembered (KEPT_ATTRS) and what build returned. `name` is the test's own, unless `shared`: then
    every test that gives it must build the same, under the same patches. What build changes elsewhere (a list of the
    test's own) is not kept: return it.
    On PostgreSQL there is no file to copy: build() runs each time."""
    if PG_ALL:
        return build()
    from examrunner.app import App
    tmp = os.path.dirname(test.app.cfg.db_path)

    def make(folder):
        made = build()
        test.app.db.close()  # the last connection: SQLite folds its -wal file into the store
        shutil.copytree(tmp, os.path.join(folder, "app"))
        with open(os.path.join(folder, "state"), "wb") as f:
            pickle.dump(({a: getattr(test, a) for a in KEPT_ATTRS if hasattr(test, a)}, made), f)
    who = test.__qualname__ if isinstance(test, type) else test.id()
    at = kept.folder(name if shared else "%s-%s" % (who, name), make)
    test.app.db.close()
    shutil.rmtree(tmp)
    shutil.copytree(os.path.join(at, "app"), tmp)
    with open(os.path.join(at, "state"), "rb") as f:
        state, made = pickle.load(f)
    for a, v in state.items():
        setattr(test, a, v)
    test.app = App(test.app.cfg, http=FakeHTTP())
    (test.addClassCleanup if isinstance(test, type) else test.addCleanup)(test.app.db.close)
    return made
