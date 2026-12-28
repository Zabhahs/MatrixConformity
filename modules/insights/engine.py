"""Insight engine: load rules, evaluate them against a profile snapshot, rank, fill templates.

Authoritative description: docs/modules/insights.md.
"""
import mclog
import glob
import json
import math
import os
import re

from consistency.registry import exam_module

from . import expr
from .expr import Missing, Undefined

HERE = os.path.dirname(os.path.abspath(__file__))
RULES_DIR = os.path.join(HERE, "rules")
LEXICON_DIR = os.path.join(HERE, "..", "symbols", "lexicon")

# ---- tuning (docs/modules/insights.md, Tuning) ---------------------------------------------
DEFAULT_CONFIDENCE = 0.7     # conf(); and the fidelity of a rule none of whose keys Da'at measures
STATUS_WEIGHT = {"sourced": 1.0, "proposed": 0.85}
GROUPS = ["now", "pattern", "relationship", "timing", "next_step"]
GROUP_TITLES = {"now": "Now", "pattern": "Pattern", "relationship": "Relationship",
                "timing": "Timing", "next_step": "Next step"}
MOON_DEG_PER_MIN = 13.176 / 1440.0   # mean lunar motion, degrees per minute of birth-time error
NAKSHATRA_DEG = 360.0 / 27            # docs/modules/jyotish.md, Chart
# The seven bodies in the order of the cuneiform horoscopes (docs/modules/babylonian.md, Method).
BAB_BODIES = ("Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars")



def _scorer_ranges():
    """Score ranges (min, max, items), read from the scorers that define them (qcae.scoring,
    raadsr.key; docs/audit/data-chain/review.md 12). SOI-R ranges follow the take's aggregation and
    form (soir.scoring.facet_range)."""
    from qcae import scoring as qcae_scoring
    from raadsr import key as raadsr_key
    out = {k: qcae_scoring.score_range(k) for k in qcae_scoring.ITEM_COUNT}
    out.update({k: raadsr_key.score_range(k) for k in raadsr_key.KEYS})
    # the readings that were in extra, and the 0-1 readings each home module computes (docs/VISION.md,
    # fifteenth and sixteenth statements): ranges from the module that defines them
    from anima_animus import scorer as aa_scorer
    from pas import signals as pas_signals
    from qcae import signals as qcae_signals
    from raadsr import signals as raadsr_signals
    for m in (pas_signals, qcae_signals, raadsr_signals, aa_scorer):
        out.update(m.RANGES)
    return out


RANGES = _scorer_ranges()

# Which exam supplies a key (for "skipped: unlocked by ...").
EXAMS = [
    ("anima_animus.polarity.observer", "TMF polarity, rated by an observer"),
    ("anima_animus.polarity.gap", "TMF polarity, rated by an observer"),
    ("anima_animus.polarity.", "TMF polarity, self-rated"),
    ("anima_animus.type.", "SL-TDI type read"),
    ("anima_animus.anima.", "Anima / Animus stage read"),
    ("anima_animus.animus.", "Anima / Animus stage read"),
    ("anima_animus.", "Anima / Animus intake questions (orientation, presentation)"),
    ("aacs.", "AACS (masculine and feminine, self form)"),
    ("subject.", "About you: sex at birth, identity, birth data"),
    ("pas.", "PAS (weighted Wechsler subtest scores)"),
    ("qcae.", "QCAE (empathy questionnaire)"),
    ("raadsr.", "RAADS-R (autism-spectrum questionnaire)"),
    ("soir.", "SOI-R (sociosexual orientation questionnaire)"),
    ("borderline.", "Borderline composite (scored from the other modules)"),
    ("jyotish.", "Jyotish (birth date, time and place)"),
    ("babylonian.", "Babylonian sky (birth date, and place if known)"),
    ("journal.", "Journal intake (your own writing)"),
    ("intake.", "Chat intake export"),
    ("consistency.", "Cross-exam consistency check"),
]

PAS_DIMS = (("ei", "E-I"), ("rf", "R-F"), ("au", "A-U"))
APPEAR = {"E": "I", "I": "E", "R": "F", "F": "R", "A": "U", "U": "A"}


def exam_for(key):
    for prefix, name in EXAMS:
        if key.startswith(prefix):
            return name
    return key.split(".")[0]


# ---- loading -----------------------------------------------------------------------------
_JSON = {}


def read_json(path):
    """A rules, lexicon or template file, read once per change of the file. What it gives is shared: no caller changes it
    (load_rules only sets the same `_file` and `value` again each time)."""
    st = os.stat(path)
    stamp = (st.st_mtime_ns, st.st_size)
    got = _JSON.get(path)
    if got is None or got[0] != stamp:
        with open(path, encoding="utf-8") as f:
            got = _JSON[path] = (stamp, json.load(f))
    return got[1]


def load_rules(rules_dir=RULES_DIR):
    rules, tables, thresholds = [], {}, {}
    for path in sorted(glob.glob(os.path.join(rules_dir, "*.json"))):
        data = read_json(path)
        name = os.path.basename(path)
        if name == "thresholds.json":
            thresholds.update(data)
        elif name == "tables.json":
            tables.update(data)
        else:
            for r in data:
                r["_file"] = name
                rules.append(r)
    ids = [r["id"] for r in rules]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise ValueError("duplicate rule ids: %s" % ", ".join(dup))
    for th in thresholds.values():
        if th.get("value_from"):
            th["value"] = threshold_from(th["value_from"])
    return rules, tables, thresholds


def threshold_from(ref):
    """A threshold's value read from the module that defines it: "module:TABLE:key", for example
    "raadsr.key:CUT:raadsr.total" (docs/audit/data-chain/review.md 12: one place per cut point)."""
    import importlib
    mod, table, key = ref.split(":", 2)
    return getattr(importlib.import_module(mod), table)[key]


def load_lexicon(lex_dir=LEXICON_DIR):
    lex = {}
    for path in sorted(glob.glob(os.path.join(lex_dir, "*.json"))):
        for e in read_json(path):
            lex[e["id"]] = e
    return lex


def first_sentence(text):
    m = re.match(r"(.+?\.)(\s+[A-Z]|$)", text or "", re.S)
    return (m.group(1) if m else text or "").strip()


def div_modules(d):
    """Modules of a divergence: those of its items[].exam (docs/modules/consistency.md section 5)."""
    out = []
    if isinstance(d, dict):
        for it in d.get("items") or []:
            ex = it.get("exam") if isinstance(it, dict) else str(it).split(".", 1)[0]
            m = exam_module(ex)
            if m and m not in out:
                out.append(m)
    return out


# ---- evaluation context ------------------------------------------------------------------
class Context:
    def __init__(self, snap, tables, thresholds, unlock):
        self.s, self.tables, self.thr, self.unlock = snap, tables, thresholds, unlock

    def get(self, key):
        if key.endswith(".*"):
            ks = self.s.matching(key)
            if not ks:
                raise Missing(key)
            return {k: self.s.values[k] for k in ks}
        v = self.s.values.get(key)
        if v is None:
            raise Missing(key)
        return v

    def threshold(self, name):
        if name not in self.thr:
            raise expr.ParseError("unknown threshold T.%s" % name)
        v = self.thr[name].get("value")
        if v is None:
            raise Undefined("T.%s (%s)" % (name, self.thr[name].get("defined_by", "not defined")))
        return v

    # functions whose arguments are key names, not values
    RAW = {"has", "frac", "item_mean", "prev", "delta", "conf", "retakes", "age_days", "soir_frac",
           "soir_item", "soir_norm_z", "soir_norm_frac", "pfrac", "top_key", "top_value", "second_value", "span", "agree", "raads"}

    def call(self, name, args):
        fn = getattr(self, "f_" + name, None)
        if fn is None:
            raise expr.ParseError("unknown function %s()" % name)
        if name in self.RAW:
            keys = []
            for a in args:
                if a[0] != "key":
                    raise expr.ParseError("%s() takes profile key names" % name)
                keys.append(a[1])
            return fn(*keys)
        if name == "if" and len(args) == 3:  # evaluate only the branch taken
            return expr.evaluate(args[1] if expr.evaluate(args[0], self) else args[2], self)
        return fn(*[expr.evaluate(a, self) for a in args])

    # -- key functions
    def f_has(self, key):
        return self.s.has(key)

    def f_frac(self, key):
        v = self.get(key)
        lo, hi = self._range(key)
        return (v - lo) / float(hi - lo)

    def _range(self, key):
        if key in RANGES:
            return RANGES[key][:2]
        if key.startswith("soir."):
            lo, hi = self._soir_range(key)
            return lo, hi
        m = self.s.meta(key)
        if key.startswith("borderline.") and m.get("value_range"):
            return m["value_range"]
        if key.startswith("anima_animus.polarity.") and m.get("polarity_range"):
            r = self.s.module_meta("anima_animus").get("polarity_range") or m.get("polarity_range")
            return r
        if key.startswith("anima_animus.type.") and self.s.module_meta("anima_animus").get("type_range"):
            return self.s.module_meta("anima_animus")["type_range"]
        raise Undefined("range of %s is not defined" % key)

    def _soir_scale(self):
        from soir.scoring import AGGREGATIONS, FORMS, TOP
        m = self.s.module_meta("soir")
        agg, form = m.get("aggregation"), m.get("form")
        if agg not in AGGREGATIONS or form not in FORMS:
            raise Undefined("SOI-R observation does not record aggregation (sum/average) and form (9-point/5-point)")
        return agg, TOP[form]

    def _soir_range(self, key):
        from soir.scoring import facet_range
        m = self.s.module_meta("soir")
        self._soir_scale()
        return facet_range(key, m["aggregation"], m["form"])

    def f_soir_item(self, key):
        from soir.norms import to_item_mean
        agg, top = self._soir_scale()
        return to_item_mean(self.get(key), agg, key)

    def f_soir_frac(self, key):
        agg, top = self._soir_scale()
        return (self.f_soir_item(key) - 1) / float(top - 1)

    # SOI-R against the author's norm tables (modules/soir/norms.json; docs/modules/insights.md 11.4):
    # a position, no cut-off. Since T8 (docs/OPEN-ITEMS.md) the position is worked out when the take is opened,
    # from SOI-R's answers and the About you answers the take points to (soir.readings.work_out); a take stored
    # before T8 carries it as its soir.norm.* keys. Either way it arrives here as gathered keys: nothing here
    # recomputes the row, the age or z (docs/audit/data-chain/review.md 6).
    SOIR_NORM_BIRTH = "subject.birth.date"
    SOIR_NORM_FACETS = ("soir.behavior", "soir.attitude", "soir.desire")
    SOIR_FACET_NAMES = {"soir.behavior": "Behavior", "soir.attitude": "Attitude", "soir.desire": "Desire"}

    def _soir_norm(self):
        """The norm block of the SOI-R take, from its soir.norm.* keys."""
        from soir.observe import norm_block
        self._soir_scale()
        nr = norm_block(self.s.values)
        if nr:
            return nr
        if self.s.values.get("soir.norm.refused"):
            raise Undefined("SOI-R norms: %s" % self.s.values["soir.norm.refused"])
        if not self.s.has(self.SOIR_NORM_BIRTH):
            raise Missing(self.SOIR_NORM_BIRTH)
        # a birth date is given, but the SOI-R take was scored before it was: the next take reads it
        raise Missing("soir.norm.z.*")

    def _soir_norm_sex(self):
        return self._soir_norm()["row"]["sex"]

    def f_soir_norm_z(self, key):
        """(item average - M) / SD for the subject's norm row and age group on the form taken, as stored."""
        z = (self._soir_norm().get("z") or {}).get(key)
        if z is None:
            raise Missing("soir.norm (%s)" % key)
        return z

    def f_soir_norm_frac(self, key):
        """The group's mean on the facet's 0-1 range: (M - 1) / (top - 1)."""
        agg, top = self._soir_scale()
        mean = (self._soir_norm().get("m") or {}).get(key)
        if mean is None:
            raise Missing("soir.norm (%s)" % key)
        return (mean - 1) / float(top - 1)

    def _soir_norm_far(self):
        """The facet furthest from its group mean (largest |z|; the facet order breaks a tie) and its z."""
        zs = [(k, self.f_soir_norm_z(k)) for k in self.SOIR_NORM_FACETS]
        return max(zs, key=lambda kz: abs(kz[1]))

    def f_soir_norm_far(self):
        return self.SOIR_FACET_NAMES[self._soir_norm_far()[0]]

    def f_soir_norm_side(self):
        zv = self._soir_norm_far()[1]
        return "above" if zv > 0 else "below" if zv < 0 else "at"

    def f_soir_norm_group(self):
        """Who the row describes, in words; outside the tables, the age group actually read."""
        row = self._soir_norm()["row"]
        pooled = row["sex"] == "pooled"
        label, outside = row["group"], bool(row.get("age_outside_table"))
        if not outside:
            return "people of your age group, men and women together" if pooled else "people of your sex and age group"
        ages = ("over " + number_words(int(label[1:]))) if label.startswith(">") else \
            " to ".join(number_words(int(x)) for x in label.split("-"))
        who = "people aged %s, men and women together" % ages if pooled else "people of your sex aged %s" % ages
        return who + ", the nearest age group in the tables"

    def f_soir_norm_gap(self):
        """|soir_frac(k) - soir_norm_frac(k)| for the furthest facet k."""
        k = self._soir_norm_far()[0]
        return abs(self.f_soir_frac(k) - self.f_soir_norm_frac(k))

    def f_span(self, key):
        """Width of the key's documented or recorded range."""
        lo, hi = self._range(key)
        return float(hi - lo)

    def f_pfrac(self, key):
        """Polarity or type value as a fraction of the scale recorded on the observation."""
        return self.f_frac(key)

    def f_item_mean(self, key):
        if key not in RANGES:
            raise Undefined("item count of %s is not documented" % key)
        return self.get(key) / float(RANGES[key][2])

    def f_prev(self, key):
        v = self.s.previous(key)
        if v is None:
            raise Missing(key + " (earlier take)")
        return v

    def f_delta(self, key):
        return self.get(key) - self.f_prev(key)

    def f_conf(self, key):
        c = self.s.meta(key).get("confidence")
        return DEFAULT_CONFIDENCE if c is None else c

    def f_retakes(self, key):
        return self.s.meta(key).get("retake_count") or 0

    def f_age_days(self, key):
        from .profile import to_date
        t = self.s.meta(key).get("observed_at")
        if not t:
            raise Undefined("observation date of %s not recorded" % key)
        return (self.s.asof - to_date(t)).days

    # -- value functions
    def f_ramp(self, x, a, b):
        if a == b:
            return 1.0 if x >= a else 0.0
        return max(0.0, min(1.0, (x - a) / float(b - a)))

    def f_if(self, cond, a, b):
        return a if cond else b

    def f_clamp(self, x, lo, hi):
        return max(lo, min(hi, x))

    def f_abs(self, x):
        return abs(x)

    def f_min(self, *xs):
        return min(xs[0] if len(xs) == 1 else xs)

    def f_max(self, *xs):
        return max(xs[0] if len(xs) == 1 else xs)

    def f_mean(self, *xs):
        xs = xs[0] if len(xs) == 1 else xs
        return sum(xs) / float(len(xs))

    def f_round(self, x, nd=0):
        r = round(x, int(nd))
        return int(r) if nd == 0 else r

    def f_len(self, x):
        return len(x)

    def f_pct(self, x):
        return "%d%%" % round(100 * x)

    def f_cat(self, *xs):
        return "".join(fmt(x) for x in xs)

    def f_join(self, xs, sep=", "):
        return sep.join(fmt(x) for x in xs) if xs else "none"

    def f_lookup(self, table, value):
        t = self.tables.get(table)
        if t is None:
            raise expr.ParseError("unknown table %s" % table)
        v = t.get(str(value))
        if v is None:
            raise Undefined("table %s has no entry %r" % (table, value))
        return v

    def f_pole(self, sym):
        return str(sym).rstrip("+")

    def f_plus(self, sym):
        return str(sym).endswith("+")

    f_comp = f_pole

    def f_ds_band(self, sym):
        bands = {"l+": "very_low", "l": "low", "m": "moderate", "h": "high", "h+": "very_high",
                 "u+": "very_low", "u": "low", "c": "moderate", "c+": "very_high"}
        if sym not in bands:
            raise Undefined("Digit Symbol reading %r is not in the chart or prose symbol sets" % sym)
        return bands[sym]

    def f_argmax(self, *xs):
        xs = xs[0] if len(xs) == 1 else xs
        return 1 + max(range(len(xs)), key=lambda i: xs[i])

    def f_share_max(self, *xs):
        xs = xs[0] if len(xs) == 1 else xs
        if any(x < 0 for x in xs) or sum(xs) == 0:
            raise Undefined("stage spread values are not non-negative weights")
        return max(xs) / float(sum(xs))

    def f_asof(self):
        return str(self.s.asof)

    def f_meta(self, module, field):
        """A vessel's field: the gather's measure (scale fields) first, then the provenance view."""
        v = self.s.module_meta(module).get(field)
        if v is None:
            raise Missing("%s observation field %s" % (module, field))
        return v

    def f_has_meta(self, module, field):
        return self.s.module_meta(module).get(field) is not None

    # -- PAS
    def _pas(self, dim, level):
        return self.get("pas.%s.%s" % (dim, level))

    def f_pas_basic(self):
        return "".join(self.f_pole(self._pas(d, "primitive")) + self.f_comp(self._pas(d, "compensation"))[0]
                       for d, _ in PAS_DIMS)

    def f_pas_cluster(self):
        out = ""
        for d, _ in PAS_DIMS:
            p = self.f_pole(self._pas(d, "primitive"))
            out += (APPEAR[p] if self.f_comp(self._pas(d, "compensation")) == "c" else p).lower()
        return out

    def f_pas_appear(self, dim):
        p = self.f_pole(self._pas(dim, "primitive"))
        return APPEAR[p] if self.f_comp(self._pas(dim, "compensation")) == "c" else p

    def f_pas_dims(self, kind):
        out = []
        for d, label in PAS_DIMS:
            prim, c, m = self._pas(d, "primitive"), self._pas(d, "compensation"), self._pas(d, "modification")
            ok = {"compensated": self.f_comp(c) == "c", "uncompensated": self.f_comp(c) == "u",
                  "modified": self.f_comp(m) == "c", "unmodified": self.f_comp(m) == "u",
                  "unmodified_plus": m == "u+",
                  "repression": self.f_plus(prim) and c == "c+",
                  "late_surface": self.f_comp(c) == "u" and self.f_comp(m) == "c"}[kind]
            if ok:
                out.append(label)
        return out

    # -- Anima / Animus
    def f_stage_top(self, fig):
        return self.f_argmax([self.get("anima_animus.%s.stage.%d" % (fig, i)) for i in range(1, 5)])

    def f_stage_share(self, fig):
        return self.f_share_max([self.get("anima_animus.%s.stage.%d" % (fig, i)) for i in range(1, 5)])

    def f_stage_top_prev(self, fig):
        return self.f_argmax([self.f_prev("anima_animus.%s.stage.%d" % (fig, i)) for i in range(1, 5)])

    def f_type_frac(self, mode):
        r = self.s.module_meta("anima_animus").get("type_range")
        if not r:
            raise Undefined("SL-TDI score range not recorded (anima_animus observation type_range)")
        return (self.get("anima_animus.type." + mode) - r[0]) / float(r[1] - r[0])

    def f_polarity_dir(self):
        fem = self.s.module_meta("anima_animus").get("polarity_feminine_high")
        if fem is None:
            raise Undefined("polarity sign convention not recorded (anima_animus observation polarity_feminine_high)")
        gap = self.get("anima_animus.polarity.gap")
        return ("more feminine" if (gap > 0) == bool(fem) else "more masculine") if gap else "the same"

    def f_polarity_span(self):
        r = self.s.module_meta("anima_animus").get("polarity_range")
        if not r:
            raise Undefined("polarity scale not recorded (anima_animus observation polarity_range)")
        return float(r[1] - r[0])

    # -- AACS (docs/modules/aacs.md): the side of the line's centre, in words
    def f_aacs_side(self):
        c = self.get("aacs.continuum")
        return "on the feminine side of" if c > 0.5 else "on the masculine side of" if c < 0.5 else "at the centre of"

    # -- Borderline
    def f_feeds_with_state(self, state):
        out = []
        for k, v in sorted(self.s.values.items()):
            if k.startswith("borderline.feeds.") and k.endswith(".state") and v == state:
                out.append(k[len("borderline.feeds."):-len(".state")])
        return out

    # -- consistency
    def f_divergences(self):
        return list(self.get("consistency.divergences"))

    def f_unexplained(self):
        return [d for d in self.f_divergences() if not (isinstance(d, dict) and d.get("explanation"))]

    def f_div_items(self, divs):
        out = []
        for d in divs:
            if isinstance(d, dict):
                out.append(" vs ".join(("%s item %s" % (i.get("exam"), i.get("item"))) if isinstance(i, dict) else str(i)
                                       for i in d.get("items", [])) or str(d))
            else:
                out.append(str(d))
        return "; ".join(out)

    # -- data / next step
    def f_best_exam(self):
        if not self.unlock:
            raise Undefined("no exam would unlock a rule")
        return self.unlock[0]["exam"]

    def f_best_exam_count(self):
        return self.unlock[0]["count"] if self.unlock else 0

    def f_second_exam(self):
        if len(self.unlock) < 2:
            raise Undefined("no second exam")
        return self.unlock[1]["exam"]

    # Readings whose items_answered / items_total and confidence count the birth data given (date,
    # place, time), not exam items: NEXT-BABYLONIAN-TO-JYOTISH names what is missing, so they are not
    # "unfinished" or "to retake" (docs/modules/babylonian.md, Output).
    BIRTH_READINGS = ("babylonian",)

    def f_incomplete(self):
        out = []
        for mod, m in sorted(self.s.obs.items()):
            if mod in self.BIRTH_READINGS:
                continue
            a, t = m.get("items_answered"), m.get("items_total")
            if a is not None and t and a < t:
                out.append(mod)
        return out

    SELF_REPORT = ("qcae", "raadsr", "soir", "anima_animus", "aacs", "pas")

    # -- words for the subject (scores stay in the machine fields; docs/modules/insights.md 10.1)
    def f_words(self, n):
        return number_words(n)

    def f_dur(self, days):
        """Exact span of this many days from the as-of date ('61 days', '1 year, 2 months and 3 days')."""
        return duration_words(days, self.s.asof)

    def f_cap(self, text):
        text = fmt(text)
        return text[:1].upper() + text[1:]

    def f_minutes(self, n):
        return _plural(int(round(n)), "minute")

    def f_feed_names(self, state):
        return [self.f_lookup("feed_text", f) if f in self.tables.get("feed_text", {}) else f
                for f in self.f_feeds_with_state(state)]

    def f_date(self, d):
        return date_words(d)

    def f_names(self, mods):
        return [MODULE_NAMES.get(m, m) for m in mods]

    def f_exam_name(self, label):
        return str(label).split(" (")[0]

    def f_best_exam_name(self):
        return self.f_exam_name(self.f_best_exam())

    def f_count_words(self, n):
        n = int(n)
        if n <= 0:
            return "no"
        if n == 1:
            return "one more"
        if n <= 4:
            return "a few more"
        if n <= 15:
            return "several more"
        return "many more"

    def f_agree(self, key):
        """QCAE subscale in the instrument's own response labels: the label nearest the item mean."""
        m = self.f_item_mean(key)
        if m >= 3.5:
            return "strongly agree"
        if m >= 2.5:
            return "slightly agree"
        if m >= 1.5:
            return "slightly disagree"
        return "strongly disagree"

    RAADS_T = {"raadsr.social_relatedness": ("raadsr_sr_cut", "raadsr_sr_asd_mean"),
               "raadsr.circumscribed_interests": ("raadsr_ci_cut", "raadsr_ci_asd_mean"),
               "raadsr.language": ("raadsr_lang_cut", "raadsr_lang_asd_mean"),
               "raadsr.sensory_motor": ("raadsr_sm_cut", "raadsr_sm_asd_mean"),
               "raadsr.total": ("raadsr_total_cut", "raadsr_total_asd_mean")}

    def f_raads(self, key):
        """RAADS-R score against the paper's cut point and autistic-group mean, in words."""
        cut, mean = (self.threshold(t) for t in self.RAADS_T[key])
        v = self.get(key)
        if v >= mean:
            return "at or beyond the typical level of the autistic adults in the validation study"
        if v >= cut:
            return "past the point the instrument treats as significant"
        return "below the point the instrument treats as significant"

    def f_div_text(self, divs):
        """Divergences named by the exams they sit between."""
        out = []
        for d in divs:
            mods = (d.get("modules") if isinstance(d, dict) else None) or div_modules(d)
            names = [MODULE_NAMES.get(m, m) for m in mods]
            if len(set(names)) == 1:
                out.append("two of your %s answers" % names[0])
            elif names:
                out.append("your %s answers" % " and ".join(names))
        return "; ".join(out) or "your answers"

    def f_freq(self, per_week):
        if per_week >= 6:
            return "almost daily"
        if per_week >= 2:
            return "several times a week"
        if per_week >= 1:
            return "about weekly"
        if per_week >= 0.25:
            return "a few times a month"
        return "now and then"

    def _confidences(self):
        out = [(m, o.get("confidence")) for m, o in sorted(self.s.obs.items())
               if o.get("confidence") is not None and m not in self.BIRTH_READINGS]
        if not out:
            raise Missing("observation confidence")
        return out

    def f_min_confidence(self):
        return min(c for _, c in self._confidences())

    def f_min_confidence_module(self):
        return min(self._confidences(), key=lambda x: x[1])[0]

    def f_taken(self):
        return [m for m in self.SELF_REPORT if m in self.s.obs]

    def f_has_window(self, kind):
        return self.s.window(kind) is not None

    def f_single_takes(self):
        return [m for m in self.SELF_REPORT if m in self.s.obs and not self.s.obs[m].get("retake_count")]

    def f_oldest_single(self):
        from .profile import to_date
        best = None
        for m in self.f_single_takes():
            t = self.s.obs[m].get("observed_at")
            if t:
                age = (self.s.asof - to_date(t)).days
                if best is None or age > best[1]:
                    best = (m, age)
        if not best:
            raise Undefined("no single-take module with an observation date")
        return best

    def f_oldest_single_module(self):
        return self.f_oldest_single()[0]

    def f_oldest_single_days(self):
        return self.f_oldest_single()[1]

    def f_birth_shift_days(self):
        u = self.s.module_meta("jyotish").get("birth_time_uncertainty_min")
        if u is None:
            raise Missing("jyotish observation field birth_time_uncertainty_min")
        lord = self.get("jyotish.mahadasha")
        from .profile import LORD_YEARS, YEAR_DAYS
        return u * MOON_DEG_PER_MIN / NAKSHATRA_DEG * LORD_YEARS[lord] * YEAR_DAYS

    def _window(self, kind):
        w = self.s.window(kind)
        if not w:
            raise Missing("jyotish.%s window dates" % kind)
        return w

    def f_days_left(self, kind):
        """Days from the as-of date to the end of the running window of this kind."""
        d = self._window(kind)["days_left"]
        if d is None:
            raise Missing("jyotish.%s window end" % kind)
        return d

    def f_days_to_start(self, kind):
        """Days from the as-of date to the start of the window of this kind (next_sade_sati)."""
        return self._window(kind)["days_to_start"]

    def f_window_next(self, kind):
        n = self._window(kind)["next"]
        if n is None:
            raise Missing("jyotish.%s window successor" % kind)
        return n

    # -- generic: the highest of a family of keys
    def _family(self, pattern):
        keys = [k for k in self.s.matching(pattern) if isinstance(self.s.values[k], (int, float))
                and not isinstance(self.s.values[k], bool)]
        if not keys:
            raise Missing(pattern)
        return keys

    def f_top_key(self, pattern):
        """Last segment of the highest-valued key in a family such as borderline.states.*."""
        ks = self._family(pattern)
        best = max(ks, key=lambda k: self.s.values[k])
        return best[len(pattern) - 1:]

    def f_top_value(self, pattern):
        ks = self._family(pattern)
        return max(self.s.values[k] for k in ks)

    def f_second_value(self, pattern):
        vs = sorted((self.s.values[k] for k in self._family(pattern)), reverse=True)
        return vs[1] if len(vs) > 1 else vs[0]

    def f_lord_years(self, lord):
        from .profile import LORD_YEARS
        return LORD_YEARS[lord]

    # -- Babylonian sky (docs/modules/babylonian.md). Names and texts come from the bab_* tables.
    def _bab_x(self, name):
        """babylonian.<name>, a key of the Babylonian reading (None when absent)."""
        return self.s.values.get("babylonian." + name)

    def _bab_name(self, body):
        """'Sîn (the Moon)'."""
        return "%s (%s)" % (self.f_lookup("bab_god", body), self.f_lookup("bab_body", body))

    def f_bab_sign(self, body):
        """Sign key of a body at the reading moment (babylonian.positions.<body>)."""
        p = self.get("babylonian.positions." + body)
        if not isinstance(p, dict) or not p.get("sign"):
            raise Missing("babylonian.positions.%s sign" % body)
        return p["sign"]

    def f_bab_signs(self, body):
        """Every sign the body is in over the span the birth can fall in: one, or two when uncertain."""
        p = self.get("babylonian.positions." + body)
        signs = p.get("signs") if isinstance(p, dict) else None
        if isinstance(p, dict) and p.get("sign_uncertain") and signs:
            return list(signs)
        return [self.f_bab_sign(body)]

    def _bab_sign_words(self, sign, seen):
        """The sign with its gloss the first time it is named, its short name after that."""
        if sign in seen:
            return self.f_lookup("bab_sign_short", sign)
        seen.add(sign)
        return self.f_lookup("bab_sign", sign)

    def f_bab_sky(self):
        """The seven bodies by sign, in the horoscopes' order, named by their gods."""
        seen, parts = set(), []
        for i, body in enumerate(BAB_BODIES):
            signs = self.f_bab_signs(body)
            where = " or ".join(self._bab_sign_words(x, seen) for x in signs)
            parts.append(("%s stood in %s" if i == 0 else "%s in %s") % (self._bab_name(body), where))
            if len(signs) > 1:
                parts[-1] += ", passing from the one into the other on the day of your birth"
        return "That day " + "; ".join(parts) + "."

    def f_bab_hidden(self):
        """The planets invisible at the birth (babylonian.visibility.<Planet>), named by their gods."""
        return [self._bab_name(b) for b in BAB_BODIES[2:]
                if self.s.values.get("babylonian.visibility." + b) == "invisible"]

    def f_and_list(self, xs):
        """'a', 'a and b', 'a, b and c'."""
        xs = [fmt(x) for x in xs]
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else "none"

    def f_bab_month(self):
        """The birth month's display name ('Ṭebētu', 'Addaru II')."""
        m = self.get("babylonian.month")
        name = self.f_lookup("bab_month", m)
        return name + " II" if self._bab_x("calendar.intercalary") else name

    def f_bab_date(self):
        """The Babylonian date: '3 Ṭebētu, year 2300 of the Seleucid Era' (exact, as dates are). Without a
        time the window's range of days, as the engine gives it (calendar.dates when calendar.day_uncertain):
        '2, 3 or 4 Ṭebētu', '30 Kislīmu or 1 Ṭebētu, year 2300 of the Seleucid Era'."""
        dates = self._bab_x("calendar.dates")
        if not (self._bab_x("calendar.day_uncertain") and isinstance(dates, list) and len(dates) > 1):
            out = "%d %s" % (int(self.get("babylonian.day")), self.f_bab_month())
            se = self._bab_x("calendar.se_year")
            return out + (", year %d of the Seleucid Era" % se if isinstance(se, int) else "")
        groups = []  # [(month name, [days], se year)] in the window's order
        for d in dates:
            name = self.f_lookup("bab_month", d["month"]) + (" II" if d.get("intercalary") else "")
            if groups and groups[-1][0] == name and groups[-1][2] == d.get("se_year"):
                groups[-1][1].append(int(d["day"]))
            else:
                groups.append((name, [int(d["day"])], d.get("se_year")))
        years = {g[2] for g in groups}
        one_year = len(years) == 1 and isinstance(next(iter(years)), int)
        parts = []
        for i, (name, days, se) in enumerate(groups):
            ds = ", ".join(str(x) for x in days[:-1]) + (" or " if len(days) > 1 else "") + str(days[-1])
            parts.append("%s %s" % (ds, name) + (", year %d of the Seleucid Era" % se
                                                 if not one_year and isinstance(se, int) else ""))
        out = " or ".join(parts)
        return out + (", year %d of the Seleucid Era" % next(iter(years)) if one_year else "")

    def _bab_birth_eclipse(self):
        """The engine's record of the birth-month eclipse (babylonian.eclipses), or None."""
        kind, month = self.get("babylonian.eclipse.kind"), self.get("babylonian.month")
        for e in self._bab_x("eclipses") or []:
            if isinstance(e, dict) and e.get("kind") == kind and e.get("month") == month and \
                    bool(e.get("intercalary")) == bool(self._bab_x("calendar.intercalary")):
                return e
        return None

    def f_bab_eclipse(self):
        """'a total eclipse of the moon on 13 Šabāṭu (9 February 1990)', as far as the engine records it."""
        kind = self.get("babylonian.eclipse.kind")
        if kind not in ("lunar", "solar"):
            raise Missing("babylonian.eclipse.kind (no eclipse)")
        e = self._bab_birth_eclipse() or {}
        typ = self.tables.get("bab_eclipse_type", {}).get(str(e.get("type")))
        out = "%s eclipse of the %s" % (typ or "an", "moon" if kind == "lunar" else "sun")
        when = []
        if e.get("day"):
            when.append("%d %s" % (int(e["day"]), self.f_bab_month()))
        if e.get("utc"):
            when.append(date_words(e["utc"]))
        if len(when) == 2:
            out += " on %s (%s)" % tuple(when)
        elif when:
            out += " on " + when[0]
        if e.get("visible_babylon") is False:
            out += ", which passed by unseen at Babylon"
        return out

    def f_bab_omens(self, family):
        """Ids in babylonian.omens of one family of the bab_omen_family table, in the engine's order."""
        fam = self.tables.get("bab_omen_family", {})
        return [i for i in self.get("babylonian.omens") or [] if fam.get(i) == family]

    def f_bab_omen_lines(self, family):
        """The family's omens, each quoted whole (protasis and apodosis as the tablet gives them).
        A 'place' line (the Uruk practice) is introduced by the body's own place."""
        seen, out = set(), []
        for i in self.f_bab_omens(family):
            q = "“%s”" % self.f_lookup("bab_omen", i)
            if re.search(r"[\w)\]]$", self.f_lookup("bab_omen", i)):
                q += "."  # a line the tablet leaves without a stop ends the sentence outside the quote
            body = self.tables.get("bab_omen_body", {}).get(i)
            if family == "place" and body:
                intro = "%s in %s:" % (self._bab_name(body), self._bab_sign_words(self.f_bab_sign(body), seen))
                q = intro + " " + q
            elif family == "place":
                q = self.f_lookup("bab_omen_intro", i) + " " + q
            out.append(q)
        if not out:
            raise Missing("babylonian.omens (%s)" % family)
        return " ".join(out)


# ---- words for the subject ---------------------------------------------------------------
MODULE_NAMES = {"pas": "PAS", "qcae": "QCAE", "raadsr": "RAADS-R", "soir": "SOI-R", "anima_animus": "Anima / Animus",
                "aacs": "AACS",
                "borderline": "Borderline", "jyotish": "Jyotish", "babylonian": "Babylonian sky", "journal": "journal",
                "intake": "chat intake",
                "consistency": "consistency check"}
_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]


def number_words(n):
    n = int(round(n))
    if n < 0:
        return "minus " + number_words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return _ONES[n // 100] + " hundred" + (" and " + number_words(n % 100) if n % 100 else "")
    return "over a thousand"


def _plural(n, unit):
    return "%d %s%s" % (n, unit, "" if n == 1 else "s")


def exact_span(d_from, d_to):
    """Exact calendar span between two dates: '61 days', '1 year, 2 months and 3 days'."""
    from .profile import to_date
    a, b = to_date(d_from), to_date(d_to)
    if b < a:
        a, b = b, a
    days = (b - a).days
    if days < 60:
        return _plural(days, "day")
    y, m = b.year - a.year, b.month - a.month
    if b.day < a.day:
        m -= 1
    if m < 0:
        y, m = y - 1, m + 12
    ay, am = a.year + y + (a.month - 1 + m) // 12, (a.month - 1 + m) % 12 + 1
    import calendar
    anchor = a.replace(year=ay, month=am, day=min(a.day, calendar.monthrange(ay, am)[1]))
    d = (b - anchor).days
    parts = [_plural(n, u) for n, u in ((y, "year"), (m, "month"), (d, "day")) if n]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def duration_words(days, asof=None):
    from datetime import date, timedelta
    base = asof or date.today()
    return exact_span(base, base + timedelta(days=int(round(days))))


def date_words(d):
    from .profile import to_date
    x = to_date(d)
    return "%d %s %d" % (x.day, _MONTHS[x.month - 1], x.year) if x else ""


# ---- templates ---------------------------------------------------------------------------
SLOT = re.compile(r"\{([^{}]+)\}")


def fmt(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if v == int(v) and abs(v) < 1e9:
            return str(int(v))
        return ("%.2f" % v).rstrip("0").rstrip(".")
    if isinstance(v, (list, tuple)):
        return ", ".join(fmt(x) for x in v)
    if v is None:
        return "none"
    return str(v)


def fill(template, ctx, window=None):
    def rep(m):
        s = m.group(1).strip()
        if s.startswith("="):
            return fmt(expr.evaluate(expr.parse(s[1:]), ctx))
        if s.startswith("timing."):
            if not window:
                raise Undefined("timing window not available")
            f = s[len("timing."):]
            if f in ("start", "end", "next_start"):
                v = date_words(window.get(f)) if window.get(f) else None
            elif f == "left":
                v = exact_span(ctx.s.asof, window["end"]) if window.get("end") else None
            elif f == "until":
                v = exact_span(ctx.s.asof, window["start"]) if window.get("start") else None
            elif f == "since":
                v = exact_span(window["start"], ctx.s.asof) if window.get("start") else None
            else:
                v = window.get(f)
            if v is None:
                raise Undefined("timing field %s not available" % s)
            return fmt(v)
        return fmt(ctx.get(s))
    return SLOT.sub(rep, template)


# ---- the run -----------------------------------------------------------------------------
def key_fidelity(snap, key):
    """Da'at's fidelity of the key's module, clarity.<module>, as the gather carries it (one formula,
    modules/visualizer/resolver/fidelity.py; docs/audit/data-chain/review.md 10). None for a key whose
    namespace Da'at does not measure (subject.*, consistency.*, intake.*): it does not weigh the rank."""
    f = snap.values.get("clarity." + key.split(".", 1)[0])
    if isinstance(f, bool) or not isinstance(f, (int, float)):
        return None
    return float(f)


def static_block(rule, thresholds):
    """Reason a rule cannot run whatever the profile holds, or None."""
    if rule.get("blocked_until"):
        b = rule["blocked_until"]
        return {"by": b.get("by"), "what": b.get("what"), "ref": b.get("ref")}
    texts = [rule.get("when") or "true", rule.get("strength") or "0"]
    for t in sorted(set().union(*[expr.thresholds_in(expr.parse(x)) for x in texts])):
        if thresholds.get(t, {}).get("value") is None:
            th = thresholds.get(t, {})
            return {"by": th.get("defined_by"), "what": "T.%s: %s" % (t, th.get("meaning", "")), "ref": th.get("ref")}
    return None


def unlock_map(rules, snap, thresholds):
    by_exam = {}
    for r in rules:
        if static_block(r, thresholds):
            continue
        miss = [k for k in r.get("requires", []) if not snap.has(k)]
        for k in miss:
            e = by_exam.setdefault(exam_for(k), {"exam": exam_for(k), "rules": set(), "keys": set()})
            e["rules"].add(r["id"])
            e["keys"].add(k)
    out = [{"exam": e["exam"], "count": len(e["rules"]), "rules": sorted(e["rules"]), "keys": sorted(e["keys"])}
           for e in by_exam.values()]
    out.sort(key=lambda e: (-e["count"], e["exam"]))
    return out


@mclog.traced("insights.run", arg=None, out=lambda r: dict(r["summary"], groups={g: len(v) for g, v in r["groups"].items()}, unlock=len(r["unlock"])))
def run(snap, rules=None, tables=None, thresholds=None, lexicon=None, top=None):
    if rules is None:
        rules, tables, thresholds = load_rules()
    # A group reading exists only once a hand has closed its group; until then its rule is no part of the run
    # (listed as skipped, it would name an exam already taken in full as the one that unlocks it).
    rules = [r for r in rules if all(".groups." not in k or snap.has(k) for k in r.get("requires", []))]
    lexicon = load_lexicon() if lexicon is None else lexicon
    unlock = unlock_map(rules, snap, thresholds)
    ctx = Context(snap, tables, thresholds, unlock)
    active, skipped, blocked = [], [], []
    for r in rules:
        sb = static_block(r, thresholds)
        if sb:
            blocked.append(dict(id=r["id"], kind="until_defined", **sb))
            continue
        miss = [k for k in r.get("requires", []) if not snap.has(k)]
        if miss:
            skipped.append({"id": r["id"], "missing": miss, "unlocked_by": sorted({exam_for(k) for k in miss})})
            continue
        try:
            if r.get("when") and not expr.evaluate(expr.parse(r["when"]), ctx):
                continue
            strength = float(expr.evaluate(expr.parse(r["strength"]), ctx))
            strength = max(0.0, min(1.0, strength))
            window = snap.window(r["timing"]["window"]) if r.get("timing") else None
            if r.get("timing", {}).get("required") and not window:
                skipped.append({"id": r["id"], "missing": ["timing window " + r["timing"]["window"]],
                                "unlocked_by": ["Jyotish engine period lists (jyotish.periods.*)"]})
                continue
            title = fill(r["title"], ctx, window)
            text = fill(r["says"], ctx, window)
            actions = [fill(a, ctx, window) for a in r["do"]]
            timing_text = None
            if window and r["timing"].get("says"):
                try:
                    timing_text = fill(r["timing"]["says"], ctx, window)
                except Undefined:
                    timing_text = None
        except Missing as e:
            skipped.append({"id": r["id"], "missing": [e.key], "unlocked_by": [exam_for(e.key)]})
            continue
        except Undefined as e:
            blocked.append({"id": r["id"], "kind": "runtime", "by": None, "what": e.what, "ref": None})
            continue
        except (KeyError, TypeError, ValueError) as e:
            blocked.append({"id": r["id"], "kind": "runtime", "by": None,
                            "what": "unexpected profile value: %s: %s" % (type(e).__name__, e), "ref": None})
            continue
        if strength <= 0:
            continue
        inputs, routes = {}, {}
        for k in r.get("requires", []):
            for kk in snap.matching(k):
                inputs[kk] = snap.values[kk]
                routes[kk] = snap.route(kk)
        fids = [f for f in (key_fidelity(snap, k) for k in inputs) if f is not None] or [DEFAULT_CONFIDENCE]
        fidelity = math.exp(sum(math.log(max(f, 1e-6)) for f in fids) / len(fids))
        rank = strength * fidelity * STATUS_WEIGHT.get(r.get("status"), 0.85)
        syms = list(r.get("symbols", []))
        for sf in r.get("symbols_from", []):
            try:
                v = ctx.get(sf["key"]) if "key" in sf else expr.evaluate(expr.parse(sf["expr"]), ctx)
                syms += ctx.f_lookup(sf["table"], v)
            except (Missing, Undefined):
                pass
        seen, symbols = set(), []
        for sid in syms:
            if sid in seen or sid not in lexicon:
                continue
            seen.add(sid)
            symbols.append({"id": sid, "name": lexicon[sid]["name"], "means": first_sentence(lexicon[sid]["definition"])})
        item = {"id": r["id"], "title": title, "group": r["group"], "modules": r.get("modules", []),
                "strength": round(strength, 3), "fidelity": round(fidelity, 3), "rank": round(rank, 3),
                "status": r["status"], "inputs": inputs, "routes": routes, "text": text, "actions": actions,
                "symbols": symbols, "basis": r["basis"]}
        if window:
            item["timing"] = dict(window, text=timing_text)
        active.append(item)
    active.sort(key=lambda a: (-a["rank"], a["id"]))
    shown = active[:top] if top else active
    groups = {g: [a for a in shown if a["group"] == g] for g in GROUPS}
    return {
        "engine": "insights", "version": "1",
        "as_of": str(snap.asof), "snapshot_id": snap.snapshot_id, "subject_id": snap.subject,
        "notes": snap.notes,
        "summary": {"rules": len(rules), "fired": len(active), "shown": len(shown),
                    "skipped_missing": len(skipped), "blocked_until_defined": sum(1 for b in blocked if b["kind"] == "until_defined"),
                    "blocked_runtime": sum(1 for b in blocked if b["kind"] == "runtime")},
        "groups": groups,
        "unlock": unlock,
        "skipped": skipped,
        "blocked": blocked,
    }


def observation(result, observed_at=None):
    """The insights.* observation written to the Universal Profile."""
    acts = [a for g in GROUPS for a in result["groups"][g]]
    acts.sort(key=lambda a: (-a["rank"], a["id"]))
    return {
        "observation": {"instrument": "insights", "instrument_version": result["version"],
                        "observed_at": observed_at or result["as_of"] + "T00:00:00Z",
                        "rater": "computed", "source": "computed", "retake_count": 0,
                        "snapshot_id": result["snapshot_id"]},
        "values": {
            "insights.active": [{"id": a["id"], "group": a["group"], "strength": a["strength"],
                                 "rank": a["rank"],
                                 "inputs": {k: {"value": v, "route": (a.get("routes") or {}).get(k)}
                                            for k, v in a["inputs"].items()},
                                 "text": a["text"],
                                 "actions": a["actions"], "status": a["status"],
                                 **({"timing": {k: a["timing"][k] for k in ("kind", "label", "start", "end")}}
                                    if a.get("timing") else {})}
                                for a in acts],
            "insights.unlock": [{"exam": u["exam"], "count": u["count"]} for u in result["unlock"]],
            "insights.blocked": sorted(b["id"] for b in result["blocked"]),
        },
    }


# ---- Markdown ----------------------------------------------------------------------------
def markdown(result, show_basis=True):
    who = result.get("subject_id") or "subject"
    out = ["# Insights: %s, as of %s" % (who, date_words(result["as_of"])), ""]
    for g in GROUPS:
        items = result["groups"][g]
        if not items:
            continue
        out += ["## " + GROUP_TITLES[g], ""]
        for a in items:
            out.append("### %s" % a["title"])
            out.append("")
            out.append(a["text"])
            if a.get("timing") and a["timing"].get("text"):
                out.append("")
                out.append("*When:* " + a["timing"]["text"])
            out.append("")
            for act in a["actions"]:
                out.append("- " + act)
            if a["symbols"]:
                out.append("")
                out.append("*Vocabulary:* " + "; ".join("%s: %s" % (s["name"], s["means"]) for s in a["symbols"]))
            if show_basis:
                out.append("")
                out.append("<sub>%s · %s · %s</sub>" % (a["id"], a["status"], a["basis"]))
            out.append("")
    if result["unlock"]:
        out += ["## What more exams would add", ""]
        for u in result["unlock"][:6]:
            n = Context.f_count_words(None, u["count"])
            out.append("- %s: %s insight%s" % (u["exam"], n, "" if n == "one more" else "s"))
        out.append("")
    return "\n".join(out).rstrip() + "\n"
