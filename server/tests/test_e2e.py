"""End to end over HTTP: dev login -> birth data -> one full exam -> profile -> insights -> write-up.
Run from server/: python -m unittest discover -s tests -t . -v"""
import gzip
import json
import os
import re
import threading
import unittest
import urllib.error
import urllib.request

from tests import helpers as H
from examrunner.app import App, serve

DIGIT = re.compile(r"\d")


def pick(q, n):
    """A deterministic answer for any question the runner presents."""
    r = q["response"]
    if r.get("options"):
        return r["options"][n % len(r["options"])]["value"]
    t = r["type"]
    if t in ("integer", "number", "unanchored"):
        lo, hi = r.get("min", 0), r.get("max", 20)
        return int(lo + (n * 7) % (hi - lo + 1))
    return {"date": "2000-01-01", "time": "12:00"}.get(t, "an answer")


class Client:
    def __init__(self, base):
        self.base, self.token = base, None

    def __call__(self, method, path, body=None, raw=False):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        try:
            with urllib.request.urlopen(req) as r:
                text = r.read().decode()
                return r.status, (text if raw else json.loads(text))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode())


class EndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = App(H.config(cls.tmp.name), http=H.FakeHTTP())
        cls.app.quiet = True
        cls.srv = serve(cls.app, "127.0.0.1", 0)
        cls.th = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.th.start()
        cls.c = Client("http://127.0.0.1:%d" % cls.srv.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.app.db.close()
        cls.tmp.cleanup()

    def test_flow(self):
        c = self.c
        st, out = c("POST", "/api/auth/dev", {"subject": "e2e"})
        self.assertEqual(st, 200, out)
        c.token = out["token"]

        # birth data, geocoded through the static provider; the Jyotish stub driver computes the chart
        st, g = c("GET", "/api/geocode?q=Seattle")
        self.assertEqual(g["results"][0]["lat"], 47.6)
        st, b = c("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15,
                                           "place": {"query": "Seattle"}})
        self.assertEqual(st, 200, b)
        self.assertEqual(b["tz"], "America/Los_Angeles")
        self.assertEqual(b["jyotish"], "computed")

        # one full exam: QCAE, all 31 items
        st, xs = c("POST", "/api/exam-sessions", {"exams": ["qcae"]})
        self.assertEqual(st, 201, xs)
        sid = xs["session_id"]
        st, nxt = c("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            self.assertNotIn("score", json.dumps(q).lower())
            st, nxt = c("POST", "/api/exam-sessions/%s/answers" % sid, {"exam": q["exam"], "item": q["item"], "answer": pick(q, n)})
            self.assertEqual(st, 200, nxt)
            n += 1
        self.assertEqual(n, 31)
        st, fin = c("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(fin["scored_modules"], ["qcae"])
        self.assertEqual(fin["not_scored"], {})

        # profile screen: modules and dates, no values
        st, prof = c("GET", "/api/me/profile")
        self.assertEqual(set(prof["modules"]) >= {"qcae", "jyotish", "consistency", "subject"}, True, prof)
        self.assertNotIn("values", json.dumps(prof))

        # insights screen: words, no strength / rank / inputs
        st, ins = c("GET", "/api/me/insights")
        self.assertEqual(st, 200, ins)
        items = [a for g in ins["groups"].values() for a in g]
        self.assertTrue(items)
        for a in items:
            for k in ("strength", "rank", "fidelity", "inputs", "routes", "basis"):
                self.assertNotIn(k, a)

        # write-up: JSON for the screen, Markdown and HTML
        st, wu = c("GET", "/api/me/writeup")
        ids = [s["id"] for s in wu["sections"]]
        self.assertIn("qcae", ids)
        self.assertIn("timing", ids)
        st, md = c("GET", "/api/me/writeup?format=md", raw=True)
        self.assertTrue(md.startswith("# Write-up, "))
        self.assertIn("## Empathy (QCAE)", md)
        st, html = c("GET", "/api/me/writeup?format=html", raw=True)
        self.assertIn("<h2>Empathy (QCAE)</h2>", html)
        qcae = next(s for s in wu["sections"] if s["id"] == "qcae")
        for b in qcae["blocks"]:
            self.assertEqual(DIGIT.findall(b["text"]), [], b["text"])

        # the JSON export carries the scores
        st, ex = c("GET", "/api/me/export")
        self.assertEqual(st, 200)
        # a QCAE take stores its answers only (group 3): the export's readings block carries the scores, and the removed
        # qcae.total is nowhere
        self.assertEqual(ex["profile"]["modules"]["qcae"]["values"], {})
        self.assertIn("qcae.cognitive", ex["readings"])
        self.assertNotIn("qcae.total", ex["readings"])
        # a chart take stores no dated reading (X17 of docs/OPEN-ITEMS.md): the export's readings block gives it
        self.assertNotIn("jyotish.mahadasha", ex["profile"]["modules"]["jyotish"]["values"])
        self.assertIn("jyotish.mahadasha", ex["readings"])
        self.assertEqual(len(ex["exam_sessions"][0]["answers"]), 31)



class RawClient(Client):
    """Also reads headers and non-JSON bodies, and does not follow redirects."""

    def raw(self, method, path, body=None, headers=None):
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        op = urllib.request.build_opener(NoRedirect)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json", **(headers or {})})
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        try:
            with op.open(req) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()


class LiveUI(unittest.TestCase):
    """The calls ui/prototype/js/live.js makes, in its order, over a real socket: the UI and the
    renderer from the same origin, owner access, birth data from a chosen place candidate, two exams
    with ask-once, divergence explanations, and every results screen. Logging on, to a file."""
    PASS = "owner passphrase for the test"

    @classmethod
    def setUpClass(cls):
        import tempfile
        import mclog
        from examrunner import owner
        cls.tmp = tempfile.TemporaryDirectory()
        cfg = H.config(cls.tmp.name)
        cfg.dev_login = False
        cfg.owner_pass_hash = owner.make_hash(cls.PASS, iterations=1000)
        cfg.owner_rate = (3, 60)
        cls.log = os.path.join(cls.tmp.name, "mc.log")
        cls.env = {k: os.environ.pop(k, None) for k in ("MC_LOG_LEVEL", "MC_LOG_FILE", "MC_LOG_DEBUG")}
        mclog.configure(level="INFO", dest=cls.log, force=True)
        cls.app = App(cfg, http=H.FakeHTTP())
        cls.app.quiet = True
        cls.srv = serve(cls.app, "127.0.0.1", 0)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.c = RawClient("http://127.0.0.1:%d" % cls.srv.server_address[1])

    @classmethod
    def tearDownClass(cls):
        import mclog
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.app.db.close()
        for k, v in cls.env.items():
            if v is not None:
                os.environ[k] = v
        mclog.configure(force=True)
        cls.tmp.cleanup()

    def test_1_static_same_origin(self):
        c = self.c
        st, h, _ = c.raw("GET", "/")
        self.assertEqual((st, h["Location"]), (302, "/ui/prototype/live.html"))
        st, h, body = c.raw("GET", "/ui/prototype/live.html")
        self.assertEqual(st, 200)
        self.assertTrue(h["Content-Type"].startswith("text/html"))
        self.assertIn(b"js/live.js", body)
        for path in ("/ui/prototype/js/live.js", "/ui/prototype/js/soul.js", "/modules/visualizer/renderer/embed.js",
                     "/modules/visualizer/renderer/renderer.js"):
            st, h, _ = c.raw("GET", path)
            self.assertEqual(st, 200, path)
            self.assertTrue(h["Content-Type"].startswith("text/javascript"), (path, h["Content-Type"]))
        st, h, _ = c.raw("GET", "/modules/visualizer/shaders/ps1_vertex.glsl")
        self.assertEqual(st, 200)
        self.assertTrue(h["Content-Type"].startswith("text/plain"))
        st, h, body = c.raw("GET", "/modules/visualizer/renderer/renderer.js", headers={"Accept-Encoding": "gzip"})
        self.assertEqual((st, h.get("Content-Encoding")), (200, "gzip"))
        self.assertIn(b"createRenderer", gzip.decompress(body))
        st, _, _ = c.raw("GET", "/ui/prototype/index.html")  # the demo still loads
        self.assertEqual(st, 200)
        for bad in ("/ui/prototype/%2e%2e/%2e%2e/server/examrunner/app.py", "/ui/prototype/..%2f..%2fREADME.md",
                    "/modules/visualizer/maps/forms.json", "/server/examrunner/app.py"):
            st, _, _ = c.raw("GET", bad)
            self.assertEqual(st, 404, bad)
        st, h, body = c.raw("GET", "/healthz")
        self.assertEqual((st, json.loads(body)), (200, {"ok": True, "db": "ok", "profile_db": "ok"}))

    def test_2_flow(self):
        c = self.c
        # sign-in screen: providers, then owner access (dev login is off here)
        st, prov = c("GET", "/api/auth/providers")
        ids = [p["id"] for p in prov["providers"]]
        self.assertIn("owner", ids)
        self.assertNotIn("dev", ids)
        st, out = c("POST", "/api/auth/dev", {"subject": "x"})
        self.assertEqual(st, 404)
        st, out = c("POST", "/api/auth/owner", {"passphrase": self.PASS})
        self.assertEqual(st, 200, out)
        c.token = out["token"]
        st, me = c("GET", "/api/me")
        self.assertEqual((st, me["providers"], me["birth_data"]), (200, ["owner"], False))

        # birth screen: search, choose a candidate, save
        st, g = c("GET", "/api/geocode?limit=8&q=Seat")
        cand = g["results"][0]
        place = {"geonameid": cand["geonameid"]} if cand.get("geonameid") is not None else {"query": cand["name"]}
        st, b = c("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": place})
        self.assertEqual(st, 200, b)
        self.assertEqual(b["tz"], "America/Los_Angeles")
        st, b2 = c("GET", "/api/me/birth")
        self.assertEqual(b2["place_name"], cand["name"])

        # exams screen, then the runner: QCAE and SOI-R in one session
        st, ex = c("GET", "/api/exams")
        self.assertTrue({"qcae", "soir"} <= {x["id"] for x in ex["exams"]})
        st, xs = c("POST", "/api/exam-sessions", {"exams": ["qcae", "soir"]})
        sid = xs["session_id"]
        st, state = c("GET", "/api/exam-sessions/" + sid)
        self.assertEqual(state["status"], "open")
        st, nxt = c("GET", "/api/exam-sessions/%s/next" % sid)
        n = 0
        while not nxt["done"]:
            q = nxt["question"]
            for k in ("exam", "item", "text", "response", "exam_title"):
                self.assertIn(k, q)
            body = {"exam": q["exam"], "item": q["item"]}
            if n == 5:
                body["skip"] = True
            else:
                body["answer"] = pick(q, n)
            st, nxt = c("POST", "/api/exam-sessions/%s/answers" % sid, body)
            self.assertEqual(st, 200, nxt)
            n += 1
        self.assertEqual(n, 40)
        st, fin = c("POST", "/api/exam-sessions/%s/finish" % sid)
        self.assertEqual(st, 200, fin)
        self.assertEqual(sorted(fin["scored_modules"]), ["qcae", "soir"])
        self.assertTrue(fin["follow_ups"], "the alternating answers diverge")
        for f in fin["follow_ups"]:
            self.assertEqual(re.findall(r"\d+%", f["text"]), [])
        st, after = c("POST", "/api/exam-sessions/%s/explanations" % sid,
                      {"id": fin["follow_ups"][0]["id"], "text": "Both are true in different settings."})
        self.assertEqual(st, 200, after)
        self.assertEqual(after["follow_ups"][0]["explanation"], "Both are true in different settings.")

        # results screens: words only
        st, ins = c("GET", "/api/me/insights")
        self.assertEqual(st, 200)
        for a in (a for g in ins["groups"].values() for a in g):
            for k in ("strength", "rank", "fidelity", "inputs", "routes", "basis"):
                self.assertNotIn(k, a)
        st, wu = c("GET", "/api/me/writeup")
        self.assertIn("soir", [s["id"] for s in wu["sections"]])
        for s in wu["sections"]:
            if s["id"] in ("qcae", "soir"):
                for b in s["blocks"]:
                    self.assertEqual(DIGIT.findall(b["text"]), [], b["text"])
        st, md = c("GET", "/api/me/writeup?format=md", raw=True)
        self.assertTrue(md.startswith("# Write-up, "))
        st, sc = c("GET", "/api/me/scene")
        self.assertEqual(st, 200, sc)
        for k in ("sky", "form", "motion", "style", "clarity"):
            self.assertIn(k, sc)
        self.assertNotIn("explain", sc)
        self.assertNotIn("unresolved", sc)
        # the real sky: the viewer's place is the birth place; the armillary is the subject's own chart
        # sphere when the headless Astrolog is built (H.ASTROLOG), else null (the renderer's fallback rings)
        self.assertEqual(sc["sky"]["observer"], {"lat": 47.6, "lon": -122.3, "tz": "America/Los_Angeles"})
        self.assertIn("armillary", sc)
        if H.ASTROLOG:
            self.assertEqual(len(sc["armillary"]["objects"]), 11)
            self.assertEqual(len(sc["armillary"]["glyphs"]["objects"]), 11)
        else:
            self.assertIsNone(sc["armillary"])
        self.assertEqual(set(sc["style"]["time_of_day"]), {"day", "golden", "night"})
        st, prof = c("GET", "/api/me/profile")
        self.assertTrue({"qcae", "soir", "subject", "consistency"} <= set(prof["modules"]))
        st, exp = c("GET", "/api/me/export")
        self.assertIn("soir.global", exp["readings"])  # worked out from the SOI-R answers (group 3)
        st, _ = c("POST", "/api/auth/logout")
        st, _ = c("GET", "/api/me")
        self.assertEqual(st, 401)

    def test_3_owner_rate_limit(self):
        c = RawClient(self.c.base)
        codes = [c.raw("POST", "/api/auth/owner", {"passphrase": "not it"})[0] for _ in range(5)]
        self.assertEqual(codes[-1], 429, codes)
        st, h, body = c.raw("POST", "/api/auth/owner", {"passphrase": self.PASS})
        self.assertEqual(st, 429)  # limited even with the right passphrase until the window passes
        self.assertTrue(int(h["Retry-After"]) > 0)

    def test_4_logs(self):
        """JSON lines with run id, stage, keys and counts, duration; no answers or personal data."""
        with open(self.log, encoding="utf-8") as f:
            text = f.read()
        recs = [json.loads(l) for l in text.splitlines() if l.strip()]
        stages = {r["stage"] for r in recs}
        for s in ("server.request", "pipeline.run", "pipeline.consistency", "consistency.check", "qcae.score",
                  "soir.score", "profile.ingest", "descent.gather", "insights.run", "writeup.build",
                  "resolver.resolve", "resolver.sky", "pipeline.birth", "server.auth.owner", "astrofait.sphere"):
            self.assertIn(s, stages)
        for r in recs:
            self.assertIn("run_id", r)
            if r["stage"] != "server.auth.owner":
                self.assertIn("duration_ms", r, r)
        run = next(r for r in recs if r["stage"] == "pipeline.run")
        self.assertTrue(run["run_id"].startswith("xs-"))
        self.assertTrue(run["parent_id"].startswith("req-"))
        for secret in ("Seattle", "1990-01-01", "Both are true", self.PASS, "not it", "Strongly"):
            self.assertNotIn(secret, text)


class GuestAccess(unittest.TestCase):
    """'Continue as guest' beside owner access: each guest gets its own account; off -> 404."""

    def _serve(self, tmp, guest):
        from examrunner import owner
        cfg = H.config(tmp)
        cfg.dev_login, cfg.guest_login = False, guest
        cfg.owner_pass_hash = owner.make_hash("owner passphrase for the test", iterations=1000)
        app = App(cfg, http=H.FakeHTTP())
        app.quiet = True
        srv = serve(app, "127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(app.db.close)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return "http://127.0.0.1:%d" % srv.server_address[1]

    def test_guest_and_owner(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = self._serve(tmp, True)
            c = RawClient(base)
            st, prov = c("GET", "/api/auth/providers")
            self.assertTrue({"guest", "owner"} <= {p["id"] for p in prov["providers"]})
            accounts = []
            for _ in range(2):
                g = RawClient(base)
                st, out = g("POST", "/api/auth/guest", {})
                self.assertEqual(st, 200, out)
                g.token = out["token"]
                st, me = g("GET", "/api/me")
                self.assertEqual((st, me["providers"]), (200, ["guest"]))
                accounts.append(me["subject_id"])
            self.assertNotEqual(accounts[0], accounts[1])
            st, out = c("POST", "/api/auth/owner", {"passphrase": "owner passphrase for the test"})
            self.assertEqual(st, 200, out)

    def test_guest_off(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            c = RawClient(self._serve(tmp, False))
            st, prov = c("GET", "/api/auth/providers")
            self.assertNotIn("guest", {p["id"] for p in prov["providers"]})
            st, _ = c("POST", "/api/auth/guest", {})
            self.assertEqual(st, 404)


if __name__ == "__main__":
    unittest.main()
