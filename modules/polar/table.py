"""The explorer export: one dated JSON file in the shape of the spec's table_contract
(docs/design/polar-spec.json), built from people's answers.

Sources, all read-only:
  from_runner_db(runner_db, profile_db=None)   the exam runner's SQLite store (accounts, birth, exam_session,
                                               answer) and, for the About-you fields, the profile store's
                                               subject.* keys (v_current); read from a private copy
  from_export_files(paths)                     files as GET /api/me/export returns them
  synth.population(...)                        a generated population (modules/polar/synth.py)

build(people) scores every person at the end of each day on which they finished an exam session, and now,
with modules/polar/score.py. A take uses the latest visible answer to each question in the sessions finished
by its as-of time; open and abandoned sessions are not read.

A person who has a profile snapshot ("snapshot" in the record: a real person) also gets each take's `gathered`: the 21
positions from their own descent at the take's date, with Da'at's gates (resolution T7). Generated people have none.
"""
import contextlib
import datetime as dt
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
from collections import OrderedDict

from . import home
from . import score as S

FORMAT = "matrixconformity-polar-table/1"
FINISHED = ("finishing", "scored")  # a session the subject finished (finished_at set; server.md, Pipeline)
DEFAULT_SALT = "polar-786"  # star_id salt; the owner's register number; change it and every star_id changes
COVER_FIELDS = ("marital_status", "children", "drivers_license", "education", "prior_diagnoses", "speech_onset")


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def star_id(person_id, salt=DEFAULT_SALT):
    return hashlib.sha256(("%s:%s" % (salt, person_id)).encode("utf-8")).hexdigest()[:16]


# ---- people records (the one shape every source gives) ------------------------------------------------
# {"person_id", "about_you": {...}, "sessions": [{"session_id", "exams", "status", "created_at", "finished_at",
#  "answers": [{"exam", "item", "answer", "before_16", "skipped", "via", "answered_at"}]}]}
# A session's answers are its visible answers (the runner's path: show_if met by answers on the path).

def empty_about_you():
    return OrderedDict([("birth_date", None), ("birth_time", None), ("birth_time_uncertainty", None),
                        ("birth_place", None), ("sex_at_birth", "unknown"), ("gender_identity", "unknown")])


def _uncertainty(minutes):
    if minutes in (None, ""):
        return None
    m = float(minutes)
    return "%d min" % m if m == int(m) else "%s min" % m


def _place(name, lat, lon):
    if lat is None or lon is None:
        return None
    return OrderedDict([("name", name), ("lat", float(lat)), ("lon", float(lon))])


def _loads(s):
    return None if s is None else json.loads(s)


def visible_answers(sequence, rows):
    """The runner's visible answers of one session (server/examrunner/runner.py Runner.visible_answers),
    for answered rows: an item is on the path when asked, for the subject, and its show_if is met by the
    answer of an item that is itself on the path; a row filled `via` another counts when that one is on it."""
    ans = {(r["exam"], r["item"]): r for r in rows}
    on = set()
    for q in sequence:
        key = (q["exam"], str(q["item"]))
        if not q.get("asked", True) or q.get("respondent", "subject") != "subject":
            continue
        cond = q.get("show_if")
        if cond:
            ck = (q["exam"], str(cond["item"]))
            a = ans.get(ck) if ck in on else None
            v = a and a["answer"]
            if "equals" in cond and v != cond["equals"]:
                continue
            if "in" in cond and v not in cond["in"]:
                continue
        if (q.get("fills") or q.get("profile_fill")) and key not in ans:
            continue  # unanswered either way; whether it was shown depends on the profile and changes nothing here
        on.add(key)
    return [r for k, r in ans.items()
            if k in on or (r.get("via") and tuple(r["via"].split(".", 1)) in on)]


@contextlib.contextmanager
def _snapshot(path):
    """Read a SQLite store from a private copy (the file and its -wal, if any) in a temp dir: the store is never
    opened, so it gets no lock and no side files (SQLite makes -shm and -wal files beside a WAL database even for a
    read-only connection)."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with tempfile.TemporaryDirectory(prefix="polar-") as tmp:
        dst = os.path.join(tmp, "store.sqlite")
        shutil.copyfile(path, dst)
        if os.path.exists(path + "-wal"):
            shutil.copyfile(path + "-wal", dst + "-wal")
        conn = sqlite3.connect(dst)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()


def _profile_about(conn):
    """{subject: {axis: value}} of the subject.* keys in the profile store's v_current: the About-you answers and birth
    data. One query for everyone: v_current ranks every value of the store, so a query for each person read it all again."""
    out = {}
    for r in conn.execute("SELECT subject, axis, num, txt, json FROM v_current WHERE axis LIKE 'subject.%'"):
        v = r["txt"] if r["txt"] is not None else (r["num"] if r["num"] is not None else _loads(r["json"]))
        out.setdefault(r["subject"], {})[r["axis"]] = v
    return out


def from_runner_db(runner_db, profile_db=None):
    """People from the exam runner's SQLite store (read-only). About-you fields: the profile store's subject.*
    keys when profile_db is given, else the runner's birth table and the account's columns of migration 0004."""
    with contextlib.ExitStack() as stack:
        conn = stack.enter_context(_snapshot(runner_db))
        pconn = stack.enter_context(_snapshot(profile_db)) if profile_db else None
        return _people(conn, pconn)


def _people(conn, pconn):
    acols = {r[1] for r in conn.execute("PRAGMA table_info(account)")}
    people = []
    about = _profile_about(pconn) if pconn else {}
    for acc in conn.execute("SELECT * FROM account ORDER BY id").fetchall():
        acc = dict(acc)
        ay = empty_about_you()
        prof = about.get(acc["subject_uid"], {})
        b = conn.execute("SELECT * FROM birth WHERE account_id = ?", (acc["id"],)).fetchone()
        b = dict(b) if b else {}
        ay["birth_date"] = prof.get("subject.birth.date") or b.get("date")
        ay["birth_time"] = prof.get("subject.birth.time") or b.get("time")
        ay["birth_time_uncertainty"] = _uncertainty(prof.get("subject.birth.time_uncertainty_min",
                                                             b.get("time_uncertainty_min")))
        ay["birth_place"] = _place(prof.get("subject.birth.place") or b.get("place_name"),
                                   prof.get("subject.birth.lat", b.get("lat")), prof.get("subject.birth.lon", b.get("lon")))
        for f in ("sex_at_birth", "gender_identity"):
            v = prof.get("subject." + f) or (acc.get(f) if f in acols else None)
            if v:
                ay[f] = v
        sessions = []
        for s in conn.execute("SELECT * FROM exam_session WHERE account_id = ? ORDER BY created_at", (acc["id"],)).fetchall():
            s = dict(s)
            rows = []
            for r in conn.execute("SELECT * FROM answer WHERE session_id = ?", (s["id"],)).fetchall():
                r = dict(r)
                rows.append(OrderedDict([("exam", r["exam"]), ("item", str(r["item"])), ("answer", _loads(r["answer"])),
                                         ("before_16", _loads(r["before_16"])), ("skipped", bool(r["skipped"])),
                                         ("via", r["via"]), ("answered_at", r["answered_at"])]))
            sessions.append(OrderedDict([("session_id", s["id"]), ("exams", _loads(s["exams"])), ("status", s["status"]),
                                         ("created_at", s["created_at"]), ("finished_at", s["finished_at"]),
                                         ("answers", visible_answers(_loads(s["sequence"]), rows))]))
        person = OrderedDict([("person_id", acc["subject_uid"]), ("about_you", ay), ("sessions", sessions)])
        if pconn:
            person["snapshot"] = _profile_snapshot(pconn, acc["subject_uid"])
            if person["snapshot"]:
                _mark_soir_forms(sessions, person["snapshot"])
        people.append(person)
    return people


def _profile_snapshot(pconn, subject):
    """The person's profile snapshot from a profile store's connection, as the server's gather reads it (not strict); None for
    a person the store holds nothing of."""
    from descent import passage
    passage._uregistry()  # puts modules/profile on the path when it is not
    from uprofile import export
    if pconn.execute("SELECT 1 FROM subject WHERE uid = ?", (subject,)).fetchone() is None:
        return None
    return export.build(pconn, subject, strict=False)[0]


def from_export(doc):
    """One person from a GET /api/me/export document (format matrixconformity-export/1)."""
    acc = doc.get("account") or {}
    birth = doc.get("birth") or {}
    ay = empty_about_you()
    ay["birth_date"] = birth.get("date")
    ay["birth_time"] = birth.get("time")
    ay["birth_time_uncertainty"] = _uncertainty(birth.get("time_uncertainty_min"))
    ay["birth_place"] = _place(birth.get("place_name"), birth.get("lat"), birth.get("lon"))
    for f in ("sex_at_birth", "gender_identity"):
        if acc.get(f):
            ay[f] = acc[f]
    snapshot = doc.get("profile_loose") or doc.get("profile")  # the gather reads the loose one (server outputs.gathered)
    sessions = []
    for s in doc.get("exam_sessions") or []:
        rows = []
        for a in s.get("answers") or []:
            r = OrderedDict([("exam", a["exam"]), ("item", str(a["item"])), ("answer", a.get("answer")),
                             ("before_16", a.get("before_16")), ("skipped", bool(a.get("skipped"))),
                             ("via", a.get("via")), ("answered_at", a.get("answered_at") or a.get("at"))])
            if isinstance(a.get("_meta"), dict) and a["_meta"].get("form"):
                r["_meta"] = OrderedDict([("form", a["_meta"]["form"])])  # the form it was asked on (X2)
            rows.append(r)
        sessions.append(OrderedDict([("session_id", s["session_id"]), ("exams", s.get("exams")), ("status", s.get("status")),
                                     ("created_at", s.get("created_at")), ("finished_at", s.get("finished_at")),
                                     ("answers", rows)]))  # the export's answers are already the visible ones
    person = OrderedDict([("person_id", acc.get("subject_id")), ("about_you", ay), ("sessions", sessions)])
    if snapshot:
        person["snapshot"] = snapshot
        _mark_soir_forms(sessions, snapshot)
    return person


def _mark_soir_forms(sessions, snapshot):
    """Mark each session's SOI-R answers with the form its take was scored on, where the answer carries none (resolution X2)."""
    forms = _soir_forms(snapshot)
    for s in sessions:
        for r in s["answers"] if s["session_id"] in forms else ():
            if r["exam"] == "soir" and "_meta" not in r:
                r["_meta"] = OrderedDict([("form", forms[s["session_id"]])])


def _soir_forms(snapshot):
    """{session id: form} of the SOI-R takes a profile snapshot holds: a take's observation is 'soir-<session>' and carries
    the form it was scored on (resolution X2)."""
    block = ((snapshot or {}).get("modules") or {}).get("soir") or {}
    out = {}
    for t in (block.get("history") or []) + [block]:
        o = t.get("observation") or {}
        if o.get("form") and str(o.get("observation_id", "")).startswith("soir-"):
            out[o["observation_id"][len("soir-"):]] = o["form"]
    return out


def from_export_files(paths):
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            out.append(from_export(json.load(f)))
    return out


# ---- the export ---------------------------------------------------------------------------------------
def _end_of_day(iso):
    return iso[:10] + "T23:59:59Z"


def _age(birth_date, as_of):
    if not birth_date:
        return None
    try:
        b = dt.date.fromisoformat(birth_date[:10])
        a = dt.date.fromisoformat(as_of[:10])
    except ValueError:
        return None
    return round((a - b).days / 365.2425, 2)


def finished(s, as_of=None):
    return (s.get("status") in FINISHED and s.get("finished_at")
            and (as_of is None or s["finished_at"] <= as_of))


def _latest_value(rows, exam, item):
    best = None
    for r in rows:
        if r["exam"] == exam and r["item"] == item and not r.get("skipped") and r.get("answer") is not None:
            if best is None or (r.get("answered_at") or "") >= (best.get("answered_at") or ""):
                best = r
    return best["answer"] if best else None


def filters(rows):
    """The filter fields from the person's own latest answers (Anima / Animus routing, RAADS-R cover)."""
    def v(exam, item):
        x = _latest_value(rows, exam, item)
        return None if x == S.UNKNOWN else x
    cover = OrderedDict((f, v("raadsr", "cover." + f)) for f in COVER_FIELDS)
    return OrderedDict([("orientation", v("anima_animus", "orientation")), ("sex_now", v("anima_animus", "sex_now")),
                        ("partner_presentation", v("anima_animus", "partner_presentation")), ("raadsr_cover", cover)])


def soir_form(rows, as_of, forms=None):
    """The form of the SOI-R answers a take uses (resolution X2): '9-point', '5-point', 'mixed', or None when it
    uses none. Each answer's own _meta.form counts; an answer without one was given on the default form (or on
    the form the caller names for the exam)."""
    default = (forms or {}).get("soir") or "9-point"
    used = {S.row_form(a) or default for (e, _), a in S.latest_answers(rows, as_of).items() if e == "soir"}
    if not used:
        return None
    return used.pop() if len(used) == 1 else "mixed"


def gathered_lines(data, snapshot, as_of):
    """{line id: record} of one real person's positions at `as_of`, from their own descent with Da'at's gates (resolution T7):
    the 6 one-sphere lines are keys of their home module, the 15 others are polar.<line> (home.line_key names both). A line
    the gather made none of is left out."""
    from visualizer.resolver.resolve import gather  # here, not above: the resolver imports the descent, which imports modules/polar
    day = as_of[:10]
    g = gather(dict(snapshot, as_of=day), as_of=day)
    return OrderedDict((l["id"], g.get(home.line_key(l))) for l in data.lines if g.get(home.line_key(l)) is not None)


def _take(data, rows, as_of, birth_date, forms=None):
    r = S.score(rows, data, as_of=as_of, forms=forms)
    return OrderedDict([("as_of", as_of), ("age_at_take", _age(birth_date, as_of)),
                        ("soir_form", soir_form(rows, as_of, forms)),
                        ("lines", r["lines"]), ("sphere", r["sphere"]), ("ghosts", r["ghosts"]), ("views", r["views"]),
                        ("pasqb_poles", r["pasqb_poles"])])


def person_entry(data, p, as_of, salt=DEFAULT_SALT, behind="all"):
    done = [s for s in p["sessions"] if finished(s, as_of)]
    rows = []
    for s in done:
        for a in s["answers"]:
            rows.append(OrderedDict([("session_id", s["session_id"])] + list(a.items())))
    ay = p["about_you"]
    forms = p.get("forms")
    dates = sorted({_end_of_day(s["finished_at"]) for s in done})
    takes = []
    for d in dates:
        in_by = {s["session_id"] for s in done if s["finished_at"] <= d}
        t = _take(data, [a for a in rows if a["session_id"] in in_by], min(d, as_of), ay.get("birth_date"), forms)
        t["kind"] = "take"
        takes.append(t)
    now = _take(data, rows, as_of, ay.get("birth_date"), forms)
    now["kind"] = "now"
    takes.append(now)
    if p.get("snapshot"):
        for t in takes:
            t["gathered"] = gathered_lines(data, p["snapshot"], t["as_of"])
    latest = S.latest_answers(rows, as_of)
    ay = OrderedDict(ay)
    for f in ("sex_at_birth", "gender_identity"):
        if ay.get(f) in (None, S.UNKNOWN):  # no About-you answer: the person's own Anima / Animus routing answer
            v = _latest_value(rows, "anima_animus", f)
            ay[f] = v if v else S.UNKNOWN
    if behind != "all":
        for t in takes:
            if behind == "none" or t["kind"] != "now":
                for r in t["lines"].values():
                    r.pop("answers_behind", None)
                for v in t["views"].values():
                    for r in v["lines"].values():
                        r.pop("answers_behind", None)
    out = OrderedDict([("person_id", p["person_id"]), ("star_id", star_id(p["person_id"], salt)),
                       ("about_you", ay), ("filters", filters(rows)), ("pasqb_poles", S.poles(latest)),
                       ("sessions", [OrderedDict([("session_id", s["session_id"]), ("exams", s.get("exams")),
                                                  ("status", s.get("status")), ("finished_at", s["finished_at"])])
                                     for s in done]),
                       ("answer_count", sum(1 for a in rows if not a.get("skipped"))),
                       ("answers", rows), ("takes", takes)])
    if p.get("generated"):
        out["generated"] = True
    return out


def key_items(data):
    """key.items of the export: every definition with its line, d or location, format, wording, options."""
    out = []
    for (exam, item), r in data.key.items():
        it = data.item_def[(exam, item)]
        rf = data.defs[exam]["response_formats"][it["response_format"]]
        wording = it.get("label") if it.get("text_kind") in ("field description", "field label") and it.get("label") \
            else it["text"]
        e = OrderedDict([("exam", exam), ("item", item), ("line", r["line"])])
        if r["kind"] == "location":
            e["location"] = r["pull"]
        else:
            e["d"] = r["pull"]
        e["format"] = it["response_format"]
        by_form = OrderedDict((f, alt["response_formats"][it["response_format"]])
                              for f, alt in (data.defs[exam].get("forms") or {}).items()
                              if isinstance(alt, dict) and it["response_format"] in (alt.get("response_formats") or {}))
        if by_form:
            e["formats_by_form"] = by_form  # the item's format on another form of its exam (SOI-R 5-point), X2
        e["wording"] = wording
        e["options"] = it.get("options") or rf.get("options")
        e["reverse_keyed"] = bool(it.get("reverse_keyed"))
        if it.get("show_if"):
            e["show_if"] = it["show_if"]
        if r["left_out"]:
            e["left_out"] = r["left_out"]
        out.append(e)
    return out


BEHIND = {"all": "every take", "now": "the now row only; the page rebuilds the other takes' lists from answers",
          "none": "none; the page rebuilds every list from answers"}


def build(people, data=None, as_of=None, made_at=None, generated=None, salt=DEFAULT_SALT, source=None, behind="all"):
    """The export document. generated: None for real data, else a dict describing the generator.
    behind: which takes carry answers_behind lists ("all", the contract; "now"; "none"), to keep a large
    file small. The answers they are built from are always in the file."""
    if behind not in BEHIND:
        raise ValueError("behind: one of %s" % ", ".join(BEHIND))
    data = data or S.load()
    made_at = made_at or now_iso()
    as_of = as_of or made_at
    lines = [OrderedDict((k, v) for k, v in l.items() if k != "nearest_lines") for l in data.lines]
    head = OrderedDict([("format", FORMAT), ("made_at", made_at), ("as_of", as_of),
                        ("key_version", data.versions["key"]), ("frame_version", data.versions["frame"]),
                        ("rule_version", data.versions["rule"]), ("lines_version", data.versions["lines"]),
                        ("views_version", data.versions["views"]), ("generated", bool(generated)),
                        ("answers_behind", BEHIND[behind])])
    if generated:
        head["generator"] = generated
    if source:
        head["source"] = source
    return OrderedDict([
        ("export", head),
        ("key", OrderedDict([("lines", lines), ("items", key_items(data))])),
        ("frame", OrderedDict([("directions", OrderedDict((l["id"], l["direction"]) for l in data.lines)),
                               ("triads", data.groups), ("default_triad", data.lines_file.get("default_group"))])),
        ("rule", data.rule),
        ("views", data.views),
        ("people", [person_entry(data, p, as_of, salt, behind) for p in people]),
    ])


def dump(doc, path=None, indent=None):
    text = json.dumps(doc, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    return text
