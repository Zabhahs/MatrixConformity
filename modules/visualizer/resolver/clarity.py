"""clarity.*: the main phase (Da'at) and the compose phase (clarity-and-scene.md sections 3, 6).

The clarity map's rules are all in the expression grammar, so both phases run through the generic
engine; this module supplies the section 6.3 builtins (coverage() ... push_targets()).
"""
import re

from . import engine as E
from .expr import smoothstep

FORMS_GLYPH_PLANET = {"saturn": "saturn", "lead": "saturn", "jupiter": "jupiter", "tin": "jupiter",
                      "mars": "mars", "iron": "mars", "sol": "sol", "gold": "sol", "venus": "venus",
                      "copper": "venus", "mercury": "mercury", "quicksilver": "mercury", "luna": "luna",
                      "silver": "luna"}


def main_functions(daat):
    return {
        "coverage": daat.coverage, "retakes": daat.retakes, "consistency": daat.consistency,
        "confidence": daat.confidence, "fidelity": daat.fidelity,
        "birth_time_uncertainty": daat.birth_time_uncertainty,
        "symbol_clarity": daat.symbol_clarity, "daat": daat.daat,
        "chart_fidelity": daat.chart_fidelity, "chart_lead": daat.chart_lead,
        "zone_matrix": lambda: {r: {z: round(w, 6) for z, w in row.items()} for r, row in daat.zone_matrix().items()},
        "zone_fidelity": daat.zone_fidelity,
    }


def run_main(ctx, daat):
    ctx.functions.update(main_functions(daat))
    E.apply_defaults(ctx, "clarity")
    E.run_rules(ctx, "clarity", "main")
    # clarity.symbol keeps only the schema's fields; delta stays null without a previous scene
    c = ctx.scene["clarity"]
    if c.get("delta") is None:
        c["delta"] = None
    return c


def flatten(prefix, obj, out):
    if isinstance(obj, dict) and obj:
        for k, v in obj.items():
            flatten(prefix + "." + str(k), v, out)
    else:
        out[prefix] = obj
    return out


def daat_keys(clarity):
    """The main phase's clarity.* keys as the relay forwards them (leaves; lists kept whole)."""
    return flatten("clarity", clarity, {})


# ---- compose phase -----------------------------------------------------------------------------
class BodyPlan:
    def __init__(self, ctx):
        self.ctx = ctx
        self.t = ctx.maps["clarity"]["tables"]
        self.body = self.t["body"]
        self.forms = ctx.maps["form"]["tables"]["forms"]
        c = ctx.scene["clarity"]
        self.zone = c.get("zone") or {}
        self.symbols = c.get("symbol") or {}

    def zone_part(self, zones):
        return sum(s * (self.zone.get(z) or 0.0) for z, s in zones.items())

    def evidence(self, sid):
        s = self.symbols.get(sid)
        if s:
            return s["evidence"], s["stored"]
        # a form called up by the forms map's own bindings: its key's module fidelity x status factor
        for c in self.ctx.param("form.candidates") or []:
            if c.get("id") == sid:
                m = (c.get("key") or "").split(".")[0]
                f = self.ctx.param("clarity.%s" % m)
                if isinstance(f, (int, float)):
                    return f * self.t["binding_status_factor"].get(c.get("status"), 0.85), \
                        self.body["part_definition"]["core_stored"]
        return 0.0, self.body["part_definition"]["core_stored"]

    def detect(self, fid):
        f = self.forms.get(fid) or {}
        found = []
        attrs = set(f.get("attributes") or [])
        text = f.get("construction") or ""
        for name, p in self.body["parts"].items():
            d = p.get("detect") or {}
            if p["source"] == "core":
                continue
            if "attribute" in d and d["attribute"] in attrs:
                found.append(name)
            elif "glyph_placement" in d and d["glyph_placement"] == "inscribed" and f.get("glyph"):
                found.append(name)
            elif "construction_regex" in d and re.search(d["construction_regex"], text, re.I):
                found.append(name)
            elif d.get("role") and f.get("role") == d["role"]:
                found.append(name)
        if "wings" in found and "wings_built" in found:
            found.remove("wings_built")
        return found

    def zones_of(self, part, fid):
        p = self.body["parts"][part]
        if part == "glyph_inscribed":
            g = (self.forms.get(fid) or {}).get("glyph")
            planet = FORMS_GLYPH_PLANET.get(g)
            if planet and planet in self.body["planet_organs"]:
                return {z: s for z, s in self.body["planet_organs"][planet].items() if z in self.body["zones"]}
        return dict(p["zones"])

    def build(self):
        pd = self.body["part_definition"]
        entries = []
        for name, p in self.body["parts"].items():
            if p["source"] == "core":
                entries.append({"key": name, "part": name, "form": None, "prominence": 1.0,
                                "zones": dict(p["zones"]), "symbol": None})
        attempts = self.ctx.param("form.attempts") or []
        tot = sum(a.get("weight", 0) for a in attempts) or 1.0
        seen = set()
        for a in attempts:
            fid = a["id"]
            for part in self.detect(fid):
                key = "%s@%s" % (part, fid)
                seen.add(key)
                entries.append({"key": key, "part": part, "form": fid, "prominence": min(1.0, a["weight"] / tot),
                                "zones": self.zones_of(part, fid), "symbol": fid})
        for at in self.ctx.param("form.attributes") or []:
            part = at.get("name")
            key = "%s@%s" % (part, at.get("from"))
            if part in self.body["parts"] and key not in seen:
                seen.add(key)
                entries.append({"key": key, "part": part, "form": at.get("from"),
                                "prominence": min(1.0, float(at.get("strength") or 0)),
                                "zones": dict(self.body["parts"][part]["zones"]), "symbol": at.get("from")})
        shell = (self.ctx.param("form.layers") or {}).get("shell") or 0
        if shell > 0:
            entries.append({"key": "pas_shell", "part": "pas_shell", "form": None, "prominence": min(1.0, shell),
                            "zones": dict(self.body["parts"]["pas_shell"]["zones"]), "symbol": None})
        sh = self.ctx.param("form.shadow") or 0
        if sh > 0:
            entries.append({"key": "shadow_double", "part": "shadow_double", "form": None, "prominence": min(1.0, sh),
                            "zones": dict(self.body["parts"]["shadow_double"]["zones"]), "symbol": "shadow"})
        comp = self.ctx.param("form.companions") or []
        for c in comp:
            entries.append({"key": "companion@%s" % c["id"], "part": "companion", "form": c["id"],
                            "prominence": min(1.0, c.get("strength", 0)),
                            "zones": dict(self.body["parts"]["companion"]["zones"]), "symbol": c["id"]})
        out = []
        for e in entries:
            zp = self.zone_part(e["zones"])
            if e["symbol"] is None:
                d, stored = zp, pd["core_stored"]
            else:
                ev, stored = self.evidence(e["symbol"])
                d = (1 - pd["beta"]) * zp + pd["beta"] * ev
            held = min(1.0, d / pd["held_scale"]) ** pd["held_power"]
            out.append({"key": e["key"], "part": e["part"], "form": e["form"], "zones": e["zones"],
                        "prominence": round(e["prominence"], 4), "definition": round(d, 4),
                        "resolve": round(0.15 + 0.85 * smoothstep(0, 0.8, d), 4), "held": round(held, 4),
                        "sharpness": round(d * (0.5 + 0.5 * stored), 4),
                        "push_affinity": self.body["parts"][e["part"]]["push_affinity"],
                        "dir": self.direction(e["zones"])})
        order = sorted(range(len(out)), key=lambda i: (out[i]["held"], out[i]["key"]))
        for rank, i in enumerate(order):
            out[i]["melt_order"] = rank
        return out

    def direction(self, zones):
        defs = self.body["zone_defs"]
        if set(zones) == {"envelope"}:
            return None
        v = [0.0, 0.0, 0.0]
        for z, s in zones.items():
            d = (defs.get(z) or {}).get("dir")
            if d:
                for i in range(3):
                    v[i] += s * d[i]
        n = sum(x * x for x in v) ** 0.5
        return [round(x / n, 4) for x in v] if n > 0 else None


def push_targets(plan):
    w = {p["key"]: p["prominence"] * p["push_affinity"] for p in plan}
    s = sum(w.values())
    return {k: round(v / s, 4) for k, v in w.items() if v > 0} if s > 0 else {}


def run_compose(ctx):
    cache = {}

    def body_plan():
        if "plan" not in cache:
            cache["plan"] = BodyPlan(ctx).build()
        return cache["plan"]

    ctx.functions["body_plan"] = body_plan
    ctx.functions["push_targets"] = lambda: push_targets(body_plan())
    E.run_rules(ctx, "clarity", "compose", readable=("clarity", "sky", "metal", "form", "motion", "familiar"))
