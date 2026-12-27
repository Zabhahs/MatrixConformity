"""Settings, all from environment variables (docs/modules/server.md, Configuration)."""
import os
from dataclasses import dataclass, field

from . import REPO
# the Babylonian driver as modules/babylonian/build.sh leaves it (the default when it exists)
BABYLONIAN_DRV = os.path.join(REPO, "modules", "babylonian", "build", "drv_bab")


def _flag(name, default=False):
    v = os.environ.get(name)
    return default if v is None else v.strip().lower() in ("1", "true", "yes", "on")


def _route(text):
    """provider:model"""
    provider, _, model = text.partition(":")
    return provider, model


def _prices(text):
    """model=in/out,model=in/out, dollars per million tokens; the fake's is zero."""
    out = {"fake": (0.0, 0.0)}
    for part in filter(None, text.split(",")):
        model, _, price = part.strip().rpartition("=")
        out[model] = tuple(float(p) for p in price.split("/", 1))
    return out


def _read_key(env, file_env):
    if os.environ.get(env):
        return os.environ[env].replace("\\n", "\n")
    p = os.environ.get(file_env)
    if p:
        with open(p, encoding="utf-8") as f:
            return f.read()
    return None


@dataclass
class Provider:
    id: str
    name: str
    client_id: str
    issuer: tuple
    jwks_uri: str
    authorization_endpoint: str
    token_endpoint: str
    redirect_uri: str
    algorithms: tuple = ("RS256",)
    client_secret: str = None          # Google
    team_id: str = None                # Apple: the client secret is a JWT signed with this team's key
    key_id: str = None
    private_key: str = None
    scope: str = "openid email"
    extra_auth_params: dict = field(default_factory=dict)
    pkce: bool = False


@dataclass
class Config:
    db_path: str = "examrunner.sqlite"
    profile_db_path: str = "profile.sqlite"
    host: str = "127.0.0.1"
    port: int = 8750
    public_url: str = "http://127.0.0.1:8750"
    ui_url: str = None
    cors_origins: tuple = ()
    dev_login: bool = False
    guest_login: bool = False          # "Continue as guest": a fresh private account, no name or password
    session_days: int = 30
    providers: dict = field(default_factory=dict)
    geocoder: str = "geonames"
    geonames_db: str = "geonames.sqlite"
    geonames_build: bool = True
    geonames_url: str = "https://download.geonames.org/export/dump/"
    nominatim_url: str = "https://nominatim.openstreetmap.org"
    nominatim_user_agent: str = None
    google_maps_key: str = None
    timezone_provider: str = "timezonefinder"
    static_places_file: str = None
    jyotish_drv: str = None
    jyotish_ephe: str = None
    astrolog: str = None               # headless Astrolog for the chart sphere (scene.armillary); unset: none
    astrolog_ephe: str = None          # its ephemeris directory (default modules/astrofait)
    sphere_cache: str = None           # computed chart spheres, one file per birth (default <data dir>/spheres)
    babylonian_drv: str = None
    babylonian_ephe: str = None
    consistency_decisions: str = None
    borderline_auto: bool = True
    data_dir: str = None
    serve_static: bool = True
    owner_pass_hash: str = None
    owner_rate: tuple = (5, 900)       # owner access: attempts per window (seconds), per client and x4 overall
    trust_proxy: bool = False          # read the client address from X-Forwarded-For (behind a proxy)
    # the Homunculus's conversation (docs/modules/homunculus.md): route -> (provider, model), the provider a name of
    # homunculus.PROVIDERS; model -> dollars per million tokens (in, out); his replies a day before the top-ups
    homunculus_routes: dict = field(default_factory=lambda: {"reply": ("fake", "fake"), "summary": ("fake", "fake")})
    homunculus_prices: dict = field(default_factory=lambda: {"fake": (0.0, 0.0)})
    homunculus_draught: int = 6
    homunculus_journal: bool = False   # bring journal entries into his context, by a message's key words
    vapid_public_key: str = None       # Web Push: the pages subscribe with it (docs/modules/reminders.md)
    vapid_private_key: str = None
    vapid_subject: str = None          # a mailto: or https: address the push service may write to

    @classmethod
    def from_env(cls):
        data = os.environ.get("MC_DATA_DIR") or None  # one directory for every store (a persistent volume)
        if data:
            os.makedirs(data, exist_ok=True)

        def path(env, name):
            return os.environ.get(env) or (os.path.join(data, name) if data else name)
        c = cls(
            db_path=path("MC_DB", "examrunner.sqlite"),
            profile_db_path=path("MC_PROFILE_DB", "profile.sqlite"),
            host=os.environ.get("MC_HOST", "127.0.0.1"),
            # MC_PORT; else PORT, which container hosts such as Cloud Run set; else 8750
            port=int(os.environ.get("MC_PORT") or os.environ.get("PORT") or "8750"),
            ui_url=os.environ.get("MC_UI_URL") or None,
            cors_origins=tuple(o.strip() for o in os.environ.get("MC_CORS_ORIGINS", "").split(",") if o.strip()),
            dev_login=_flag("MC_DEV_LOGIN"),
            guest_login=_flag("MC_GUEST_LOGIN"),
            session_days=int(os.environ.get("MC_SESSION_DAYS", "30")),
            geocoder=os.environ.get("MC_GEOCODER", "geonames"),
            geonames_db=path("MC_GEONAMES_DB", "geonames.sqlite"),
            geonames_build=_flag("MC_GEONAMES_BUILD", True),
            geonames_url=os.environ.get("MC_GEONAMES_URL", "https://download.geonames.org/export/dump/"),
            nominatim_url=os.environ.get("NOMINATIM_URL", "https://nominatim.openstreetmap.org"),
            nominatim_user_agent=os.environ.get("NOMINATIM_USER_AGENT") or None,
            google_maps_key=os.environ.get("GOOGLE_MAPS_API_KEY") or None,
            timezone_provider=os.environ.get("MC_TIMEZONE", "timezonefinder"),
            static_places_file=os.environ.get("MC_STATIC_PLACES") or None,
            jyotish_drv=os.environ.get("MC_JYOTISH_DRV") or None,
            jyotish_ephe=os.environ.get("MC_JYOTISH_EPHE") or None,
            astrolog=os.environ.get("MC_ASTROLOG") or None,
            astrolog_ephe=os.environ.get("MC_ASTROLOG_EPHE") or None,
            sphere_cache=path("MC_SPHERE_CACHE", "spheres"),
            babylonian_drv=os.environ.get("MC_BABYLONIAN_DRV") or (BABYLONIAN_DRV if os.path.isfile(BABYLONIAN_DRV) else None),
            babylonian_ephe=os.environ.get("MC_BABYLONIAN_EPHE") or os.environ.get("MC_JYOTISH_EPHE") or None,
            consistency_decisions=os.environ.get("MC_CONSISTENCY_DECISIONS") or None,
            borderline_auto=_flag("MC_BORDERLINE_AUTO", True),
            data_dir=data,
            serve_static=_flag("MC_SERVE_UI", True),
            owner_pass_hash=os.environ.get("MC_OWNER_PASS_HASH") or None,
            owner_rate=(int(os.environ.get("MC_OWNER_RATE", "5")), int(os.environ.get("MC_OWNER_RATE_WINDOW", "900"))),
            trust_proxy=_flag("MC_TRUST_PROXY"),
            homunculus_routes={r: _route(os.environ.get("MC_HOMUNCULUS_" + r.upper()) or "fake:fake") for r in ("reply", "summary")},
            homunculus_prices=_prices(os.environ.get("MC_HOMUNCULUS_PRICES", "")),
            homunculus_draught=int(os.environ.get("MC_HOMUNCULUS_DRAUGHT", "6")),
            homunculus_journal=_flag("MC_HOMUNCULUS_JOURNAL"),
            vapid_public_key=os.environ.get("MC_VAPID_PUBLIC_KEY") or None,
            vapid_private_key=os.environ.get("MC_VAPID_PRIVATE_KEY") or None,
            vapid_subject=os.environ.get("MC_VAPID_SUBJECT") or None,
        )
        c.public_url = os.environ.get("MC_PUBLIC_URL", "http://%s:%d" % (c.host, c.port)).rstrip("/")
        if c.serve_static and not c.ui_url:  # the UI is served here: redirect sign-ins back to it
            c.ui_url = c.public_url + "/ui/prototype/live.html"
        if os.environ.get("GOOGLE_CLIENT_ID"):
            c.providers["google"] = Provider(
                id="google", name="Google", client_id=os.environ["GOOGLE_CLIENT_ID"],
                client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
                issuer=("https://accounts.google.com", "accounts.google.com"),
                jwks_uri=os.environ.get("GOOGLE_JWKS_URI", "https://www.googleapis.com/oauth2/v3/certs"),
                authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
                token_endpoint="https://oauth2.googleapis.com/token",
                redirect_uri=os.environ.get("GOOGLE_REDIRECT_URI", c.public_url + "/api/auth/google/callback"),
                pkce=True)
        if os.environ.get("APPLE_CLIENT_ID"):
            c.providers["apple"] = Provider(
                id="apple", name="Apple", client_id=os.environ["APPLE_CLIENT_ID"],
                team_id=os.environ.get("APPLE_TEAM_ID"), key_id=os.environ.get("APPLE_KEY_ID"),
                private_key=_read_key("APPLE_PRIVATE_KEY", "APPLE_PRIVATE_KEY_FILE"),
                issuer=("https://appleid.apple.com",),
                jwks_uri=os.environ.get("APPLE_JWKS_URI", "https://appleid.apple.com/auth/keys"),
                authorization_endpoint="https://appleid.apple.com/auth/authorize",
                token_endpoint="https://appleid.apple.com/auth/token",
                redirect_uri=os.environ.get("APPLE_REDIRECT_URI", c.public_url + "/api/auth/apple/callback"),
                scope="openid email", extra_auth_params={"response_mode": "form_post"})
        return c
