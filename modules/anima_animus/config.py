"""Settings for the pending decisions, with their status.

Every setting starts at a default marked `proposed`. If the decisions council's rulings file
(docs/audit/decisions-council/rulings.json) exists, a ruling it holds for a setting replaces the
default and is marked `ruled`. A config file passed with --config overrides both and is marked
`override`. See docs/modules/anima-animus-scorer.md, section 2.
"""
import copy
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
RULINGS_PATH = os.path.join(REPO, "docs", "audit", "decisions-council", "rulings.json")
INSTRUMENT_PATH = os.path.join(REPO, "modules", "instruments", "jungian.json")

C1_VALUES = ("attitude", "identity")
C2_VALUES = ("eros_first", "compensation_first", "plural")
POSITION_VALUES = ("presentation", "polarity_self", "polarity_observer")

# The defaults. Each is proposed until ruled.
DEFAULTS = {
    # C1: what fixes the compensatory figure. "attitude": own presentation (step 2) is read
    # before gender identity (step 4), as written in docs/modules/anima-animus.md.
    # "identity": gender identity is read before own presentation.
    "c1": "attitude",
    # C2: which figure is operative when the eros and compensatory figures diverge.
    # "eros_first": the written step order 1..6. "compensation_first": steps 2 and 4 before
    # 1 and 3. "plural": operative = both when the first eros answer and the first
    # compensatory answer disagree.
    "c2": "eros_first",
    # Which read gives the conscious gender position at step 2. "presentation" is the
    # written rule ("Routing uses the presentation input, not the polarity read").
    "conscious_position": "presentation",
    # TMF scale: response points (1..points) for the polarity items.
    "polarity_points": 7,
    # Sign convention: true = higher polarity values are the feminine pole (TMF, jungian.md 1.2).
    "polarity_feminine_high": True,
    # Neutral band on the normalised 0..1 polarity scale: raw TMF mean 3.5..4.5 on 1..7.
    "neutral_band": [2.5 / 6, 3.5 / 6],
    # Answered items a polarity form needs (5 of 6, jungian.md 1.5).
    "polarity_min_items": 5,
    # Which polarity read stands for the conscious gender position. Informational while
    # conscious_position is "presentation"; it names the read the gap is taken against.
    "polarity_conscious_read": "self",
    # Integration axis component weights (docs/modules/anima-animus-scorer.md, section 7).
    "integration_weights": {
        "projection": 1.0, "stage": 1.0, "face": 1.0,
        "attachment": 1.0, "emotional_intelligence": 1.0, "ego_development": 1.0,
    },
    # Integration: the absolute polarity gap at which projection reads as full (0 integration).
    "integration_gap_full": 0.5,
}

# Ruling ids accepted from the rulings file, and the setting each one sets.
RULING_ALIASES = {
    "c1": "c1", "anima_c1": "c1", "routing_c1": "c1",
    "c2": "c2", "anima_c2": "c2", "routing_c2": "c2",
    "tmf_scale": "polarity_points", "polarity_scale": "polarity_points", "tmf_points": "polarity_points",
    "neutral_band": "neutral_band", "tmf_neutral_band": "neutral_band",
    "aacs_sign": "polarity_feminine_high", "polarity_sign": "polarity_feminine_high",
    "aacs_sign_convention": "polarity_feminine_high", "sign_convention": "polarity_feminine_high",
    "polarity_rater": "polarity_conscious_read", "conscious_position": "conscious_position",
    "conscious_gender_position": "polarity_conscious_read",
    "polarity_min_items": "polarity_min_items", "polarity_conscious_read": "polarity_conscious_read",
}


class ConfigError(ValueError):
    pass


def _norm_value(setting, v, points):
    """Turn a ruling's value into the setting's form. Raises ConfigError if it cannot."""
    if setting == "c1":
        s = str(v).lower()
        for c in C1_VALUES:
            if c in s:
                return c
    elif setting == "c2":
        s = str(v).lower().replace("-", "_").replace(" ", "_")
        if "plural" in s:
            return "plural"
        if "compensat" in s:
            return "compensation_first"
        if "eros" in s:
            return "eros_first"
    elif setting == "polarity_points":
        if isinstance(v, dict):
            v = v.get("points")
        if isinstance(v, str):
            v = "".join(ch for ch in v if ch.isdigit()) or None
        if v is not None and int(v) >= 2:
            return int(v)
    elif setting == "neutral_band":
        if isinstance(v, dict):
            raw = v.get("scale") == "raw"
            v = [v.get("low"), v.get("high")]
        else:
            raw = False
        lo, hi = float(v[0]), float(v[1])
        if raw or hi > 1:
            lo, hi = (lo - 1) / (points - 1), (hi - 1) / (points - 1)
        if 0 <= lo <= hi <= 1:
            return [lo, hi]
    elif setting == "polarity_feminine_high":
        if isinstance(v, bool):
            return v
        s = str(v).lower()
        if "feminine" in s and ("high" in s or "7" in s or "positive" in s):
            return True
        if "masculine" in s and ("high" in s or "7" in s or "positive" in s):
            return False
    elif setting == "polarity_min_items":
        if int(v) >= 1:
            return int(v)
    elif setting == "polarity_conscious_read":
        # The first of the two words named wins ("self-rated (observer kept ...)" -> self).
        s = str(v).lower()
        hits = sorted((s.find(w), w) for w in ("self", "observer") if w in s)
        if hits:
            return hits[0][1]
    elif setting == "conscious_position":
        s = str(v).lower()
        if "observer" in s:
            return "polarity_observer"
        if "self" in s:
            return "polarity_self"
        if "presentation" in s:
            return "presentation"
    raise ConfigError("%s: cannot read %r" % (setting, v))


def _ruling_entries(raw):
    """Yield (id, value) pairs from the rulings file, flat or as a list of entries."""
    body = raw.get("rulings", raw) if isinstance(raw, dict) else raw
    if isinstance(body, dict):
        for k, v in body.items():
            if isinstance(v, dict) and any(f in v for f in ("ruling", "decision", "value")):
                v = next(v[f] for f in ("value", "ruling", "decision") if f in v)
            yield k, v
    elif isinstance(body, list):
        for e in body:
            if not isinstance(e, dict):
                continue
            rid = e.get("id") or e.get("topic") or e.get("key")
            val = next((e[f] for f in ("value", "ruling", "decision") if f in e), None)
            if rid is not None and val is not None:
                yield rid, val


def _council_entries(raw):
    """(setting, value, council status) from the decisions council's rulings file, whose
    Anima / Animus rulings are formulas.polarity and formulas.anima_routing."""
    f = raw.get("formulas") or {}
    out = []
    pol = f.get("polarity")
    if isinstance(pol, dict):
        st = pol.get("status", raw.get("status", "proposed"))
        text = str(pol.get("ruling", ""))
        m = re.search(r"TMF (\d+)-point", text) or re.search(r"(\d+)-point", text)
        if m:
            out.append(("polarity_points", int(m.group(1)), st))
        fem = re.search(r"(\d+) = very feminine", text)
        mas = re.search(r"(\d+) = very masculine", text)
        if fem and mas:
            out.append(("polarity_feminine_high", int(fem.group(1)) > int(mas.group(1)), st))
        params = pol.get("parameters") or {}
        band = pol.get("neutral_band")
        if isinstance(band, dict) and band.get("raw"):
            out.append(("neutral_band", {"low": band["raw"][0], "high": band["raw"][1], "scale": "raw"}, st))
        elif isinstance(band, dict) and band.get("normalised"):
            out.append(("neutral_band", band["normalised"], st))
        elif params.get("anima_animus.polarity.neutral_band_raw"):
            b = params["anima_animus.polarity.neutral_band_raw"]
            out.append(("neutral_band", {"low": b[0], "high": b[1], "scale": "raw"}, st))
        if params.get("anima_animus.polarity.min_items"):
            out.append(("polarity_min_items", params["anima_animus.polarity.min_items"], st))
        if pol.get("conscious_position"):
            out.append(("polarity_conscious_read", pol["conscious_position"], st))
        routing = str(pol.get("routing", "")).lower()
        if "presentation" in routing and "does not route" in routing:
            out.append(("conscious_position", "presentation", st))
    ar = f.get("anima_routing")
    if isinstance(ar, dict):
        st = ar.get("status", raw.get("status", "proposed"))
        text = str(ar.get("ruling", ""))
        for c in ("C1", "C2"):
            m = re.search(c + r"\s*=\s*([A-Za-z_-]+)", text)
            if m:
                out.append((c.lower(), m.group(1), st))
    return out


class Config:
    def __init__(self, rulings_path=RULINGS_PATH, overrides=None):
        self.values = copy.deepcopy(DEFAULTS)
        self.status = {k: {"status": "proposed", "source": "default"} for k in DEFAULTS}
        self.unrecognized = []
        if rulings_path and os.path.exists(rulings_path):
            with open(rulings_path, encoding="utf-8") as f:
                raw = json.load(f)
            src = os.path.relpath(rulings_path, REPO)
            if isinstance(raw, dict) and "formulas" in raw:
                self._apply_council(raw, src)
            else:
                self._apply(raw, "ruled", src)
        if overrides:
            self._apply(overrides, "override", "config file")
        self._check()

    def _apply_council(self, raw, source):
        """Council rulings; marked `ruled` with the council's own status (it rules
        `proposed` / `ratify` until the owner ratifies)."""
        entries = _council_entries(raw)
        entries.sort(key=lambda e: e[0] != "polarity_points")
        for setting, val, st in entries:
            self.values[setting] = _norm_value(setting, val, self.values["polarity_points"])
            self.status[setting] = {"status": "ruled", "council_status": st, "source": source}

    def _apply(self, raw, status, source):
        entries = list(_ruling_entries(raw))
        # The scale must be known before a raw neutral band is normalised.
        entries.sort(key=lambda e: RULING_ALIASES.get(str(e[0]).lower()) != "polarity_points")
        for rid, val in entries:
            setting = RULING_ALIASES.get(str(rid).lower(), str(rid) if str(rid) in DEFAULTS else None)
            if setting is None:
                self.unrecognized.append(str(rid))
                continue
            if setting in ("integration_weights",):
                self.values[setting].update(val)
            elif setting == "integration_gap_full":
                self.values[setting] = float(val)
            else:
                self.values[setting] = _norm_value(setting, val, self.values["polarity_points"])
            self.status[setting] = {"status": status, "source": source}

    def _check(self):
        v = self.values
        if v["c1"] not in C1_VALUES:
            raise ConfigError("c1 must be one of %s" % (C1_VALUES,))
        if v["c2"] not in C2_VALUES:
            raise ConfigError("c2 must be one of %s" % (C2_VALUES,))
        if v["conscious_position"] not in POSITION_VALUES:
            raise ConfigError("conscious_position must be one of %s" % (POSITION_VALUES,))

    def __getitem__(self, k):
        return self.values[k]

    def step_order(self):
        """The order in which routing steps 1..6 are evaluated."""
        comp = [2, 4] if self["c1"] == "attitude" else [4, 2]
        if self["c2"] == "compensation_first":
            return comp + [1, 3, 5, 6]
        # eros_first and plural use the written order; identity-anchored C1 moves identity
        # ahead of presentation.
        return [1, 2, 3, 4, 5, 6] if self["c1"] == "attitude" else [1, 3, 4, 2, 5, 6]

    def report(self):
        out = {}
        for k, v in self.values.items():
            out[k] = dict(self.status[k], value=v)
        out["step_order"] = {"value": self.step_order(), "status": self.status["c1"]["status"]
                             if self.status["c1"]["status"] == self.status["c2"]["status"] else "proposed",
                             "source": "derived from c1 and c2"}
        if self.unrecognized:
            out["unrecognized_rulings"] = self.unrecognized
        return out
