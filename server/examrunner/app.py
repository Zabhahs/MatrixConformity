"""The HTTP API (standard library http.server). Routes: docs/modules/server.md, API."""
import datetime as dt
import hashlib
import json
import re
import secrets
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import writeup

from . import birthtime
from . import geo as geo_mod
from . import outputs
from .config import Config
from .db import DB, dumps, loads
from .oidc import OIDC, AuthError
from .pipeline import Pipeline, ProfileStore
from .runner import NotFound, Runner, RunnerError, catalogue, now_iso

MAX_BODY = 256 * 1024


class HTTPError(Exception):
    def __init__(self, status, message, **extra):
        super().__init__(message)
        self.status, self.message, self.extra = status, message, extra


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class App:
    def __init__(self, cfg=None, http=None, geo=None, tz=None):
        self.cfg = cfg or Config.from_env()
        self.db = DB(self.cfg.db_path)
        self.oidc = OIDC(self.cfg.providers, self.db, http)
        self.store = ProfileStore(self.cfg.profile_db_path)
        self.pipeline = Pipeline(self.store, self.cfg)
        self.runner = Runner(self.db, self.pipeline.decisions, self._profile_values)
        if geo is None or tz is None:
            g, t = geo_mod.make(self.cfg, http)
            geo, tz = geo or g, tz or t
        self.geo, self.tz = geo, tz
        self.routes = [
            ("GET", r"/api/health", self.health, False),
            ("GET", r"/api/auth/providers", self.providers, False),
            ("POST", r"/api/auth/dev", self.dev_login, False),
            ("POST", r"/api/auth/(google|apple)/start", self.auth_start, False),
            ("GET", r"/api/auth/(google|apple)/callback", self.auth_callback, False),
            ("POST", r"/api/auth/(google|apple)/callback", self.auth_callback, False),
            ("POST", r"/api/auth/(google|apple)/id-token", self.auth_id_token, False),
            ("POST", r"/api/auth/logout", self.logout, True),
            ("GET", r"/api/me", self.me, True),
            ("GET", r"/api/geocode", self.geocode, True),
            ("GET", r"/api/me/birth", self.get_birth, True),
            ("PUT", r"/api/me/birth", self.put_birth, True),
            ("GET", r"/api/exams", self.exams, True),
            ("POST", r"/api/exam-sessions", self.create_session, True),
            ("GET", r"/api/exam-sessions/([\w-]+)", self.get_session, True),
            ("GET", r"/api/exam-sessions/([\w-]+)/next", self.next_q, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/answers", self.post_answer, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/finish", self.finish, True),
            ("POST", r"/api/exam-sessions/([\w-]+)/explanations", self.explain, True),
            ("GET", r"/api/me/profile", self.profile, True),
            ("GET", r"/api/me/insights", self.insights, True),
            ("GET", r"/api/me/writeup", self.writeup, True),
            ("GET", r"/api/me/export", self.export, True),
        ]

    # ---- accounts ----------------------------------------------------------------------------
    def _account_for(self, provider, sub, email=None):
        row = self.db.one("SELECT account_id FROM identity WHERE provider = ? AND sub = ?", (provider, sub))
        if row:
            return row["account_id"]
        now = now_iso()
        with self.db.lock:
            cur = self.db.conn.execute("INSERT INTO account(subject_uid, email, created_at) VALUES (?,?,?)",
                                       ("u-" + secrets.token_hex(8), email, now))
            aid = cur.lastrowid
            self.db.conn.execute("INSERT INTO identity(provider, sub, account_id, email, created_at) VALUES (?,?,?,?,?)",
                                 (provider, sub, aid, email, now))
            self.db.conn.commit()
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
        if row is None or row["expires_at"] < dt.datetime.now(dt.timezone.utc).isoformat():
            raise HTTPError(401, "session unknown or expired")
        return row

    def _signed_in(self, provider, claims):
        aid = self._account_for(provider, claims["sub"], claims.get("email"))
        return {"token": self._new_session(aid), "account": self._me(aid)}

    def _me(self, aid):
        a = self.db.one("SELECT * FROM account WHERE id = ?", (aid,))
        ids = [r["provider"] for r in self.db.q("SELECT provider FROM identity WHERE account_id = ?", (aid,))]
        return {"subject_id": a["subject_uid"], "email": a["email"], "providers": ids,
                "birth_data": self.db.one("SELECT 1 FROM birth WHERE account_id = ?", (aid,)) is not None}

    # ---- handlers: (request) -> (status, body) -------------------------------------------------
    def health(self, req):
        return 200, {"ok": True}

    def providers(self, req):
        out = [{"id": p.id, "name": p.name} for p in self.cfg.providers.values()]
        if self.cfg.dev_login:
            out.append({"id": "dev", "name": "Development login"})
        return 200, {"providers": out}

    def dev_login(self, req):
        if not self.cfg.dev_login:
            raise HTTPError(404, "not found")
        sub = str(req.body.get("subject") or "dev")
        if not re.match(r"^[\w.@-]{1,64}$", sub):
            raise HTTPError(400, "subject: letters, digits and ._@- only")
        return 200, self._signed_in("dev", {"sub": sub, "email": req.body.get("email")})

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

    def get_birth(self, req):
        row = self.db.one("SELECT * FROM birth WHERE account_id = ?", (req.account["id"],))
        if row is None:
            raise HTTPError(404, "no birth data yet")
        return 200, {k: row[k] for k in row.keys() if k != "account_id"}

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
            dt.date.fromisoformat(b.get("date") or "")
        except ValueError:
            raise HTTPError(400, "date: YYYY-MM-DD")
        t = b.get("time")
        if t is not None and not re.match(r"^\d{2}:\d{2}$", str(t)):
            raise HTTPError(400, "time: HH:MM (local clock at the birth place), or null when unknown")
        fold = b.get("fold")
        if fold is not None and fold not in (0, 1):
            raise HTTPError(400, "fold: 0 (the earlier of a repeated hour) or 1 (the later)")
        try:
            pl = self._birth_place(b.get("place") or {})
        except geo_mod.GeoError as e:
            raise HTTPError(502, str(e))
        tz = pl["tz"]
        conv = {}
        if t is not None:
            try:
                conv = birthtime.to_utc(b["date"], t, tz, utc_offset=b.get("utc_offset"), fold=fold)
            except birthtime.AmbiguousTime as e:
                raise HTTPError(409, str(e), reason="ambiguous_local_time", tz=tz, candidates=e.candidates,
                                place=pl)
            except (birthtime.BirthTimeError, ValueError) as e:
                raise HTTPError(400, str(e))
        unc = b.get("time_uncertainty_min")
        rec = {"date": b["date"], "time": t, "time_uncertainty_min": unc, "place_name": pl["name"], "lat": pl["lat"],
               "lon": pl["lon"], "tz": tz, "geocoder": pl.get("source"), "country_code": pl.get("country_code"),
               "geonameid": pl.get("geonameid"), "utc": conv.get("utc"), "utc_offset": conv.get("utc_offset"),
               "offset_source": conv.get("offset_source"), "time_check": conv.get("time_check")}
        self.db.x("INSERT OR REPLACE INTO birth(account_id, date, time, time_uncertainty_min, place_name, lat, lon, tz, "
                  "geocoder, country_code, updated_at, geonameid, utc, utc_offset, offset_source, time_check) "
                  "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (req.account["id"], rec["date"], t, unc, rec["place_name"], rec["lat"], rec["lon"], tz,
                   rec["geocoder"], rec["country_code"], now_iso(), rec["geonameid"], rec["utc"], rec["utc_offset"],
                   rec["offset_source"], rec["time_check"]))
        subject = req.account["subject_uid"]
        # the engine gets the IANA zone for a plain reading, else the fixed offset that was applied
        run = dict(rec, tz=birthtime.engine_tz(tz, conv)) if conv else rec
        try:
            jy = self.pipeline.birth(subject, run)
        except Exception as e:
            jy = "failed: %s: %s" % (type(e).__name__, e)
        except SystemExit as e:  # the engine's argument checks exit
            jy = "failed: %s" % e
        self._birth_keys(subject, rec)
        out = dict(rec, jyotish=jy)
        for k in ("shifted_time", "shifted_date", "candidates", "tzdata"):
            if k in conv:
                out[k] = conv[k]
        return 200, out

    def _birth_keys(self, subject, rec):
        """subject.birth.* keys the pipeline's birth take does not carry (and tz, which it carries as
        the engine's zone when a fixed offset was applied), as key observations after that take."""
        at, tag = now_iso(), secrets.token_hex(3)

        def meta(key=""):
            return {"observation_id": "subject-birth%s-%s-%s" % (key, at, tag), "observed_at": at, "rater": "self",
                    "source": "in_app", "instrument": "birth data"}
        vals = {"subject.birth.tz": rec["tz"]}
        for k in ("geonameid", "utc", "utc_offset", "offset_source", "time_check"):
            if rec.get(k) is not None:
                vals["subject.birth." + k] = rec[k]
        if hasattr(self.store, "append_keys"):
            self.store.append_keys(subject, "subject", [(k, v, meta("-" + k.rsplit(".", 1)[1])) for k, v in vals.items()])
        else:
            self.store.append(subject, "subject", {"observation": meta("-keys"), "values": vals})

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

    def finish(self, req, sid):
        aid, subject = req.account["id"], req.account["subject_uid"]
        row = self.runner.session(aid, sid)
        if row["status"] != "open":
            raise HTTPError(409, "this exam session is already %s" % row["status"])
        res = self.pipeline.run(subject, sid, self.runner.by_exam(sid), self.runner.consistency_responses(sid))
        self.db.x("UPDATE exam_session SET status = ?, finished_at = ?, consistency = ?, scored = ? WHERE id = ?",
                  ("scored", now_iso(), dumps(res["consistency"]) if res["consistency"] else None,
                   dumps({"modules": res["scored"], "errors": res["errors"]}), sid))
        st = self.runner.state(aid, sid)
        st["scored_modules"] = res["scored"]
        st["not_scored"] = res["errors"]
        return 200, st

    def explain(self, req, sid):
        aid = req.account["id"]
        row = self.runner.session(aid, sid)
        check = loads(row["consistency"])
        text = str(req.body.get("text") or "").strip()
        if not check or not text:
            raise HTTPError(400, "give the divergence id and a short text")
        n = sum(1 for d in check["values"]["consistency.divergences"] if d.get("explanation")) + 1
        try:
            res = self.pipeline.explain(req.account["subject_uid"], sid, check, req.body.get("id"), text[:2000], n)
        except KeyError as e:
            raise HTTPError(404, str(e))
        self.db.x("UPDATE exam_session SET consistency = ? WHERE id = ?", (dumps(res), sid))
        return 200, self.runner.state(aid, sid)

    # ---- outputs -----------------------------------------------------------------------------
    def _snapshot(self, req, strict=False):
        snap = self.store.snapshot(req.account["subject_uid"], req.query.get("as_of"), strict=strict)
        if snap is None:
            raise HTTPError(404, "the profile is empty: take an exam or enter birth data first")
        return snap

    def _profile_values(self, account_id):
        a = self.db.one("SELECT subject_uid FROM account WHERE id = ?", (account_id,))
        snap = a and self.store.snapshot(a["subject_uid"], None, strict=False)
        out = {}
        for b in (snap or {}).get("modules", {}).values():
            out.update(b.get("values") or {})
        return out

    def profile(self, req):
        return 200, outputs.profile_screen(self.store.snapshot(req.account["subject_uid"], req.query.get("as_of")))

    def insights(self, req):
        g = outputs.gathered(self._snapshot(req))
        return 200, outputs.insights_screen(outputs.insights_full(g))

    def writeup(self, req):
        g = outputs.gathered(self._snapshot(req))
        doc = outputs.writeup_doc(g)
        fmt = req.query.get("format", "json")
        if fmt == "md":
            return 200, {"_text": writeup.markdown(doc), "_type": "text/markdown; charset=utf-8"}
        if fmt == "html":
            return 200, {"_text": writeup.html_document(doc), "_type": "text/html; charset=utf-8"}
        return 200, outputs.writeup_screen(doc)

    def export(self, req):
        aid = req.account["id"]
        loose = self._snapshot(req)
        g = outputs.gathered(loose)
        ins = outputs.insights_full(g)
        birth = self.db.one("SELECT * FROM birth WHERE account_id = ?", (aid,))
        sessions = []
        for s in self.db.q("SELECT * FROM exam_session WHERE account_id = ? ORDER BY created_at", (aid,)):
            sessions.append({"session_id": s["id"], "exams": loads(s["exams"]), "status": s["status"],
                             "created_at": s["created_at"], "finished_at": s["finished_at"],
                             "answers": [{"exam": e, "item": i, **a} for (e, i), a in self.runner.answers(s["id"]).items()]})
        return 200, {"format": "matrixconformity-export/1", "exported_at": now_iso(),
                     "account": self._me(aid), "birth": dict(birth) if birth else None,
                     "profile": self.store.snapshot(req.account["subject_uid"], req.query.get("as_of"), strict=True),
                     "profile_loose": loose, "insights": ins, "writeup": outputs.writeup_doc(g, ins),
                     "exam_sessions": sessions}

    # ---- dispatch ----------------------------------------------------------------------------
    def dispatch(self, method, path, query, headers, body_bytes, content_type):
        req = Request(method, path, query, headers)
        for m, pat, fn, auth in self.routes:
            mt = re.fullmatch(pat, path)
            if mt and m == method:
                break
        else:
            if any(re.fullmatch(pat, path) for _, pat, _, _ in self.routes):
                return 405, {"error": "method not allowed"}
            return 404, {"error": "not found"}
        try:
            if body_bytes:
                if "application/x-www-form-urlencoded" in (content_type or ""):
                    req.form = dict(urllib.parse.parse_qsl(body_bytes.decode("utf-8")))
                else:
                    try:
                        req.body = json.loads(body_bytes.decode("utf-8"))
                    except ValueError:
                        raise HTTPError(400, "body must be JSON")
                    if not isinstance(req.body, dict):
                        raise HTTPError(400, "body must be a JSON object")
            if auth:
                req.account = self.authenticate(headers)
            return fn(req, *mt.groups())
        except HTTPError as e:
            return e.status, dict(e.extra, error=e.message)
        except RunnerError as e:
            return e.status, {"error": str(e)}
        except Exception as e:  # keep the server up; the detail goes to stderr
            traceback.print_exc()
            return 500, {"error": "internal error: %s" % type(e).__name__}



class Request:
    def __init__(self, method, path, query, headers):
        self.method, self.path, self.query, self.headers = method, path, query, headers
        self.body, self.form, self.account = {}, None, None


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version = "examrunner/1"

        def _cors(self):
            origin = self.headers.get("Origin")
            if origin and (origin in app.cfg.cors_origins or "*" in app.cfg.cors_origins):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def _go(self):
            u = urllib.parse.urlsplit(self.path)
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                status, body = 413, {"error": "body too large"}
            else:
                raw = self.rfile.read(n) if n else b""
                status, body = app.dispatch(self.command, u.path, dict(urllib.parse.parse_qsl(u.query)), self.headers,
                                            raw, self.headers.get("Content-Type"))
            if "_redirect" in body:
                self.send_response(status)
                self.send_header("Location", body["_redirect"])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if "_text" in body:
                data, ctype = body["_text"].encode("utf-8"), body["_type"]
            else:
                data, ctype = json.dumps(body, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = _go

        def log_message(self, fmt, *args):
            if not getattr(app, "quiet", False):
                super().log_message(fmt, *args)

    return Handler


def serve(app, host=None, port=None):
    srv = ThreadingHTTPServer((host or app.cfg.host, app.cfg.port if port is None else port), make_handler(app))
    return srv
