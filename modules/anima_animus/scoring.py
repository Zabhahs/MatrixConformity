"""The polarity, stage, type and integration reads (docs/instruments/jungian.md, sections 1.5,
2.5 and 3.4; integration: docs/modules/anima-animus-scorer.md, section 7)."""
import json

from .config import INSTRUMENT_PATH

MODES = ("IS", "ES", "IN", "EN", "IT", "ET", "IF", "EF")
FIGURES = ("anima", "animus")
TMF = tuple("tmf_%d" % i for i in range(1, 7))
OBS = tuple("aa_pol_obs_%d" % i for i in range(1, 7))


class ResponseError(ValueError):
    pass


def load_instrument(path=INSTRUMENT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class ItemBank:
    """Item ids, scales and subscales from modules/instruments/jungian.json."""

    def __init__(self, inst=None):
        inst = inst or load_instrument()
        self.version = inst.get("version")
        self.items = {i["id"]: i for i in inst["items"] + inst["adopted_items"]}
        self.scales = inst["response_scales"]
        self.stage = {f: {k: [] for k in range(1, 5)} for f in FIGURES}
        self.face = {f: {"positive": [], "negative": []} for f in FIGURES}
        self.mode = {m: [] for m in MODES}
        for iid, it in self.items.items():
            sub = it["subscale"]
            parts = sub.split()
            if parts[0] in FIGURES and parts[1] == "stage":
                self.stage[parts[0]][int(parts[2])].append(iid)
            elif parts[0] in FIGURES and parts[1] == "face":
                self.face[parts[0]][parts[2]].append(iid)
            elif sub in MODES:
                self.mode[sub].append(iid)
        for d in (self.stage, self.face):
            for f in d:
                for k in d[f]:
                    d[f][k].sort()
        for m in self.mode:
            self.mode[m].sort()

    def points(self, iid, polarity_points):
        it = self.items[iid]
        sid = it["response_scale"]["id"] if isinstance(it["response_scale"], dict) else it["response_scale"]
        if sid == "polarity7":
            return polarity_points
        return self.scales[sid]["points"]

    def self_items(self):
        return [i for i in self.items if i not in OBS]


def clean_answers(answers, bank, allowed, polarity_points):
    """Answers as {item: int}; None / "" / "skip" mean unanswered. Unknown items and
    out-of-range values raise ResponseError."""
    out = {}
    for iid, v in (answers or {}).items():
        if iid.startswith("_"):
            continue
        if iid not in bank.items or iid not in allowed:
            raise ResponseError("%s: not an item of this form" % iid)
        if isinstance(v, dict):
            v = v.get("answer")
        if v is None or v == "" or v == "skip":
            continue
        try:
            x = int(v)
        except (TypeError, ValueError):
            raise ResponseError("%s: %r is not a number" % (iid, v))
        if x != v and not (isinstance(v, str) and v.strip().isdigit()):
            raise ResponseError("%s: %r is not a whole number" % (iid, v))
        top = bank.points(iid, polarity_points)
        if not 1 <= x <= top:
            raise ResponseError("%s: %d is outside 1..%d" % (iid, x, top))
        out[iid] = x
    return out


def _mean(xs):
    return sum(xs) / float(len(xs)) if xs else None


def _answered(ans, ids):
    return [ans[i] for i in ids if i in ans]


def polarity_score(ans, ids, points, need=5):
    """(mean - 1) / (points - 1) on 0..1, feminine high; None below `need` answered."""
    xs = _answered(ans, ids)
    if len(xs) < need:
        return None
    return (_mean(xs) - 1) / float(points - 1)


def polarity(self_ans, observers, cfg):
    """polarity.self, .observer (mean over observers), .gap, in the configured sign."""
    pts = cfg["polarity_points"]
    need = cfg["polarity_min_items"]
    s = polarity_score(self_ans, TMF, pts, need)
    per_obs = []
    for o in observers:
        v = polarity_score(o["answers"], OBS, pts, need)
        if v is not None:
            per_obs.append(v)
    o = _mean(per_obs)
    if not cfg["polarity_feminine_high"]:
        s = None if s is None else 1 - s
        o = None if o is None else 1 - o
        per_obs = [1 - v for v in per_obs]
    gap = s - o if s is not None and o is not None else None
    return {"self": s, "observer": o, "gap": gap, "observer_scores": per_obs}


def stage_spread(ans, bank, fig):
    """Spread over stages 1..4 (sums to 1), raw stage means, face, face score F."""
    raw, d = {}, {}
    ok = True
    for k in range(1, 5):
        xs = _answered(ans, bank.stage[fig][k])
        if len(xs) < 2:
            ok = False
            raw[k] = _mean(xs)
            continue
        raw[k] = _mean(xs)
        d[k] = (raw[k] - 1) / 4.0
    spread = None
    if ok and sum(d.values()) > 0:
        tot = sum(d.values())
        spread = {k: d[k] / tot for k in range(1, 5)}
    pos = _answered(ans, bank.face[fig]["positive"])
    neg = _answered(ans, bank.face[fig]["negative"])
    F = _mean(pos) - _mean(neg) if pos and neg else None
    face = None
    if F is not None and F > 0:
        face = "positive"
    elif F is not None and F < 0:
        face = "negative"
    return {"spread": spread, "raw_means": raw, "face": face, "face_score": F}


def type_modes(ans, bank):
    """Mode scores on 0..1 (2 of 3 answered) and the dense ranking with ties."""
    scores = {}
    for m in MODES:
        xs = _answered(ans, bank.mode[m])
        if len(xs) >= 2:
            scores[m] = (_mean(xs) - 1) / 4.0
    ranks = None
    if len(scores) == len(MODES):
        levels = sorted(set(round(v, 12) for v in scores.values()), reverse=True)

        def at(level):
            return [m for m in MODES if round(scores[m], 12) == level]

        ranks = {
            "dominant": at(levels[0]),
            "auxiliary": at(levels[1]) if len(levels) > 1 else [],
            "inferior": at(levels[-1]),
        }
    return {"scores": scores, "ranks": ranks}


def _centroid(spread):
    """Stage centroid on 0..1: 0 = all weight on stage 1, 1 = all on stage 4."""
    if not spread:
        return None
    return (sum(k * spread[k] for k in range(1, 5)) - 1) / 3.0


def integration(route, stages, pol, anchors, cfg):
    """The integration axis, projection (0) -> integration (1). Proposed: the weighted mean of
    the components that are present. See docs/modules/anima-animus-scorer.md, section 7."""
    figs = FIGURES if route["operative"] == "both" else (route["operative"],)
    comps = {}
    if pol.get("gap") is not None:
        comps["projection"] = 1 - min(abs(pol["gap"]) / cfg["integration_gap_full"], 1.0)
    cs = [_centroid(stages[f]["spread"]) for f in figs]
    cs = [c for c in cs if c is not None]
    if cs:
        comps["stage"] = _mean(cs)
    fs = [stages[f]["face_score"] for f in figs if stages[f]["face_score"] is not None]
    if fs:
        comps["face"] = (_mean(fs) + 4) / 8.0
    for k in ("attachment", "emotional_intelligence", "ego_development"):
        v = (anchors or {}).get(k)
        if v is None:
            continue
        v = float(v)
        if not 0 <= v <= 1:
            raise ResponseError("integration_anchors.%s: %r is outside 0..1" % (k, v))
        comps[k] = v
    w = cfg["integration_weights"]
    tw = sum(w.get(k, 0) for k in comps)
    value = sum(w.get(k, 0) * v for k, v in comps.items()) / tw if tw > 0 else None
    return {"value": value, "components": comps, "figures": list(figs), "status": "proposed"}
