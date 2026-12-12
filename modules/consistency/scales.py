"""Response scales: how each raw answer is put on a 0-1 footing, and back.

Every scale's `norm(answer, footing)` returns a value in [0, 1] in the direction of the
item's own wording (1 = the statement is endorsed / the higher-coded option), or None
when the answer carries no position (e.g. "unknown"). Reverse keying for scoring is not
applied here; it lives on the item (`reverse_keyed`) and is used only by scale-level sides.
`from_norm(value, footing)` maps a 0-1 value to the nearest raw answer of the scale; it is
the derivation rule for `ask_once` groups.
"""
from . import config


class Scale:
    id = ""
    points = None
    anchors = None          # list of (raw value, label) in scale order, or None if not in repo
    direction = ""
    values_in_repo = True    # False: the scale's values/anchors are not in the repository

    def norm(self, answer, footing=None):
        raise NotImplementedError

    def from_norm(self, value, footing=None):
        raise NotImplementedError

    def label(self, answer):
        for raw, lab in self.anchors or []:
            if str(raw) == str(answer):
                return lab
        return str(answer)

    def describe(self):
        return {"id": self.id, "points": self.points,
                "anchors": [[raw, lab] for raw, lab in self.anchors] if self.anchors else None,
                "direction": self.direction, "values_in_repo": self.values_in_repo}


class Likert(Scale):
    """Integer rating lo..hi; norm = (x - lo) / (hi - lo)."""

    def __init__(self, id, lo, hi, anchors, direction):
        self.id, self.lo, self.hi, self.direction = id, lo, hi, direction
        self.points = hi - lo + 1
        self.anchors = anchors

    def _num(self, answer):
        if isinstance(answer, bool):
            raise ValueError(f"{self.id}: not a rating: {answer!r}")
        if isinstance(answer, str):
            for raw, lab in self.anchors or []:
                if answer.strip().lower() == lab.lower():
                    return raw
            answer = answer.strip()
            if answer.lower() == "unknown":
                return None
        x = float(answer)
        if x != int(x) or not self.lo <= x <= self.hi:
            raise ValueError(f"{self.id}: answer {answer!r} is outside {self.lo}..{self.hi}")
        return int(x)

    def norm(self, answer, footing=None):
        x = self._num(answer)
        return None if x is None else (x - self.lo) / (self.hi - self.lo)

    def from_norm(self, value, footing=None):
        return int(round(self.lo + value * (self.hi - self.lo) + 1e-9))

    def raw(self, answer):
        return self._num(answer)


class Options(Scale):
    """Named options; each footing assigns every option a 0-1 value."""

    def __init__(self, id, options, footings, default_footing, derive, direction):
        self.id, self.direction = id, direction
        self.options = [o for o, _ in options]
        self.anchors = options
        self.points = len(options)
        self.footings, self.default_footing = footings, default_footing
        self.derive = derive  # footing -> {0-1 value: option} used by from_norm

    def key(self, answer):
        if isinstance(answer, int) and not isinstance(answer, bool) and 0 <= answer < len(self.options):
            return self.options[answer]
        a = str(answer).strip()
        for o, lab in self.anchors:
            if a.lower() in (o.lower(), lab.lower()):
                return o
        raise ValueError(f"{self.id}: unknown answer {answer!r}; options: {self.options}")

    def norm(self, answer, footing=None):
        return self.footings[footing or self.default_footing][self.key(answer)]

    def from_norm(self, value, footing=None):
        table = self.derive[footing or self.default_footing]
        best = min(table, key=lambda v: (abs(v - value), -v))
        return table[best]


class CountBands(Likert):
    """SOI-R items 1-3: a partner count or its band, coded 1..9 (or 1..5 on the 5-point form)."""

    def __init__(self, id, bands, direction):
        anchors = [(i + 1, lab) for i, (lab, _, _) in enumerate(bands)]
        super().__init__(id, 1, len(bands), anchors, direction)
        self.bands = bands

    def _num(self, answer):
        if isinstance(answer, str):
            a = answer.strip().replace("–", "-").lower()
            for i, (lab, lo, hi) in enumerate(self.bands):
                if a == lab.replace("–", "-").lower():
                    return i + 1
            if a == "unknown":
                return None
            answer = a
        if isinstance(answer, dict) and "count" in answer:
            n = int(answer["count"])
            for i, (lab, lo, hi) in enumerate(self.bands):
                if lo <= n and (hi is None or n <= hi):
                    return i + 1
            raise ValueError(f"{self.id}: count {n} fits no band")
        return super()._num(answer)

    def label(self, answer):
        x = self._num(answer)
        return self.bands[x - 1][0] if x else str(answer)


class ForcedChoice(Scale):
    """PASQ: choose (a) or (b). Item-level norm: a = 1, b = 0; a side's `pole` re-centres it."""
    id, points, direction = "pasq_ab", 2, "1 = option (a) chosen, 0 = option (b) chosen"
    anchors = [("a", "(a)"), ("b", "(b)")]

    def key(self, answer):
        a = str(answer).strip().lower().strip("()")
        if a not in ("a", "b"):
            raise ValueError(f"pasq_ab: answer must be a or b, got {answer!r}")
        return a

    def norm(self, answer, footing=None):
        return 1.0 if self.key(answer) == "a" else 0.0

    def from_norm(self, value, footing=None):
        return "a" if value >= 0.5 else "b"


class Categorical(Scale):
    """Unordered values; compared only through a side's `map` or by equality."""

    def __init__(self, id, values, direction="unordered"):
        self.id, self.values, self.direction = id, values, direction
        self.points = len(values) if values else None
        self.anchors = [(v, v) for v in values] if values else None
        self.values_in_repo = values is not None

    def key(self, answer):
        a = str(answer).strip().lower()
        if self.values and a not in self.values:
            raise ValueError(f"{self.id}: unknown value {answer!r}; values: {self.values}")
        return a

    def norm(self, answer, footing=None):
        return None

    def from_norm(self, value, footing=None):
        raise ValueError(f"{self.id}: categorical; no 0-1 inverse")


class Unanchored(Scale):
    """A scale whose point count is documented but whose values and anchors are not in the repo."""

    def __init__(self, id, points, direction):
        self.id, self.points, self.direction = id, points, direction
        self.values_in_repo = False

    def norm(self, answer, footing=None):
        raise ValueError(f"{self.id}: scale values and anchors are not in the repository")

    def from_norm(self, value, footing=None):
        raise ValueError(f"{self.id}: scale values and anchors are not in the repository")


class Free(Scale):
    """Free entry (text, number or date); compared only by a group's comparator."""

    def __init__(self, id, kind):
        self.id, self.kind, self.direction = id, kind, "not ordered"
        self.values_in_repo = kind != "unspecified"

    def norm(self, answer, footing=None):
        return None

    def from_norm(self, value, footing=None):
        raise ValueError(f"{self.id}: free entry; no 0-1 inverse")


R = config.RAADS_FOOTINGS


def _raads_derive_table(f):
    """0-1 value -> RAADS-R option written by ask_once; on ties the footing's RAADS_DERIVE_TRUE wins."""
    t = {}
    for o in (config.RAADS_DERIVE_TRUE.get(f), "never", "only_now", "now_and_young", "only_young"):
        if o:
            t.setdefault(R[f][o], o)
    return t


SCALES = {s.id: s for s in [
    Likert("qcae4", 1, 4, [(1, "Strongly disagree"), (2, "Slightly disagree"), (3, "Slightly agree"),
                           (4, "Strongly agree")], "4 = strongly agree with the statement"),
    Options("raadsr4", [("now_and_young", "True now and when I was young"), ("only_now", "True only now"),
                        ("only_young", "True only when I was younger than 16"), ("never", "Never true")],
            R, "now",
            {f: _raads_derive_table(f) for f in R},
            "statement true (in the footing's time frame) = 1"),
    CountBands("soir_count9", [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4", 4, 4), ("5–6", 5, 6),
                               ("7–9", 7, 9), ("10–19", 10, 19), ("20 or more", 20, None)],
               "more partners = higher code (1-9)"),
    Likert("agree9", 1, 9, [(1, "strongly disagree"), (9, "strongly agree")], "9 = strongly agree"),
    Likert("freq9", 1, 9, [(1, "never"), (2, "very seldom"), (3, "about once every two or three months"),
                           (4, "about once a month"), (5, "about once every two weeks"), (6, "about once a week"),
                           (7, "several times per week"), (8, "nearly every day"), (9, "at least once a day")],
           "9 = at least once a day"),
    CountBands("soir_count5", [("0", 0, 0), ("1", 1, 1), ("2–3", 2, 3), ("4–7", 4, 7), ("8 or more", 8, None)],
               "more partners = higher code (1-5)"),
    Likert("agree5", 1, 5, [(1, "strongly disagree"), (5, "strongly agree")], "5 = strongly agree"),
    Likert("freq5", 1, 5, [(1, "never"), (2, "very seldom"), (3, "about once a month"), (4, "about once a week"),
                           (5, "nearly every day")], "5 = nearly every day"),
    ForcedChoice(),
    Likert("presentation7", 1, 7, [(1, "very masculine"), (4, "neither"), (7, "very feminine")],
           "7 = very feminine"),
    Categorical("sex", ["male", "female", "intersex", "unknown"]),
    Categorical("gender_identity", ["man", "woman", "non-binary", "unknown"]),
    Categorical("orientation", ["heterosexual", "homosexual", "bisexual", "asexual", "other", "unknown"]),
    Categorical("speech_onset", ["usual", "late", "no information"]),
    Categorical("education_class", ["regular class", "special education"]),
    Categorical("unspecified_choice", None),
    Free("text", "text"), Free("number", "number"), Free("date", "date"), Free("time", "time"),
    Free("unspecified", "unspecified"),
    Likert("aacs11", 0, 10, [(0, "extremely masculine"), (5, "equally masculine and feminine"),
                             (10, "extremely feminine")],
           "10 = extremely feminine (modules/instruments/aacs.json; ends and centre from Chow & Jeffery 2018)"),
    Likert("paibor4", 0, 3, [(0, "False, Not at all true"), (1, "Slightly true"), (2, "Mainly true"),
                             (3, "Very true")], "3 = very true (docs/research/pai-bor/source.md section 4)"),
]}

SOIR_5PT = {"soir_count9": "soir_count5", "agree9": "agree5", "freq9": "freq5"}


def scale_for(item, meta=None):
    sid = item["response_scale"]["id"]
    if meta and str(meta.get("form", "")).startswith("5") and sid in SOIR_5PT:
        sid = SOIR_5PT[sid]
    return SCALES[sid]
