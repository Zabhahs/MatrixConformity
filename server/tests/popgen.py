"""A generated population, driven through the app's own request entry (App.dispatch): the people of
modules/polar/synth.py (population(n, seed): their About-you answers, their sessions and the answers they give), each
signed in, with birth data, About-you answers and sessions answered and finished as the server asks. Used by the
readings-table tests (tests/test_readings_table.py). The generator is deterministic; the clock is the caller's.

    people = synth.population(N, 786)[:n]
    build(app, people, tick)            # tick(iso): sets the clock the app reads (examrunner now_iso)
"""
import json

SEATTLE = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}
SYDNEY = {"date": "1985-07-13", "time": "06:30", "time_uncertainty_min": 15, "place": {"query": "Sydney"}}


def cost(person):
    return sum(len(s["answers"]) for s in person["sessions"])


def choose(people, n=32):
    """n people of the generated population that cover every exam and some retakes, with the fewest answers (a person is
    answered one question at a time through the server: about 40 ms an answer). Deterministic."""
    done = lambda s: s.get("status") in ("scored", "finished")
    order = sorted(range(len(people)), key=lambda i: (cost(people[i]), i))
    exams = sorted({e for p in people for s in p["sessions"] for e in s["exams"]})
    chosen = []
    for e in exams:  # three of the cheapest people who finished each exam
        have = [i for i in order if i not in chosen and any(e in s["exams"] and done(s) for s in people[i]["sessions"])]
        chosen += have[:3]
    again = [i for i in order if i not in chosen and sum(1 for s in people[i]["sessions"] if done(s)) >= 2]
    chosen += again[:4]  # some who sat more than one session
    chosen += [i for i in order if i not in chosen][:max(0, n - len(chosen))]
    return [people[i] for i in sorted(chosen)]


def pick(q, n):
    r = q["response"]
    if r.get("options"):
        return r["options"][n % len(r["options"])]["value"]
    t = r["type"]
    if t in ("integer", "number", "unanchored"):
        lo, hi = r.get("min", 0), r.get("max", 20)
        return int(lo + (n * 7) % (hi - lo + 1))
    return {"date": "2000-01-01", "time": "12:00"}.get(t, "an answer")


class Driver:
    def __init__(self, app, tick):
        self.app, self.tick = app, tick
        self.problems = []

    def call(self, token, method, path, body=None):
        headers = {"Authorization": "Bearer " + token} if token else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, {}, headers, raw, "application/json")

    def person(self, p, idx):
        first = (p["sessions"] or [{"created_at": "2025-12-01T10:00:00Z"}])[0]["created_at"]
        self.tick(first)
        tok = self.call(None, "POST", "/api/auth/dev", {"subject": p["person_id"]})[1]["token"]
        st, out = self.call(tok, "PUT", "/api/me/birth", SEATTLE if idx % 2 == 0 else SYDNEY)
        if st >= 400:
            self.problems.append((p["person_id"], "birth", st, out))
        ay = p["about_you"]
        self.call(tok, "PUT", "/api/me/demographics",
                  {"sex_at_birth": ay.get("sex_at_birth"), "gender_identity": ay.get("gender_identity")})
        for s in p["sessions"]:
            given = {(a["exam"], a["item"]): a for a in s["answers"]}
            self.tick(s["created_at"])
            tok = self.call(None, "POST", "/api/auth/dev", {"subject": p["person_id"]})[1]["token"]
            st, xs = self.call(tok, "POST", "/api/exam-sessions", {"exams": s["exams"]})
            if st >= 400:
                self.problems.append((p["person_id"], "create", st, xs))
                continue
            sid = xs["session_id"]
            nxt = self.call(tok, "GET", "/api/exam-sessions/%s/next" % sid)[1]
            n = 0
            while not nxt.get("done"):
                q = nxt["question"]
                body = {"exam": q["exam"], "item": q["item"]}
                g = given.get((q["exam"], q["item"]))
                if g is not None and g.get("skipped"):
                    body["skip"] = True
                else:
                    body["answer"] = g["answer"] if g is not None and g.get("answer") is not None else pick(q, (idx + n) % 97)
                    if q.get("part_b"):
                        pb = q["part_b"]
                        body[pb.get("key", "before_16")] = (g or {}).get("before_16") or pb["options"][0]["value"]
                st, nxt2 = self.call(tok, "POST", "/api/exam-sessions/%s/answers" % sid, body)
                if st >= 400 and "answer" in body:  # the generated answer does not fit what was asked: the pick instead
                    body["answer"] = pick(q, n)
                    st, nxt2 = self.call(tok, "POST", "/api/exam-sessions/%s/answers" % sid, body)
                if st >= 400:
                    self.problems.append((p["person_id"], "answer", st, nxt2))
                    break
                nxt = nxt2
                n += 1
            if s.get("status") in ("scored", "finished") and nxt.get("done"):
                self.tick(s.get("finished_at") or s["created_at"])
                st, fin = self.call(tok, "POST", "/api/exam-sessions/%s/finish" % sid)
                if st >= 400:
                    self.problems.append((p["person_id"], "finish", st, fin))


def build(app, people, tick, first_index=0):
    """Run every person through the app; -> the Driver (its `problems` list what the server refused)."""
    d = Driver(app, tick)
    for i, p in enumerate(people):
        d.person(p, first_index + i)
    return d
