"""A generated population, for building and judging the explorer. Not real people, not real answers.

population(n=313, seed=786) gives people records in the shape table.py reads (person_id, about_you,
sessions with their visible answers), deterministic from the seed. The people answer the real exam
definitions (modules/exams/defs) the way the exam runner would ask them:
- show_if branching on answers in the same session (PASQB variants by the poles entered in primd1..3,
  the partner question by orientation);
- PASQB only in a session after a finished PASQ session, its primd1..3 filled with the poles the person's
  PASQ answers give by PASF's probed rule (modules/instruments/pasq_key.json: first pole when 8 or more of
  the dimension's 20 answers are (a));
- items with profile_fill (sex at birth, gender identity, sex now, RAADS-R cover age and gender) are not
  asked when the About-you answers give them; the Borderline PAS supplement (`fills`) only after a
  finished PASQ session; the PAS Wechsler subtests are never answered; observer blocks are not answered
  by the person, but about one in twelve of those who took Anima / Animus gets a later session holding the
  Anima / Animus observer form, as if filled in by someone who knows them (so the observer twin can be seen);
- text fields of the RAADS-R cover (name, address, phone) are skipped; prior diagnoses is answered by about
  three in five of those who took RAADS-R, from a short list of generated answers (drawn from a separate random
  stream, so nothing else in the population moves), so its filter has values.

The answers come from a few latent tendencies so the cloud has shape: each person belongs to one of three
tendencies (a centre in the pole sphere's space, read onto each line through its direction), plus three shared factors and their own noise; MF leans with sex
and gender identity; DRAW and FACE are read by endorsement from two figure banks whose strength follows
orientation; statements carry a small yes-saying lean. Some people take only some exams, skip some
questions, or leave a session unfinished; about a third retake some exams later, drifting a little, so
trails exist.
"""
import datetime as dt
import math
import random
from collections import OrderedDict

from . import score as S
from .table import empty_about_you

DEFAULT_N = 313
DEFAULT_SEED = 786
ANCHOR = "2026-12-12"  # the last day a generated session can finish
EXAMS = ("pasq", "pasqb", "borderline_pas", "qcae", "raadsr", "paibor", "soir", "aacs", "anima_animus", "type_modes")
CITIES = (("Karachi", 24.8607, 67.0011), ("Tehran", 35.6892, 51.389), ("Cairo", 30.0444, 31.2357),
          ("Istanbul", 41.0082, 28.9784), ("London", 51.5074, -0.1278), ("Toronto", 43.6532, -79.3832),
          ("Lagos", 6.5244, 3.3792), ("Mumbai", 19.076, 72.8777), ("Jakarta", -6.2088, 106.8456),
          ("New York", 40.7128, -74.006), ("Berlin", 52.52, 13.405), ("Sydney", -33.8688, 151.2093),
          ("Sao Paulo", -23.5505, -46.6333), ("Baghdad", 33.3152, 44.3661), ("Kuala Lumpur", 3.139, 101.6869),
          ("Mexico City", 19.4326, -99.1332), ("Nairobi", -1.2921, 36.8219), ("Paris", 48.8566, 2.3522),
          ("Lahore", 31.5204, 74.3587), ("Dhaka", 23.8103, 90.4125))
OBSERVER_SHARE = 0.08
TEXT_SKIP = ("cover.name", "cover.address", "cover.phone", "cover.prior_diagnoses")
# cover.prior_diagnoses is filled afterwards from its own random stream (fill_prior_diagnoses): generated answers
PRIOR_DIAGNOSES = (("none", 50), ("ADHD", 12), ("anxiety", 14), ("depression", 14), ("autism", 6), ("dyslexia", 4))
PRIOR_DIAGNOSES_SHARE = 0.6
NOTE = ("Generated people for building and judging the explorer (modules/polar/synth.py): not real people and not "
        "real answers. Drawn from three latent tendencies (centres in the pole sphere's space), three shared factors and noise.")


def _clip(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def _pick(rng, pairs):
    r = rng.random() * sum(w for _, w in pairs)
    for v, w in pairs:
        r -= w
        if r <= 0:
            return v
    return pairs[-1][0]


def _items(exam):
    blocks = sorted(exam["blocks"], key=lambda b: b["order"])
    by_id = {i["id"]: i for i in exam["items"]}
    return [(b, by_id[i]) for b in blocks for i in sorted(b["items"], key=lambda x: (by_id[x]["order"], x))]


def _iso(t):
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")


class Person:
    def __init__(self, rng, data, idx, model):
        self.rng, self.data = rng, data
        self.pid = "gen-%04d" % idx
        sex = _pick(rng, (("male", 48), ("female", 48), ("intersex", 1), ("unknown", 3)))
        gid = {"male": (("man", 90), ("woman", 3), ("non-binary", 5), ("unknown", 2)),
               "female": (("woman", 90), ("man", 3), ("non-binary", 5), ("unknown", 2))}.get(
            sex, (("man", 30), ("woman", 30), ("non-binary", 30), ("unknown", 10)))
        gender = _pick(rng, gid)
        self.sex, self.gender = sex, gender
        self.orientation = _pick(rng, (("heterosexual", 80), ("homosexual", 7), ("bisexual", 8), ("asexual", 2),
                                       ("other", 1), ("unknown", 2)))
        bd = dt.date(1950, 1, 1) + dt.timedelta(days=rng.randrange((dt.date(2008, 12, 31) - dt.date(1950, 1, 1)).days))
        ay = empty_about_you()
        ay["birth_date"] = bd.isoformat()
        if rng.random() < 0.7:
            ay["birth_time"] = "%02d:%02d" % (rng.randrange(24), rng.randrange(60))
            ay["birth_time_uncertainty"] = _pick(rng, ((None, 4), ("5 min", 2), ("15 min", 2), ("30 min", 1), ("60 min", 1)))
        name, lat, lon = CITIES[rng.randrange(len(CITIES))]
        ay["birth_place"] = OrderedDict([("name", name), ("lat", lat), ("lon", lon)])
        self.about_given = rng.random() < 0.92
        if self.about_given:
            ay["sex_at_birth"], ay["gender_identity"] = sex, gender
        self.about = ay
        # latent positions on the 21 lines
        k = _pick(rng, ((0, 45), (1, 35), (2, 20)))
        f = [rng.gauss(0, 1) for _ in range(3)]
        fem = (1 if gender == "woman" or (gender not in ("man",) and sex == "female") else
               -1 if gender == "man" or sex == "male" else 0)
        self.t = {}
        # a latent point in the pole sphere's own space: one of three tendency centres plus spread, so the
        # least-squares point and the right-angled group views show clusters; each line adds shared factors
        c = model["centres"][k]
        X = [c[j] + rng.gauss(0, 0.3) for j in range(3)]
        for li in data.line:
            u = data.line_direction(li)
            v = (1.3 * sum(a * b for a, b in zip(u, X)) + sum(w * x for w, x in zip(model["load"][li], f))
                 + rng.gauss(0, 0.25))
            if li == "MF":
                v = 0.25 * v + 1.0 * fem + rng.gauss(0, 0.35)
            self.t[li] = math.tanh(v)
        self.acq = rng.gauss(0, 0.12)
        women = {"heterosexual": 1 if fem < 0 else 0, "homosexual": 1 if fem > 0 else 0, "bisexual": 0.6}.get(
            self.orientation, 0.3)
        men = {"heterosexual": 1 if fem > 0 else 0, "homosexual": 1 if fem < 0 else 0, "bisexual": 0.6}.get(
            self.orientation, 0.3)
        self.bank = {"anima": _clip(0.15 + 0.7 * women + rng.gauss(0, 0.15), 0, 1),
                     "animus": _clip(0.15 + 0.7 * men + rng.gauss(0, 0.15), 0, 1)}
        self.skip = _pick(rng, ((0.0, 60), (0.03, 25), (0.15, 15)))
        self.sessions = []
        self.answers_so_far = {}  # (exam, item) -> answer, across finished sessions (for PASQB poles)
        self.pas_done_at = None

    # -- one answer ----------------------------------------------------------------------------------
    def value(self, exam, it):
        rng, data = self.rng, self.data
        k = (exam, str(it["id"]))
        r = data.key.get(k) or {}
        fname = it["response_format"]
        fmt = data.formats.get(fname)
        line = r.get("line")
        if exam == "anima_animus" and it["id"] == "orientation":
            return self.orientation
        if exam == "anima_animus" and it["id"] in ("sex_at_birth", "sex_now"):
            return self.sex
        if exam == "anima_animus" and it["id"] == "gender_identity":
            return self.gender
        if exam == "anima_animus" and it["id"] == "partner_presentation":
            return "unknown" if rng.random() < 0.15 else rng.randint(1, 7)
        if exam == "anima_animus" and it["id"] == "presentation" and rng.random() < 0.05:
            return "unknown"
        if exam == "raadsr" and it["block"] == "cover":
            return self.cover(it)
        if exam == "pasqb" and it["id"] in ("primd1", "primd2", "primd3"):
            return self.pole(it["id"])
        if fmt is None:
            return None
        if fmt.endorsement:  # DRAW, FACE and the left-out face item: endorsement by figure bank
            loc = r.get("pull") if r.get("kind") == "location" else (1 if "face_neg" in k[1] else -1)
            tl = self.t["FACE" if "face" in k[1] else "DRAW"]
            bank = self.bank["animus" if "animus" in k[1] else "anima"]
            e = _clip(bank * math.exp(-((loc - tl) ** 2) / 0.6) + rng.gauss(0, 0.08), 0, 1)
            return fmt.lo + int(round(e * (fmt.hi - fmt.lo)))
        if line:
            d = r["pull"]
            t = self.t[line]
        elif exam == "pasq" and it.get("dimension") in ("EI", "RF", "AU"):
            d, t = -1, self.pas_lean(it["dimension"])
        elif k in data.ghost_items["ideal"]:
            d, t = 1, _clip(self.t["MF"] + rng.gauss(0, 0.25), -1, 1)
        else:
            d, t = 1, rng.gauss(0, 0.3)
        if fmt.kind == "named" and sorted(fmt.values) == ["a", "b"]:
            pa = 1 / (1 + math.exp(-3 * d * t))
            return "a" if rng.random() < pa else "b"
        statement = fname not in S.BIPOLAR_FORMATS
        y = d * t + (self.acq if statement else 0) + rng.gauss(0, 0.35)
        if fmt.kind == "named":
            return min(fmt.values, key=lambda c: abs(fmt.values[c] - y))
        mid, half = (fmt.lo + fmt.hi) / 2.0, (fmt.hi - fmt.lo) / 2.0
        return int(_clip(round(mid + _clip(y, -1, 1) * half), fmt.lo, fmt.hi))

    def pas_lean(self, dim):
        """A PASQ item on no line: lean by the person's lines that the dimension's keyed items sit on."""
        data = self.data
        cs = []
        for v in data.views:
            for kk in v["key"]:
                it = data.item_def[(kk["exam"], kk["item"])]
                r = data.key.get((kk["exam"], kk["item"]))
                if it.get("dimension") == dim and r and r["line"]:
                    cs.append(-r["pull"] * self.t[r["line"]])
        return sum(cs) / len(cs) if cs else 0.0

    def cover(self, it):
        rng = self.rng
        i = it["id"]
        if i == "cover.marital_status":
            return _pick(rng, (("single", 40), ("married", 40), ("divorced", 12), ("widowed", 3), (None, 5)))
        if i == "cover.children":
            return _pick(rng, (("no", 80), ("yes", 10), (None, 10)))
        if i == "cover.drivers_license":
            return _pick(rng, (("yes", 65), ("no", 30), (None, 5)))
        if i == "cover.education":
            return _pick(rng, (("regular class", 92), ("special education", 8)))
        if i == "cover.speech_onset":
            return _pick(rng, (("usual", 75), ("late", 8), ("no information", 17)))
        return None

    def pole(self, item):
        dim = {"primd1": "EI", "primd2": "RF", "primd3": "AU"}[item]
        first = {"EI": ("E", "I"), "RF": ("R", "F"), "AU": ("A", "U")}[dim]
        n_a = sum(1 for (e, i), v in self.answers_so_far.items()
                  if e == "pasq" and self.data.item_def[(e, i)].get("dimension") == dim and v == "a")
        return first[0] if n_a >= 8 else first[1]

    # -- one session ---------------------------------------------------------------------------------
    def session(self, exams, start, finish=True):
        rng, data = self.rng, self.data
        sid = "gs-%s-%02d" % (self.pid[4:], len(self.sessions) + 1)
        t = start
        rows, here = [], {}
        for exam in exams:
            x = data.defs[exam]
            for b, it in _items(x):
                if b["respondent"] != "subject":
                    continue
                iid = str(it["id"])
                cond = it.get("show_if")
                if cond:
                    v = here.get((exam, str(cond["item"])))
                    if ("equals" in cond and v != cond["equals"]) or ("in" in cond and v not in cond["in"]):
                        continue
                pf = it.get("profile_fill")
                if pf:
                    key = pf["key"]
                    given = (self.about_given and key in ("subject.sex_at_birth", "subject.gender_identity")
                             and self.about[key.split(".", 1)[1]] != "unknown") or key == "subject.birth.date"
                    if key == "subject.gender_identity" and pf.get("values"):
                        given = self.about_given and self.gender in pf["values"]
                    if given:
                        continue
                if it.get("fills") and self.pas_done_at is None:
                    continue
                t = t + dt.timedelta(seconds=rng.randint(4, 40))
                if iid in TEXT_SKIP or (exam == "raadsr" and iid in ("cover.age", "cover.gender")):
                    val, skipped = None, True
                elif exam == "raadsr" and iid == "cover.date":
                    val, skipped = t.date().isoformat(), False
                else:
                    val = self.value(exam, it)
                    skipped = val is None or (rng.random() < self.skip and not (exam == "pasqb" and iid.startswith("primd")))
                    if skipped:
                        val = None
                here[(exam, iid)] = val
                rows.append(OrderedDict([("exam", exam), ("item", iid), ("answer", val), ("before_16", None),
                                         ("skipped", skipped), ("via", None), ("answered_at", _iso(t))]))
        if finish:
            fin = t + dt.timedelta(seconds=30)
            for (e, i), v in here.items():
                if v is not None:
                    self.answers_so_far[(e, i)] = v
            if "pasq" in exams:
                self.pas_done_at = fin
        else:  # left open part way through: the last questions never answered
            rows = rows[:max(1, int(len(rows) * rng.uniform(0.2, 0.8)))]
        self.sessions.append(OrderedDict([("session_id", sid), ("exams", list(exams)),
                                          ("status", "scored" if finish else "open"), ("created_at", _iso(start)),
                                          ("finished_at", _iso(t + dt.timedelta(seconds=30)) if finish else None),
                                          ("answers", rows)]))

    def observer_form(self, rng, day):
        """The Anima / Animus observer block, as if someone who knows the person filled it in: its six items
        lean like the person's own MF latent, with an observer's own noise. Its own rng, so drawing it moves
        no one else in the population."""
        data = self.data
        obs = data.ghost_items["observer"]
        pulls = {r["pull"] for r in data.key.values() if r.get("line") == "MF"}
        d = pulls.pop() if len(pulls) == 1 else 1
        fmt = data.formats[data.item_def[obs[0]]["response_format"]]
        sid = "gs-%s-obs" % self.pid[4:]
        t = day
        lean = _clip(self.t["MF"] + rng.gauss(0, 0.2), -1, 1)
        rows = []
        for e, i in obs:
            t = t + dt.timedelta(seconds=rng.randint(4, 30))
            y = d * lean + rng.gauss(0, 0.2)
            mid, half = (fmt.lo + fmt.hi) / 2.0, (fmt.hi - fmt.lo) / 2.0
            v = int(_clip(round(mid + _clip(y, -1, 1) * half), fmt.lo, fmt.hi))
            rows.append(OrderedDict([("exam", e), ("item", i), ("answer", v), ("before_16", None),
                                     ("skipped", False), ("via", None), ("answered_at", _iso(t))]))
        self.sessions.append(OrderedDict([("session_id", sid), ("exams", ["anima_animus"]), ("status", "scored"),
                                          ("respondent", "observer"), ("created_at", _iso(day)),
                                          ("finished_at", _iso(t + dt.timedelta(seconds=30))), ("answers", rows)]))

    def record(self):
        return OrderedDict([("person_id", self.pid), ("generated", True), ("about_you", self.about),
                            ("sessions", self.sessions)])


def fill_prior_diagnoses(record, seed, i):
    """Answer cover.prior_diagnoses (a text field the session skips) for about three in five people who took RAADS-R,
    the same answer in each RAADS-R session. Its own random stream, so no other answer in the population moves."""
    rows = [r for s in record["sessions"] for r in s["answers"] if r["exam"] == "raadsr" and r["item"] == "cover.prior_diagnoses"]
    drng = random.Random("diagnoses-%d-%d" % (seed, i))
    if not rows or drng.random() >= PRIOR_DIAGNOSES_SHARE:
        return
    v = _pick(drng, PRIOR_DIAGNOSES)
    for r in rows:
        r["answer"], r["skipped"] = v, False


def _model(rng, data):
    centres = []
    for _ in range(3):  # three directions in the sphere, at radius 0.7
        v = [rng.gauss(0, 1) for _ in range(3)]
        r = math.sqrt(sum(x * x for x in v))
        centres.append([0.7 * x / r for x in v])
    load = {li: [rng.gauss(0, 0.3) for _ in range(3)] for li in data.line}
    return {"centres": centres, "load": load}


def population(n=DEFAULT_N, seed=DEFAULT_SEED, data=None, anchor=ANCHOR):
    """n generated people records, deterministic from seed."""
    data = data or S.load()
    rng = random.Random(seed)
    model = _model(rng, data)
    end = dt.datetime.fromisoformat(anchor + "T21:00:00+00:00")
    people = []
    for i in range(1, n + 1):
        p = Person(rng, data, i, model)
        if rng.random() < 0.55:
            exams = list(EXAMS)
        else:
            exams = rng.sample([e for e in EXAMS if e != "pasqb"], rng.randint(2, 7))
            if "pasq" in exams and rng.random() < 0.6:
                exams.append("pasqb")
        first = [e for e in exams if e != "pasqb"]
        rng.shuffle(first)
        k = min(len(first), rng.randint(1, 3))
        groups = [first[j::k] for j in range(k)]
        day = end - dt.timedelta(days=rng.randint(75, 540), hours=rng.randint(0, 12))
        for g in groups:
            p.session(g, day, finish=rng.random() > 0.04)
            day += dt.timedelta(days=_pick(rng, ((0, 6), (1, 2), (7, 1), (20, 1))), hours=rng.randint(0, 2))
        if "pasqb" in exams and p.pas_done_at is not None:
            day = max(day, p.pas_done_at + dt.timedelta(days=1))
            p.session(["pasqb"], day, finish=rng.random() > 0.04)
        if rng.random() < 0.35:  # retakes, drifting a little each time
            for _ in range(rng.randint(1, 3)):
                day += dt.timedelta(days=rng.randint(14, 120))
                if day > end:
                    break
                for li in p.t:
                    p.t[li] = _clip(p.t[li] + rng.gauss(0, 0.15), -0.98, 0.98)
                pool = [e for e in exams if e != "pasqb"] or exams
                again = rng.sample(pool, min(len(pool), rng.randint(1, 3)))
                if "pasqb" in exams and p.pas_done_at is not None and rng.random() < 0.3:
                    again.append("pasqb")
                p.session(again, day, finish=True)
        # about one in twelve of those who took Anima / Animus also has an observer form, so the observer twin
        # can be seen; drawn from a separate rng so the rest of the population is the same as without it
        orng = random.Random("observer-%d-%d" % (seed, i))
        if "anima_animus" in exams and orng.random() < OBSERVER_SHARE:
            fins = [dt.datetime.fromisoformat(s["finished_at"].replace("Z", "+00:00"))
                    for s in p.sessions if s["finished_at"]]
            last = max(fins) if fins else day
            oday = last + dt.timedelta(days=orng.randint(1, 30), hours=orng.randint(0, 6))
            if oday < end:
                p.observer_form(orng, oday)
        rec = p.record()
        fill_prior_diagnoses(rec, seed, i)
        people.append(rec)
    return people


def generator_info(n=DEFAULT_N, seed=DEFAULT_SEED):
    return OrderedDict([("module", "modules/polar/synth.py"), ("n", n), ("seed", seed), ("anchor", ANCHOR),
                        ("note", NOTE)])
