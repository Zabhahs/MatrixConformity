"""metal.*: planetary metal sheen (docs/visualizer/metals.md, maps/metals.json)."""
from . import engine as E
from . import jy
from .expr import clamp

NS = "metal"
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
DASHA = (("mahadasha", 3), ("antardasha", 4), ("pratyantardasha", 5))


def dignity(t, planet, lon):
    if lon is None:
        return "other"
    sign = jy.sign_of(lon)
    deg = lon % 30
    d = t["dignity"]
    ex = d["exalted"].get(planet)
    if ex and ex[0] == sign and ex[1] <= deg < ex[2]:
        return "exalted"
    if d["debilitated"].get(planet) == sign:
        return "debilitated"
    mt = d["moolatrikona"].get(planet)
    if mt and mt[0] == sign and mt[1] <= deg < mt[2]:
        return "moolatrikona"
    if sign in (d["own"].get(planet) or []):
        return "own"
    return "other"


def strengths(ctx, t):
    """S(p) for the seven planets and the inputs each read: (S, info)."""
    w = t["weighting"]
    pos = jy.positions(ctx)
    lords = t["sign_lords"]
    S = {p: w["base"] for p in PLANETS}
    info = {p: {"inputs": [], "rules": [2], "dignity": "other", "retro": False, "combust": False} for p in PLANETS}

    def resolve_lord(g):
        if g in ("Rahu", "Ketu"):
            pt = jy.graha_point(g)
            if pt in pos:
                return lords[jy.sign_of(pos[pt][0]["lon"])], pos[pt][1]
            return None, None
        return g, None

    for key, rule in DASHA:
        g = ctx.gv("jyotish." + key)
        p, k = resolve_lord(g)
        if p in S:
            S[p] += w["role_points"][key]
            info[p]["inputs"] += ["jyotish." + key] + ([k] if k else [])
            info[p]["rules"].append(rule if g not in ("Rahu", "Ketu") else 12)
    lg = ctx.gv("jyotish.lagna")
    if lg in lords:
        S[lords[lg]] += w["role_points"]["lagna_lord"]
        info[lords[lg]]["inputs"].append("jyotish.lagna")
        info[lords[lg]]["rules"].append(6)
    ms = ctx.gv("jyotish.moon_sign")
    if ms in lords:
        S[lords[ms]] += w["role_points"]["moon_sign_lord"]
        info[lords[ms]]["inputs"].append("jyotish.moon_sign")
        info[lords[ms]]["rules"].append(7)
    ph = ctx.gv("jyotish.sade_sati_phase")
    dh = ctx.gv("jyotish.dhaiya")
    pts = w["sade_sati_points"].get(ph) or w["sade_sati_points"].get(dh)
    if pts:
        S["Saturn"] += pts
        info["Saturn"]["inputs"] += ["jyotish.sade_sati_phase", "jyotish.dhaiya"]
        info["Saturn"]["rules"].append(8)
    sun = pos.get("Sun")
    for p in PLANETS:
        if p not in pos:
            continue
        pp, k = pos[p]
        dg = dignity(t, p, pp["lon"])
        info[p]["dignity"] = dg
        info[p]["inputs"].append(k)
        S[p] *= w["dignity_factor"][dg]
        if dg != "other":
            info[p]["rules"].append(9)
        if pp.get("retro"):
            S[p] *= w["retrograde_factor"]
            info[p]["retro"] = True
            info[p]["rules"].append(10)
        orbs = t["combustion_orbs"].get(p)
        if sun and p != "Sun" and orbs:
            orb = orbs[1] if pp.get("retro") else orbs[0]
            if jy.angdist(pp["lon"], sun[0]["lon"]) < orb:
                S[p] *= w["combustion_factor"]
                info[p]["combust"] = True
                info[p]["inputs"].append(sun[1])
                info[p]["rules"].append(11)
    return S, info


def run(ctx):
    m = ctx.maps[NS]
    t = m["tables"]
    E.apply_defaults(ctx, NS)
    s = ctx.set
    if not jy.any_jyotish(ctx):
        s("metal.mode", "neutral", rule=0, inputs=[], basis="No Jyotish keys: the map's even default weights.")
    else:
        S, info = strengths(ctx, t)
        tot = sum(S.values())
        s("metal.strength", {p: round(v, 4) for p, v in S.items()}, rule=0,
          inputs=sorted({k for p in PLANETS for k in info[p]["inputs"]}))
        G = 0.0
        gin = []
        ph, dh = ctx.gv("jyotish.sade_sati_phase"), ctx.gv("jyotish.dhaiya")
        gs = t["tarnishing"]["G_sade_sati"]
        if ph in gs:
            G += gs[ph]
            gin.append("jyotish.sade_sati_phase")
        elif dh in gs:
            G += gs[dh]
            gin.append("jyotish.dhaiya")
        active_ids = {a["id"] for a in (ctx.gv("symbol.active") or [])}
        for sid, dv in t["tarnishing"]["G_symbols"].items():
            if sid in active_ids:
                G += dv
                gin.append("symbol.active")
        running = {k: ctx.gv("jyotish." + k) for k, _ in DASHA}
        for mid in t["metal_order"]:
            mt = t["metals"][mid]
            p = mt["planet"]
            inf = info[p]
            s("metal.weight." + mid, round(S[p] / tot, 4), rule=0, inputs=inf["inputs"])
            act = min(1.0, (running["mahadasha"] == p) + 0.66 * (running["antardasha"] == p)
                      + 0.33 * (running["pratyantardasha"] == p))
            dg = inf["dignity"]
            tv = clamp(mt["tarnish_base"] + 0.30 * (dg == "debilitated")
                       - 0.20 * (dg in ("exalted", "moolatrikona", "own")) + 0.15 * inf["combust"] - 0.25 * act + G
                       + (0.25 if (mid == "copper" and "viriditas" in active_ids) else 0.0), 0, 1) * mt["tarnishability"]
            s("metal.tarnish." + mid, round(tv, 4), rule=15 if mid != "gold" else 16,
              inputs=inf["inputs"] + gin + ["jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha"])
            if inf["retro"]:
                s("metal.aniso_angle." + mid, 1.5708, rule=10, inputs=inf["inputs"])
        for node, key, rule in (("Rahu", "metal.smoke", 13), ("Ketu", "metal.fleck", 14)):
            v = (3 * (running["mahadasha"] == node) + 2 * (running["antardasha"] == node)
                 + (running["pratyantardasha"] == node)) / 6.0
            s(key, round(v, 4), rule=rule, inputs=["jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha"])
        if "cauda_pavonis" in active_ids:
            s("metal.smoke", max(ctx.param("metal.smoke"), 0.3), rule=20, inputs=["symbol.active"])
    s("metal.clarity_input", ctx.param("clarity.sheen_sharpness", 1.0), rule=21, inputs=["clarity.sheen_sharpness"])
    s("metal.env_gain", 0.6, rule=23)
    s("metal.band_mix", 0.35, rule=25)
    s("metal.drift", 0.02, rule=22, basis="0.02 x the motion map's tempo scale: the renderer multiplies by motion.tempo_mult "
      "(motion resolves after metal).")
    s("metal.order", list(t["metal_order"]), rule=1)
    s("metal.f0", {k: v["f0"] for k, v in t["metals"].items()}, rule=1)
    s("metal.f82", {k: v.get("f82_tint", [1.0, 1.0, 1.0]) for k, v in t["metals"].items()}, rule=1)
    s("metal.tarnish_colour", {k: [v["tarnish_early"], v["tarnish_late"]] for k, v in t["metals"].items()}, rule=1)
    s("metal.roughness", {k: [v["roughness"], v["roughness_tarnished"]] for k, v in t["metals"].items()}, rule=1)
    s("metal.anisotropy", {k: v["anisotropy"] for k, v in t["metals"].items()}, rule=1)

