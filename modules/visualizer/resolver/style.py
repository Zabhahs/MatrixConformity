"""style.*: the render style (docs/visualizer/style.md, maps/style.json).

Static terms are resolved here; per-frame terms (pushes, melt progress, struggle state, motion
velocity and definition) are left to the renderer, which reads the same parameters.
"""
import math
import re

from . import engine as E
from .expr import clamp, smoothstep

NS = "style"
PARAM_NUM = (int, float)


def _hex(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


def _tohex(rgb):
    return "#" + "".join("%02x" % int(round(clamp(x) * 255)) for x in rgb)


def _mix(a, b, t):
    return _tohex([x + (y - x) * t for x, y in zip(_hex(a), _hex(b))])


def _lerp(a, b, f):
    if isinstance(a, bool) or isinstance(b, bool):
        return a if f < 0.5 else b
    if isinstance(a, PARAM_NUM) and isinstance(b, PARAM_NUM):
        v = a + (b - a) * f
        return int(round(v)) if isinstance(a, int) and isinstance(b, int) else round(v, 5)
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [_lerp(x, y, f) for x, y in zip(a, b)]
    return a if f < 0.5 else b


def apply_delta(style, key, delta, w):
    """'+0.3', '-0.2', 'x0.8', an absolute number, or 'mix N% toward #hex'; weighted by w. -> True if used."""
    name = key.split(".", 1)[1] if key.startswith("style.") else key
    cur = style.get(name)
    d = str(delta).strip().replace("×", "x").replace("−", "-")
    m = re.match(r"^mix (\d+)% toward (#[0-9a-fA-F]{6})", d)
    if m and isinstance(cur, str) and cur.startswith("#"):
        style[name] = _mix(cur, m.group(2), w * int(m.group(1)) / 100.0)
        return True
    if not isinstance(cur, PARAM_NUM) or isinstance(cur, bool):
        return False
    m = re.match(r"^([+-])\s*(\d+(?:\.\d+)?)$", d)
    if m:
        v = float(m.group(2)) * (1 if m.group(1) == "+" else -1)
        nv = cur + w * v
    else:
        m = re.match(r"^x\s*(\d+(?:\.\d+)?)$", d)
        if m:
            nv = cur * (1 + w * (float(m.group(1)) - 1))
        else:
            m = re.match(r"^(\d+(?:\.\d+)?)$", d)
            if not m:
                return False
            nv = cur + w * (float(m.group(1)) - cur)
    style[name] = int(round(nv)) if isinstance(cur, int) else round(nv, 5)
    return True


def _coord(term, v, a, d):
    x = {"valence": v, "arousal": a - 0.3, "dominance": d}
    parts = term.split("_")
    val = None
    out = 1.0
    i = 0
    while i < len(parts):
        p = parts[i]
        if p in x:
            val = x[p]
            if i + 1 < len(parts) and parts[i + 1] in ("pos", "neg", "low"):
                q = parts[i + 1]
                val = max(0.0, val) if q == "pos" else (max(0.0, -val) if q == "neg" else max(0.0, -val))
                i += 1
            out *= val
        i += 1
    return out


def run(ctx):
    m = ctx.maps[NS]
    t = m["tables"]
    E.apply_defaults(ctx, NS)
    st = ctx.scene["style"]
    c = ctx.scene["clarity"]
    s = ctx.set
    # 0 stage rows, cross-faded
    rows = sorted(t["stages"].values(), key=lambda r: r["index"])
    k = int(c.get("emergence_stage") or 0)
    fr = (c.get("emergence") or 0.0) - math.floor(c.get("emergence") or 0.0)
    a, b = rows[k], rows[min(k + 1, len(rows) - 1)]
    for key, val in a.items():
        if key in ("index", "look"):
            continue
        st[key] = _lerp(val, b.get(key, val), fr)
    s("style.stage", {"name": [n for n, r in t["stages"].items() if r["index"] == k][0], "index": k,
                      "fraction": round(fr, 4), "look": a["look"]}, rule=0,
      inputs=["clarity.emergence_stage", "clarity.emergence"])
    s("style.stage_rows", [{k: v for k, v in r.items() if k != "look"} for r in rows], rule=0, inputs=[],
      basis="tables.stages, for the renderer's emergence scrubber (cross-faded the same way).")
    s("style.snap_px", round(max(1, st["internal_res"][0] / float(c.get("vertex_snap") or 480)), 4), rule=1, inputs=["clarity.vertex_snap"])
    s("style.opacity_face", round(0.04 + 0.86 * (1 - (c.get("translucency") or 0)) / 0.85, 4), rule=2, inputs=["clarity.translucency"])
    s("style.trail_decay", round(c.get("afterimage_persistence") or st["trail_decay"], 4), rule=3, inputs=["clarity.afterimage_persistence"])
    s("style.grade_saturation", round(c.get("saturation") or st["grade_saturation"], 4), rule=4, inputs=["clarity.saturation"])
    s("style.sheen_res_mix", round(smoothstep(0.6, 0.95, c.get("sheen_sharpness") or 0), 4), rule=5, inputs=["clarity.sheen_sharpness"])
    s("style.audio_lowpass_hz", round(min(c.get("lowpass_hz") or 12670, 0.45 * st["audio_sample_rate"]), 2), rule=6,
      inputs=["clarity.lowpass_hz"])
    # 7-9 symbols
    active = ctx.gv("symbol.active") or []
    lex = {e["id"]: e for e in ctx.lexicon}
    csym = c.get("symbol") or {}
    seen, ranked = set(), []
    for a_ in active:
        if a_["id"] in seen:
            continue
        seen.add(a_["id"])
        ranked.append((-(csym.get(a_["id"]) or {}).get("value", 0.0), a_["id"]))
    ranked.sort()
    if ranked:
        cols = [(lex.get(i) or {}).get("values", {}).get("colour") for _, i in ranked]
        cols = [x for x in cols if isinstance(x, str) and re.match(r"^#[0-9a-fA-F]{6}$", x)][:12]
        if cols:
            ramp = [_mix(cols[0], st["void_colour"], f) for f in (0.33, 0.66)] + [_mix(cols[0], "#ffffff", f) for f in (0.33, 0.66)]
            s("style.palette", cols + ramp, rule=7, inputs=["symbol.active"])
            s("style.tint", cols[0], rule=7, inputs=["symbol.active"])
        used = []
        for _, sid in ranked:
            tex = ((lex.get(sid) or {}).get("values") or {}).get("texture") or ""
            w = (csym.get(sid) or {}).get("value", 0.0)
            for pat, deltas in t["texture_words"].items():
                if pat.startswith("$") or not isinstance(deltas, dict):
                    continue
                if re.search(r"\b(%s)" % pat, tex, re.I):
                    for kk, dv in deltas.items():
                        if apply_delta(st, kk, dv, w):
                            used.append(kk)
        if used:
            s("style.texture_deltas", sorted(set(used)), rule=8, inputs=["symbol.active"])
    attrs = {x.get("name") for x in ctx.param("form.attributes") or []}
    if not attrs & {"halo", "wings", "veil"}:
        kind = "rings"
        for _, sid in ranked:
            if sid in t["secondary"] and not sid.startswith("$"):
                kind = t["secondary"][sid]
                break
        s("style.halo_kind", kind, rule=9, inputs=["symbol.active", "form.attributes"])
    stage_row = a
    s("style.facet", round(max(ctx.param("form.facet", 0.5), stage_row.get("facet_floor", 0.0)), 4), rule=10, inputs=["form.facet"])
    # 11-15 metal and sky
    weights = {k_.split(".")[-1]: v for k_, v in (ctx.scene["metal"].get("weight") or {}).items()}
    if weights:
        top = sorted(weights.items(), key=lambda x: (-x[1], x[0]))[0][0]
        f0 = (ctx.scene["metal"].get("f0") or {}).get(top) or [1, 0.9, 0.7]
        s("style.halo_colour", _mix(_tohex([min(1, x ** (1 / 2.2)) for x in f0]), st["tint"], 0.5), rule=11, inputs=["metal.weight"])
    sky = ctx.scene["sky"]
    rim = (sky.get("light") or {}).get("rim") or {}
    if rim.get("colour") and rim.get("intensity"):
        rc = _hex(rim["colour"])
        comp = [1 - x for x in _hex(st["tint"])]
        s("style.rim_tint", _tohex([0.6 * r * rim["intensity"] + 0.4 * q for r, q in zip(rc, comp)]), rule=12,
          inputs=["sky.light.rim.colour", "sky.light.rim.intensity"])
    flick = ((sky.get("light") or {}).get("key") or {}).get("flicker") or 0.0
    s("style.flicker", round(st["flicker"] + 0.5 * flick, 4), rule=13, inputs=["sky.light.key.flicker"])
    veil = (sky.get("saturn") or {}).get("veil") or 0.0
    s("style.grade_saturation", round(st["grade_saturation"] * (1 - 0.4 * veil), 4), rule=14, inputs=["sky.saturn.veil"])
    s("style.grade_lift", [round(x + 0.01 * veil, 4) for x in st["grade_lift"]], rule=14, inputs=["sky.saturn.veil"])
    mo = ctx.scene["motion"]
    s("style.selflight", round(st["selflight"] * (1 + 0.3 * (mo.get("heat") or 0)), 4), rule=15, inputs=["motion.heat"])
    # 16-18 agitation
    settle = mo.get("settle") or 0.0
    agit = clamp(0.45 * (mo.get("instability") or 0) + 0.25 * (mo.get("anger") or 0)) * (1 - 0.8 * settle)
    s("style.agitation", round(agit, 4), rule=16, inputs=["motion.instability", "motion.anger", "motion.settle"])
    s("style.trail_decay", round(clamp(st["trail_decay"] + 0.25 * agit, 0, 0.97), 4), rule=16, inputs=["style.agitation"])
    s("style.ghost_count", int(st["ghost_count"] + round(5 * agit)), rule=16, inputs=["style.agitation"])
    s("style.ghost_interval_s", round(st["ghost_interval_s"] * (1 + 2 * (mo.get("jitter") or 0)), 4), rule=16, inputs=["motion.jitter"])
    emo = mo.get("emo") or {}
    s("style.snap_px", round(st["snap_px"] * (1 + 0.5 * (1 - emo.get("smooth", 1.0))), 4), rule=17, inputs=["motion.emo.smooth"])
    if mo.get("flicker_hz"):
        s("style.flicker_hz", round(mo["flicker_hz"], 3), rule=17, inputs=["motion.flicker_hz"])
    ai = mo.get("affect_intensity") or 0.0
    s("style.band_amp", round(st["band_amp"] + 0.3 * ai, 4), rule=17, inputs=["motion.affect_intensity"])
    s("style.pulse_kick", round(st["pulse_kick"] + 0.2 * ai, 4), rule=17, inputs=["motion.affect_intensity"])
    if settle >= 0.5:
        s("style.trail_decay", min(st["trail_decay"], 0.35), rule=18, inputs=["motion.settle"])
        s("style.ghost_count", 0, rule=18, inputs=["motion.settle"])
    # 20-22 emotion and demeanour
    em = mo.get("emotion") or {}
    v, ar, d = em.get("valence", 0.0), em.get("arousal", 0.3), em.get("dominance", 0.0)
    dm = t["demeanours"]
    for key, coefs in dm["emotion_response"].items():
        if key.startswith("$"):
            continue
        name = key.split(".", 1)[1]
        cur = st.get(name)
        if not isinstance(cur, PARAM_NUM) or isinstance(cur, bool):
            continue
        add, mul = 0.0, 1.0
        for term, cf in coefs.items():
            x = _coord(term.replace("_mult", ""), v, ar, d)
            if term.endswith("_mult"):
                mul *= 1 + cf * x
            else:
                add += cf * x
        nv = cur * mul + add
        st[name] = int(round(nv)) if isinstance(cur, int) else round(nv, 5)
    s("style.emotion_response", {"valence": v, "arousal": ar, "dominance": d}, rule=20,
      inputs=["motion.emotion.valence", "motion.emotion.arousal", "motion.emotion.dominance"])
    for it in em.get("blend") or []:
        row = dm["emotion_presets"].get(it.get("name"))
        for kk, dv in (row or {}).items():
            apply_delta(st, kk, dv, it.get("weight", 0))
    s("style.emotion_presets", [it.get("name") for it in em.get("blend") or [] if it.get("name") in dm["emotion_presets"]],
      rule=21, inputs=["motion.emotion.blend"])
    dl = (mo.get("demeanour") or {}).get("list") or []
    for it in dl:
        for kk, dv in (dm["demeanour_presets"].get(it["name"]) or {}).items():
            apply_delta(st, kk, dv, it["weight"])
    s("style.demeanour_presets", [it["name"] for it in dl if it["name"] in dm["demeanour_presets"]], rule=22,
      inputs=["motion.demeanour.list"])
    force = (mo.get("demeanour") or {}).get("force")
    rec = (mo.get("demeanour") or {}).get("recovery")
    # 24 membrane, 25-31 per frame
    struggle = c.get("struggle") or {}
    mem = struggle.get("membrane") or 0.0
    if mem > 0.01:
        s("style.membrane_round", round(0.85 * mem, 4), rule=24, inputs=["clarity.struggle.membrane"])
        s("style.membrane_gain", round(mem, 4), rule=24, inputs=["clarity.struggle.membrane"])
        s("style.inner_gain", round(0.35 + 0.65 * (1 - mem), 4), rule=24, inputs=["clarity.struggle.membrane"])
        if struggle.get("imprint_sharpness") is not None:
            s("style.push_width", round(0.55 - 0.25 * struggle["imprint_sharpness"], 4), rule=24,
              inputs=["clarity.struggle.imprint_sharpness"])
        if struggle.get("push_stretch") is not None:
            s("style.membrane_film", round(2 + 8 * struggle["push_stretch"], 4), rule=24, inputs=["clarity.struggle.push_stretch"])
    if force is not None:
        s("style.push_width", round(st["push_width"] * (1.2 - 0.4 * force), 4), rule=22, inputs=["motion.demeanour.force"])
    if rec is not None:
        s("style.shake_jitter_mult", round(1.5 - rec, 4), rule=22, inputs=["motion.demeanour.recovery"])
    # 32-40 atmosphere
    kd = ((sky.get("light") or {}).get("key") or {}).get("dir") or [0.42, 0.57, -0.7]
    n = math.sqrt(sum(x * x for x in kd)) or 1.0
    elev = math.degrees(math.asin(clamp(kd[1] / n, -1, 1)))
    golden = (1 - smoothstep(10, 25, elev)) if elev >= -2 else 0.0
    night = 1 - smoothstep(-8, -2, elev)
    md = ctx.gv("jyotish.mahadasha")
    br = (((sky.get("graha") or {}).get(md) or {}).get("brightness")) if md else None
    clear = smoothstep(1.0, 1.5, br) if br is not None else 0.0
    golden = max(golden, 0.8 * clear)
    atime = "night" if night > 0.5 else ("golden" if golden > 0.5 else "day")
    s("style.atmo_time", atime, rule=32, inputs=["sky.light.key.dir"])
    s("style.atmo_key_elevation_deg", round(elev, 3), rule=32, inputs=["sky.light.key.dir"])
    tod = t["time_of_day"][atime]
    s("style.atmo_fog_far_colour", tod["fog_far"], rule=32, inputs=["sky.light.key.dir"])
    s("style.atmo_fog_near_colour", tod["fog_near"], rule=32, inputs=["sky.light.key.dir"])
    s("style.atmo_ambient_sky", tod["ambient_sky"], rule=32, inputs=["sky.light.key.dir"])
    over = clamp(0.9 * veil - 0.5 * clear)
    mist = 0.15 + 0.8 * veil
    s("style.weather_overcast", round(over, 4), rule=34, inputs=["sky.saturn.veil"])
    s("style.weather_mist", round(mist, 4), rule=34, inputs=["sky.saturn.veil"])
    s("style.atmo_fog_height_falloff", round(st["atmo_fog_height_falloff"] * (1 - 0.6 * veil), 4), rule=34, inputs=["sky.saturn.veil"])
    s("style.atmo_sun_intensity", round(st["atmo_sun_intensity"] * (1 - 0.7 * over), 4), rule=34, inputs=["style.weather_overcast"])
    s("style.shadow_softness", round(st["shadow_softness"] * (1 + 3 * over), 4), rule=34, inputs=["style.weather_overcast"])
    s("style.shadow_strength", round(1 - 0.7 * over, 4), rule=34, inputs=["style.weather_overcast"])
    s("style.atmo_inscatter_power", round(16 + (4 - 16) * mist, 4), rule=34, inputs=["style.weather_mist"])
    s("style.post_rays_strength", round(st["post_rays_strength"] * (1 + 0.5 * clear), 4), rule=33, inputs=["sky.graha"])
    s("style.atmo_fog_density", round(st["atmo_fog_density"] * (1 + 2 * mist) * (1 + 1.5 * (1 - (c.get("sky_detail") or 0))), 5),
      rule=35, inputs=["style.weather_mist", "clarity.sky_detail"])
    mdh = (sky.get("dasha") or {}).get("md_halo") or {}
    if mdh.get("colour"):
        s("style.atmo_fog_mid_colour", _mix("#738f99", mdh["colour"], 0.15), rule=36, inputs=["sky.dasha.md_halo"])
    hg = sky.get("horizon_glow") or {}
    if hg.get("colour"):
        s("style.fog_glow", {"colour": hg["colour"], "intensity": hg.get("intensity", 0), "dir": [0, 0, -1]}, rule=37,
          inputs=["sky.horizon_glow.colour"])
    if atime == "night":
        acc = (sky.get("light") or {}).get("accent") or {}
        ill = (sky.get("moon") or {}).get("illumination", 1.0)
        s("style.atmo_sun_colour", _mix(acc.get("colour") or "#b8c8e0", "#b8c8e0", 1 - ill), rule=38, inputs=["sky.light.accent.colour"])
        s("style.atmo_sun_intensity", round(0.35 * ill, 4), rule=38, inputs=["sky.moon.illumination"])
        s("style.atmo_fog_far_colour", "#10202a", rule=38, inputs=[])
        s("style.weather_mote_count", 60, rule=38, inputs=[])
    s("style.weather_wind", [round(0.2 + 0.6 * (mo.get("instability") or 0), 4), round(0.05 * (1 + 2 * flick), 4)], rule=39,
      inputs=["motion.instability", "sky.light.key.flicker"])
    s("style.weather_ember_count", int(round(150 * max(mo.get("heat") or 0, 0.5 * flick))), rule=39, inputs=["motion.heat"])
    s("style.figure_exposure", round(stage_row.get("figure_exposure_day", 0.55) + (1.0 - stage_row.get("figure_exposure_day", 0.55)) * night, 4),
      rule=40, inputs=["clarity.emergence_stage"])
    s("style.post_rays_trail_catch", round(0.6 * st["trail_gain"], 4), rule=40, inputs=[])
    # 41-42 familiar
    fam = ctx.scene.get("familiar") or {}
    if fam.get("present"):
        if fam.get("colour"):
            s("style.familiar_tint", fam["colour"], rule=41, inputs=["familiar.colour"])
        fstage = int(clamp(round(5 * (fam.get("resolution") or 0.15)) - 0, 0, 5))
        s("style.familiar_stage", fstage, rule=41, inputs=["familiar.resolution"])
        gap = None
        g_ = ctx.gv("anima_animus.polarity.gap")
        if g_ is not None:
            r = ctx.measure("anima_animus").get("polarity_range") or [1, 7]
            gap = clamp(abs(g_) / float(r[1] - r[0]))
            s("style.trail_entangle", round(0.2 + 0.5 * (1 - gap), 4), rule=42, inputs=["anima_animus.polarity.gap"])
        s("style.trail_braid", round(0.2 + 0.6 * (ctx.param("form.union", 0.5)), 4), rule=42, inputs=["form.union"])
    s("style.frame_rules", [19, 23, 25, 26, 27, 28, 29, 30, 31], rule=25,
      basis="Per-frame rules (ghost layers, leak, pushes, tear, struggle states) run in the renderer.")
