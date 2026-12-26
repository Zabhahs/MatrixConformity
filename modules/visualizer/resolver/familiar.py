"""familiar.*: the creature near the soul (docs/visualizer/familiar.md, maps/familiar.json).

The map's rules are in the expression grammar with the function vocabulary of tables.functions;
this module supplies those functions and runs the rules. Rules whose `when` starts with "frame:"
run per frame in the renderer.
"""
import math
from datetime import date

from . import engine as E
from . import jy
from .norm import normalise

NS = "familiar"
CHART_MODES = ("chart", "babylonian")  # sky modes with a frame (skybox.md 3 and "The Babylonian sky")
KIND_POINT = {"seventh": "seventh", "lagna": "Asc", "moon": "Moon", "chandra_seventh": "Moon",
              "karaka_venus": "Venus", "karaka_jupiter": "Jupiter", "sun_tropical": "sun_tropical"}


def functions(ctx):
    t = ctx.maps[NS]["tables"]
    daat = ctx.daat
    yoni_names = [n for n, _ in sorted(t["yoni"].items(), key=lambda kv: kv[1]["index"])]

    def btu():
        return daat.birth_time_uncertainty() if daat else 0.0

    def spread(fig):
        def one(f):
            s = [ctx.gv("anima_animus.%s.stage.%d" % (f, k)) for k in range(1, 5)]
            if any(x is None for x in s):
                return None
            tot = float(sum(s))
            return [round(x / tot, 6) for x in s] if tot > 0 else None
        if fig == "both":
            a, b = one("anima"), one("animus")
            return [round((x + y) / 2, 6) for x, y in zip(a, b)] if a and b else (a or b)
        return one(fig)

    def describe(kind, lon):
        lon %= 360
        i = int(lon // jy.NK)
        return {"kind": kind, "lon": round(lon, 4), "nakshatra": yoni_names[i],
                "pada": int((lon % jy.NK) // (jy.NK / 4)) + 1, "sign": jy.sign_of(lon), "sign_deg": round(lon % 30, 4)}

    def lon_of(name):
        p, _ = jy.position(ctx, name)
        return p["lon"] if p else None

    def unit(route, figure):
        no_time = btu() >= 720
        if route == "eros":
            planet = "Venus" if figure == "anima" else "Jupiter"
            lon = lon_of(planet)
            if lon is not None:
                return describe("karaka_" + planet.lower(), lon)
        if route == "compensatory":
            if no_time or lon_of("Asc") is None:
                m = lon_of("Moon")
                return describe("chandra_seventh", m + 180) if m is not None else None
            return describe("seventh", lon_of("Asc") + 180)
        if route == "present_body":
            if no_time or lon_of("Asc") is None:
                m = lon_of("Moon")
                return describe("moon", m) if m is not None else None
            return describe("lagna", lon_of("Asc"))
        m = lon_of("Moon")
        return describe("moon", m) if m is not None else None

    def window(u, minutes, size, names):
        if not u:
            return []
        speed = t["point_speed_deg_per_min"].get(KIND_POINT.get(u["kind"], "Moon"), 0.0)
        w = speed * (minutes or 0)
        lo_, hi_ = u["lon"] - w, u["lon"] + w
        if w <= 0:
            i = int((u["lon"] % 360) // size)
            return [{"name": names[i], "weight": 1.0}]
        out = []
        k = math.floor(lo_ / size)
        while k * size < hi_:
            a, b = max(lo_, k * size), min(hi_, (k + 1) * size)
            if b > a:
                out.append({"name": names[int(k) % len(names)], "weight": round((b - a) / (2 * w), 4)})
            k += 1
        return out

    def candidates(u, minutes):
        return window(u, minutes, jy.NK, yoni_names)

    def sign_candidates(u, minutes):
        if u and u.get("kind") == "sun_tropical":
            west = [n for n, _ in sorted(t["western"].items(), key=lambda kv: kv[1]["start_lon_tropical"])]
            return window(u, minutes, 30.0, west)
        return window(u, minutes, 30.0, jy.SIGNS)

    def sun_tropical(d):
        d = jy.to_date(d)
        if d is None:
            return None
        n = (d - date(2000, 1, 1)).days + 0.0
        # local mean noon at the birth place when one is known (subject.birth.lon, proposed key), else 12:00 UT
        plon = ctx.gv("subject.birth.lon")
        if isinstance(plon, (int, float)):
            n -= plon / 360.0
        L = 280.460 + 0.9856474 * n
        g = math.radians(357.528 + 0.9856003 * n)
        return round((L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360, 4)

    def tropical_sign(lon):
        if lon is None:
            return None
        for n, w in t["western"].items():
            if w["start_lon_tropical"] <= lon % 360 < w["start_lon_tropical"] + 30:
                return n
        return None

    def babylonian_unit(moon=None, sun=None, moon_uncertain=None, first_when_uncertain=False):
        """The Babylonian Moon when its sign is certain, else the Sun (rules 6 and 9). The arguments are
        babylonian.positions.Moon, .Sun and babylonian.moon_sign_uncertain as the rule reads them. With
        first_when_uncertain (rule 9, Babylonian council), a unit whose own sign is uncertain over the window
        takes the first sign of its range. The sign is the gathered reading (babylonian.moon_sign or sun_sign,
        worked out at Hod from the position); only a position the gather gives no sign for has it read from its
        longitude here."""
        for body, kind, p in (("Moon", "babylonian_moon", moon), ("Sun", "babylonian_sun", sun)):
            if body == "Moon" and (moon_uncertain or (isinstance(p, dict) and p.get("sign_uncertain"))):
                continue
            if not (isinstance(p, dict) and p.get("lon") is not None):
                continue
            lon = p["lon"] % 360
            sign = ctx.gv("babylonian.%s_sign" % body.lower())
            if sign is None:
                sign = jy.sign_of(lon, jy.BABYLONIAN)
            u = {"kind": kind, "lon": round(lon, 4), "sign": sign, "sign_deg": round(lon % 30, 4)}
            rng = p.get("lon_range")  # the position key holds the range and the signs over the window
            if isinstance(rng, list) and len(rng) == 2:
                u["lon_range"] = [rng[0], rng[1]]
            signs = p.get("signs")
            if first_when_uncertain and p.get("sign_uncertain") and isinstance(signs, list) and signs and signs[0] in jy.BAB_SIGNS:
                u["sign"] = signs[0]
            return u
        return None

    def babylonian_candidates(u):
        if not u:
            return []
        rng = u.get("lon_range")
        if not rng:
            return [{"name": u["sign"], "weight": 1.0}]
        lo_ = rng[0]
        hi_ = lo_ + (rng[1] - rng[0]) % 360
        if hi_ <= lo_:
            return [{"name": u["sign"], "weight": 1.0}]
        out = []
        k = math.floor(lo_ / 30.0)
        while k * 30.0 < hi_:
            a, b = max(lo_, k * 30.0), min(hi_, (k + 1) * 30.0)
            if b > a:
                out.append({"name": jy.BAB_SIGNS[int(k) % 12], "weight": round((b - a) / (hi_ - lo_), 4)})
            k += 1
        return out

    def fantastic_of(species, tradition, sex):
        c = t["creatures"].get(species) or {}
        f = (c.get("fantastic_form") or {}).get(tradition)
        if isinstance(f, dict):
            return f.get(sex) or f.get("female" if sex != "male" else "male")
        return f

    def creature_for(figure, route):
        u = unit(route, figure)
        if not u:
            return None
        y = t["yoni"][u["nakshatra"]]
        sex = {"anima": "female", "animus": "male"}.get(figure, "both")
        return {"species": y["species"], "fantastic_form": fantastic_of(y["species"], "jyotish", sex), "sex": sex,
                "figure": figure, "route": route, "unit": u, "stage_spread": spread(figure),
                "face": ctx.gv("anima_animus.%s.face" % figure)}

    def count_answering_steps():
        return sum(1 for k in range(1, 7) if ctx.gv("anima_animus.figure.step.%d" % k) is not None)

    def opposite(x):
        return {"anima": "animus", "animus": "anima", "female": "male", "male": "female"}.get(x, x)

    def habitat(sign, deg):
        h = (t["rashi"].get(sign) or {}).get("habitat")
        if isinstance(h, list):
            return h[0] if (deg or 0) < 15 else h[1]
        return h

    def horizontal(v):
        if not v:
            return None
        x, z = v[0], v[2]
        n = math.hypot(x, z) or 1.0
        return [round(x / n, 4), 0.0, round(z / n, 4)]

    def mesh_triangles(f):
        cr = t["creatures"]

        def one(species, ff, fant, hybrid):
            n = 0
            if species in cr and 1 - (fant or 0) >= 0.1:
                n += cr[species]["triangle_budget"]
            if ff in cr and (fant or 0) >= 0.1:
                n += cr[ff]["triangle_budget"]
            if hybrid == "makara":
                n += 8
            return n
        n = one(f.get("species"), f.get("fantastic_form"), f.get("fantastic"), f.get("hybrid")) + 8
        sec = f.get("second")
        if f.get("mode") in ("pair", "shifting") and isinstance(sec, dict):
            n += one(sec.get("species"), sec.get("fantastic_form"), f.get("fantastic"), None)
        return n

    def has_wings(cid):
        return "wing" in ((t["creatures"].get(cid) or {}).get("features") or {})

    def frame():
        asc = ctx.param("sky.frame.asc_lon")
        alt = ctx.param("sky.frame.culmination_alt", 50)
        return jy.Frame(asc or 0.0, alt, ctx.param("sky.frame.mirror_x", False))

    def norm(key):
        v = ctx.gv(key)
        if v is None or isinstance(v, bool):
            return None
        if key == "anima_animus.polarity.gap":
            r = ctx.measure("anima_animus").get("polarity_range") or [1, 7]
            return v / float(r[1] - r[0])
        return normalise(key, v, ctx.measure(key.split(".")[0]), ctx.maps["clarity"]["tables"]["key_ranges"])

    def table(name, key):
        tb = t.get(name)
        if tb is None or key is None:
            return None
        return tb.get(str(key)) if isinstance(tb, dict) else None

    return {
        "spread": spread, "unit": unit, "candidates": candidates, "sign_candidates": sign_candidates,
        "sun_tropical": sun_tropical, "tropical_sign": tropical_sign, "fantastic_of": fantastic_of,
        "babylonian_unit": babylonian_unit, "babylonian_candidates": babylonian_candidates,
        "creature_for": creature_for, "count_answering_steps": count_answering_steps, "opposite": opposite,
        "habitat": habitat, "horizontal": horizontal, "mesh_triangles": mesh_triangles, "has_wings": has_wings,
        "birth_time_uncertainty": btu, "local": lambda m: daat.local(m) if daat else 0.0, "norm": norm,
        "table": table,
        "sky.frame.theta": lambda lon: None if lon is None or ctx.param("sky.mode") not in CHART_MODES else round(frame().theta(lon), 4),
        "sky.frame.position": lambda lon, beta=0: None if lon is None or ctx.param("sky.mode") not in CHART_MODES else frame().position(lon, beta),
    }


def run(ctx):
    ctx.functions.update(functions(ctx))
    E.apply_defaults(ctx, NS)
    frame = []
    for i, r in enumerate(ctx.maps[NS]["rules"]):
        if str(r.get("when", "")).startswith("frame:"):
            frame.append({"rule": i, "when": r["when"][6:].strip(), "set": r.get("set"), "status": r.get("status")})
    E.run_rules(ctx, NS, "main", skip=lambda i, r: str(r.get("when", "")).startswith("frame:"))
    f = ctx.scene["familiar"]
    if f.get("present") and f.get("home_dir") is None:
        f["home_dir"] = [0, 0, -1]
    t = ctx.maps[NS]["tables"]
    if f.get("present"):
        cr = t["creatures"].get(f.get("symbol") or f.get("species")) or t["creatures"].get(f.get("species")) or {}
        ctx.set("familiar.body", {"features": cr.get("features") or {}, "size_class": cr.get("size_class"),
                                  "silhouette": cr.get("silhouette"), "gait": cr.get("gait"), "kind": cr.get("kind")},
                rule=37, inputs=["familiar.symbol"], basis="tables.creatures[familiar.symbol]: the parts the renderer builds.")
    ctx.set("familiar.frame_rules", [x["rule"] for x in frame], rule=38,
            basis="Per-frame rules (when starts with 'frame:') run in the renderer.")
