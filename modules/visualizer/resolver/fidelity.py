"""Da'at: the clarity main phase (docs/visualizer/clarity-and-scene.md sections 2 and 3).

Reads only the snapshot's vessel metadata (observation, history, key_meta), its values and
symbol.active (the letters), never another scene namespace. Everything it returns reaches the
other maps through the Tiferet relay and the Yesod gather (modules/descent).
"""
import math
import re
from datetime import date

from .expr import clamp
from .norm import normalise

MODULES = ("jyotish", "babylonian", "pas", "qcae", "raadsr", "soir", "anima_animus", "aacs", "journal", "borderline")
# The two birth-chart readings (Chokhmah). They complement each other (implementation_plan.md D7):
# both count and complement each other: the chart's fidelity is 1 - prod(1 - F) (tables.shared_weight),
# and where only one can be shown the one with the higher fidelity leads (chart_lead), Jyotish on a tie.
CHART_READINGS = ("jyotish", "babylonian")


def _date(s):
    if s is None:
        return None
    if isinstance(s, date):
        return s
    return date.fromisoformat(str(s)[:10])


class Daat:
    """Fidelity functions over an as-of view (descent.as_of_view)."""

    def __init__(self, view, clarity_map, lexicon=None, active=None):
        self.view = view
        self.blocks = view["blocks"]
        self.as_of = view["as_of"]
        self.t = clarity_map["tables"]
        self.lexicon = lexicon or {}
        self.active = active or []
        self._cache = {}

    # ---- helpers ------------------------------------------------------------------------------
    def block(self, m):
        return self.blocks.get(m)

    def values(self, m):
        b = self.block(m)
        return (b or {}).get("values") or {}

    def obs(self, m):
        b = self.block(m)
        return (b or {}).get("observation") or {}

    def has_data(self, m):
        v = self.values(m)
        return any(x is not None for x in v.values())

    def takes(self, m):
        """[(observation, values)] oldest first, the latest last."""
        b = self.block(m)
        if not b:
            return []
        out = [(h.get("observation") or {}, h.get("values") or {}) for h in b.get("history") or []]
        out.append((b.get("observation") or {}, b.get("values") or {}))
        return out

    def measure(self, m):
        return self.obs(m)

    def norm(self, key, value=None, m=None):
        m = m or key.split(".", 1)[0]
        if value is None:
            value = self.values(m).get(key)
        return normalise(key, value, self.measure(m), self.t["key_ranges"])

    def memo(name):
        def deco(f):
            def g(self, m):
                k = (name, m)
                if k not in self._cache:
                    self._cache[k] = f(self, m)
                return self._cache[k]
            return g
        return deco

    # ---- 2.2 coverage -------------------------------------------------------------------------
    @memo("coverage")
    def coverage(self, m):
        if m == "journal":
            w = self.values("journal").get(self.t["journal"]["word_count_key"])
            if not w:
                return 0.0
            return 1 - math.exp(-float(w) / self.t["journal"]["words_scale"])
        if m == "borderline":
            return self._borderline_coverage()
        if not self.has_data(m):
            return 0.0
        if m == "anima_animus":
            c = 0.0
            for part in self.t["anima_animus_coverage_parts"].values():
                keys = part["keys"]
                n = 0
                for k in keys:
                    # each key from its own vessel: sex at birth and gender identity are subject.* (Keter),
                    # their one store (docs/audit/data-chain/review.md 7)
                    vals = self.values(k.split(".", 1)[0])
                    if k.endswith("partner_presentation") and k not in vals:
                        n += 1  # not asked counts as present (proposed)
                    elif vals.get(k) is not None:
                        n += 1
                c += part["weight"] * n / len(keys)
            return c
        o = self.obs(m)
        if o.get("items_answered") is not None and o.get("items_total"):
            return clamp(o["items_answered"] / o["items_total"])
        return 1.0

    def _feeds(self):
        vals = self.values("borderline")
        out = {}
        for fid, meta in self.t["borderline_feeds"].items():
            st = vals.get("borderline.feeds.%s.state" % fid)
            out[fid] = (st, meta)
        return out

    def _feed_on(self, fid, st, meta):
        if st == "off":
            return False
        if st == "fixed":
            return True
        if st is None and not any(s is not None for s, _ in self._feeds().values()):
            return False
        return self.has_data(meta["source"]) if st in ("on", None) else False

    def _borderline_coverage(self):
        if not self.has_data("borderline"):
            return 0.0
        feeds = self._feeds()
        on = [fid for fid, (st, meta) in feeds.items() if self._feed_on(fid, st, meta)]
        if not any(not self.t["borderline_feeds"][f]["timing"] for f in on):
            return 0.0
        return len(on) / len(feeds)

    # ---- 2.3 retakes --------------------------------------------------------------------------
    @memo("n_eff")
    def n_eff(self, m):
        if m == "jyotish":
            return float(self.obs(m).get("birth_time_sources") or 1)
        if m == "babylonian":
            return 1.0  # one engine run from the inputs given; a later run with more inputs refines it
        if m == "journal":
            v = self.values("journal")
            j = self.t["journal"]
            n = v.get(j["entry_count_key"]) or 1
            span = v.get(j["span_days_key"]) or 0
            T = self.t["retake"]["min_interval_days"]["journal"]
            return 1 + min(max(0, n - 1), span / T)
        T = self.t["retake"]["min_interval_days"].get(m)
        dates = [_date(o.get("observed_at")) for o, _ in self.takes(m)]
        dates = [d for d in dates if d is not None]
        if not dates:
            return 1.0
        n = 1.0
        for a, b in zip(dates, dates[1:]):
            n += min(1.0, max(0, (b - a).days) / T) if T else 1.0
        return n

    def retakes(self, m):
        if self.coverage(m) <= 0 or m == "borderline":
            return 0.0
        return 1 - math.exp(-self.n_eff(m) / self.t["retake"]["tau"])

    # ---- 2.4 consistency ----------------------------------------------------------------------
    def _ladder(self, key):
        L = self.t["ordinal_ladders"]
        if key.startswith("pas.") and key.endswith(".primitive"):
            return L[key.split(".")[1]]
        if key.startswith("pas.") and (key.endswith(".compensation") or key.endswith(".modification")):
            return L["uc"]
        if key == "pas.digit_symbol":
            return L["digit_symbol"]
        return None

    def _agree(self, m, key, a, b, obs_a, obs_b):
        if a is None or b is None:
            return None
        lad = self._ladder(key)
        if lad and a in lad and b in lad:
            d = abs(lad.index(a) - lad.index(b))
            return 1.0 if d == 0 else (0.5 if d == 1 else 0.0)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            na = normalise(key, a, obs_a, self.t["key_ranges"])
            nb = normalise(key, b, obs_b, self.t["key_ranges"])
            if na is None or nb is None:
                return None
            return max(0.0, 1 - abs(na - nb) / self.t["consistency"]["retest_tolerance"])
        return 1.0 if a == b else 0.0

    def a_retest(self, m):
        takes = self.takes(m)
        if len(takes) < 2:
            return None
        (oa, va), (ob, vb) = takes[-2], takes[-1]
        keys = self.t["retest_keys"].get(m) or []
        s = [self._agree(m, k, va.get(k), vb.get(k), oa, ob) for k in keys]
        s = [x for x in s if x is not None]
        return sum(s) / len(s) if s else None

    def a_self_observer(self, m):
        if m != "anima_animus":
            return None
        v = self.values(m)
        o = self.obs(m)
        if o.get("polarity_range") is None:
            return None
        s = normalise("anima_animus.polarity.self", v.get("anima_animus.polarity.self"), o, self.t["key_ranges"])
        ob = normalise("anima_animus.polarity.observer", v.get("anima_animus.polarity.observer"), o,
                       self.t["key_ranges"])
        if s is None or ob is None:
            return None
        return max(0.0, 1 - abs(s - ob) / self.t["consistency"]["self_observer_tolerance"])

    def _checked(self, exam):
        return self.values("consistency").get("consistency.score.%s" % exam) is not None

    def _exam_module(self, exam):
        if exam in MODULES:
            return exam
        if exam.startswith("pas"):
            return "pas"
        if exam in ("sltdi", "tmf"):
            return "anima_animus"
        return exam

    def _cross_norm(self, how, key, v, m):
        o = self.obs(m)
        if v is None:
            return None
        if how == "range":
            return normalise(key, v, o, self.t["key_ranges"])
        if how == "cut_anchored":
            cut = self.t["cut_points"][key]
            return clamp(v / (2.0 * cut))
        if how == "polarity":
            return normalise(key, v, o, self.t["key_ranges"])
        if how == "presentation":
            return clamp((v - 1) / 6.0) if isinstance(v, (int, float)) else None
        return None

    def a_cross(self, m):
        num = den = 0.0
        for c in self.t["cross_checks"]:
            ma, mb = c["a"].split(".")[0], c["b"].split(".")[0]
            if m not in (ma, mb):
                continue
            if all(self._checked(e) for e in c.get("consistency_exams") or []) and c.get("consistency_exams"):
                continue  # counted once, through A_div
            u = self._cross_norm(c["norm_a"], c["a"], self.values(ma).get(c["a"]), ma)
            v = self._cross_norm(c["norm_b"], c["b"], self.values(mb).get(c["b"]), mb)
            if u is None or v is None:
                continue
            if c["direction"] < 0:
                v = 1 - v
            num += c["weight"] * (1 - abs(u - v))
            den += c["weight"]
        return num / den if den else None

    def a_divergence(self, m):
        cv = self.values("consistency")
        exams = [k.split(".", 2)[2] for k, v in cv.items() if k.startswith("consistency.score.") and v is not None
                 and k != "consistency.score.total"]
        if not any(self._exam_module(e) == m for e in exams):
            return None
        divs = cv.get("consistency.divergences")
        cfg = self.t["consistency"]
        S = 0.0
        if isinstance(divs, list):
            for d in divs:
                mods = {self._exam_module(i.get("exam")) for i in d.get("items") or [] if i.get("exam")}
                if m in mods:
                    mag = float(d.get(cfg["divergence_severity_field"]) or 0)
                    S += mag * (cfg["explained_factor"] if d.get("explanation") else 1.0)
        elif isinstance(divs, dict):
            S = float(divs.get("count") or 0) * float(divs.get("severity") or 0)
        return math.exp(-S / cfg["divergence_scale"])

    @memo("consistency")
    def consistency(self, m):
        if self.coverage(m) <= 0:
            return 0.5
        if m == "journal":
            return 0.5
        if m == "borderline":
            return 0.5
        c = self.t["consistency"]
        parts = [(c["w_retest"], self.a_retest(m)), (c["w_self_observer"], self.a_self_observer(m)),
                 (c["w_cross"], self.a_cross(m)), (c["w_divergence"], self.a_divergence(m))]
        num = c["w_prior"] * c["prior"]
        den = c["w_prior"]
        for w, a in parts:
            if a is not None:
                num += w * a
                den += w
        return num / den

    # ---- 2.5 confidence -----------------------------------------------------------------------
    def birth_time_uncertainty(self):
        u = self.obs("jyotish").get("birth_time_uncertainty_min")
        return float(self.t["jyotish"]["default_uncertainty_min"] if u is None else u)

    @memo("confidence")
    def confidence(self, m):
        if self.coverage(m) <= 0:
            return 0.0
        o = self.obs(m)
        q = o.get("confidence")
        if q is None:
            if m == "jyotish":
                j = self.t["jyotish"]
                q = 1 - j["uncertainty_weight"] * min(1, self.birth_time_uncertainty() / j["uncertainty_full_scale_min"])
            elif m == "babylonian" and o.get("input_level") in self.t["babylonian"]["confidence_by_input_level"]:
                q = self.t["babylonian"]["confidence_by_input_level"][o["input_level"]]
            else:
                q = self.t["reliability"].get(m, 0.7)
                q *= self.t["source_factor"].get(o.get("source") or "in_app", 1.0)
                if m == "pas":
                    form = o.get("test_form")
                    q *= self.t["pas_test_form_factor"].get(form, 1.0 if form is None else 0.0)
        H = self.t["recency_half_life_days"].get(m)
        if H and o.get("observed_at"):
            age = max(0, (self.as_of - _date(o["observed_at"])).days)
            q *= 2 ** (-age / H)
        return float(q)

    # ---- 2.1 fidelity -------------------------------------------------------------------------
    @memo("fidelity")
    def fidelity(self, m):
        C = self.coverage(m)
        if C <= 0:
            return 0.0
        if m == "borderline":
            src = [self.fidelity(meta["source"]) for fid, (st, meta) in self._feeds().items()
                   if self._feed_on(fid, st, meta)]
            mean = sum(src) / len(src) if src else 0.0
            return C * mean * self.confidence(m)
        w = self.t["ingredient_weights"]
        return C * (w["retakes"] * self.retakes(m) + w["consistency"] * self.consistency(m)
                    + w["confidence"] * self.confidence(m))

    def gate(self, m):
        return self.coverage(m) > 0

    def weight(self, m):
        """The module's importance weight. The readings of tables.shared_weight (Jyotish and Babylonian)
        split the birth-chart weight in proportion to their fidelity (Da'at's consistency sum); a single
        reading keeps the whole weight. total() counts them together through chart_fidelity()."""
        sw = self.t.get("shared_weight") or {}
        group = sw.get("modules") or []
        if m not in group:
            return self.t["importance_weights"][m]
        W = self.t["importance_weights"][sw["weight_of"]]
        f = {x: self.fidelity(x) for x in group}
        tot = sum(f.values())
        return W * (f[m] / tot if tot > 0 else 1.0 / len(group))

    def chart_fidelity(self):
        """The fidelity of the birth chart as a whole: the readings complement each other, so it is the
        complementary combination 1 - prod(1 - F_m) over the readings present. It equals the single
        reading's fidelity when only one is present and is higher than either when both are (no
        reading: 0)."""
        sw = self.t.get("shared_weight") or {}
        miss = 1.0
        for m in sw.get("modules") or []:
            miss *= 1.0 - self.fidelity(m)
        return 1.0 - miss

    def chart_lead(self):
        """The birth-chart reading with the higher fidelity (Jyotish on a tie); None when neither has data."""
        best = None
        for m in CHART_READINGS:
            f = self.fidelity(m)
            if f > 0 and (best is None or f > self.fidelity(best)):
                best = m
        return best

    def total(self):
        """Importance-weighted sum of the module fidelities; the birth-chart readings complement each
        other, so together they count as the birth-chart weight times chart_fidelity()."""
        sw = self.t.get("shared_weight") or {}
        group = sw.get("modules") or []
        t = sum(self.weight(m) * self.fidelity(m) for m in MODULES if m not in group)
        if group:
            t += self.t["importance_weights"][sw["weight_of"]] * self.chart_fidelity()
        return t

    # ---- 3.1 helpers ----------------------------------------------------------------------------
    def curve(self):
        from .expr import smoothstep
        return smoothstep(0.05, 0.85, self.total())

    def local(self, m):
        return 0.6 * self.fidelity(m) + 0.4 * self.curve()

    # ---- 3.7 zones -----------------------------------------------------------------------------
    def daat(self):
        return sum(self.weight(m) * (1 if self.gate(m) else 0) * self.consistency(m) for m in MODULES)

    def row_fidelity(self, row):
        if row == "daat":
            return self.daat()
        # the row takes the higher fidelity of its own module and the modules listed for it
        # (tables.body.row_stand_in: the Babylonian reading fills the Jyotish row while Jyotish is absent)
        return max([self.fidelity(row)] + [self.fidelity(m) for m in self.t["body"].get("row_stand_in", {}).get(row, [])])

    def _sign_names(self):
        return list(self.t["body"]["kalapurusha"]["signs"].keys())

    def occupancy(self):
        body = self.t["body"]
        kp = body["kalapurusha"]
        signs = self._sign_names()
        vals = self.values("jyotish")
        occ = {z: 0.0 for z in body["zones"]}
        have_pos = any(k.startswith("jyotish.positions.") for k in vals)
        for point, w in kp["point_weights"].items():
            sign = None
            p = vals.get("jyotish.positions.%s" % point)
            if isinstance(p, dict) and p.get("lon") is not None:
                sign = signs[int(float(p["lon"]) // 30) % 12]
            elif point in kp["fallback_points"] and not (have_pos and vals.get("jyotish.positions.%s" % point)):
                sign = vals.get(kp["fallback_points"][point])
            if sign in kp["signs"]:
                for z, s in kp["signs"][sign].items():
                    occ[z] += w * s
        return occ

    def zone_matrix(self):
        if "zm" in self._cache:
            return self._cache["zm"]
        body = self.t["body"]
        W = {r: dict(body["matrix_static"][r]) for r in body["rows"]}
        if self.gate("jyotish"):
            occ = self.occupancy()
            mx = max(occ.values()) if occ else 0
            if mx > 0:
                for z in body["zones"]:
                    W["jyotish"][z] += body["kalapurusha"]["boost"] * occ[z] / mx
                for z in body["zones"]:
                    s = sum(W[r][z] for r in body["rows"])
                    for r in body["rows"]:
                        W[r][z] = W[r][z] / s
        self._cache["zm"] = W
        return W

    def zone_fidelity(self, z):
        W = self.zone_matrix()
        return sum(W[r][z] * self.row_fidelity(r) for r in self.t["body"]["rows"])

    # ---- 3.5 symbols ---------------------------------------------------------------------------
    def stored_clarity(self, sid):
        e = self.lexicon.get(sid) or {}
        text = ((e.get("values") or {}).get("clarity") or "").lower()
        words = self.t["symbol_clarity_words"]
        for phrase, v in words.items():
            if phrase.startswith("_"):
                continue
            if re.search(r"\b%s\b" % re.escape(phrase.lower()), text):
                return float(v)
        return float(words.get("_default", 0.65))

    def trend(self, sid):
        e = self.lexicon.get(sid) or {}
        text = ((e.get("values") or {}).get("clarity") or "").lower()
        tr = self.t["symbol_clarity_trend"]
        if any(re.search(r"\b%s\b" % re.escape(w), text) for w in tr["up"]):
            return 1
        if any(re.search(r"\b%s\b" % re.escape(w), text) for w in tr["down"]):
            return -1
        return 0

    def symbol_clarity(self):
        out = {}
        f = self.t["binding_status_factor"]
        for a in self.active or []:
            dim = (a.get("via") or {}).get("dimension") or ""
            m = dim.split(".", 1)[0]
            ev = clamp(self.fidelity(m) * f.get(a.get("status"), 0.85)) if m in MODULES else 0.0
            sid = a["id"]
            if sid in out and out[sid]["evidence"] >= ev:
                continue
            st = self.stored_clarity(sid)
            out[sid] = {"evidence": round(ev, 6), "stored": st, "value": round(ev * st, 6), "trend": self.trend(sid)}
        return out
