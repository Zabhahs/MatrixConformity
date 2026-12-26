"""form.*: the forms the soul attempts (docs/visualizer/forms.md section 4, maps/forms.json).

Rules 0-198 are bindings in the lexicon grammar (section 6.4 of clarity-and-scene.md); they are
evaluated over the gather with the same binder the symbol step uses. Rules 199-223 are the
direct rules, implemented below. Scoring, merging, convergence and slots follow tables.ranking.
"""
import re

from . import engine as E
from .binder import Binder
from .expr import clamp
from .norm import normalise

NS = "form"
POLE_PREFIX = {"ei": ("E", "I"), "rf": ("R", "F"), "au": ("A", "U")}
COMP = {"u+": 0.0, "u": 0.2, "c": 0.6, "c+": 1.0}
CONVERGE = ("echoes", "part_of", "contains", "instance_of")
TRACK_REALM = ("dante_descent", "dante_ascent", "dante_heavens", "chymical_wedding", "royal_union")


def gather_view(g):
    """The gather as the binder reads a view: namespaces, their values and scale fields."""
    blocks = {}
    for k in g.keys:
        ns = k.split(".", 1)[0]
        blocks.setdefault(ns, {"values": {}, "observation": g.measure.get(ns) or {}, "history": []})
        blocks[ns]["values"][k] = g.get(k)
    for ns, rows in (getattr(g, "history", None) or {}).items():
        if ns in blocks:
            blocks[ns]["history"] = [{"values": r} for r in rows]
    return {"blocks": blocks}


def lexicon_index(lexicon):
    return {e["id"]: e for e in lexicon}


class Forms:
    def __init__(self, ctx):
        self.ctx = ctx
        self.m = ctx.maps[NS]
        self.t = self.m["tables"]
        self.forms = self.t["forms"]
        ct = ctx.maps["clarity"]["tables"]
        self.binder = Binder(gather_view(ctx.g), ct["key_ranges"], ct["bands"])
        self.lex = lexicon_index(ctx.lexicon)
        self.rank = self.t["ranking"]
        self.transient = set(self.rank["timescale"]["transient_keys"])

    # ---- strengths ---------------------------------------------------------------------------
    def strength(self, dim, cond, key):
        c = (cond or "").strip()
        fig, k = Binder.stage_of(dim)
        if c in ("any", "the graha's position", "") and not fig:
            return 0.5 if c else self._hl(key or dim, "high")
        if fig and c in ("", "high"):
            s = self.binder.spread(fig)
            return s[k - 1] if s else 0.0
        m = re.search(r"\b(high|low)$", c)
        if m:
            return self._hl(key or dim, m.group(1))
        return 1.0

    def _hl(self, key, which):
        b = self.binder
        n = normalise(key, b.get(key), b.measure(key.split(".")[0]), b.kr)
        if n is None:
            return 0.5
        cut = b.bands["high"] if which == "high" else b.bands["low"]
        if which == "high":
            return clamp(0.5 + 0.5 * (n - cut) / max(1e-9, 1 - cut), 0.5, 1.0)
        return clamp(0.5 + 0.5 * (cut - n) / max(1e-9, cut), 0.5, 1.0)

    # ---- candidates --------------------------------------------------------------------------
    def candidates(self):
        hits = {}
        for i, r in enumerate(self.m["rules"][:199]):
            when = r.get("when") or ""
            add = (r.get("set") or {}).get("form.candidates", "")
            sid = add.lstrip("+").strip()
            if " = " not in when or sid not in self.forms:
                continue
            dim, cond = when.split(" = ", 1)
            if dim.split(".", 1)[0] not in self.binder.view["blocks"]:
                continue
            hit, key = self.binder.evaluate(dim.strip(), cond.strip())
            if hit is None:
                self.ctx.unresolved.append({"where": "form rule %d" % i, "expression": when,
                                            "reason": "binding condition outside the grammar"})
                continue
            if not hit:
                continue
            key = key or dim.replace(".*", "")
            st = self.strength(dim.strip(), cond.strip(), key)
            sw = self.rank["status_weight"].get(r.get("status"), 0.7)
            hits.setdefault(sid, {}).setdefault((dim.strip(), cond.strip()), (key, st, sw, i))
        # rule 199: symbol.active, the bindings the symbol step already made
        for a in self.ctx.gv("symbol.active") or []:
            sid = a["id"]
            if sid not in self.forms:
                continue
            via = a.get("via") or {}
            dim, cond = via.get("dimension", ""), via.get("condition")
            if (dim, (cond or "").strip()) in hits.get(sid, {}):
                continue
            key = via.get("key") or dim.replace(".*", "")
            st = self.strength(dim, cond, key)
            sw = self.rank["status_weight"].get(a.get("status"), 0.7)
            hits.setdefault(sid, {})[(dim, (cond or "").strip())] = (key, st, sw, 199)
        out = {}
        for sid, bs in hits.items():
            full, base = 1.0, 1.0
            keys = set()
            rules = []
            sourced = False
            for (dim, cond), (key, st, sw, i) in bs.items():
                full *= 1 - sw * st
                f = self.rank["timescale"]["base_slot_factor"] if key.split(".")[0] == "jyotish" and \
                    any(key.startswith(tk) for tk in self.transient) else 1.0
                base *= 1 - sw * st * f
                keys.add(key)
                rules.append(i)
                sourced = sourced or sw == 1.0
            out[sid] = {"id": sid, "score": 1 - full, "base_score": 1 - base, "keys": keys, "rules": sorted(rules),
                        "n": len(bs), "sourced": sourced, "role": self.forms[sid]["role"],
                        "kind": (self.lex.get(sid) or {}).get("kind")}
        return out

    def relations(self, sid, types):
        return [r["target"] for r in (self.lex.get(sid) or {}).get("relations") or [] if r.get("type") in types]

    def merge_and_converge(self, c):
        prio = {"figure": 0, "substance": 1, "body": 2}
        for sid in sorted(c):
            if sid not in c:
                continue
            for o in self.relations(sid, ("equivalent_to",)):
                if o not in c or o == sid:
                    continue
                a, b = c[sid], c[o]
                keep, drop = sorted([a, b], key=lambda x: (-x["score"], prio.get(x["kind"], 3), x["id"]))
                if drop["keys"] - keep["keys"]:
                    keep["score"] += 0.25 * drop["score"]
                    keep["base_score"] += 0.25 * drop["base_score"]
                keep["keys"] |= drop["keys"]
                keep.setdefault("merged", []).append(drop["id"])
                del c[drop["id"]]
                if drop["id"] == sid:
                    break
        pre = {k: (v["score"], v["base_score"]) for k, v in c.items()}
        for sid, v in c.items():
            nb = set(self.relations(sid, CONVERGE))
            nb |= {o for o in c if sid in self.relations(o, CONVERGE)}
            for o in sorted(nb):
                if o in c and o != sid and (c[o]["keys"] - v["keys"]):
                    v["score"] += 0.25 * pre[o][0]
                    v["base_score"] += 0.25 * pre[o][1]
                    v.setdefault("converged", []).append(o)
        return c

    # ---- tracks ------------------------------------------------------------------------------
    def track(self, c):
        tracks = {k: v for k, v in self.t["tracks"].items() if isinstance(v, list)}
        ranked = []
        for name, st in tracks.items():
            act = [x for x in st if x in c]
            if act:
                ranked.append((sum(c[x]["score"] for x in act) * (1 + 0.1 * len(act)), name, act))
        ranked.sort(key=lambda x: (-x[0], x[1]))
        chosen, pos, rule, inputs = None, None, None, []
        aa_fig = self.ctx.gv("anima_animus.figure.operative")
        if aa_fig:
            sp = self.spread(aa_fig)
            if sp:
                mean = sum((k + 1) * p for k, p in enumerate(sp))
                chosen, pos, rule = "individuation", 0.25 + 0.75 * (mean - 1) / 3, 219
                inputs = ["anima_animus.figure.operative", "anima_animus.%s.stage.1" % (aa_fig if aa_fig != "both" else "anima")]
        ph = self.ctx.gv("jyotish.sade_sati_phase")
        sp_pos = {"rising (12th)": 0.14, "peak (1st)": 0.16, "setting (2nd)": 0.57}
        if ph in sp_pos:
            chosen, pos, rule, inputs = "opus_colours", sp_pos[ph], 220, ["jyotish.sade_sati_phase"]
        if chosen is None and ranked:
            score, chosen, act = ranked[0]
            st = tracks[chosen]
            w = sum(c[x]["score"] for x in act)
            pos = sum(c[x]["score"] * st.index(x) for x in act) / w / max(1, len(st) - 1)
            rule = 221
            inputs = sorted({k for x in act for k in c[x]["keys"]})
        secondary = [r[1] for r in ranked if r[1] != chosen][:2]
        return chosen, pos, rule, inputs, secondary, ranked

    def spread(self, fig):
        if fig == "both":
            a, b = self.binder.spread("anima"), self.binder.spread("animus")
            return [(x + y) / 2 for x, y in zip(a, b)] if a and b else (a or b)
        return self.binder.spread(fig)


def _symmetry(text):
    t = (text or "").strip()
    m = re.match(r"^([CDSTOI][A-Za-z0-9-]*)", t)
    g = m.group(1) if m else "C1"
    n = re.search(r"(\d+)", g)
    order = int(n.group(1)) if n else {"T": 12, "Td": 24, "O": 24, "Oh": 48, "I": 60, "Ih": 120}.get(g, 1)
    if g.startswith("C-inf") or "infinity" in t:
        g, order = "Cinf", 0
    return {"group": g, "order": order}


def run(ctx):
    F = Forms(ctx)
    t = F.t
    E.apply_defaults(ctx, NS)
    s = ctx.set
    c = F.merge_and_converge(F.candidates())
    track, tpos, trule, tin, secondary_tracks, ranked = F.track(c)
    if track:
        for sid in t["tracks"][track]:
            if sid in c:
                c[sid]["score"] += 0.1
                c[sid]["base_score"] += 0.1
    order = sorted(c.values(), key=lambda x: (-x["score"], not x["sourced"], -x["n"], x["id"]))
    s("form.candidates", [{"id": x["id"], "score": round(x["score"], 4), "role": x["role"], "kind": x["kind"],
                           "status": "sourced" if x["sourced"] else "proposed", "key": sorted(x["keys"])[0],
                           "keys": sorted(x["keys"]), "rules": x["rules"]} for x in order],
      rule=199, inputs=sorted({k for x in order for k in x["keys"]}))
    bases = sorted([x for x in c.values() if x["role"] == "base"],
                   key=lambda x: (-x["base_score"], not x["sourced"], -x["n"], x["id"]))
    primary = bases[0]["id"] if bases else "prima_materia"
    prule, pin = 199, sorted(bases[0]["keys"]) if bases else []
    op = ctx.gv("anima_animus.figure.operative")
    if op in ("anima", "animus", "both"):
        primary = {"anima": "anima_figure", "animus": "animus_figure", "both": "syzygy"}[op]
        prule, pin = 217, ["anima_animus.figure.operative"]
    pscore = c[primary]["base_score"] if primary in c else 1.0
    if primary not in c:
        pscore = max([b["base_score"] for b in bases] + [0.5])
    sec = [b for b in bases if b["id"] != primary][:3]
    opp = [o for o in F.relations(primary, ("opposes",)) if o in c and c[o]["role"] == "base"]
    for o in opp:
        if o not in [x["id"] for x in sec]:
            sec = sec[:2] + [c[o]]
    if ctx.gv("anima_animus.figure.divergent") is True:
        for fid in ("anima_figure", "animus_figure"):
            if fid != primary and fid not in [x["id"] for x in sec]:
                sec = sec[:2] + [{"id": fid, "base_score": pscore * 0.95}]
    tot = pscore + sum(x["base_score"] for x in sec)
    att = [{"id": primary, "weight": pscore / tot if tot else 1.0, "role": "base"}] + \
          [{"id": x["id"], "weight": x["base_score"] / tot, "role": "base"} for x in sec]
    if att[0]["weight"] < 0.4:
        rest = sum(a["weight"] for a in att[1:])
        att[0]["weight"] = 0.4
        for a in att[1:]:
            a["weight"] = 0.6 * a["weight"] / rest if rest else 0
    for a in att:
        a["weight"] = round(a["weight"], 4)
    s("form.primary", primary, rule=prule, inputs=pin)
    s("form.attempts", att, rule=218 if ctx.gv("anima_animus.figure.divergent") is True else 199,
      inputs=sorted({k for x in sec if "keys" in x for k in x["keys"]}) + pin)
    pf = F.forms.get(primary) or {}
    s("form.base.primitive", pf.get("primitive", "blob"), rule=prule, inputs=pin)
    if pf.get("solid") or pf.get("element_solid"):
        s("form.base.solid", pf.get("solid") or pf.get("element_solid"), rule=prule, inputs=pin)
    # deformations, in opus_operations order
    ops = t["tracks"]["opus_operations"]
    defs = sorted([x for x in c.values() if x["role"] == "deformation"], key=lambda x: (-x["score"], x["id"]))[:3]
    defs.sort(key=lambda x: (ops.index(x["id"]) if x["id"] in ops else 99, -x["score"]))
    s("form.deformations", [{"id": x["id"], "amount": round(min(1.0, x["score"]), 4),
                             "operator": F.forms[x["id"]].get("operator")} for x in defs],
      rule=199, inputs=sorted({k for x in defs for k in x["keys"]}))
    # track and surface
    if track:
        st = t["tracks"][track]
        idx = int(round(tpos * (len(st) - 1)))
        s("form.track", {"id": track, "position": round(tpos, 4), "station": st[idx], "stations": st,
                         "loop": (t["track_meta"].get(track) or {}).get("loop", False),
                         "secondary": secondary_tracks}, rule=trule, inputs=tin)
    stages = sorted([x for x in c.values() if x["role"] == "surface"], key=lambda x: (-x["score"], x["id"]))
    surf = None
    if track:
        station = ctx.param("form.track.station")
        tscore = ranked and max([r[0] for r in ranked if r[1] == track] or [0])
        if station in F.forms and F.forms[station]["role"] == "surface" and (
                not stages or trule in (219, 220) or tscore > stages[0]["score"]):
            surf = (station, trule, tin)
    if surf is None and stages:
        surf = (stages[0]["id"], 199, sorted(stages[0]["keys"]))
    if surf:
        sid = surf[0]
        bands = [x["id"] for x in stages if x["id"] != sid and (x.get("kind") == "colour")][:3]
        s("form.surface", {"id": sid, "treatment": F.forms[sid].get("surface") or "matte", "bands": bands},
          rule=surf[1], inputs=surf[2])
    # vessel
    vs = sorted([x for x in c.values() if x["role"] == "vessel"], key=lambda x: (-x["score"], x["id"]))
    vessel = None
    if vs:
        vessel = {"id": vs[0]["id"], "nested": None}
        if vs[0]["id"] == "athanor" and "vas_hermeticum" in c:
            vessel = {"id": "vas_hermeticum", "nested": "athanor"}
    elif any(x.get("kind") == "operation" for x in c.values()):
        vessel = {"id": "vas_hermeticum", "nested": None}
    sr = ctx.gv("raadsr.social_relatedness")
    if vessel is not None or sr is not None:
        vessel = vessel or {"id": None, "nested": None}
        if sr is not None:
            vessel["closure"] = round(clamp(sr / float(ctx.maps["clarity"]["tables"]["key_ranges"]["raadsr.social_relatedness"][1]), 0, 1), 4)
        if vessel["id"]:
            vessel["profile"] = F.forms[vessel["id"]].get("profile")
            vessel["opacity"] = F.forms[vessel["id"]].get("opacity", 0.15)
        s("form.vessel", vessel, rule=210 if sr is not None else 199,
          inputs=(["raadsr.social_relatedness"] if sr is not None else []) + (sorted(vs[0]["keys"]) if vs else []))
    # setting
    if track in TRACK_REALM:
        s("form.setting", {"id": track, "kind": "realm"}, rule=trule, inputs=tin)
    else:
        sets = sorted([x for x in c.values() if x["role"] == "setting"], key=lambda x: (-x["score"], x["id"]))
        if sets:
            s("form.setting", {"id": sets[0]["id"], "kind": "place"}, rule=199, inputs=sorted(sets[0]["keys"]))
    # symmetry
    nums = sorted([x for x in c.values() if x.get("kind") == "number"], key=lambda x: (-x["score"], x["id"]))
    if nums:
        f = F.forms[nums[0]["id"]]
        sym = _symmetry(f.get("symmetry"))
        if f.get("order"):
            sym["order"] = f["order"]
        s("form.symmetry", sym, rule=199, inputs=sorted(nums[0]["keys"]))
    else:
        s("form.symmetry", _symmetry(pf.get("symmetry")), rule=prule, inputs=pin)
    # attributes and companions
    attrs, comps = [], []
    for x in order:
        if x.get("kind") != "figure" or x["score"] < 0.3 * pscore:
            continue
        f = F.forms.get(x["id"]) or {}
        if x["id"] != primary:
            for a in f.get("attributes") or []:
                attrs.append({"name": a, "from": x["id"], "strength": round(min(1.0, x["score"] / pscore), 4)})
            if re.search(r"\bahead\b", f.get("construction", "")) and len(comps) < 3:
                comps.append({"id": x["id"], "strength": round(min(1.0, x["score"] / pscore), 4)})
    for a in pf.get("attributes") or []:
        attrs.append({"name": a, "from": primary, "strength": 1.0})
    shadow = 0.0
    gap = ctx.gv("anima_animus.polarity.gap")
    if gap is not None:
        meas = ctx.measure("anima_animus")
        r = meas.get("polarity_range") or [1, 7]
        g = clamp(abs(gap) / float(r[1] - r[0]), 0, 1)
        shadow = g
        s("form.union", round(1 - g, 4), rule=213, inputs=["anima_animus.polarity.gap"])
    for fig in ("anima", "animus"):
        if ctx.gv("anima_animus.%s.face" % fig) == "negative":
            attrs.append({"name": "thorns", "from": fig + "_figure", "strength": 1.0})
            shadow = min(1.0, shadow + 0.2)
    s("form.attributes", attrs, rule=216 if any(a["name"] == "thorns" for a in attrs) else 199,
      inputs=sorted({k for x in order if x.get("kind") == "figure" for k in x["keys"]}))
    s("form.companions", comps, rule=199, inputs=[])
    s("form.shadow", round(shadow, 4), rule=213, inputs=["anima_animus.polarity.gap", "anima_animus.anima.face",
                                                        "anima_animus.animus.face"])
    # glyphs
    ladder = ["saturn", "jupiter", "mars", "sol", "venus", "mercury", "luna"]
    gl = []
    for x in order:
        if x["id"] == primary or x.get("kind") not in ("metal", "planet", "element", "principle", "substance", "body"):
            continue
        g = (F.forms.get(x["id"]) or {}).get("glyph")
        if g and g not in [y["glyph"] for y in gl]:
            gl.append({"glyph": g, "from": x["id"], "placement": "inscribed",
                       "orbit": x.get("kind") == "planet" or F.forms[x["id"]].get("role") == "base" and x.get("kind") == "body"})
    gl.sort(key=lambda y: ladder.index(y["glyph"]) if y["glyph"] in ladder else 99)
    s("form.glyphs", gl[:7], rule=222, inputs=[])
    # direct PAS rules 200-207
    for dim, key, rule, table in (("ei", "form.extroversion", 200, {"E+": 1.0, "E": 0.5, "I": -0.5, "I+": -1.0}),
                                  ("rf", "form.facet", 201, {"R+": 1.0, "R": 0.75, "F": 0.25, "F+": 0.0}),
                                  ("au", "form.conformity", 202, {"A+": 1.0, "A": 0.75, "U": 0.25, "U+": 0.0})):
        v = ctx.gv("pas.%s.primitive" % dim)
        if v in table:
            s(key, table[v], rule=rule, inputs=["pas.%s.primitive" % dim])
    prims = {d: ctx.gv("pas.%s.primitive" % d) for d in ("ei", "rf", "au")}
    layers = dict(ctx.param("form.layers") or {})
    if any(prims.values()):
        layers["core"] = "prima_materia"
        layers["poles"] = {d: v for d, v in prims.items() if v}
        comp = [COMP.get(ctx.gv("pas.%s.compensation" % d)) for d in prims]
        comp = [x for x in comp if x is not None]
        mod = [COMP.get(ctx.gv("pas.%s.modification" % d)) for d in prims]
        mod = [x for x in mod if x is not None]
        if comp:
            layers["shell"] = round(sum(comp) / len(comp), 4)
            layers["shell_poles"] = {d: _opposite_pole(d, prims[d]) for d in prims
                                     if prims[d] and ctx.gv("pas.%s.compensation" % d) in ("c", "c+")}
        if mod:
            layers["veneer"] = round(sum(mod) / len(mod), 4)
        layers["sealed"] = any((prims[d] or "").endswith("+") and ctx.gv("pas.%s.compensation" % d) == "c+"
                               for d in prims)
    ds = ctx.gv("pas.digit_symbol")
    perm = {"l+": 0.0, "l": 0.25, "m": 0.5, "h": 0.75, "h+": 1.0}
    if ds in perm:
        layers["permeability"] = perm[ds]
    s("form.layers", layers, rule=204, inputs=["pas.%s.%s" % (d, f) for d in ("ei", "rf", "au")
                                               for f in ("primitive", "compensation", "modification")] + ["pas.digit_symbol"])
    detail = ctx.param("clarity.form_resolution", 0.5)
    s("form.detail", round(detail, 4), rule=223, inputs=["clarity.form_resolution"])
    # Ranges and the cut point come from the clarity tables, which read them from raadsr/key.py
    # (resolve.scorer_tables): no second copy here. A score at or above the cut has crossed it (key.CUT).
    ct = ctx.maps["clarity"]["tables"]
    sm = ctx.gv("raadsr.sensory_motor")
    if sm is not None:
        lo, hi = ct["key_ranges"]["raadsr.sensory_motor"]
        s("form.grain", round(clamp((sm - lo) / float(hi - lo), 0, 1), 4), rule=208, inputs=["raadsr.sensory_motor"])
        s("form.grain_frequency", 2 if sm >= ct["cut_points"]["raadsr.sensory_motor"] else 1, rule=208,
          inputs=["raadsr.sensory_motor"])
    ci = ctx.gv("raadsr.circumscribed_interests")
    if ci is not None:
        lod = ctx.param("clarity.geometry_lod", 5)
        lo, hi = ct["key_ranges"]["raadsr.circumscribed_interests"]
        s("form.depth", int(min(2 + round(3 * (ci - lo) / float(hi - lo)), lod)), rule=209,
          inputs=["raadsr.circumscribed_interests"])
    bc = ctx.gv("borderline.coordinate")
    if bc is not None:
        s("form.cohesion", round(1 - 0.7 * clamp(bc, 0, 1), 4), rule=211, inputs=["borderline.coordinate"])
    ps = ctx.gv("anima_animus.polarity.self")
    if ps is not None:
        n = normalise("anima_animus.polarity.self", ps, ctx.measure("anima_animus"),
                      ctx.maps["clarity"]["tables"]["key_ranges"])
        if n is not None:
            s("form.polarity", round(1 - 2 * n, 4), rule=212, inputs=["anima_animus.polarity.self"])
    fs = {}
    for fig in ("anima", "animus"):
        sp = F.binder.spread(fig)
        if sp:
            fs[fig] = [round(x, 4) for x in sp]
    if fs:
        cur = dict(ctx.param("form.figure_stage") or {})
        cur.update(fs)
        s("form.figure_stage", cur, rule=214, inputs=["anima_animus.anima.stage.1", "anima_animus.animus.stage.1"])
    # the solid of each attempt, for the renderer
    s("form.library", {a["id"]: _lib(F.forms.get(a["id"]) or {}) for a in att}, rule=199, inputs=[])


def _opposite_pole(d, v):
    a, b = POLE_PREFIX[d]
    return (b if v.startswith(a) else a) + ("+" if v.endswith("+") else "")


def _lib(f):
    return {k: f[k] for k in ("role", "primitive", "symmetry", "solid", "element_solid", "glyph", "attributes",
                              "surface", "order", "profile") if k in f}
