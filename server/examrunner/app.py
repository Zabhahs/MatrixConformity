"""The HTTP API (standard library http.server). Routes: docs/modules/server.md, API."""
import datetime as dt
import gzip
import hashlib
import json
import mimetypes
import os
import re
import secrets
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mclog
import writeup
from anima_animus.routing import ENUMS
from consistency import readings as creadings
from descent import passage
from uprofile.ingest import IngestError

from . import birthrecord
from . import birthtime
from . import daily
from . import geo as geo_mod
from . import homunculus
from . import journal
from . import reflection
from . import outputs
from . import owner
from . import push
from . import sky
from .config import Config
from . import REPO
from .db import DB, dumps, loads
from .oidc import OIDC, AuthError
from .pipeline import BIRTH_KEY_FIELDS, EARLIER_GROUPS, Pipeline, ProfileStore, VERSION_FIELD, group_rows
from .runner import TIME_RE, Runner, RunnerError, catalogue, now_iso

MAX_BODY = 256 * 1024
DEMOGRAPHIC_FIELDS = ("sex_at_birth", "gender_identity")
# fields of the birth record kept only in the runner's `birth` table (how the place was found, when)
BIRTH_RECORD_ONLY = ("geocoder", "country_code", "updated_at", "time_source", "time_attested_at", "version")
# Served from the same origin as the API (MC_SERVE_UI): the prototype UI and the soul renderer. The
# URL paths mirror the repository, so the prototype's relative path to the renderer holds.
STATIC_ROOTS = {"/ui/prototype/": os.path.join(REPO, "ui", "prototype"),
                "/modules/visualizer/renderer/": os.path.join(REPO, "modules", "visualizer", "renderer"),
                "/modules/visualizer/shaders/": os.path.join(REPO, "modules", "visualizer", "shaders")}
HOME = "/ui/prototype/live.html"
TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".html": "text/html",
         ".json": "application/json", ".glsl": "text/plain", ".woff2": "font/woff2", ".png": "image/png",
         ".svg": "image/svg+xml", ".txt": "text/plain"}


class HTTPError(Exception):
    def __init__(self, status, message, **extra):
        super().__init__(message)
        self.status, self.message, self.extra = status, message, extra


EXPORT_FORMAT = "matrixconformity-export/2"
EXPORT_FORMATS = ("matrixconformity-export/1", EXPORT_FORMAT)  # what a reader of an export accepts


def _without_answers(check):
    """A session's check result without the copy of every answer (TC3-12)."""
    out = dict(check)
    out["extra"] = {k: v for k, v in (check.get("extra") or {}).items() if k != "filled_responses"}
    return out


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class App:
    def __init__(self, cfg=None, http=None, geo=None, tz=None):
        self.cfg = cfg or Config.from_env()
        self.db = DB(self.cfg.db_path)
        self.oidc = OIDC(self.cfg.providers, self.db, http)
        self.store = ProfileStore(self.cfg.profile_db_path)
        self.pipeline = Pipeline(self.store, self.cfg)
        self._reads = None
        self.runner = Runner(self.db, self.pipeline.decisions, self._exam_profile_values, self._session_record)
        if geo is None or tz is None:
            g, t = geo_mod.make(self.cfg, http)
            geo, tz = geo or g, tz or t
        self.geo, self.tz = geo, tz
        self.clock = lambda: dt.datetime.now(dt.timezone.utc)  # "now" for the person's date; tests replace it
        if self.cfg.owner_pass_hash:
            owner.parse(self.cfg.owner_pass_hash)  # refuse to start on a malformed hash
        self.owner_limit = owner.RateLimiter(*self.cfg.owner_rate)
        self._finishing, self._finishing_lock = set(), threading.Lock()  # sessions being finished here
        self._birth_lock = threading.Lock()  # one birth submission at a time: each takes the next version
        self._demographic_columns_to_profile()
        self.routes = [
            ("GET", r"/healthz", self.healthz, False),
            ("GET", r"/api/health", self.health, False),
            ("POST", r"/api/auth/owner", self.owner_login, False),
            ("GET", r"/api/auth/providers", self.providers, False),
            ("POST", r"/api/auth/dev", self.dev_login, False),
            ("POST", r"/api/auth/guest", self.guest_login, False),
            ("POST", r"/api/auth/(google|apple)/start", self.auth_start, False),
            ("GET", r"/api/auth/(google|apple)/callback", self.auth_callback, False),
            ("POST", r"/api/auth/(google|apple)/callback", self.auth_callback, False),
            ("POST", r"/api/auth/(google|apple)/id-token", self.auth_id_token, False),
            ("POST", r"/api/auth/logout", self.logout, True),
            ("GET", r"/api/me", self.me, True),
            ("GET", r"/api/geocode", self.geocode, True),
            ("GET", r"/api/me/birth", self.get_birth, True),
            ("PUT", r"/api/me/birth", self.put_birth, True),
            ("POST", r"/api/me/birth/time", self.post_birth_time, True),
            ("GET", r"/api/me/birth/history", self.get_birth_history, True),
            ("PUT", r"/api/me/demographics", self.put_demographics, True),
            ("GET", r"/api/exams", self.exams, True),
            ("POST", r"/api/exam-sessions", self.create_session, True),
            ("GET", r"/api/exam-sessions", self.list_sessions, True),
            ("GET", r"/api/exam-sessions/([\w-]+)", self.get_session, True),
            ("GET", r"/api/exam-sessions/([\w-]+)/next", self.next_q, True),
            ("GET", r"/api/exam-sessions/([\w-]+)/script", self.script, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/answers:batch", self.post_batch, True),
            ("PUT", r"/api/exam-sessions/([\w-]+)/answers/([\w.-]+)/([\w.-]+)", self.put_answer, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/answers", self.post_answer, True),
            ("PUT", r"/api/exam-sessions/([\w-]+)/cursor", self.put_cursor, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/finish", self.finish, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/explanations", self.explain, True),
            ("GET", r"/api/me/profile", self.profile, True),
            ("GET", r"/api/me/insights", self.insights, True),
            ("GET", r"/api/me/writeup", self.writeup, True),
            ("GET", r"/api/me/export", self.export, True),
            ("GET", r"/api/me/scene", self.scene, True),
            ("GET", r"/api/me/today", self.today, True),
            ("GET", r"/api/me/sky/(babylonian|jyotish)", self.sky_card, True),
            ("PUT", r"/api/me/settings", self.put_settings, True),
        ] + journal.routes(self) + reflection.routes(self) + push.routes(self) + homunculus.routes(self)

    # ---- accounts ----------------------------------------------------------------------------
    def _account_for(self, provider, sub, email=None):
        row = self.db.one("SELECT account_id FROM identity WHERE provider = ? AND sub = ?", (provider, sub))
        if row:
            return row["account_id"]
        now = now_iso()
        with self.db.lock, self.db.conn.transaction():
            cur = self.db.conn.execute("INSERT INTO account(subject_uid, email, created_at) VALUES (?,?,?)",
                                       ("u-" + secrets.token_hex(8), email, now))
            aid = cur.lastrowid
            self.db.conn.execute("INSERT INTO identity(provider, sub, account_id, email, created_at) VALUES (?,?,?,?,?)",
                                 (provider, sub, aid, email, now))
        return aid

    def _new_session(self, account_id):
        token = secrets.token_urlsafe(32)
        now = dt.datetime.now(dt.timezone.utc)
        self.db.x("INSERT INTO auth_session(token_hash, account_id, created_at, expires_at) VALUES (?,?,?,?)",
                  (_hash(token), account_id, now.isoformat(), (now + dt.timedelta(days=self.cfg.session_days)).isoformat()))
        return token

    def authenticate(self, headers):
        h = headers.get("Authorization") or ""
        if not h.startswith("Bearer "):
            raise HTTPError(401, "sign in first (Authorization: Bearer <token>)")
        row = self.db.one("SELECT a.*, s.expires_at FROM auth_session s JOIN account a ON a.id = s.account_id "
                          "WHERE s.token_hash = ?", (_hash(h[7:].strip()),))
        now = dt.datetime.now(dt.timezone.utc)
        if row is None or row["expires_at"] < now.isoformat():
            raise HTTPError(401, "session unknown or expired")
        # sliding renewal: under half its life left, the session gets session_days more (so at most once a day)
        expires, life = dt.datetime.fromisoformat(row["expires_at"]), dt.timedelta(days=self.cfg.session_days)
        if expires - now < life / 2:
            self.db.x("UPDATE auth_session SET expires_at = ? WHERE token_hash = ? AND expires_at = ?",
                      ((expires + life).isoformat(), _hash(h[7:].strip()), row["expires_at"]))
        return row

    def _signed_in(self, provider, claims):
        aid = self._account_for(provider, claims["sub"], claims.get("email"))
        return {"token": self._new_session(aid), "account": self._me(aid)}

    def _me(self, aid):
        """The account, with what the profile holds of the subject: the birth data and the two demographic
        answers are read from the subject.* keys, their one store."""
        a = self.db.one("SELECT * FROM account WHERE id = ?", (aid,))
        ids = [r["provider"] for r in self.db.q("SELECT provider FROM identity WHERE account_id = ?", (aid,))]
        prof = self._profile_values(aid)
        demo = {f: prof.get("subject." + f) for f in DEMOGRAPHIC_FIELDS}
        return {"subject_id": a["subject_uid"], "email": a["email"], "providers": ids,
                "birth_data": prof.get("subject.birth.date") is not None,
                **demo, "demographics": all(v is not None for v in demo.values())}

    def _demographic_columns_to_profile(self):
        """The account columns of migration 0004 held a copy of the two demographic answers; the profile's
        subject.* keys are their one store. A store from then is moved over once at start: an answer the
        profile lacks is written to it, and the columns are cleared, so no second copy is left to disagree."""
        rows = self.db.q("SELECT id, subject_uid, sex_at_birth, gender_identity FROM account "
                         "WHERE sex_at_birth IS NOT NULL OR gender_identity IS NOT NULL")
        for r in rows:
            prof = self._profile_values(r["id"])
            vals = {f: r[f] for f in DEMOGRAPHIC_FIELDS if r[f] in ENUMS[f] and prof.get("subject." + f) is None}
            if vals:
                self._store_demographics(r["subject_uid"], vals)
            self.db.x("UPDATE account SET sex_at_birth = NULL, gender_identity = NULL, demographics_at = NULL "
                      "WHERE id = ?", (r["id"],))

    # ---- handlers: (request) -> (status, body) -------------------------------------------------
    def health(self, req):
        return 200, {"ok": True}

    def healthz(self, req):
        """Liveness and readiness: both stores answer a query."""
        out = {"ok": True}
        try:
            self.db.one("SELECT 1")
            out["db"] = "ok"
        except Exception as e:
            out["ok"], out["db"] = False, type(e).__name__
        try:
            self.store.has_subject("-")
            out["profile_db"] = "ok"
        except Exception as e:
            out["ok"], out["profile_db"] = False, type(e).__name__
        return (200 if out["ok"] else 503), out

    def providers(self, req):
        out = [{"id": p.id, "name": p.name} for p in self.cfg.providers.values()]
        if self.cfg.dev_login:
            out.append({"id": "dev", "name": "Development login"})
        if self.cfg.guest_login:
            out.append({"id": "guest", "name": "Guest"})
        if self.cfg.owner_pass_hash:
            out.append({"id": "owner", "name": "Owner access"})
        return 200, {"providers": out}

    def owner_login(self, req):
        """POST /api/auth/owner {passphrase}: only with MC_OWNER_PASS_HASH set; rate-limited."""
        if not self.cfg.owner_pass_hash:
            raise HTTPError(404, "not found")
        wait = self.owner_limit.check(req.client or "-")
        if wait:
            mclog.emit("server.auth.owner", mclog.WARNING, outcome="rate_limited", retry_after=wait)
            raise HTTPError(429, "too many attempts; try again later", retry_after=wait)
        ok = owner.verify(str(req.body.get("passphrase") or ""), self.cfg.owner_pass_hash)
        mclog.emit("server.auth.owner", mclog.INFO if ok else mclog.WARNING, outcome="ok" if ok else "refused")
        if not ok:
            raise HTTPError(401, "passphrase not accepted")
        return 200, self._signed_in("owner", {"sub": "owner"})

    def dev_login(self, req):
        if not self.cfg.dev_login:
            raise HTTPError(404, "not found")
        sub = str(req.body.get("subject") or "dev")
        if not re.match(r"^[\w.@-]{1,64}$", sub):
            raise HTTPError(400, "subject: letters, digits and ._@- only")
        return 200, self._signed_in("dev", {"sub": sub, "email": req.body.get("email")})

    def guest_login(self, req):
        """POST /api/auth/guest: only with MC_GUEST_LOGIN on; every call makes a new private account."""
        if not self.cfg.guest_login:
            raise HTTPError(404, "not found")
        mclog.emit("server.auth.guest", mclog.INFO, outcome="ok")
        return 200, self._signed_in("guest", {"sub": "g-" + secrets.token_hex(16)})

    def auth_start(self, req, pid):
        try:
            return 200, self.oidc.start(pid, req.body.get("redirect_uri"))
        except AuthError as e:
            raise HTTPError(400, str(e))

    def auth_callback(self, req, pid):
        p = dict(req.query, **(req.form or {}))
        if p.get("error"):
            raise HTTPError(400, "sign-in refused by %s: %s" % (pid, p["error"]))
        try:
            claims = self.oidc.finish_with_code(pid, p.get("state"), p.get("code"))
        except AuthError as e:
            raise HTTPError(401, str(e))
        out = self._signed_in(pid, claims)
        if self.cfg.ui_url:
            return 303, {"_redirect": self.cfg.ui_url + "#token=" + urllib.parse.quote(out["token"])}
        return 200, out

    def auth_id_token(self, req, pid):
        try:
            claims = self.oidc.finish_with_id_token(pid, req.body.get("state"), req.body.get("id_token"))
        except AuthError as e:
            raise HTTPError(401, str(e))
        return 200, self._signed_in(pid, claims)

    def logout(self, req):
        self.db.x("DELETE FROM auth_session WHERE token_hash = ?", (_hash(req.headers["Authorization"][7:].strip()),))
        return 200, {"ok": True}

    def me(self, req):
        return 200, self._me(req.account["id"])

    # ---- birth data --------------------------------------------------------------------------
    def geocode(self, req):
        q = (req.query.get("q") or "").strip()
        if not q:
            raise HTTPError(400, "q is required")
        try:
            limit = max(1, min(20, int(req.query.get("limit") or 8)))
        except ValueError:
            raise HTTPError(400, "limit: a number from 1 to 20")
        try:
            return 200, {"results": self.geo.search(q, limit=limit)}
        except geo_mod.GeoError as e:
            raise HTTPError(502, str(e))

    def _birth(self, aid):
        """The birth data as the profile holds it (subject.birth.*, its one store), in the record's field
        names, or None. The record-only fields (geocoder, country_code, updated_at) come from the table."""
        prof = self._profile_values(aid)
        if prof.get("subject.birth.date") is None:
            return None
        out = {f: prof.get(k) for k, f in BIRTH_KEY_FIELDS.items()}
        row = self.db.one("SELECT * FROM birth WHERE account_id = ?", (aid,))
        out.update({f: (row[f] if row is not None else None) for f in BIRTH_RECORD_ONLY})
        out["version"] = out["version"] or 1
        return out

    def get_birth(self, req):
        b = self._birth(req.account["id"])
        if b is None:
            raise HTTPError(404, "no birth data yet")
        return 200, b

    def _birth_place(self, place):
        """{geonameid} | {query} | {lat, lon, name?} -> a place with its IANA zone."""
        if place.get("geonameid") is not None:
            if not hasattr(self.geo, "get"):
                raise HTTPError(400, "place.geonameid needs the geonames geocoder")
            pl = self.geo.get(place["geonameid"])
            if pl is None:
                raise HTTPError(422, "no place with geonameid %r" % place["geonameid"])
        elif place.get("lat") is not None and place.get("lon") is not None:
            try:
                lat, lon = float(place["lat"]), float(place["lon"])
            except (TypeError, ValueError):
                raise HTTPError(400, "place.lat and place.lon must be numbers")
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise HTTPError(400, "place.lat / place.lon out of range")
            pl = {"name": place.get("name") or "%.4f, %.4f" % (lat, lon), "lat": lat, "lon": lon,
                  "country_code": place.get("country_code"), "tz": None, "source": "given"}
        elif place.get("query"):
            hits = self.geo.search(place["query"], limit=1)
            if not hits:
                raise HTTPError(422, "no place found for %r" % place["query"])
            pl = hits[0]
        else:
            raise HTTPError(400, "place: {geonameid}, {query} or {name, lat, lon}")
        if not pl.get("tz"):  # coordinates entered directly or by map pin, or a vendor geocoder's hit
            pl = dict(pl, tz=self.tz.zone(pl))
        return pl

    def put_birth(self, req):
        b = req.body
        try:
            born = dt.date.fromisoformat(b.get("date") or "")
        except (TypeError, ValueError):
            raise HTTPError(400, "date: YYYY-MM-DD")
        # the latest date it is anywhere on Earth now (UTC+14)
        if born > (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=14)).date():
            raise HTTPError(400, "date: a birth date cannot be in the future")
        t = b.get("time")
        if t is not None and not TIME_RE.match(str(t)):
            raise HTTPError(400, "time: HH:MM (local clock at the birth place), or null when unknown")
        fold, unc = self._time_options(b)
        source = b.get("time_source")
        if source is not None:
            self._time_source(source)
        place = b.get("place")
        if place in (None, {}):  # no place (D6): the date alone, or with a zone
            pl, tz = None, b.get("tz") or None
            if tz is not None:
                try:
                    birthtime.check_zone(tz)
                except birthtime.BirthTimeError as e:
                    raise HTTPError(400, str(e))
        else:
            if not isinstance(place, dict):
                raise HTTPError(400, "place: {geonameid}, {query} or {name, lat, lon}, or null when unknown")
            try:
                pl = self._birth_place(place)
            except geo_mod.GeoError as e:
                raise HTTPError(502, str(e))
            tz = pl["tz"]
        with self._birth_lock:
            rec, conv, res, meta, _ = self._save_birth(req.account, b["date"], t, pl, tz, b.get("utc_offset"), fold,
                                                       unc, source)
        out = dict(rec, chart=res["chart"], chart_level=res["chart_level"], charts=res["charts"],
                   jyotish=res["jyotish"], babylonian=res["babylonian"],
                   **{k: meta[k] for k in ("version", "time_source", "time_attested_at")})
        for k in ("shifted_time", "shifted_date", "candidates", "tzdata"):
            if k in conv:
                out[k] = conv[k]
        return 200, out

    @staticmethod
    def _time_options(b):
        fold = b.get("fold")
        if fold is not None and fold not in (0, 1):
            raise HTTPError(400, "fold: 0 (the earlier of a repeated hour) or 1 (the later)")
        unc = b.get("time_uncertainty_min")
        if unc is not None and (isinstance(unc, bool) or not isinstance(unc, (int, float)) or not unc >= 0
                                or unc == float("inf")):
            raise HTTPError(400, "time_uncertainty_min: a number of minutes, 0 or more, or null")
        return fold, unc

    @staticmethod
    def _time_source(source):
        if source not in birthrecord.TIME_SOURCES:
            raise HTTPError(400, "time_source: one of %s" % ", ".join(birthrecord.TIME_SOURCES))

    def _save_birth(self, account, date, t, pl, tz, utc_offset, fold, unc, source, note=None, compare=False):
        """One submission of the birth data, under _birth_lock: the profile take, the table row with its next
        version, the history and the readings. compare: count the sources that agree on the time.
        -> (the record, its time conversion, the readings' outcome, the record-only time fields, the record before)."""
        conv = {}
        if t is not None and (tz or utc_offset not in (None, "")):
            try:
                conv = birthtime.to_utc(date, t, tz, utc_offset=utc_offset, fold=fold)
            except birthtime.AmbiguousTime as e:
                raise HTTPError(409, str(e), reason="ambiguous_local_time", tz=tz, candidates=e.candidates,
                                place=pl)
            except (birthtime.BirthTimeError, ValueError) as e:
                raise HTTPError(400, str(e))
            if conv.get("utc") and conv["utc"] > dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"):
                raise HTTPError(400, "date and time: a birth cannot be in the future")
        pl = pl or {}
        rec = {"date": date, "time": t, "time_uncertainty_min": unc, "place_name": pl.get("name"), "lat": pl.get("lat"),
               "lon": pl.get("lon"), "tz": tz, "geocoder": pl.get("source"), "country_code": pl.get("country_code"),
               "geonameid": pl.get("geonameid"), "utc": conv.get("utc"), "utc_offset": conv.get("utc_offset"),
               "offset_source": conv.get("offset_source"), "time_check": conv.get("time_check")}
        subject, aid = account["subject_uid"], account["id"]
        old = self._birth(aid)
        # The profile's subject.birth.* take is the one store of the birth data and goes first: when the store
        # refuses it nothing is changed (the table, the readings and every reader keep the earlier data).
        at = now_iso()
        meta = {"version": old["version"] + 1 if old else 1, "time_source": source, "time_source_note": note,
                "time_attested_at": at if t is not None and source in birthrecord.RECORD_SOURCES else None,
                "time_sources": birthrecord.time_sources(old, rec, source) if compare else None}
        try:
            birth_oid = self.pipeline.birth_subject(subject, rec, at)
        except Exception as e:
            raise HTTPError(503, "birth data not saved: %s" % type(e).__name__)
        try:  # the birth takes are stored: the readings table follows them even when what comes after fails
            cols = ("date", "time", "time_uncertainty_min", "place_name", "lat", "lon", "tz", "geocoder", "country_code",
                    "updated_at", "geonameid", "utc", "utc_offset", "offset_source", "time_check", *meta)
            if old:
                birthrecord.supersede(self, aid, old, at)
            self.db.x("INSERT INTO birth(account_id, %s) VALUES (?,%s) ON CONFLICT (account_id) DO UPDATE SET %s"
                      % (", ".join(cols), ",".join("?" * len(cols)), ", ".join("%s = excluded.%s" % (c, c) for c in cols)),
                      (aid, rec["date"], t, unc, rec["place_name"], rec["lat"], rec["lon"], tz,
                       rec["geocoder"], rec["country_code"], at, rec["geonameid"], rec["utc"], rec["utc_offset"],
                       rec["offset_source"], rec["time_check"], *meta.values()))
            birthrecord.keep(self, aid, dict(rec, **meta), at)
            # the engines get the IANA zone for a plain reading, else the fixed offset that was applied
            try:
                res = self.pipeline.birth(subject, rec, engine_tz=birthtime.engine_tz(tz, conv) if conv else None, at=at,
                                          birth_observation=birth_oid, sources=meta["time_sources"])
            except Exception as e:
                res = {"chart": "failed: %s: %s" % (type(e).__name__, e), "chart_level": None}
            except SystemExit as e:  # the engine's argument checks exit
                res = {"chart": "failed: %s" % e, "chart_level": None}
            res.setdefault("jyotish", res["chart"])
            res.setdefault("charts", [])
            res.setdefault("babylonian", res["chart"])  # a failure outside the engines: no reading of this entry
            for m in ("jyotish", "babylonian"):  # a reading of the earlier birth data no longer holds
                if res[m] != "computed":
                    self.pipeline.clear_chart(subject, m, res[m])
            birthrecord.keep_charts(self, aid, meta["version"],
                                    {k: res.get(k) for k in ("jyotish", "babylonian", "watch")})
        finally:
            self.store.refresh_readings(subject)  # the readings table follows the birth data and the charts made from it
        return rec, conv, res, meta, old

    def post_birth_time(self, req):
        """POST /api/me/birth/time: a new time for the birth on record; the date and the place stay."""
        b, account = req.body, req.account
        t, source, note = b.get("time"), b.get("time_source"), b.get("note")
        if not TIME_RE.match(str(t)):
            raise HTTPError(400, "time: HH:MM (local clock at the birth place)")
        self._time_source(source)
        if note is not None:
            if not isinstance(note, str):
                raise HTTPError(400, "note: text")
            note = note[:2000]
        fold, unc = self._time_options(b)
        if unc is None and source in birthrecord.RECORD_SOURCES:
            unc = 5
        with self._birth_lock:
            cur = self._birth(account["id"])
            if cur is None:
                raise HTTPError(404, "no birth data yet")
            pl = None
            if cur["lat"] is not None:
                pl = {"name": cur["place_name"], "lat": cur["lat"], "lon": cur["lon"], "tz": cur["tz"],
                      "source": cur["geocoder"], "country_code": cur["country_code"], "geonameid": cur["geonameid"]}
            # an offset the person gave with the place stays with it; a looked-up one is looked up again
            offset = cur["utc_offset"] if cur["offset_source"] == "manual" else None
            before = sky._values(self, account)
            watch = birthrecord.charts_of(self, account["id"], cur["version"]).get("watch")
            _, _, res, meta, _ = self._save_birth(account, cur["date"], t, pl, cur["tz"], offset, fold, unc, source,
                                                  note=note, compare=True)
            changed = birthrecord.changes(before, sky._values(self, account), daily.local_date(self, account), watch,
                                          res.get("watch"))
            birth = self._birth(account["id"])
        return 200, {"birth": birth, "version": meta["version"], "jyotish": res["jyotish"],
                     "babylonian": res["babylonian"], "changes": changed}

    def get_birth_history(self, req):
        aid = req.account["id"]
        return 200, {"versions": birthrecord.versions(self, aid, self._birth(aid))}

    # ---- demographics (asked once; docs/modules/server.md, Demographics) ----------------------
    def put_demographics(self, req):
        """PUT /api/me/demographics {sex_at_birth, gender_identity}: the two answers of the "About you"
        screen, values as the Anima / Animus routing enums. Stored as subject.* keys, their one store."""
        b, vals = req.body, {}
        for f in DEMOGRAPHIC_FIELDS:
            v = b.get(f)
            if not isinstance(v, str) or v not in ENUMS[f]:
                raise HTTPError(400, "%s: one of %s" % (f, ", ".join(ENUMS[f])))
            vals[f] = v
        self._store_demographics(req.account["subject_uid"], vals)
        self.store.refresh_readings(req.account["subject_uid"])
        return 200, self._me(req.account["id"])

    def _store_demographics(self, subject, vals):
        """Write the given fields to the profile as subject.<field> key observations (no new subject take,
        so the birth take keeps its values), in one transaction."""
        at = now_iso()
        tag = secrets.token_hex(3)
        self.store.append_keys(subject, "subject", [
            ("subject." + f, v, {"observation_id": "subject-%s-%s-%s" % (f, at, tag), "observed_at": at,
                                 "rater": "self", "source": "in_app", "instrument": "about you"})
            for f, v in vals.items()])

    # ---- exams -------------------------------------------------------------------------------
    def exams(self, req):
        return 200, {"exams": catalogue()}

    def create_session(self, req):
        return 201, self.runner.create(req.account["id"], req.body.get("exams"))

    def get_session(self, req, sid):
        return 200, self.runner.state(req.account["id"], sid)

    def next_q(self, req, sid):
        return 200, self.runner.next_question(req.account["id"], sid)

    def post_answer(self, req, sid):
        return 200, self.runner.answer(req.account["id"], sid, req.body)

    def list_sessions(self, req):
        status = req.query.get("status", "open")
        return 200, self.runner.open_sessions(req.account["id"], None if status == "all" else status)

    def script(self, req, sid):
        return 200, self.runner.script(req.account["id"], sid)

    def put_answer(self, req, sid, exam, item):
        return 200, self.runner.save_answer(req.account["id"], sid, exam, item, req.body)

    def post_batch(self, req, sid):
        return 200, self.runner.save_batch(req.account["id"], sid, req.body)

    def put_cursor(self, req, sid):
        self.runner.set_cursor(req.account["id"], sid, req.body)
        return 204, {}

    def finish(self, req, sid):
        """open -> finishing -> scored. The first finish claims the session (one UPDATE ... WHERE
        status = 'open') and fixes its time in finished_at; a finish of a session left 'finishing' by
        an interrupted one runs the pipeline again with that time, and the pipeline skips what was
        stored. A second finish while one is running in this server gets 409."""
        aid, subject = req.account["id"], req.account["subject_uid"]
        with self._finishing_lock:
            if sid in self._finishing:
                raise HTTPError(409, "this exam session is being finished")
            row = self.runner.session(aid, sid)
            if row["status"] == "open":
                left = self.runner.remaining(aid, sid)
                if left:
                    raise HTTPError(409, "%d questions are still unanswered" % left, remaining=left)
                self.db.x("UPDATE exam_session SET status = 'finishing', finished_at = ? WHERE id = ? AND status = 'open'",
                          (now_iso(), sid))
                row = self.runner.session(aid, sid)
            if row["status"] != "finishing":
                raise HTTPError(409, "this exam session is already %s" % row["status"])
            self._finishing.add(sid)
        try:
            at = row["finished_at"]
            # Forward only: the session's answers feed its scorers; nothing of it is written back to the subject's
            # intake (an in-session demographic answer is scored in this session and nowhere else).
            # answers an earlier session gave that this one lacks (section 5, rule 4), read from the profile; from
            # the runner's copy only for a session finished before the profile kept its answers
            earlier = self.runner.earlier_answers(aid, sid, EARLIER_GROUPS, before=at,
                                                  profile=self._kept_answers(subject))
            before, _ = self._records_around(aid, subject, row)
            res = self.pipeline.run(subject, sid, self.runner.by_exam(aid, sid), self.runner.consistency_responses(aid, sid),
                                    at=at, earlier=earlier, seq=self.runner.sequence(row), prior_checks=before)
            # exam_session.consistency is written history: read only for a session finished before Da'at's session
            # records were kept in the profile (_session_record). A new session leaves it NULL (X21, statement 28),
            # unless the profile failed to keep the session's record: then the runner's copy is the only one.
            keep = res["consistency"] and sid not in self._subject_records(subject)
            self.db.x("UPDATE exam_session SET status = ?, consistency = ?, scored = ? WHERE id = ? AND status = 'finishing'",
                      ("scored", dumps(_without_answers(res["consistency"])) if keep else None,
                       dumps({"modules": res["scored"], "errors": res["errors"]}), sid))
        finally:
            with self._finishing_lock:
                self._finishing.discard(sid)
            # the readings table follows the takes the pipeline stored, even when what comes after them failed
            self.store.refresh_readings(subject)  # (it never raises)
        st = self.runner.state(aid, sid)
        st["scored_modules"] = res["scored"]
        st["not_scored"] = res["errors"]
        return 200, st

    def explain(self, req, sid):
        aid, subject = req.account["id"], req.account["subject_uid"]
        row = self.runner.session(aid, sid)
        check = self._session_record(aid, row) if row["status"] == "scored" else None
        text = str(req.body.get("text") or "").strip()
        if not check or not text:
            raise HTTPError(400, "give the divergence id and a short text")
        n = sum(1 for d in check["values"]["consistency.divergences"] if d.get("explanation")) + 1
        before, after = self._records_around(aid, subject, row)
        try:
            res = self.pipeline.explain(subject, sid, check, req.body.get("id"), text[:2000], n,
                                        before=before, after=after, finished_at=row["finished_at"])
        except KeyError as e:
            raise HTTPError(404, str(e))
        except IngestError as e:
            raise HTTPError(409, str(e))
        # the explanation is kept in the profile as a new session record; the runner's copy is written history
        # and is not written again (essence.md section 9: "exam_session.consistency stays as written history")
        self.store.refresh_readings(subject)  # Da'at's combined take is made again, so its readings are
        journal.add_entry(self.db, aid, text[:2000], "explanation", str(req.body.get("id")))
        return 200, self.runner.state(aid, sid)

    def _kept_answers(self, subject):
        """(session row, exam, prefixes) -> (answers {item: {answer}}, complete, observation id) of one carry-over
        group as the profile keeps that session's answers: on the sphere's take of the session, or on its answer
        set (essence.md section 5, rule 4); None when the profile keeps no answers of that session for the sphere
        (a session finished before step 0b). A group the take itself carried over is not its own: it counts as not
        answered there, as in the runner's copy. Complete: none of the group's items is in the observation's
        `unanswered` record."""
        from descent.passage import CARRIED_OVER, UNANSWERED
        cache = {}

        def kept(module):
            if module not in cache:
                cache[module] = [r for role in ("take", "responses") for r in self.store.records(subject, module, role)
                                 if (r["observation"] or {}).get(VERSION_FIELD) is not None]
            return cache[module]

        def lookup(row, exam, prefixes):
            g = group_rows(exam, prefixes)
            if g is None:
                return None
            module, inst, pre, codes = g
            sid = row["id"]
            mine = [r for r in kept(module)
                    if r["observation"].get("observation_id") in ("%s-%s" % (module, sid), "%s-%s-set" % (module, sid))
                    or r["observation"].get("session") == sid]
            if not mine:
                return None
            for r in mine:
                obs = r["observation"]
                if any(c.get("instrument") == inst and pre.startswith(str(c.get("items") or ""))
                       for c in obs.get(CARRIED_OVER) or []):
                    continue  # carried over into this take, not answered in its session
                own = {codes[c]: {"answer": v} for c, v in ((r.get("answers") or {}).get(inst) or {}).items()
                       if c in codes and v is not None}
                if own:
                    missing = set((obs.get(UNANSWERED) or {}).get(inst) or ()) & set(codes)
                    return own, not missing, obs.get("observation_id")
            return {}, False, None
        return lookup

    # ---- Da'at's session records (docs/design/essence.md section 5, C20) ---------------------------
    def _subject_records(self, subject):
        """session id -> the latest of Da'at's session records of that session in the profile."""
        return {r["observation"][creadings.SESSION]: r
                for r in creadings.latest_per_session(self.store.records(subject, "consistency"))}

    def _session_record(self, aid, row, records=None):
        """The session's consistency check, read from its latest session record in the profile. A session
        finished before the records were kept has none there: its check is the runner's copy of it."""
        if records is None:
            a = self.db.one("SELECT subject_uid FROM account WHERE id = ?", (aid,))
            records = self._subject_records(a["subject_uid"]) if a else {}
        rec = records.get(row["id"])
        # read as the runner's copy was read (sorted keys), so the combination is laid out as before
        return loads(dumps(rec)) if rec else loads(row["consistency"])

    def _records_around(self, aid, subject, row):
        """The session records of the account's other finished sessions, in the order they finished: (those
        finished before `row`, those finished after it)."""
        records = self._subject_records(subject)
        before, after = [], []
        rows = self.db.q("SELECT id, finished_at, consistency FROM exam_session WHERE account_id = ? AND id <> ? "
                         "AND status = 'scored'", (aid, row["id"]))
        for r in sorted(rows, key=lambda r: (r["finished_at"] or "", r["id"])):
            rec = self._session_record(aid, r, records)
            if rec:
                (before if (r["finished_at"] or "", r["id"]) < (row["finished_at"] or "", row["id"]) else after).append(rec)
        return before, after

    # ---- outputs -----------------------------------------------------------------------------
    def _snapshot(self, req, strict=False, local=False):
        """The profile as of ?as_of=; without it, local: as it stands on the account's local date."""
        if local and not req.query.get("as_of"):
            snap = daily.snapshot_on(self.store, req.account["subject_uid"], daily.local_date(self, req.account), strict)
        else:
            snap = self.store.snapshot(req.account["subject_uid"], req.query.get("as_of"), strict=strict)
        if snap is None:
            raise HTTPError(404, "the profile is empty: take an exam or enter birth data first")
        return snap

    def _profile_snapshot(self, account_id):
        a = self.db.one("SELECT subject_uid FROM account WHERE id = ?", (account_id,))
        return a and self.store.snapshot(a["subject_uid"], None, strict=False)

    def _profile_values(self, account_id):
        return ProfileStore.values_of(self._profile_snapshot(account_id))

    def _exam_reads(self):
        """The profile keys the exam items read to word or skip an item (`fills.by`, `profile_fill.key`,
        `prefill.profile_key`), read from the definitions once."""
        if self._reads is None:
            from exams import load_all
            keys = set()
            for exam in load_all().values():
                for it in exam.get("items") or []:
                    for field, name in (("fills", "by"), ("profile_fill", "key"), ("prefill", "profile_key")):
                        if (it.get(field) or {}).get(name):
                            keys.add(it[field][name])
            self._reads = keys
        return self._reads

    def _exam_profile_values(self, account_id):
        """The profile values the exam runner reads: the stored values, and, for a key an exam item reads that its home
        sphere works out when its vessel is opened (the registry holds it `passage`: the primitive pole a PASQB or a
        pasqbs item is worded from), the opened value. Only the homes of those keys are opened."""
        snap = self._profile_snapshot(account_id)  # one read for both the stored and the opened values
        out = ProfileStore.values_of(snap)
        reg = passage.registry_passages()
        worked = {k for k in self._exam_reads() if reg["held"].get(k) == "passage"}
        homes = {r["home"] for r in reg["passages"] if r["key"] in worked}
        if snap and homes:
            for b in passage.open_snapshot(snap, None, homes)["modules"].values():
                out.update({k: v for k, v in b["values"].items() if k in worked})
        return out

    def profile(self, req):
        return 200, outputs.profile_screen(self.store.snapshot(req.account["subject_uid"], req.query.get("as_of")))

    def insights(self, req):
        g = outputs.gathered(self._snapshot(req, local=True))
        return 200, outputs.insights_screen(outputs.insights_full(g))

    def writeup(self, req):
        g = outputs.gathered(self._snapshot(req, local=True))
        doc = outputs.writeup_doc(g)
        fmt = req.query.get("format", "json")
        if fmt == "md":
            return 200, {"_text": writeup.markdown(doc), "_type": "text/markdown; charset=utf-8"}
        if fmt == "html":
            return 200, {"_text": writeup.html_document(doc), "_type": "text/html; charset=utf-8"}
        return 200, outputs.writeup_screen(doc)

    def export(self, req):
        aid = req.account["id"]
        uid, as_of = req.account["subject_uid"], req.query.get("as_of")
        loose = self.store.snapshot(uid, as_of, strict=False)
        # an empty profile (a person with only conversations, say) still has an export: its profile parts are null
        g = outputs.gathered(loose) if loose else None
        ins = outputs.insights_full(g) if loose else None
        birth = self._birth(aid)
        sessions = []
        with self.runner._profile_once():  # the profile is read once for all the sessions, not once for each
            for s in self.db.q("SELECT * FROM exam_session WHERE account_id = ? ORDER BY created_at", (aid,)):
                sessions.append({"session_id": s["id"], "exams": loads(s["exams"]), "status": s["status"],
                                 "created_at": s["created_at"], "finished_at": s["finished_at"],
                                 "answers": [{"exam": e, "item": i, **a} for (e, i), a in self.runner.visible_answers(aid, s).items()]})
        # format 2 (docs/design/essence.md section 9): the snapshots carry each take's answers and extra
        # (snapshot schema_version 2), and `readings` lists the readings worked out at their passage
        return 200, {"format": EXPORT_FORMAT, "exported_at": now_iso(),
                     "account": self._me(aid), "birth": birth,
                     "profile": self.store.snapshot(uid, as_of, strict=True) if loose else None,
                     "profile_loose": loose, "readings": outputs.readings_block(g, loose) if loose else None,
                     "insights": ins, "writeup": outputs.writeup_doc(g, ins) if loose else None, "exam_sessions": sessions,
                     "settings": daily.settings_of(req.account),
                     "birth_history": birthrecord.versions(self, aid, birth),
                     "activity": [dict(r) for r in self.db.q("SELECT local_date, kind, ref, at FROM activity "
                                                             "WHERE account_id = ? ORDER BY at, kind, ref", (aid,))],
                     **journal.export(self.db, aid),
                     **push.export(self.db, aid), **homunculus.export(self, req.account)}

    def scene(self, req):
        """The soul viewport's scene: the visualizer resolver on the schema-valid snapshot, with the
        subject's own chart sphere as scene.armillary. Render parameters only: the resolver's explain and
        unresolved lists (inputs and values) stay out."""
        from visualizer.resolver.resolve import resolve
        snap = self._snapshot(req, strict=True, local=True)
        scene = resolve(snap, as_of=req.query.get("as_of"), armillary=self._sphere(req.account["id"]))
        return 200, {k: v for k, v in scene.items() if k not in ("explain", "unresolved")}

    def _sphere(self, account_id):
        """The chart sphere for the account's birth data (cached per birth), or None: no birth time, no
        Astrolog (MC_ASTROLOG), or a failed run, which is logged; the scene never fails on it."""
        from visualizer.astrofait import chart_sphere
        b = self._birth(account_id)  # the profile's subject.birth.*, as every other reader of the birth data
        if b is None:
            return None
        return chart_sphere.for_birth({k: b[k] for k in ("date", "time", "tz", "lat", "lon", "utc")},
                                      astrolog=self.cfg.astrolog or "", ephe=self.cfg.astrolog_ephe,
                                      cache_dir=self.cfg.sphere_cache)

    # ---- the day (daily.py, sky.py) ----------------------------------------------------------
    def today(self, req):
        return daily.today(self, req)

    def sky_card(self, req, kind):
        return sky.card(self, req, kind)

    def put_settings(self, req):
        return daily.put_settings(self, req)

    # ---- static files (the UI and the renderer, same origin) -------------------------------------
    def static(self, path):
        """-> (status, bytes, content type) or None when the path is not a static one."""
        if path in ("/", "/index.html"):
            return 302, HOME, None
        for prefix, root in STATIC_ROOTS.items():
            if path.startswith(prefix):
                rel = urllib.parse.unquote(path[len(prefix):]) or "index.html"
                full = os.path.realpath(os.path.join(root, rel))
                if not full.startswith(os.path.realpath(root) + os.sep) or not os.path.isfile(full):
                    return 404, b"not found", "text/plain; charset=utf-8"
                ext = os.path.splitext(full)[1].lower()
                ctype = TYPES.get(ext) or mimetypes.guess_type(full)[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype == "application/json":
                    ctype += "; charset=utf-8"
                with open(full, "rb") as f:
                    return 200, f.read(), ctype
        return None

    # ---- dispatch ----------------------------------------------------------------------------
    def dispatch(self, method, path, query, headers, body_bytes, content_type, client=None):
        rid = mclog.new_id("req")
        with mclog.run(rid):
            t0 = time.perf_counter()
            status, body, route, req = self._dispatch(method, path, query, headers, body_bytes, content_type, client)
            if mclog.enabled():
                acc = req.account if req is not None else None
                rec = {"method": method, "route": route or "unmatched", "status": status,
                       "query_keys": sorted(query) if query else None,
                       "in": mclog.summarise(req.body) if req is not None and req.body else None,
                       "out": mclog.summarise(body) if isinstance(body, dict) and "_text" not in body and "_stream" not in body else
                       ({"type": "text", "len": len(body.get("_text") or "")} if isinstance(body, dict) else None),
                       "subject": acc["subject_uid"] if acc else None,
                       "duration_ms": round((time.perf_counter() - t0) * 1000, 2)}
                if status >= 400 and isinstance(body, dict):
                    rec["error"] = mclog.scrub(body.get("error"))
                mclog.emit("server.request", mclog.WARNING if status >= 500 else mclog.INFO, **rec)
            return status, body

    def _dispatch(self, method, path, query, headers, body_bytes, content_type, client):
        req = Request(method, path, query, headers)
        req.client = client
        for m, pat, fn, auth in self.routes:
            mt = re.fullmatch(pat, path)
            if mt and m == method:
                break
        else:
            if any(re.fullmatch(pat, path) for _, pat, _, _ in self.routes):
                return 405, {"error": "method not allowed"}, None, None
            return 404, {"error": "not found"}, None, None
        try:
            if body_bytes:
                if "application/x-www-form-urlencoded" in (content_type or ""):
                    req.form = dict(urllib.parse.parse_qsl(body_bytes.decode("utf-8")))
                else:
                    try:
                        req.body = json.loads(body_bytes.decode("utf-8"))
                    except (ValueError, RecursionError):
                        raise HTTPError(400, "body must be JSON")
                    if not isinstance(req.body, dict):
                        raise HTTPError(400, "body must be a JSON object")
            if auth:
                req.account = self.authenticate(headers)
            st, out = fn(req, *mt.groups())
            return st, out, pat, req
        except HTTPError as e:
            return e.status, dict(e.extra, error=e.message), pat, req
        except RunnerError as e:
            return e.status, dict(getattr(e, "extra", {}), error=str(e)), pat, req
        except Exception as e:  # keep the server up; the detail goes to stderr
            traceback.print_exc()
            return 500, {"error": "internal error: %s" % type(e).__name__}, pat, req



class Request:
    def __init__(self, method, path, query, headers):
        self.method, self.path, self.query, self.headers = method, path, query, headers
        self.body, self.form, self.account, self.client = {}, None, None, None


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version = "examrunner/1"

        def _cors(self):
            origin = self.headers.get("Origin")
            if origin and (origin in app.cfg.cors_origins or "*" in app.cfg.cors_origins):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def _client(self):
            if app.cfg.trust_proxy and self.headers.get("X-Forwarded-For"):
                return self.headers["X-Forwarded-For"].split(",")[0].strip()
            return self.client_address[0]

        def _gzip(self, data, ctype):
            """Compress text and JSON over 1 KiB when the client accepts gzip (the scene carries the
            chart sphere, a few hundred KiB of numbers)."""
            if len(data) < 1024 or "gzip" not in (self.headers.get("Accept-Encoding") or ""):
                return data, False
            if not (ctype.startswith("text/") or "json" in ctype or "javascript" in ctype):
                return data, False
            return gzip.compress(data, 6), True

        def _static(self, u):
            if not app.cfg.serve_static or self.command not in ("GET", "HEAD") or u.path.startswith("/api/"):
                return False
            hit = app.static(u.path)
            if hit is None:
                return False
            status, data, ctype = hit
            self.send_response(status)
            if status == 302:
                self.send_header("Location", data)
                self.send_header("Content-Length", "0")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return True
            data, gz = self._gzip(data, ctype)
            self.send_header("Content-Type", ctype)
            if gz:
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if self.command == "GET":
                self.wfile.write(data)
            return True

        def _go(self):
            u = urllib.parse.urlsplit(self.path)
            if self._static(u):
                return
            n = int(self.headers.get("Content-Length") or 0)
            if n > (journal.MAX_IMPORT if u.path == journal.IMPORT_PATH else MAX_BODY):
                status, body = 413, {"error": "body too large"}
            else:
                raw = self.rfile.read(n) if n else b""
                status, body = app.dispatch(self.command, u.path, dict(urllib.parse.parse_qsl(u.query)), self.headers,
                                            raw, self.headers.get("Content-Type"), client=self._client())
            if "_redirect" in body:  # the sign-in callback's 303 carries the token: never cached on the way
                self.send_response(status)
                self.send_header("Location", body["_redirect"])
                self.send_header("Content-Length", "0")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            if status == 204:
                self.send_response(204)
                self.send_header("Cache-Control", "no-store")
                self._cors()
                self.end_headers()
                return
            if "_stream" in body:  # an iterable of strings, one chunk each
                self.protocol_version = "HTTP/1.1"
                self.send_response(status)
                self.send_header("Content-Type", body["_type"])
                self.send_header("Transfer-Encoding", "chunked")
                self.send_header("Connection", "close")
                self.send_header("Cache-Control", "no-store")
                self._cors()
                self.end_headers()
                for piece in body["_stream"]:
                    data = piece.encode("utf-8")
                    self.wfile.write(b"%x\r\n%s\r\n" % (len(data), data))
                self.wfile.write(b"0\r\n\r\n")
                return
            if "_text" in body:
                data, ctype = body["_text"].encode("utf-8"), body["_type"]
            else:
                data, ctype = json.dumps(body, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"
            self.send_response(status)
            if status == 429 and body.get("retry_after"):
                self.send_header("Retry-After", str(body["retry_after"]))
            data, gz = self._gzip(data, ctype)
            self.send_header("Content-Type", ctype)
            if gz:
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = _go

        def log_message(self, fmt, *args):
            # with JSON logging on, server.request records replace the plain access log
            if not getattr(app, "quiet", False) and not mclog.enabled():
                super().log_message(fmt, *args)

    return Handler


def serve(app, host=None, port=None):
    srv = ThreadingHTTPServer((host or app.cfg.host, app.cfg.port if port is None else port), make_handler(app))
    return srv
