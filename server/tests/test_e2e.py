"""End to end over HTTP: dev login -> birth data -> one full exam -> profile -> insights -> write-up.
Run from server/: python -m unittest discover -s tests -t . -v"""
import json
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
        self.assertIn("qcae.total", ex["profile"]["modules"]["qcae"]["values"])
        self.assertIn("jyotish.mahadasha", ex["profile"]["modules"]["jyotish"]["values"])
        self.assertEqual(len(ex["exam_sessions"][0]["answers"]), 31)


if __name__ == "__main__":
    unittest.main()
