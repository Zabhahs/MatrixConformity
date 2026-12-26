"""What a home module works out of the polar rule and key (docs/design/essence.md section 8; resolutions X4 and T1).

modules/polar/score.py is the one place the rule and the key are applied to answers. This file lets a home module's
`readings.py` call it, as a library, on the answers its essence holds:

    from polar import home
    home.readings("raadsr", essence.answers)        -> {"raadsr.polar.senses": {...}, "raadsr.polar_share.READ": {...}, ...}

Two kinds of reading, both worked out when the home's vessel is opened and never stored:

  a one-sphere line   the line's namespace in modules/polar/data/lines.json is the home's ("anima_animus.polar" for MF,
                      DRAW and FACE, "soir.polar" for SEX, "raadsr.polar" for SENSES and MANNER). Its value is the line's
                      record: placed, position, answered, shown, coverage, sd, half_width, confidence, one_sided (and, for
                      DRAW and FACE, sum_e and n_eff). It is score.py's own result for the line, less the answers behind it.
  a share             a line whose namespace is "polar" draws on several spheres. Each sphere that owns questions on it works
                      out its part, `<home>.polar_share.<LINE>`, from its own answers only: six numbers (SHARE_FIELDS).
                      Nothing pools them here: adding the shares of a line gives what score.py gives for the whole line
                      (`pooled`, the sum the gather's pooling step, modules/descent/pool.py, makes; the tests use it too).

Which module owns a question is the item list the exam definitions generate (registry/items.json: the sphere each answer is
filed under, its instrument and its code). Nothing here names a station, a channel or a module's questions.
"""
import json
import math
import os

from . import score as S

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(os.path.dirname(HERE), "profile", "uprofile", "registry", "items.json")
# The six numbers of a share, in this order. The pulls are the item scores of score.py (y x d, -1 to +1 each).
SHARE_FIELDS = ("pull_sum", "answered", "shown", "pull_square_sum", "toward_a", "toward_b")
SHARE = "polar_share"          # <home>.polar_share.<LINE>
POOLED = "polar"               # the namespace of a line that draws on several spheres (lines.json)
DIGITS = 12                    # a sum is kept to twelve places, so adding shares in any order gives the same position
_C = {}


class _Map:
    """The answer-row names and the owner of every question of the key, read once."""

    def __init__(self, items_path=ITEMS, data=None):
        self.data = data or S.load()
        with open(items_path, encoding="utf-8") as f:
            rows = json.load(f)["rows"]
        self.to_polar = {}      # (instrument, code) -> (exam, item)
        self.owner = {}         # (exam, item) -> module
        self.instrument = {}    # (exam, item) -> instrument
        self.code = {}          # (exam, item) -> code
        for r in rows:
            if r["kind"] in ("item", "observer"):
                k = (r["exam"], str(r["item"]))
                self.to_polar[(r["instrument"], str(r["code"]))] = k
                self.owner[k] = r["module"]
                self.instrument[k] = r["instrument"]
                self.code[k] = str(r["code"])
        self.own_instruments = {}
        for k, m in self.owner.items():
            self.own_instruments.setdefault(m, set()).add(self.instrument[k])


def _map():
    if "map" not in _C:
        _C["map"] = _Map()
    return _C["map"]


def load(items_path=None):
    """The map of the generated item list (a path is for the tests)."""
    return _Map(items_path) if items_path else _map()


def _namespace(line):
    return line.get("namespace") or POOLED


def home_of(line):
    """The module a one-sphere line is made in (the first name of its namespace), or None for a line of several spheres."""
    ns = _namespace(line)
    return None if ns == POOLED else ns.split(".", 1)[0]


def line_key(line):
    """The registry key of a one-sphere line: its namespace and its name in lower case (anima_animus.polar.mf)."""
    return "%s.%s" % (_namespace(line), line["id"].lower())


def share_key(module, line_id):
    return "%s.%s.%s" % (module, SHARE, line_id)


def keys(module=None, m=None):
    """The polar readings each home module works out: [{"key", "home", "line", "kind": "line" or "share", "items":
    [(exam, item)], "instruments": {instrument: [codes]}}], for one module or every one. Read from lines.json and the
    item list; this is what the registry's rows for these keys are made from, and what each readings.py names in READINGS."""
    m = m or _map()
    data = m.data
    out = []
    for line in data.lines:
        lid = line["id"]
        items = list(data.on_line[lid])
        h = home_of(line)
        if h is not None:
            if module in (None, h):
                out.append(_row(m, line_key(line), h, lid, "line", items))
            continue
        for mod in sorted({m.owner[k] for k in items}):
            if module in (None, mod):
                out.append(_row(m, share_key(mod, lid), mod, lid, "share", [k for k in items if m.owner[k] == mod]))
    return out


def _row(m, key, home, line, kind, items):
    ins = {}
    for k in items:
        ins.setdefault(m.instrument[k], []).append(m.code[k])
    return {"key": key, "home": home, "line": line, "kind": kind, "items": items, "instruments": ins}


def readings_map(module):
    """{key: what it is made from} of the module's polar readings, in the form of a readings.py READINGS entry:
    ((instrument, "codes"), ...) one pair for each instrument the questions are filed under."""
    return {r["key"]: tuple((i, ",".join(c)) for i, c in r["instruments"].items()) for r in keys(module)}


# ---- the answers -------------------------------------------------------------------------------------
def latest_of(answers, m=None, pointed=None):
    """{(exam, item): {"answer": value}} of the answers an essence holds ({instrument: {code: answer}}), for the questions of
    the key. An essence holds one answer to each question: the take's own, the group it carried over, and every pointer resolved. pointed ({instrument: {code}}): the answers the
    essence holds only by pointer. They are another record's answers, counted where they were given, and score.py does not
    count a row filled `via` another item: they are left out."""
    m = m or _map()
    out = {}
    for inst, rows in (answers or {}).items():
        if not isinstance(rows, dict):
            continue
        skip = (pointed or {}).get(inst) or ()
        for code, v in rows.items():
            if code in skip:
                continue
            k = m.to_polar.get((inst, str(code)))
            if k is not None and v is not None:
                out[k] = {"answer": v}
    return out


def has_answers(module, answers, m=None, pointed=None):
    """Whether the essence holds an answer of its own filed under an instrument of `module` (not one it holds only by
    pointer): a take with none has no polar reading."""
    m = m or _map()
    return any(set(rows) - set((pointed or {}).get(i) or ()) for i in m.own_instruments.get(module, ())
               for rows in [(answers or {}).get(i) or {}])


# ---- one line, one share -----------------------------------------------------------------------------
LINE_FIELDS = ("placed", "position", "answered", "shown", "coverage", "sd", "half_width", "confidence", "one_sided",
               "sum_e", "n_eff")


def line_record(data, line_id, latest, forms=None):
    """score.py's result for one line, as a reading: its numbers and flags, without the answers behind it."""
    res = S.score_line(data, line_id, latest, forms)
    return {f: res[f] for f in LINE_FIELDS if f in res}


def share(data, line_id, keys, latest, forms=None):
    """One home's share of a line of several spheres (a signed line), from its own answers: `keys` are the line's questions
    that module owns. -> {SHARE_FIELDS: numbers}. The answers are read by score.item_entries, as score.py reads them; a
    two-way question (a forced choice, or a scale with both ends named) is worded toward both poles."""
    pulls = {k: data.key[k]["pull"] for k in keys}
    shown, entries, _ = S.item_entries(data, keys, pulls, latest, forms)
    a = b = 0
    for e in entries:
        if data.is_forced(e["exam"], e["item"]) or data.is_bipolar(e["exam"], e["item"]):
            a, b = a + 1, b + 1
        elif e["d"] < 0:
            a += 1
        else:
            b += 1
    c = [e["contribution"] for e in entries]
    return {"pull_sum": round(sum(c), DIGITS), "answered": len(entries), "shown": len(shown),
            "pull_square_sum": round(sum(x * x for x in c), DIGITS), "toward_a": a, "toward_b": b}


def readings(module, answers, forms=None, data=None, m=None, pointed=None):
    """{key: value} of the polar readings of `module` that its answers allow: its one-sphere lines and its share of each line
    of several spheres. {} when the essence holds no answer of the module's own."""
    m = m or _map()
    data = data or m.data
    if not has_answers(module, answers, m, pointed):
        return {}
    latest = latest_of(answers, m, pointed)
    out = {}
    for r in keys(module, m):
        if r["kind"] == "line":
            out[r["key"]] = line_record(data, r["line"], latest, forms)
        else:
            out[r["key"]] = share(data, r["line"], r["items"], latest, forms)
    return out


# ---- the sum of the shares (what the pooling step in modules/descent/pool.py calls; the proof and the tests use it too) ----
def pooled(shares, line_id, shown=None):
    """The position of a line of several spheres from the shares of its homes ([{SHARE_FIELDS}], those that reach), as the
    gather's pooling step adds them (C8 of docs/audit/tree-council-3/resolution.md): the sums, the position, the spread and
    band, the placement test, the one-sided flag, coverage and confidence. `shown`: the count of items the person can be shown on
    the whole line, when it is not the sum of these shares (a sphere sent none: resolution X30). -> the record `line_record`
    gives for the line."""
    s = {f: sum(x[f] for x in shares) for f in SHARE_FIELDS}
    if shown is not None:
        s["shown"] = shown
    n = s["answered"]
    p = sd = h = None
    if n:
        p = s["pull_sum"] / n
        sd = math.sqrt(max(0.0, s["pull_square_sum"] / n - p * p))   # from the sums: the shares carry no item scores
        h = S.Z * sd / math.sqrt(n)
    return dict(S.line_numbers(n, s["shown"], p, sd, h, bool(n and (s["toward_a"] == 0 or s["toward_b"] == 0))))
