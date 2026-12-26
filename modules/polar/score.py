"""A person's answers in, positions out, exactly by modules/polar/data/rule.json.

Everything the rule and the key say is read from the data files (lines.json, key.json, rule.json,
frame.json, views.json) and the exam definitions (modules/exams/defs/*.json, for each item's
response format and show_if). Nothing here reads a profile key or a questionnaire score.

    from polar import score
    d = score.load()
    res = score.score(answers, d, as_of="2026-12-12T23:59:59Z")

`answers` is a list of {exam, item, answer, before_16?, skipped?, via?, answered_at?, _meta?}: every stored
answer row of the person. For each item the latest given answer on or before as_of is used (rows with
skipped true are not answers; "unknown" is an answer that counts as unanswered). When two rows of an item
have the same answered_at, the one later in the list counts (the stores list rows in the order they were
written). When as_of is given, a row with no answered_at is left out: it cannot be shown to be on or
before as_of. A row with _meta.form (the SOI-R "5-point" form) is read on that form's scale.

What the code settles where the rule is written in words (docs/modules/polar.md, "Settled in code"):
- a row filled `via` another item (an ask-once copy) is not counted again: an answer counts once,
  on the item that asked it;
- an item with show_if (the PASQB variants) is shown to the person only when the latest answer to
  its condition item meets the condition (PASQB: the pole the person entered in primd1..3); a variant
  that is not shown is not on the person's line, neither in `shown` nor in `answered`;
- forced choice = a format coded a / b; bipolar = a scale with both ends named (BIPOLAR_FORMATS);
  every other item is a one-sided statement for the one-sided flag; the flag is false for DRAW and
  FACE (read by endorsement, they have no d) and when nothing is answered.
"""
import glob
import json
import math
import os
import re
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
DEFS = os.path.join(os.path.dirname(HERE), "exams", "defs")

# Scales with both ends named (the definitions' two-pole "bipolar scale, end labels": AACS 0-10 masculine to
# feminine, TMF and own presentation 1-7). The rule names "bipolar item" without listing the formats.
BIPOLAR_FORMATS = ("aacs11", "polarity7", "presentation7")
# The two RAADS-R options that say the statement was true before 16 (option labels in raadsr.json:
# "True now and when I was young", "True only when I was younger than 16"). Used only by the before-16 ghost.
TRUE_BEFORE_16 = ("now_and_young", "only_young")
# Part B of a split response (modules/consistency/registry.py SPLIT_PART_B options), when a decisions file
# merges a RAADS-R item into another item's wording.
PART_B_YES = ("yes", "Yes", True)
PART_B_NO = ("no", "No", False)
# The SOI-R 5-point form: the definition maps soir_count9 to soir_count5, which the rule lists as
# "soir 5-point form" (agree5 and freq5 have entries of their own).
FORMAT_ALIASES = {"soir_count5": "soir 5-point form"}
UNKNOWN = "unknown"
Z = 1.96


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=OrderedDict)


def _num(s):
    """'+1', '-1/3', '0.5' -> float."""
    s = s.strip()
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b)
    return float(s)


class Format:
    """One answer format of rule.json: numeric codes lo..hi read as y = (x - mid) / half (or, for the
    ideal-point stage scale, e = (x - lo) / (hi - lo)), or named codes each with its y."""

    def __init__(self, name, entry):
        self.name = name
        self.entry = entry
        codes, y = entry["codes"], entry["y"]
        m = re.match(r"\s*(-?\d+)\.\.(-?\d+)", codes)
        self.endorsement = "endorsement" in y
        if m:
            self.kind = "numeric"
            self.lo, self.hi = int(m.group(1)), int(m.group(2))
            self.unknown_allowed = UNKNOWN in codes
            self.values = None
        else:
            self.kind = "named"
            names = [c.strip() for c in re.split(r"\s*/\s*", codes.split(",")[0])]
            pairs = re.findall(r"(\w+)\s*=\s*([+-]?\d+(?:/\d+)?)", y)
            if pairs:
                vals = {k: _num(v) for k, v in pairs}
            else:
                ys = [t for t in re.split(r"\s+/\s+", y.strip())]
                if len(ys) != len(names):
                    raise ValueError("rule format %s: %d codes, %d values" % (name, len(names), len(ys)))
                vals = dict(zip(names, (_num(t) for t in ys)))
            if set(vals) != set(names):
                raise ValueError("rule format %s: codes %s, values for %s" % (name, names, sorted(vals)))
            self.values = vals
            self.unknown_allowed = False

    def stated_linear(self):
        """(mid, half) as written in the rule's y, for the check; None when the rule writes no formula."""
        m = re.search(r"\(x - ([\d.]+)\) / ([\d.]+)", self.entry["y"])
        return (float(m.group(1)), float(m.group(2))) if m else None

    def read(self, value):
        """-> (y or e, None) or (None, reason it is unanswered)."""
        if value is None:
            return None, "missing"
        if value == UNKNOWN:
            return None, "unknown"
        if self.kind == "named":
            if isinstance(value, str) and value in self.values:
                return self.values[value], None
            return None, "not one of %s" % sorted(self.values)
        if isinstance(value, bool):
            return None, "not a number"
        try:
            x = float(value)
        except (TypeError, ValueError):
            return None, "not a number"
        if x != int(x) or not (self.lo <= x <= self.hi):
            return None, "not a code %d..%d" % (self.lo, self.hi)
        if self.endorsement:
            return (x - self.lo) / (self.hi - self.lo), None
        mid, half = (self.lo + self.hi) / 2.0, (self.hi - self.lo) / 2.0
        return (x - mid) / half, None


class Data:
    """The data files and what the code needs from the exam definitions."""

    def __init__(self, data_dir=DATA, defs_dir=DEFS):
        self.data_dir = data_dir
        L = _read(os.path.join(data_dir, "lines.json"))
        K = _read(os.path.join(data_dir, "key.json"))
        self.rule = _read(os.path.join(data_dir, "rule.json"))
        self.frame = _read(os.path.join(data_dir, "frame.json"))
        V = _read(os.path.join(data_dir, "views.json"))
        self.lines_file, self.key_file, self.views_file = L, K, V
        self.lines = L["lines"]
        self.line = OrderedDict((l["id"], l) for l in self.lines)
        self.groups = L["groups"]
        self.key = OrderedDict(((r["exam"], r["item"]), r) for r in K["items"])
        self.on_line = OrderedDict((i, []) for i in self.line)
        for k, r in self.key.items():
            if r["line"]:
                self.on_line[r["line"]].append(k)
        self.views = V["views"]
        # each view line's items and pulls depend only on the definitions: made once, not for every take
        self.view_line_keys = {(v["id"], l["id"]): ([(k["exam"], k["item"]) for k in v["key"] if k["line"] == l["id"]],
                                                    {(k["exam"], k["item"]): k["pull"] for k in v["key"] if k["line"] == l["id"]})
                               for v in self.views for l in v["lines"]}
        self.versions = OrderedDict([("lines", L["version"]), ("key", K["version"]), ("rule", self.rule["version"]),
                                     ("frame", self.frame["version"]), ("views", V["version"])])
        self.ideal_lines = set(self.rule["ideal_point"]["applies_to"])
        self.signed_lines = set(self.rule["signed_mean"]["applies_to"])
        # formats: each rule entry under each name it lists ("soir_count9, agree9, freq9")
        self.formats = {}
        for name, entry in self.rule["formats"].items():
            f = Format(name, entry)
            for n in [s.strip() for s in name.split(",")]:
                self.formats[n] = f
        for alias, name in FORMAT_ALIASES.items():
            if name in self.formats:
                self.formats[alias] = self.formats[name]
        # definitions
        self.defs = OrderedDict()
        self.item_def = {}
        for path in sorted(glob.glob(os.path.join(defs_dir, "*.json"))):
            d = _read(path)
            self.defs[d["id"]] = d
            for it in d["items"]:
                self.item_def[(d["id"], str(it["id"]))] = it
        # display-only ghosts: the items each one reads, found by the key's own left_out reasons
        self.ghost_items = {"observer": [k for k, r in self.key.items() if r["left_out"] and "observer twin" in r["left_out"]],
                            "ideal": [k for k, r in self.key.items() if r["left_out"] and "ideal ghost" in r["left_out"]]}
        do = self.rule["display_only"]
        self.ghost_lines = {name: list(OrderedDict.fromkeys(w for w in re.findall(r"\b[A-Z]{2,}\b", text)
                                                            if w in self.line))
                            for name, text in do.items()}

    def format_name(self, exam, item, form=None):
        """The item's response format, as asked (the SOI-R 5-point form when form says so)."""
        it = self.item_def[(exam, item)]
        fmt = it["response_format"]
        if form:
            alt = self.defs[exam].get("forms", {}).get(form, {}).get("response_formats", {})
            fmt = alt.get(fmt, fmt)
        return fmt

    def fmt(self, exam, item, form=None):
        name = self.format_name(exam, item, form)
        if name not in self.formats:
            raise KeyError("no rule format for %s.%s (%s)" % (exam, item, name))
        return self.formats[name]

    def is_forced(self, exam, item):
        f = self.fmt(exam, item)
        return f.kind == "named" and sorted(f.values) == ["a", "b"]

    def is_bipolar(self, exam, item):
        return self.format_name(exam, item) in BIPOLAR_FORMATS

    def line_direction(self, line_id):
        return self.line[line_id]["direction"]


_CACHE = {}


def load(data_dir=DATA, defs_dir=DEFS):
    k = (data_dir, defs_dir)
    if k not in _CACHE:
        _CACHE[k] = Data(data_dir, defs_dir)
    return _CACHE[k]


# ---- answers used -----------------------------------------------------------------------------------
def _time(a):
    return str(a.get("answered_at") or a.get("at") or "")


def latest_answers(answers, as_of=None):
    """{(exam, item): row} of the latest given answer per item on or before as_of. Skipped rows and rows
    filled `via` another item are not answers here. Times compare as ISO text (all UTC 'Z' in the stores)."""
    out = {}
    for a in answers:
        if a.get("skipped") or a.get("via"):
            continue
        t = _time(a)
        if as_of is not None and (not t or t > as_of):
            continue
        k = (a["exam"], str(a["item"]))
        if k not in out or _time(out[k]) <= t:
            out[k] = a
    return out


def row_form(a):
    """The form a row was answered on (its _meta.form, e.g. the SOI-R "5-point"), or None for the default."""
    m = a.get("_meta")
    f = m.get("form") if isinstance(m, dict) else None
    return f or None


def shown(data, key, latest):
    """True when the item can be shown to this person: no show_if, or its condition met by the latest
    answer to the condition item (PASQB variants: the pole entered in primd1..3)."""
    cond = data.item_def[key].get("show_if")
    if not cond:
        return True
    a = latest.get((key[0], str(cond["item"])))
    v = a and a.get("answer")
    if v is None:
        return False
    if "equals" in cond and v != cond["equals"]:
        return False
    if "in" in cond and v not in cond["in"]:
        return False
    return True


def poles(latest):
    """The PAS poles the person entered for PASQB (primd1..3), from the definitions' pole formats."""
    out = OrderedDict()
    for dim, item in (("ei", "primd1"), ("rf", "primd2"), ("au", "primd3")):
        a = latest.get(("pasqb", item))
        out[dim] = a.get("answer") if a else None
    return out


# ---- one line ----------------------------------------------------------------------------------------
def _round(v, n=4):
    return None if v is None else round(v, n)


def _signed(entries):
    n = len(entries)
    if n == 0:
        return None, None, None
    p = sum(e["contribution"] for e in entries) / n
    sd = math.sqrt(sum((e["contribution"] - p) ** 2 for e in entries) / n)
    return p, sd, Z * sd / math.sqrt(n)


def _ideal(entries):
    s = sum(e["y"] for e in entries)
    if s <= 0:
        return None, None, None, s, None
    p = sum(e["y"] * e["d"] for e in entries) / s
    sd = math.sqrt(sum(e["y"] * (e["d"] - p) ** 2 for e in entries) / s)
    n_eff = s * s / sum(e["y"] ** 2 for e in entries)
    return p, sd, Z * sd / math.sqrt(n_eff), s, n_eff


def item_entries(data, keys, pulls, latest, forms=None):
    """The items of one line that count for a person: keys = the items on it, pulls = {key: d or l}. -> (shown_keys,
    entries, ignored): the items the person can be shown, one entry per answered item (y, d and contribution as
    worked out, not yet rounded), and the answers that are not readable. score_items and the home modules'
    shares (polar/home.py) both read the answers through this one function."""
    forms = forms or {}
    shown_keys = [k for k in keys if shown(data, k, latest)]
    entries, ignored = [], []
    for k in shown_keys:
        a = latest.get(k)
        if a is None:
            continue
        y, why = data.fmt(k[0], k[1], row_form(a) or forms.get(k[0])).read(a.get("answer"))
        if why:
            if why not in ("missing", "unknown"):
                ignored.append({"exam": k[0], "item": k[1], "answer": a.get("answer"), "why": why})
            continue
        d = pulls[k]
        e = OrderedDict([("exam", k[0]), ("item", k[1]), ("answer", a.get("answer")),
                         ("answered_at", a.get("answered_at") or a.get("at")),
                         ("y", y), ("d", d), ("contribution", y * d),
                         ("reverse_keyed", bool(data.item_def[k].get("reverse_keyed")))])
        entries.append(e)
    return shown_keys, entries, ignored


def line_numbers(answered, n_shown, p, sd, h, one_sided, can_place=True):
    """The numbers and flags of a line from its position p, spread sd and band h (None when nothing is answered), the count
    answered and the count the person can be shown: placed, position, answered, shown, coverage, sd, half_width, confidence,
    one_sided, each rounded to 4 places. The one place the placement test, coverage and confidence are worked out: score_items
    gives it what the answers make, polar/home.py (the sum of the home modules' shares) what the sums make."""
    need = max(math.ceil(n_shown / 2.0), 3)
    cov = answered / n_shown if n_shown else 0.0
    out = OrderedDict()
    out["placed"] = bool(answered >= need and p is not None and can_place)
    out["position"] = _round(p)
    out["answered"] = answered
    out["shown"] = n_shown
    out["coverage"] = _round(cov)
    out["sd"] = _round(sd)
    out["half_width"] = _round(h)
    out["confidence"] = _round(cov * max(0.0, 1 - h) if h is not None else 0.0)
    out["one_sided"] = bool(one_sided)
    return out


def score_items(data, keys, pulls, kind, latest, forms=None, item_info=True):
    """Score one line (or view line): keys = the items on it, pulls = {key: d or l}, kind = 'signed' or
    'location'. -> the line's result with answers_behind."""
    shown_keys, entries, ignored = item_entries(data, keys, pulls, latest, forms)
    n_shown = len(shown_keys)
    answered = len(entries)
    sum_e = n_eff = None
    if kind == "location":
        p, sd, h, sum_e, n_eff = _ideal(entries)
    else:
        p, sd, h = _signed(entries)
    if kind == "location" or answered == 0:
        one_sided = False
    else:
        two_way = any(data.is_forced(e["exam"], e["item"]) or data.is_bipolar(e["exam"], e["item"]) for e in entries)
        one_sided = (not two_way) and len({e["d"] for e in entries}) == 1
    out = line_numbers(answered, n_shown, p, sd, h, one_sided, kind != "location" or sum_e > 0)
    if kind == "location":
        out["sum_e"] = _round(sum_e)
        out["n_eff"] = _round(n_eff)
    for e in entries:
        e["y"], e["contribution"] = round(e["y"], 4), round(e["contribution"], 4)
    out["answers_behind"] = sorted(entries, key=lambda e: e["contribution"])
    if ignored:
        out["ignored"] = ignored
    return out


def score_line(data, line_id, latest, forms=None):
    kind = "location" if line_id in data.ideal_lines else "signed"
    keys = data.on_line[line_id]
    res = score_items(data, keys, {k: data.key[k]["pull"] for k in keys}, kind, latest, forms)
    res["made_at"] = data.line[line_id].get("made_at")
    return res


# ---- the sphere view ---------------------------------------------------------------------------------
def _det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def _solve3(m, b):
    d = _det3(m)
    out = []
    for c in range(3):
        mc = [[b[r] if j == c else m[r][j] for j in range(3)] for r in range(3)]
        out.append(_det3(mc) / d)
    return out


def sphere(data, positions):
    """positions: {line: p} over the placed lines. Least squares x = (U^T U)^-1 U^T p; needs at least 3 lines
    not all in one plane. -> {x, fit, visible_share, hidden_share, lines_placed}."""
    ids = [i for i in data.line if positions.get(i) is not None]
    out = OrderedDict([("x", None), ("fit", None), ("visible_share", None), ("hidden_share", None),
                       ("lines_placed", len(ids))])
    if len(ids) < 3:
        return out
    U = [data.line_direction(i) for i in ids]
    p = [positions[i] for i in ids]
    M = [[sum(u[r] * u[c] for u in U) for c in range(3)] for r in range(3)]
    if abs(_det3(M)) < 1e-9 * max(1.0, len(ids)) ** 3:
        return out  # all in one plane
    b = [sum(pk * u[r] for pk, u in zip(p, U)) for r in range(3)]
    x = _solve3(M, b)
    ss = sum(pk * pk for pk in p)
    res = sum((pk - sum(u[r] * x[r] for r in range(3))) ** 2 for pk, u in zip(p, U))
    fit = 1 - res / ss if ss > 0 else None
    tot = sum(abs(pk) for pk in p)
    vis = math.sqrt(sum(v * v for v in b)) / tot if tot > 0 else None
    out["x"] = [round(v, 4) for v in x]
    out["fit"] = _round(fit)
    out["visible_share"] = _round(vis)
    out["hidden_share"] = _round(None if fit is None else 1 - fit)
    return out


# ---- ghosts (display only, never stored, never in the sphere view) -----------------------------------
def _common_pull(data, line_id):
    pulls = {data.key[k]["pull"] for k in data.on_line[line_id]}
    if len(pulls) != 1:
        raise ValueError("%s: its items do not all point one way; no single rule for its ghosts" % line_id)
    return pulls.pop()


def _mean_of(data, keys, d, latest):
    cs = []
    for k in keys:
        a = latest.get(k)
        if a is None:
            continue
        y, why = data.fmt(*k).read(a.get("answer"))
        if why is None:
            cs.append(d * y)
    return _round(sum(cs) / len(cs)) if cs else None


def _before16(data, line_id, latest):
    cs = []
    for k in data.on_line[line_id]:
        if data.format_name(*k) != "raadsr4":
            continue
        a = latest.get(k)
        if a is None:
            continue
        b16 = a.get("before_16")
        v = a.get("answer")
        if b16 in PART_B_YES:
            y = 1
        elif b16 in PART_B_NO:
            y = -1
        elif v in TRUE_BEFORE_16:
            y = 1
        elif v in data.fmt(*k).values:
            y = -1
        else:
            continue
        cs.append(data.key[k]["pull"] * y)
    return _round(sum(cs) / len(cs)) if cs else None


def ghosts(data, latest):
    out = OrderedDict()
    for line_id in data.ghost_lines.get("observer_twin", []):
        out["observer_" + line_id] = _mean_of(data, data.ghost_items["observer"], _common_pull(data, line_id), latest)
    for line_id in data.ghost_lines.get("ideal_ghost", []):
        out["ideal_" + line_id] = _mean_of(data, data.ghost_items["ideal"], _common_pull(data, line_id), latest)
    for line_id in data.ghost_lines.get("before16_ghost", []):
        out["before16_" + line_id] = _before16(data, line_id, latest)
    return out


# ---- views outside the frame (the PAS's own axes) ----------------------------------------------------
def score_views(data, latest, forms=None):
    out = OrderedDict()
    for v in data.views:
        lines = OrderedDict()
        for l in v["lines"]:
            ks, pulls = data.view_line_keys[v["id"], l["id"]]
            lines[l["id"]] = score_items(data, ks, pulls, "signed", latest, forms)
        point = [lines[l["id"]]["position"] for l in v["lines"]]
        out[v["id"]] = OrderedDict([("outside_frame", bool(v.get("outside_frame"))), ("lines", lines),
                                    ("x", point if all(p is not None for p in point) else None)])
    return out


# ---- a person -----------------------------------------------------------------------------------------
def score(answers, data=None, as_of=None, forms=None, behind=True):
    """All positions for one person as of a time. -> {as_of, versions, pasqb_poles, lines, sphere, ghosts,
    views}. With behind=False the answers_behind lists are left out."""
    data = data or load()
    latest = latest_answers(answers, as_of)
    lines = OrderedDict((i, score_line(data, i, latest, forms)) for i in data.line)
    placed = {i: r["position"] for i, r in lines.items() if r["placed"]}
    views = score_views(data, latest, forms)
    if not behind:
        for r in lines.values():
            r.pop("answers_behind", None)
        for v in views.values():
            for r in v["lines"].values():
                r.pop("answers_behind", None)
    return OrderedDict([("as_of", as_of), ("versions", data.versions), ("pasqb_poles", poles(latest)),
                        ("lines", lines), ("sphere", sphere(data, placed)), ("ghosts", ghosts(data, latest)),
                        ("views", views)])


# ---- checks the CLI runs ------------------------------------------------------------------------------
def check_rule(data=None):
    """Every keyed item (line, view or ghost) has a rule format; each numeric format's written formula equals
    the one the codes give; the rule's test vectors come out. Raises AssertionError; returns a summary."""
    data = data or load()
    keys = [k for k, r in data.key.items() if r["line"]]
    keys += [(k["exam"], k["item"]) for v in data.views for k in v["key"]]
    keys += data.ghost_items["observer"] + data.ghost_items["ideal"]
    used = set()
    for k in keys:
        f = data.fmt(*k)
        used.add(f.name)
        if data.key.get(k, {}).get("line") in data.ideal_lines:
            assert f.endorsement, (k, f.name)
    for name, f in set((f.name, f) for f in data.formats.values()):
        if f.kind == "numeric" and not f.endorsement:
            st = f.stated_linear()
            assert st is not None, name
            want = ((f.lo + f.hi) / 2.0, (f.hi - f.lo) / 2.0)
            assert abs(st[0] - want[0]) < 1e-9 and abs(st[1] - want[1]) < 1e-9, (name, st, want)
    assert set(data.ideal_lines) | set(data.signed_lines) == set(data.line), "every line has one scoring kind"
    assert not set(data.ideal_lines) & set(data.signed_lines)
    for k, r in data.key.items():
        if r["line"]:
            assert (r["kind"] == "location") == (r["line"] in data.ideal_lines), k
    assert data.ghost_items["observer"] and data.ghost_items["ideal"]
    assert all(data.ghost_lines.get(n) for n in ("observer_twin", "ideal_ghost", "before16_ghost")), data.ghost_lines
    run_test_vectors(data)
    return {"formats_used": sorted(used), "test_vectors": len(data.rule["test_vectors"])}


def _vector_answers(tv):
    out = []
    for k, v in tv["answers"].items():
        exam, item = k.split(".", 1)
        out.append({"exam": exam, "item": item, "answer": v, "answered_at": "2026-01-01T00:00:00Z"})
    return out


def run_test_vectors(data=None):
    """The rule's test vectors. Raises AssertionError with the first mismatch."""
    data = data or load()
    tvs = data.rule["test_vectors"]
    for tv in tvs:
        if "sphere_positions" in tv:
            pos = tv["sphere_positions"]
            s = sphere(data, pos)
            _close(s["x"], tv["x"], 1e-3, "sphere x")
            _close(s["fit"], tv["fit"], 1e-3, "sphere fit")
            _close(s["visible_share"], tv["visible_share"], 1e-3, "visible share")
            grp = next(g for g in data.groups if g["id"] == "T7")
            s7 = sphere(data, {k: v for k, v in pos.items() if k not in grp["lines"]})
            _close(s7["x"], tv["x_with_T7_unplaced"], 1e-3, "sphere x without T7")
            _close(s7["fit"], tv["fit_with_T7_unplaced"], 1e-3, "fit without T7")
        elif tv["line"] == "DRAW":
            ans = draw_vector_answers(tv["answers"])
            r = score_line(data, "DRAW", latest_answers(ans))
            _close(r["sum_e"], tv["sum_e"], 1e-3, "DRAW sum e")
            se_l = sum(e["contribution"] for e in r["answers_behind"])
            _close(se_l, tv["sum_e_times_l"], 1e-3, "DRAW sum e*l")
            for f in ("position", "sd", "n_eff", "half_width"):
                _close(r[f], tv[f], 2e-3, "DRAW " + f)
        else:
            ans = _vector_answers(tv)
            # the person's poles as the vector states them (F shown): enter primd2 = F
            m = re.match(r"([EIRFAU]) ", tv.get("person_poles", ""))
            if m:
                dim = {"E": "primd1", "I": "primd1", "R": "primd2", "F": "primd2", "A": "primd3", "U": "primd3"}[m.group(1)]
                ans.append({"exam": "pasqb", "item": dim, "answer": m.group(1), "answered_at": "2026-01-01T00:00:00Z"})
            r = score_line(data, tv["line"], latest_answers(ans))
            got = {"%s.%s" % (e["exam"], e["item"]): e["contribution"] for e in r["answers_behind"]}
            for k, c in tv["contributions"].items():
                _close(got.get(k), c, 1e-3, "%s contribution %s" % (tv["line"], k))
            for f in ("position", "sd", "half_width", "coverage", "confidence"):
                _close(r[f], tv[f], 1e-3, "%s %s" % (tv["line"], f))
    return len(tvs)


def draw_vector_answers(text):
    """The DRAW test vector's answers, read from its words: 'anima s1: 2,2,1; s2: ...; all 12 animus stage
    items answered 1'."""
    out = []
    m = re.search(r"anima (.*?); all (\d+) animus stage items answered (\d)", text)
    for part in m.group(1).split(";"):
        stage, vals = part.strip().split(":")
        stage = stage.replace("anima", "").strip()
        for n, v in enumerate(vals.split(","), 1):
            out.append({"exam": "anima_animus", "item": "aa_anima_%s_%d" % (stage, n), "answer": int(v)})
    for s in range(1, 5):
        for n in range(1, 4):
            out.append({"exam": "anima_animus", "item": "aa_animus_s%d_%d" % (s, n), "answer": int(m.group(3))})
    return out


def _places(v):
    """Half a unit of the last decimal written in a test vector's number (9.31 -> 0.005)."""
    s = repr(float(v))
    return 0.5 * 10 ** -(len(s.split(".")[1]) if "." in s else 0)


def _close(a, b, tol, what):
    if isinstance(b, list):
        assert a is not None and len(a) == len(b), (what, a, b)
        for x, y in zip(a, b):
            assert abs(x - y) <= max(tol, _places(y)) + 1e-9, (what, a, b)
        return
    assert a is not None and abs(a - b) <= max(tol, _places(b)) + 1e-9, (what, a, b)
