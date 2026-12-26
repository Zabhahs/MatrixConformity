"""motion.*: fluctuation, drivers, emotion and demeanour (docs/visualizer/motion.md, maps/motion.json).

The resolver writes the snapshot values (axis flags 1-47, drivers I P T A S, the resting emotion,
the demeanour, the person-expression constants, the combined multipliers and the summaries other
layers read). Per-frame state (phase, blend, seam, pressure, flare) starts at its rest value and is
run by the renderer from these constants (motion.md sections 6-8).

Emotion is an open space: motion.emotion.input may name any entry of tables.emotions, any mixed
state, a weighted list of either, or raw (v, a, d) coordinates; with no input the resting emotion
is drawn from the profile presets (flags across every axis). borderline.flags.* is never read.
"""
import math
import re

from . import engine as E
from . import expr as X
from . import jy
from .expr import clamp, smoothstep
from .norm import normalise

NS = "motion"
PAS_STRENGTH = {"+": 1.0, "": 0.55}
COMP = {"c+": 1.0, "c": 0.7, "u": 0.2, "u+": 0.0}
N0 = (0.0, 0.25, 0.0)


def hi(x):
    return None if x is None else smoothstep(0.55, 0.80, x)


def lo(x):
    return None if x is None else 1 - smoothstep(0.20, 0.45, x)


def wsum(terms):
    """Weighted sum; missing terms drop out and the remaining weights are rescaled (normalisation table)."""
    tw = sum(w for w, v in terms)
    have = [(w, v) for w, v in terms if v is not None]
    hw = sum(w for w, v in have)
    if not have or hw == 0:
        return None
    return sum(w * v for w, v in have) * tw / hw


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


class Inputs:
    """The normalised quantities of motion.json tables.normalisation, read from the gather."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.kr = ctx.maps["clarity"]["tables"]["key_ranges"]
        self.v = {}
        self.used = {}
        self._build()

    def g(self, key):
        if key.startswith("borderline.flags."):
            return None
        return self.ctx.gv(key)

    def n(self, key):
        v = self.g(key)
        if v is None or isinstance(v, bool) or not isinstance(v, (int, float)):
            return None
        return normalise(key, v, self.ctx.measure(key.split(".")[0]), self.kr)

    def put(self, name, value, *keys):
        self.v[name] = value
        self.used[name] = list(keys)

    def _build(self):
        g, n, put = self.g, self.n, self.put
        # borderline (values as given, 0-1)
        put("b", g("borderline.coordinate"), "borderline.coordinate")
        for i in range(1, 10):
            put("dsm%d" % i, g("borderline.dsm.%d" % i), "borderline.dsm.%d" % i)
        for i in range(1, 25):
            put("f%d" % i, g("borderline.features.%d" % i), "borderline.features.%d" % i)
        for name, key in (("negaff", "borderline.ampd.negative_affectivity"), ("antag", "borderline.ampd.antagonism"),
                          ("nsc", "borderline.cptsd.negative_self_concept"), ("cp_ad", "borderline.cptsd.affect_dysregulation"),
                          ("gyre", "borderline.bollas.widening_gyre"), ("merger", "borderline.bollas.merger_through_affliction"),
                          ("screen", "borderline.bollas.screen_objects_and_the_contractual_false_self"),
                          ("catas", "borderline.bollas.catastrophe_affinity"), ("retreat", "borderline.bollas.retreat_and_return"),
                          ("turb", "borderline.bollas.turbulence_as_primary_object"), ("vert", "borderline.bollas.vertiginous_self"),
                          ("fullempty", "borderline.bollas.fullness_and_emptiness"), ("st_dep", "borderline.states.depressive"),
                          ("st_dis", "borderline.states.dissociative"), ("st_anx", "borderline.states.anxiety"),
                          ("st_ptsd", "borderline.states.ptsd"), ("st_narc", "borderline.states.narcissistic")):
            put(name, g(key), key)
        v = self.v
        put("mood", mean([v["f1"], v["f4"], v["f7"]]), "borderline.features.1", "borderline.features.4", "borderline.features.7")
        put("c_net", mean([v["f4"], v["f5"], v["f1"], v["f12"]]), "borderline.features.4", "borderline.features.5")
        # PAS
        comp, mod, rep, prim_s = [], [], [], {}
        for d in ("ei", "rf", "au"):
            p = g("pas.%s.primitive" % d)
            s = None if p is None else PAS_STRENGTH["+" if str(p).endswith("+") else ""]
            first = {"ei": "E", "rf": "R", "au": "A"}[d]
            pole = None if p is None else (s if str(p).startswith(first) else -s)
            c = COMP.get(g("pas.%s.compensation" % d))
            m = COMP.get(g("pas.%s.modification" % d))
            put(d + "_pole", pole, "pas.%s.primitive" % d)
            put("comp_" + d, c, "pas.%s.compensation" % d)
            put("mod_" + d, m, "pas.%s.modification" % d)
            put("rep_" + d, None if s is None or c is None else s * c, "pas.%s.primitive" % d, "pas.%s.compensation" % d)
            prim_s[d] = s
            comp.append(c)
            mod.append(m)
            rep.append(v["rep_" + d])
            if s is not None and (c is not None or m is not None):
                pass
        put("comp_tension", mean(comp), "pas.ei.compensation", "pas.rf.compensation", "pas.au.compensation")
        put("rep_max", max([x for x in rep if x is not None], default=None), "pas.ei.compensation")
        ds = g("pas.digit_symbol")
        put("episodic", {"l+": 1.0, "h+": 1.0, "l": 0.35, "h": 0.35, "m": 0.0}.get(ds), "pas.digit_symbol")
        put("vigour", {"l+": 0.0, "l": 0.25, "m": 0.5, "h": 0.75, "h+": 1.0}.get(ds), "pas.digit_symbol")
        put("ds_high", {"h+": 1.0, "h": 0.5}.get(ds, 0.0 if ds else None), "pas.digit_symbol")
        reg = g("pas.regression")  # PAS's own reading at Binah (docs/VISION.md, sixteenth statement)
        if reg is not None:
            put("reg", reg, "pas.regression")
        else:
            # Where PAS makes no regression (no Contact reading) the map builds one from the gathered levels. Taking it
            # out changes the scene's explain list for a PASQ-only profile (the comparison shows it): kept, open point.
            xs = [prim_s[d] * max(v["comp_" + d] or 0, v["mod_" + d] or 0) for d in prim_s if prim_s[d] is not None]
            put("reg", mean(xs), "pas.ei.primitive", "pas.ei.compensation", "pas.ei.modification")
        # SOI-R
        for name, key in (("beh", "soir.behavior"), ("att", "soir.attitude"), ("des", "soir.desire"), ("glob", "soir.global")):
            put(name, n(key), key)
        put("soir_gap", None if v["beh"] is None or v["des"] is None else max(0.0, v["beh"] - v["des"]), "soir.behavior", "soir.desire")
        put("soir_want", None if v["beh"] is None or v["des"] is None else max(0.0, v["des"] - v["beh"]), "soir.behavior", "soir.desire")
        # QCAE (qcae.md ranges)
        def lin(key, lo_, span):
            x = g(key)
            return None if x is None else clamp((x - lo_) / float(span), 0, 1)
        put("pt", lin("qcae.perspective_taking", 10, 30), "qcae.perspective_taking")
        put("ec", lin("qcae.emotion_contagion", 4, 12), "qcae.emotion_contagion")
        put("cog", lin("qcae.cognitive", 19, 57), "qcae.cognitive")
        put("aff", lin("qcae.affective", 12, 36), "qcae.affective")
        put("prox", n("qcae.proximal_responsivity"), "qcae.proximal_responsivity")
        put("cold", None if v["cog"] is None or v["aff"] is None else max(0.0, v["cog"] - v["aff"]), "qcae.cognitive", "qcae.affective")
        put("flood", None if v["ec"] is None or v["pt"] is None else max(0.0, v["ec"] - v["pt"]), "qcae.emotion_contagion", "qcae.perspective_taking")
        # RAADS-R
        put("sm", lin("raadsr.sensory_motor", 0, 60), "raadsr.sensory_motor")
        put("ci", lin("raadsr.circumscribed_interests", 0, 42), "raadsr.circumscribed_interests")
        put("sr", n("raadsr.social_relatedness"), "raadsr.social_relatedness")
        put("lang", n("raadsr.language"), "raadsr.language")
        # anima / animus
        op = g("anima_animus.figure.operative")
        put("operative", op, "anima_animus.figure.operative")

        def spread(fig):
            s = [g("anima_animus.%s.stage.%d" % (fig, k)) for k in range(1, 5)]
            if any(x is None for x in s):
                return None
            t = float(sum(s))
            return [x / t for x in s] if t > 0 else None
        sp = None
        if op in ("anima", "animus"):
            sp = spread(op)
        elif op == "both":
            a, b = spread("anima"), spread("animus")
            sp = [(x + y) / 2 for x, y in zip(a, b)] if a and b else (a or b)
        put("op_spread", sp, "anima_animus.%s.stage.1" % (op if op in ("anima", "animus") else "anima"))
        put("stage_mean", None if sp is None else (sum((k + 1) * p for k, p in enumerate(sp)) - 1) / 3,
            "anima_animus.anima.stage.1")
        put("stage_entropy", None if sp is None else -sum(p * math.log(p) for p in sp if p > 0) / math.log(4),
            "anima_animus.anima.stage.1")
        put("high_stage", None if sp is None else sp[2] + sp[3], "anima_animus.anima.stage.3")
        faces = [g("anima_animus.%s.face" % f) for f in (("anima", "animus") if op == "both" else (op,))] if op else []
        fn = [{"negative": 1.0, "positive": 0.0}.get(f, 0.5) for f in faces]
        put("face", (faces[0] if faces else None), "anima_animus.anima.face")
        put("face_neg", max(fn) if fn else None, "anima_animus.anima.face", "anima_animus.animus.face")
        dv = g("anima_animus.figure.divergent")
        put("div", None if dv is None else (1.0 if dv else 0.0), "anima_animus.figure.divergent")
        gap = g("anima_animus.polarity.gap")
        meas = self.ctx.measure("anima_animus")
        r = meas.get("polarity_range") or [1, 7]
        # the gap is the gathered reading (the home module works it out whenever it holds both the self and the
        # observer reading); nothing is worked out here
        put("gap", None if gap is None else clamp(abs(gap) / float(r[1] - r[0]), 0, 1), "anima_animus.polarity.gap")
        put("polarity_self", n("anima_animus.polarity.self"), "anima_animus.polarity.self")
        inf = g("anima_animus.type.inferior")
        put("inf_mode", inf, "anima_animus.type.inferior")
        put("inf_dev", n("anima_animus.type.%s" % inf) if inf else None, "anima_animus.type.%s" % inf if inf else "anima_animus.type.inferior")
        put("ss_peak", None if g("jyotish.sade_sati_phase") is None else (1.0 if g("jyotish.sade_sati_phase") == "peak (1st)" else 0.0),
            "jyotish.sade_sati_phase")


def _emotion_point(tables, name):
    e = tables["emotions"].get(name)
    if e:
        return (e["v"], e["a"], e["d"])
    ms = tables["mixed_states"].get(name)
    if ms:
        pts = [(w, _emotion_point(tables, k)) for k, w in ms.items()]
        pts = [(w, p) for w, p in pts if p]
        tw = sum(w for w, _ in pts) or 1.0
        return tuple(sum(w * p[i] for w, p in pts) / tw for i in range(3))
    return None


def resolve_emotion(tables, spec):
    """motion.emotion.input -> (point, blend list, spread, mode). Open space (motion.md 5.2)."""
    if spec is None:
        return None
    if isinstance(spec, dict) and all(k in spec for k in ("v", "a", "d")):
        return (spec["v"], spec["a"], spec["d"]), [{"name": "raw", "weight": 1.0}], 0.0, "blend"
    items = []
    if isinstance(spec, str):
        items = [(spec, 1.0, 1.0)]
    elif isinstance(spec, list):
        for it in spec:
            if isinstance(it, str):
                items.append((it, 1.0, 1.0))
            elif isinstance(it, dict):
                items.append((it.get("name"), float(it.get("weight", 1.0)), float(it.get("intensity", 1.0))))
    pts = []
    for name, w, i in items:
        p = _emotion_point(tables, name)
        if p is None:
            continue
        pts.append((name, w, tuple(N0[k] + i * (p[k] - N0[k]) for k in range(3))))
    if not pts:
        return None
    tw = sum(w for _, w, _ in pts) or 1.0
    pm = tuple(sum(w * p[k] for _, w, p in pts) / tw for k in range(3))
    spread = math.sqrt(sum(w / tw * sum((p[k] - pm[k]) ** 2 for k in range(3)) for _, w, p in pts))
    vs = [p[0] for _, _, p in pts]
    mode = "oscillate" if (max(vs) - min(vs)) > 0.35 * 2 else "blend"
    return pm, [{"name": n, "weight": round(w / tw, 4)} for n, w, _ in pts], spread, mode


def features(v, a, d):
    ap = clamp(0.4 * v + 0.8 * d, -1, 1)
    ex = clamp(0.6 * d + 0.4 * v + 0.3 * (a - 0.5), -1, 1)
    return {"approach": ap, "expansion": ex, "heading": clamp(0.5 * v + 0.3 * d, -1, 1), "focus": 0.0,
            "gaze": clamp(0.5 * 0 + 0.5 * ap, -1, 1),
            "tremor": clamp(1.2 * a * (1 - d) / 2 + 0.15 * max(0, -v)) * (1 - 0.5 * max(0, v)),
            "tempo": 0.5 + 1.1 * a, "amp": 0.4 + 0.9 * a + 0.2 * ex,
            "smooth": clamp(1 - 0.8 * a * (0.5 + 0.5 * max(0, -v)))}


DEM_VAR = re.compile(r"[A-Za-z_][A-Za-z_0-9.]*")


def demeanour_expr(when):
    s = when.replace("·", " * ").replace("≥", ">=").replace("≤", "<=").replace("−", "-")
    s = re.sub(r"op_spread\.stage\.(\d)", lambda m: "op_spread_%s" % m.group(1), s)
    s = re.sub(r"(?<![<>=!])=\s*([A-Za-z_][\w-]*)", lambda m: "== '%s'" % m.group(1), s)

    def setlit(m):
        items = [x.strip() for x in m.group(1).split(",")]
        return "in [" + ", ".join("'%s'" % x for x in items) + "]"
    s = re.sub(r"∈\s*\{([^}]*)\}", setlit, s)
    s = re.sub(r"\[([^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*)\]", lambda m: "((%s) ? 1 : 0)" % m.group(1)
               if not m.group(1).strip().startswith("'") else m.group(0), s)
    return s


class DemEnv:
    def __init__(self, inp, ctx):
        self.inp = inp
        self.ctx = ctx

    def lookup(self, parts):
        name = ".".join(parts)
        m = re.match(r"op_spread_(\d)$", name)
        if m:
            sp = self.inp.v.get("op_spread")
            return sp[int(m.group(1)) - 1] if sp else None
        if name in self.inp.v:
            return self.inp.v[name]
        if name in ("A", "I", "P", "T", "S"):
            return self.inp.v.get("_" + name)
        if name.startswith("borderline.flags."):
            return None
        return self.ctx.gv(name)

    def call(self, name, args, asts):
        if name == "hi":
            return 0.0 if args[0] is None else hi(args[0])
        if name == "lo":
            return 0.0 if args[0] is None else lo(args[0])
        if name == "max":
            xs = [x for x in args if x is not None]
            return max(xs) if xs else None
        return X.BUILTINS[name](*args)


def _sig(sig, what, default):
    m = re.search(r"\b%s\s*([+−-]?\d+(?:\.\d+)?)" % what, sig or "")
    if not m:
        return default
    return float(m.group(1).replace("−", "-"))


def run(ctx, emotion=None):
    m = ctx.maps[NS]
    t = m["tables"]
    E.apply_defaults(ctx, NS)
    s = ctx.set
    inp = Inputs(ctx)
    v = inp.v

    def ins(*names):
        out = []
        for n in names:
            out += inp.used.get(n, [])
        return sorted(set(out))

    def put(name, value, rule, *names):
        if value is None:
            return
        s(name, round(value, 4) if isinstance(value, float) else value, rule=rule, inputs=ins(*names))

    # axis flags 1-47 (rules 0-46)
    put("motion.gaze", None if v["ei_pole"] is None else -v["ei_pole"], 0, "ei_pole")
    put("motion.drive", v["comp_ei"], 1, "comp_ei")
    put("motion.display", v["mod_ei"], 2, "mod_ei")
    put("motion.path_curvature", None if v["rf_pole"] is None else (v["rf_pole"] + 1) / 2, 3, "rf_pole")
    put("motion.stiffness", v["comp_rf"], 4, "comp_rf")
    put("motion.damping", 0.3 + 0.6 * (v["mod_rf"] if v["mod_rf"] is not None else 0.5), 5, "mod_rf")
    put("motion.role_range", 0.2 + 0.8 * ((v["au_pole"] if v["au_pole"] is not None else 0) + 1) / 2, 6, "au_pole")
    put("motion.mask", v["comp_au"], 7, "comp_au")
    put("motion.poise", v["mod_au"], 8, "mod_au")
    put("motion.vigour", v["vigour"] if v["vigour"] is not None else 0.5, 9, "vigour")
    put("motion.advance", v["beh"], 10, "beh")
    put("motion.openness", v["att"], 11, "att")
    put("motion.undulation", v["des"], 12, "des")
    put("motion.tracking", v["cog"], 14, "cog")
    put("motion.contagion", v["aff"], 15, "aff")
    put("motion.distance", 0.2 + 0.8 * v["sr"] if v["sr"] is not None else None, 16, "sr")
    put("motion.repetition", v["ci"], 17, "ci")
    put("motion.idiom", v["lang"], 18, "lang")
    if v["sm"] is not None:
        put("motion.startle", v["sm"], 19, "sm")
        put("motion.flicker_hz", 12 + 18 * v["sm"], 19, "sm")
        put("motion.flicker_amp", 0.004 * v["sm"], 19, "sm")
    gaits = {"anima": "flowing, lilting", "animus": "marked, directed", "both": "alternating call and response"}
    put("motion.figure_gait", gaits.get(v["operative"]), 20, "operative")
    put("motion.doubling", v["div"], 21, "div")
    put("motion.face_valence", None if v["face_neg"] is None else 1 - 2 * v["face_neg"], 22, "face_neg")
    put("motion.elevation", v["stage_mean"], 23, "stage_mean")
    put("motion.line", None if v["polarity_self"] is None else 1 - 2 * v["polarity_self"], 24, "polarity_self")
    put("motion.back_divergence", v["gap"], 25, "gap")
    put("motion.inferior_channel", v["inf_mode"], 26, "inf_mode")
    put("motion.inferior_lurch", None if v["inf_dev"] is None else 1 - v["inf_dev"], 26, "inf_dev")
    b = v["b"]
    put("motion.syncopation", b, 27, "b")
    put("motion.jitter", 0.03 + 0.30 * (b or 0.0), 27, "b")
    put("motion.p_fail", None if v["dsm1"] is None else 0.7 * v["dsm1"], 28, "dsm1")
    put("motion.p_split", None if v["dsm2"] is None else 0.6 * v["dsm2"], 29, "dsm2")
    put("motion.swing", v["dsm2"], 29, "dsm2")
    put("motion.lunge_rate", None if v["dsm4"] is None else 0.05 + 0.5 * v["dsm4"], 31, "dsm4")
    put("motion.self_turn", v["dsm5"], 32, "dsm5")
    put("motion.hollow", v["dsm7"], 34, "dsm7")
    put("motion.detach", v["dsm9"], 36, "dsm9")
    for name, var, rule in (("storm_seek", "turb", 37), ("teeter", "vert", 38), ("orbit", "gyre", 39),
                            ("retreat", "retreat", 40), ("screen", "screen", 41), ("fall_pull", "catas", 42),
                            ("fill_cycle", "fullempty", 43)):
        put("motion." + name, v[var], rule, var)
    # timeline (rules 44-46, 69-73)
    md = ctx.gv("jyotish.mahadasha")
    era = t["timeline"]["mahadasha_lord"].get(md) or {}
    if md:
        s("motion.era_gait", dict({"lord": md}, **era), rule=44, inputs=["jyotish.mahadasha"])
        s("motion.lord_dwell", era.get("lord_dwell", 1.0), rule=73, inputs=["jyotish.mahadasha"])
    asof = jy.as_of(ctx)
    gravity, grule, gin = 0.0, 46, []
    ph, dh = ctx.gv("jyotish.sade_sati_phase"), ctx.gv("jyotish.dhaiya")
    segs = ctx.gv("jyotish.saturn.transits")
    seg = jy.segment(segs, asof) if isinstance(segs, list) else None
    env = math.sin(math.pi * jy.progress(seg, asof)) if seg else 1.0
    if ph and ph != "none" and ph in t["timeline"]["sade_sati"]:
        row = t["timeline"]["sade_sati"][ph]
        gravity, grule, gin = row["gravity"] * env, 69, ["jyotish.sade_sati_phase", "jyotish.saturn.transits"]
        s("motion.track_direction", row.get("track_bias", 0), rule=69, inputs=["jyotish.sade_sati_phase"])
    elif dh and dh != "none" and dh in t["timeline"]["dhaiya"]:
        gravity, grule, gin = t["timeline"]["dhaiya"][dh]["gravity"] * env, 70, ["jyotish.dhaiya"]
    s("motion.gravity", round(gravity, 4), rule=grule, inputs=gin)
    pb = 0.0
    if asof:
        for key, days, rule in (("jyotish.periods.antardasha", 14, 71),
                                ("jyotish.periods.pratyantardasha", 3, 72)):
            rows = ctx.gv(key)
            if isinstance(rows, list):
                for r in rows:
                    for edge in (r.get("start"), r.get("end")):
                        d = jy.to_date(edge)
                        if d and abs((d - asof).days) <= days:
                            pb = max(pb, 1 - abs((d - asof).days) / float(days))
    s("motion.period_boundary", round(pb, 4), rule=71, inputs=["jyotish.periods.antardasha"])
    timeline_emerge = 0.5 * gravity + era.get("timeline_emerge", 0.0)
    s("motion.timeline_emerge", round(timeline_emerge, 4), rule=66, inputs=gin + (["jyotish.mahadasha"] if md else []))
    # drivers (rules 47-51)
    I = wsum([(0.25, b), (0.20, v["dsm6"]), (0.15, v["dsm3"]), (0.15, v["mood"]), (0.10, v["episodic"]),
              (0.10, v["reg"]), (0.05, v["retreat"])])
    P = wsum([(0.16, v["dsm3"]), (0.14, v["dsm6"]), (0.12, v["dsm7"]), (0.10, b), (0.10, v["c_net"]),
              (0.08, v["comp_tension"]), (0.08, v["reg"]), (0.08, v["gap"]), (0.05, v["face_neg"]),
              (0.05, v["stage_entropy"]), (0.04, v["nsc"])])
    T = wsum([(0.25, v["comp_tension"]), (0.20, v["rep_max"]), (0.15, v["negaff"]), (0.10, v["dsm1"]),
              (0.10, v["f18"]), (0.10, v["screen"]), (0.10, v["soir_gap"])])
    A = wsum([(0.45, v["dsm8"]), (0.20, v["antag"]), (0.20, v["f10"]), (0.15, v["cold"])])
    I, P, T, A = (clamp(x) if x is not None else 0.0 for x in (I, P, T, A))
    drv = [x for x in (b, P, T, A, I) if x is not None]
    R = 0.5 * max(drv) + 0.5 * sum(drv) / len(drv)
    G = mean([None if v["comp_tension"] is None else 1 - v["comp_tension"],
              None if v["face_neg"] is None else 1 - v["face_neg"], v["stage_mean"],
              None if v["gap"] is None else 1 - v["gap"], None if v["dsm3"] is None else 1 - v["dsm3"],
              None if v["episodic"] is None else 1 - v["episodic"]])
    S = clamp((1 - R) * (0.5 + 0.5 * (G if G is not None else 0.5)))
    v.update({"_I": I, "_P": P, "_T": T, "_A": A, "_S": S})
    put("motion.instability", I, 47, "b", "dsm6", "dsm3", "mood", "episodic", "reg", "retreat")
    put("motion.pain", P, 48, "dsm3", "dsm6", "dsm7", "b", "c_net", "comp_tension", "reg", "gap", "face_neg", "stage_entropy", "nsc")
    put("motion.tension", T, 49, "comp_tension", "rep_max", "negaff", "dsm1", "f18", "screen", "soir_gap")
    put("motion.anger", A, 50, "dsm8", "antag", "f10", "cold")
    put("motion.security", S, 51, "b", "comp_tension", "face_neg", "stage_mean", "gap", "dsm3", "episodic")
    # rest state of the per-frame values (rule 52, 61, 64)
    stress = clamp(0.4 * T + 0.3 * I + 0.3 * P + gravity)
    reg = v["reg"] or 0.0
    regress = reg * smoothstep(0.4, 0.9, stress)
    sec_eff = S * (1 - gravity)
    settle = smoothstep(0.55, 0.80, sec_eff)
    s("motion.stress", round(stress, 4), rule=52, inputs=["motion.tension", "motion.instability", "motion.pain", "motion.gravity"])
    s("motion.regress", round(regress, 4), rule=52, inputs=ins("reg"))
    s("motion.security_eff", round(sec_eff, 4), rule=52, inputs=["motion.security", "motion.gravity"])
    s("motion.settle", round(settle, 4), rule=52, inputs=["motion.security_eff"])
    s("motion.flare_threshold", round(0.75 - 0.45 * A, 4), rule=64, inputs=["motion.anger"])
    s("motion.spike_count", int(round(6 + 18 * A)), rule=64, inputs=["motion.anger"])
    s("motion.flare_kind", "outward" if A >= 0.35 else "inward", rule=64, inputs=["motion.anger"])
    s("motion.heat", round(clamp(0.6 * A), 4), rule=64, inputs=["motion.anger"])
    s("motion.contraction", round(0.04 * T, 4), rule=64, inputs=["motion.tension"])
    # transition style scores (tables.transitions)
    sv = dict((k, (x if x is not None else 0.0)) for k, x in v.items() if not isinstance(x, (list, str)))
    sv.update({"I": I, "P": P, "T": T, "A": A, "S": S, "settle": settle, "d_stage_mean": 0.0})
    styles = {}
    for name, tr in t["transitions"].items():
        try:
            sc = X.evaluate(X.parse(tr["score"]), _Vars(sv))
        except Exception:
            continue
        if isinstance(sc, (int, float)):
            styles[name] = round(clamp(sc), 4)
    if styles:
        best = sorted(styles.items(), key=lambda x: (-x[1], x[0]))[0][0]
        s("motion.style", best, rule=53, inputs=sorted({k for n in ("reg", "gyre", "ec", "dsm8", "antag", "dsm2", "div",
                                                                     "gap", "merger", "dsm3", "comp_tension", "dsm5",
                                                                     "catas", "st_dep", "dsm9", "st_dis", "retreat", "f1",
                                                                     "ci") for k in inp.used.get(n, [])}))
        s("motion.style_scores", styles, rule=53, inputs=[])
        s("motion.transition_ease", {k: t["transitions"][k].get("easing") for k in styles}, rule=53, inputs=[])
        s("motion.transition_mult", {k: t["transitions"][k].get("duration_mult") for k in styles}, rule=53, inputs=[])
    # presets (resting emotion, section 5.3)
    levels = {}
    pv = dict(sv)
    pv.update({"P": P, "T": T, "A": A, "settle": settle})
    for name, pr in t["presets"].items():
        lv = pr["level"]
        if name == "pain (anguish)":
            x = P
        elif lv.strip() in ("settle", "T", "A"):
            x = {"settle": settle, "T": T, "A": A}[lv.strip()]
        else:
            ex = lv.split("(")[0].replace("·", "*").replace("−", "-")
            try:
                x = X.evaluate(X.parse(ex), _Vars(pv))
            except Exception:
                x = None
        levels[name] = clamp(x or 0.0)
    levels["calm"] = max(levels.get("calm", 0.05), 0.05)
    w = {k: x * x for k, x in levels.items()}
    tw = sum(w.values()) or 1.0
    w = {k: x / tw for k, x in w.items()}
    top = sorted(w.items(), key=lambda x: (-x[1], x[0]))
    s("motion.affect", top[0][0], rule=81, inputs=sorted({k for n in inp.used for k in inp.used[n]})[:40])
    s("motion.affect_intensity", round(levels[top[0][0]], 4), rule=81, inputs=[])
    s("motion.emotion.presets", {k: round(x, 4) for k, x in top}, rule=81, inputs=[])
    e0 = tuple(sum(wt * _emotion_point(t, k)[i] for k, wt in w.items() if _emotion_point(t, k)) for i in range(3))
    # demeanours (rules 84-105)
    dem = []
    for i, r in enumerate(m["rules"]):
        name = r.get("demeanour")
        if not name:
            continue
        try:
            wv = X.evaluate(X.parse(demeanour_expr(r["when"])), DemEnv(inp, ctx))
        except X.ExprError as e:
            ctx.unresolved_rule(NS, i, r, str(e))
            continue
        if isinstance(wv, (int, float)) and wv > 0.05:
            dem.append((name, float(wv), i, r))
    dem.sort(key=lambda x: (-x[1], x[0]))
    dem = dem[:3]
    dt = sum(x[1] for x in dem)
    if dem:
        dl = []
        for name, wv, i, r in dem:
            c = t["demeanour_regions"][name]
            sig = r.get("signature", "")
            dl.append({"name": name, "weight": round(wv / dt, 4), "centre": [c["v"], c["a"], c["d"]],
                       "tempo": _sig(sig, "tempo", 1.0), "amp": _sig(sig, "amp", 1.0),
                       "approach": _sig(sig, "approach", 0.0), "signature": sig, "rule": i})
        s("motion.demeanour.list", dl, rule=dem[0][2], inputs=[])
    else:
        dl = [{"name": "unformed", "weight": 1.0, "centre": list(N0), "tempo": 1.0, "amp": 1.0, "approach": 0.0}]
        s("motion.demeanour.list", dl, rule=84, inputs=[], basis="No demeanour rule passes 0.05: unformed (membership table).")
    d_tempo = sum(d["weight"] * d["tempo"] for d in dl)
    d_amp = sum(d["weight"] * d["amp"] for d in dl)
    d_appr = sum(d["weight"] * d["approach"] for d in dl)
    topc = dl[0]["centre"]
    pull = 0.3 * dl[0]["weight"] if dem else 0.0
    e0 = tuple(e0[i] + pull * (topc[i] - e0[i]) for i in range(3))
    # person expression (rule 79)
    vig = v["vigour"] if v["vigour"] is not None else 0.5
    damping = ctx.param("motion.damping", 0.6)
    k = clamp(0.5 + 0.4 * I + 0.3 * (v["aff"] or 0) + 0.2 * (v["episodic"] or 0) - 0.3 * (v["screen"] or 0), 0.2, 1.5) \
        * (1 + 0.5 * (v["dsm6"] or 0)) * (1 - 0.6 * max(v["dsm9"] or 0, v["st_dis"] or 0))
    tau_up = 0.3 + 2.0 * (1 - I) * (1 - 0.5 * vig)
    tau_down = 1.0 + 5 * (v["gyre"] or 0) + 2 * (1 - damping)
    a_max = 0.7 + 0.3 * ((v["rf_pole"] or 0) + 1) / 2
    overt = clamp(0.3 + 0.4 * ((v["au_pole"] or 0) + 1) / 2 + 0.3 * (v["mod_au"] or 0) - 0.5 * (v["screen"] or 0)
                  - 0.3 * (v["comp_au"] or 0))
    display = "overt" if overt >= 0.6 else ("masked" if overt >= 0.3 else "suppressed")
    dfac = 1.0 if display == "overt" else ((0.5 + 0.5 * overt) if display == "masked" else 0.3)
    gate = 1.0
    leak = clamp(1 - min(1.0, gate) * dfac)
    pin = ins("I", "aff", "episodic", "screen", "dsm6", "dsm9", "st_dis", "gyre", "rf_pole", "au_pole", "mod_au", "comp_au")
    for name, val in (("motion.emo.k", k), ("motion.emo.tau_up", tau_up), ("motion.emo.a_max", a_max),
                      ("motion.emo.gate", gate), ("motion.emo.leak", leak)):
        s(name, round(val, 4), rule=79, inputs=pin)
    s("motion.emo.display", display, rule=79, inputs=pin)
    s("motion.emo.e0", [round(x, 4) for x in e0], rule=79, inputs=[])
    # the emotion input: the open space, or the resting presets
    res = resolve_emotion(t, emotion)
    if res is None:
        p, blend, spread, mode = e0, [{"name": n, "weight": round(x, 4)} for n, x in top[:3]], 0.0, "blend"
        s("motion.emotion.input", None, rule=81, inputs=[])
    else:
        p, blend, spread, mode = res
        s("motion.emotion.input", emotion, rule=77, inputs=[], basis="UI input (open emotion space, motion.md 5.2)")
    ev = [e0[i] + k * gate * (p[i] - e0[i]) for i in range(3)]
    ev = [clamp(ev[0], -1, 1), clamp(ev[1], 0, 1), clamp(ev[2], -1, 1)]
    excess = max(0.0, ev[1] - a_max)
    ev[1] = min(ev[1], a_max)
    if v["turb"] is not None:
        ev[1] = min(a_max, ev[1] + 0.2 * v["turb"])
    if ev[0] > 0 and v["dsm7"] is not None:
        tau_down *= 1 - 0.6 * v["dsm7"]
    s("motion.emo.tau_down", round(tau_down, 4), rule=79, inputs=pin)
    f = features(*ev)
    f["tremor"] = clamp(f["tremor"] + 2 * excess + 0.2 * leak)
    for nm, val in (("v", ev[0]), ("a", ev[1]), ("d", ev[2])):
        s("motion.emo." + nm, round(val, 4), rule=79, inputs=[])
    for nm, val in f.items():
        s("motion.emo." + nm, round(val, 4), rule=78, inputs=[])
    s("motion.emo.spread", round(spread, 4), rule=77, inputs=[])
    s("motion.emo.mode", mode, rule=77, inputs=[])
    nearest = sorted(t["emotions"].items(), key=lambda kv: sum((kv[1][c] - ev[i]) ** 2 for i, c in enumerate("vad")))[0][0]
    s("motion.emo.nearest", nearest, rule=77, inputs=[])
    # combine (rule 80)
    era_t, era_a = era.get("tempo", 1.0), era.get("amp", 1.0)
    tempo_mult = f["tempo"] * d_tempo * era_t
    amp_mult = f["amp"] * d_amp * era_a
    approach = clamp(0.6 * f["approach"] + 0.4 * d_appr, -1, 1)
    s("motion.tempo_mult", round(tempo_mult, 4), rule=80, inputs=["jyotish.mahadasha"] if md else [])
    s("motion.amp_mult", round(amp_mult, 4), rule=80, inputs=["jyotish.mahadasha"] if md else [])
    s("motion.approach", round(approach, 4), rule=80, inputs=[])
    s("motion.heading", round(f["heading"] - 0.5 * gravity, 4), rule=80, inputs=["motion.gravity"])
    glob = v["glob"] if v["glob"] is not None else 0.5
    s("motion.pulse_bpm", round(clamp((44 + 52 * glob) * tempo_mult, 36, 140), 2), rule=68, inputs=ins("glob"))
    s("motion.accent", round(0.25 + 0.75 * vig, 4), rule=68, inputs=ins("vigour"))
    s("motion.breath_amp", round(0.015 * (0.5 + 0.5 * settle), 4), rule=61, inputs=["motion.settle"])
    s("motion.breath_period_s", round(4 * 60 / ctx.param("motion.pulse_bpm"), 4), rule=61, inputs=["motion.pulse_bpm"])
    s("motion.sheen_stability", round(0.3 + 0.7 * settle, 4), rule=61, inputs=["motion.settle"])
    s("motion.vessel_closure", round(settle, 4), rule=61, inputs=["motion.settle"])
    dwell = max(0.8, 6 * (1 - 0.8 * (v["dsm6"] or 0)) * (1 + 4 * settle) * era.get("lord_dwell", 1.0) / tempo_mult)
    s("motion.dwell_s", round(dwell, 4), rule=53, inputs=ins("dsm6") + ["motion.settle"])
    trs = (3.8 - 2.4 * vig) * (t["transitions"].get(ctx.param("motion.style") or "", {}).get("duration_mult") or 1.0) \
        * (1 + 0.5 * settle) / tempo_mult
    s("motion.transition_s", round(trs, 4), rule=53, inputs=ins("vigour"))
    s("motion.focus_gamma", round(1 + 3 * settle + 2 * (v["ci"] or 0), 4), rule=53, inputs=ins("ci"))
    s("motion.tremor_amp", round((0.002 + 0.03 * max(levels[top[0][0]], f["tremor"])) * (1 - 0.8 * settle), 4), rule=59, inputs=[])
    # ghosts at rest (rule 66; tables.hidden)
    ghosts = []
    edrive = clamp(0.35 * stress + 0.25 * regress + 0.20 * timeline_emerge)
    hid = {"pas.<d>.suppressed": [(d, v["rep_" + d]) for d in ("ei", "rf", "au")
                                   if v["rep_" + d] is not None and 0.30 <= v["rep_" + d] < 0.62],
           "pas.<d>.repressed": [(d, v["rep_" + d]) for d in ("ei", "rf", "au")
                                  if v["rep_" + d] is not None and v["rep_" + d] >= 0.62]}
    singles = {"anima_animus.type.inferior": None if v["inf_dev"] is None else 1 - v["inf_dev"],
               "anima_animus.figure.operative": None if v["stage_mean"] is None else 1 - v["stage_mean"],
               "anima_animus.figure.divergent": None if v["div"] is None else 0.8 * v["div"],
               "shadow": None if v["face_neg"] is None and v["gap"] is None else max(v["face_neg"] or 0, v["gap"] or 0),
               "anima_animus.polarity.gap": v["gap"],
               "dissociation": None if v["dsm9"] is None and v["st_dis"] is None else max(v["dsm9"] or 0, v["st_dis"] or 0),
               "unexpressed": leak}
    for src, row in t["hidden"].items():
        cases = hid.get(src)
        if cases is None:
            h = singles.get(src)
            cases = [(None, h)] if h is not None else []
        for d, h in cases:
            ghosts.append({"source": src.replace("<d>", d) if d else src, "h": round(h, 4), "theta": row["theta"],
                           "depth": row["depth"], "place": row["place"],
                           "visibility": round(clamp(h * smoothstep(row["theta"], row["theta"] + 0.3, edrive)), 4)})
    s("motion.ghosts", ghosts, rule=66, inputs=["motion.stress", "motion.regress"])
    s("motion.emergence_drive", round(edrive, 4), rule=66, inputs=["motion.stress"])
    s("motion.emergence", round(max([g_["visibility"] for g_ in ghosts] + [0.0]), 4), rule=66, inputs=[])
    # summaries other layers read (rule 76)
    s("motion.emotion.valence", round(ev[0], 4), rule=76, inputs=[])
    s("motion.emotion.arousal", round(ev[1], 4), rule=76, inputs=[])
    s("motion.emotion.dominance", round(ev[2], 4), rule=76, inputs=[])
    s("motion.emotion.blend", blend, rule=76, inputs=[])
    s("motion.demeanour.force", round(clamp(0.4 * A + 0.3 * max(0, approach) + 0.3 * (amp_mult - 0.5) / 1.5), 4), rule=76, inputs=["motion.anger"])
    s("motion.demeanour.urgency", round(clamp(0.6 * (tempo_mult - 0.5) / 1.5 + 0.4 * (v["comp_ei"] or 0)), 4), rule=76, inputs=ins("comp_ei"))
    s("motion.demeanour.regularity", round(clamp(0.5 * (1 - (b or 0)) + 0.3 * (v["ci"] or 0) + 0.2 * (1 - (v["vert"] or 0))), 4), rule=76, inputs=ins("b", "ci", "vert"))
    s("motion.demeanour.recovery", round(clamp(0.6 * (damping - 0.3) / 0.6 + 0.4 * (1 - (tau_down - 1) / 7.2)), 4), rule=76, inputs=["motion.damping"])
    # the open emotion space the renderer and UI may move through (motion.md 5.2)
    space = {n: [e["v"], e["a"], e["d"]] for n, e in t["emotions"].items()}
    for n in t["mixed_states"]:
        space[n] = [round(x, 4) for x in _emotion_point(t, n)]
    s("motion.emotion.space", space, rule=77, inputs=[])
    s("motion.definition", 0.0, rule=82, inputs=[])
    s("motion.phase", "materialise", rule=82, inputs=[])
    s("motion.current_form", ctx.param("form.primary"), rule=82, inputs=["form.primary"])


class _Vars:
    def __init__(self, d):
        self.d = d

    def lookup(self, parts):
        return self.d.get(".".join(parts), 0.0)

    def call(self, name, args, asts):
        return X.BUILTINS[name](*[a if a is not None else 0.0 for a in args])
