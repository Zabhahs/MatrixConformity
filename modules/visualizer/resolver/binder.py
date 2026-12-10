"""Letters: symbol bindings evaluated against the snapshot (clarity-and-scene.md sections 6.1 step 2, 6.4).

bind(view, lexicon) -> (symbol.active, unresolved). `view` is descent.as_of_view(snapshot).
Keys under borderline.flags.* are never read here: the owner ruled that
borderline.flags.self_harm_positive is raised in analysis only, and the scene does not react to it.
"""
import glob
import json
import os
import re

from .norm import normalise

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.dirname(os.path.dirname(HERE))
LEXICON_DIR = os.path.join(MODULES_DIR, "symbols", "lexicon")

STAGE_NAMES = {"Eve": 1, "Helen": 2, "Mary": 3, "Sophia": 4,
               "Man of physical power": 1, "Man of action": 2, "Man of the word": 3, "Man of meaning": 4}
EXCLUDED_PREFIXES = ("borderline.flags.",)


def load_lexicon(path=LEXICON_DIR):
    entries = []
    for f in sorted(glob.glob(os.path.join(path, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            entries.extend(json.load(fh))
    return entries


def slug(label):
    s = label.strip()
    if s.lower().startswith("the "):
        s = s[4:]
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


class Binder:
    def __init__(self, view, key_ranges, bands):
        self.view = view
        self.kr = key_ranges
        self.bands = bands

    def values(self, m):
        b = self.view["blocks"].get(m) or {}
        return b.get("values") or {}

    def measure(self, m):
        b = self.view["blocks"].get(m) or {}
        return b.get("observation") or {}

    def previous(self, m):
        b = self.view["blocks"].get(m) or {}
        h = b.get("history") or []
        return (h[-1].get("values") or {}) if h else None

    def get(self, key):
        if key.startswith(EXCLUDED_PREFIXES):
            return None
        return self.values(key.split(".", 1)[0]).get(key)

    def band(self, key):
        m = key.split(".", 1)[0]
        n = normalise(key, self.get(key), self.measure(m), self.kr)
        if n is None:
            return None
        if n <= self.bands["low"]:
            return "low"
        if n >= self.bands["high"]:
            return "high"
        return "mid"

    def spread(self, fig, values=None):
        vals = values if values is not None else self.values("anima_animus")
        s = [vals.get("anima_animus.%s.stage.%d" % (fig, k)) for k in range(1, 5)]
        if any(x is None for x in s):
            return None
        tot = float(sum(s))
        return [x / tot for x in s] if tot > 0 else None

    @staticmethod
    def stage_of(dim):
        m = re.match(r"anima_animus\.(anima|animus)\.stage\.(\d)$", dim)
        return (m.group(1), int(m.group(2))) if m else (None, None)

    def evaluate(self, dim, cond):
        """-> (hit: True/False/None for unresolvable, key)"""
        if dim.startswith(EXCLUDED_PREFIXES):
            return False, None
        c = (cond or "").strip()
        fig, k = self.stage_of(dim)
        wildcard = dim.endswith(".*")
        if c in ("any", "the graha's position"):
            if wildcard:
                p = dim[:-1]
                m = dim.split(".", 1)[0]
                return any(kk.startswith(p) and v is not None for kk, v in self.values(m).items()), None
            return self.get(dim) is not None, dim
        if not c:
            if fig:
                s = self.spread(fig)
                return (s is not None and max(s) == s[k - 1]), dim
            return self.band(dim) == "high", dim
        if c in ("true", "false"):
            v = self.get(dim)
            return (v is not None and bool(v) == (c == "true")), dim
        if c in STAGE_NAMES and fig:
            s = self.spread(fig)
            return (s is not None and max(s) == s[STAGE_NAMES[c] - 1]), dim
        if c in ("high", "low"):
            if fig:
                s = self.spread(fig)
                if s is None:
                    return False, dim
                return (s[k - 1] >= self.bands["stage_high"] if c == "high" else s[k - 1] <= 0.165), dim
            return self.band(dim) == c, dim
        if c in ("large", "small"):
            v = self.get(dim)
            if v is None:
                return False, dim
            if dim == "anima_animus.polarity.gap":
                r = self.measure("anima_animus").get("polarity_range") or [1, 7]
                g = abs(v) / float(r[1] - r[0])
            else:
                n = normalise(dim, v, self.measure(dim.split(".")[0]), self.kr)
                if n is None:
                    return False, dim
                g = abs(n - 0.5) * 2
            return (g >= self.bands["gap_large"] if c == "large" else g <= self.bands["gap_small"]), dim
        m = re.match(r"^(.+):\s*(high|low)$", c)
        if m and wildcard:
            label = m.group(1).strip()
            num = re.match(r"^(\d+)\b", label)
            key = dim[:-1] + (num.group(1) if num else slug(label))
            return self.band(key) == m.group(2), key
        if c == "spread moving between observations" and fig:
            prev = self.previous("anima_animus")
            a, b = self.spread(fig), self.spread(fig, prev) if prev else None
            if a is None or b is None:
                return False, dim
            return sum(abs(x - y) for x, y in zip(a, b)) >= self.bands["spread_move"], dim
        if c == "spread moving toward higher stages across observations" and fig:
            prev = self.previous("anima_animus")
            a, b = self.spread(fig), self.spread(fig, prev) if prev else None
            if a is None or b is None:
                return False, dim
            mean = lambda s: sum((i + 1) * p for i, p in enumerate(s))
            return mean(a) - mean(b) >= self.bands["stage_shift"], dim
        if c == "both stage spreads flat or low, figure not yet differentiated":
            a, b = self.spread("anima"), self.spread("animus")
            if a is None or b is None:
                return False, dim
            return max(a) <= self.bands["flat"] and max(b) <= self.bands["flat"], dim
        m = re.match(r"^(anima|animus|both), with both stage spreads", c)
        if m and dim == "anima_animus.figure.operative":
            a, b = self.spread("anima"), self.spread("animus")
            ok = self.get(dim) == m.group(1) and a is not None and b is not None \
                and a[2] + a[3] >= 0.5 and b[2] + b[3] >= 0.5
            return ok, dim
        m = re.match(r"^(-?\d+(?:\.\d+)?)\s*\(", c)
        if m:
            v = self.get(dim)
            return (v is not None and isinstance(v, (int, float)) and float(v) == float(m.group(1))), dim
        if wildcard:
            return None, None
        opts = [o.strip() for o in re.split(r",\s*|\s+or\s+", c) if o.strip()]
        v = self.get(dim)
        if v is None:
            return False, dim
        return str(v) in opts or (isinstance(v, (int, float)) and _num_in(v, opts)), dim


def _num_in(v, opts):
    for o in opts:
        try:
            if float(o) == float(v):
                return True
        except ValueError:
            pass
    return False


def bind(view, lexicon, key_ranges, bands):
    """-> (active, unresolved)"""
    b = Binder(view, key_ranges, bands)
    present = {m for m, blk in view["blocks"].items() if any(v is not None for v in (blk.get("values") or {}).values())}
    active, unresolved = [], []
    for e in lexicon:
        for bd in e.get("bindings") or []:
            dim = bd.get("dimension") or ""
            if dim.split(".", 1)[0] not in present:
                continue
            hit, key = b.evaluate(dim, bd.get("condition"))
            if hit is None:
                unresolved.append({"where": "symbol %s" % e["id"], "expression": "%s = %s" % (dim, bd.get("condition")),
                                   "reason": "binding condition outside the grammar of section 6.4"})
            elif hit:
                via = {"dimension": dim}
                if bd.get("condition") is not None:
                    via["condition"] = bd["condition"]
                if dim.endswith(".*") and key:
                    via["key"] = key
                active.append({"id": e["id"], "via": via, "status": bd.get("status", "proposed")})
    return active, unresolved
