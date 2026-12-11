"""sky.*: the skybox (docs/visualizer/skybox.md, maps/skybox.json): the Jyotish chart, the Babylonian
reading (rules 43-53), or the neutral dome. The sky can show one reading: when both can be drawn,
the one with the higher fidelity leads, Jyotish on a tie (rule 54, sky.tradition).

The map's rules are prose; each block below names the rule index it implements and writes through
Context.set(), so the explain record cites the map, rule, status and basis.
"""
import math
import zlib

from . import engine as E
from . import jy
from .expr import clamp, smoothstep

NS = "sky"


def _mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join("%02x" % int(round(x + (y - x) * t)) for x, y in zip(ca, cb))


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _zone_of(birth_local):
    """The zone at the end of the engine's 'YYYY-MM-DD HH:MM <zone>' (an IANA name or an offset)."""
    parts = str(birth_local or "").split()
    return parts[2] if len(parts) >= 3 else None


def observer(ctx):
    """-> ({lat, lon, tz} or None, the keys read). Rule 55."""
    given = getattr(ctx, "observer", None)
    if given:
        return {"lat": float(given["lat"]), "lon": float(given["lon"]), "tz": given.get("tz")}, []
    lat, lon = ctx.gv("subject.birth.lat"), ctx.gv("subject.birth.lon")
    if _num(lat) and _num(lon):
        tz = ctx.gv("subject.birth.tz")
        return ({"lat": lat, "lon": lon, "tz": tz if isinstance(tz, str) else None},
                ["subject.birth.lat", "subject.birth.lon", "subject.birth.tz"])
    lat, lon = ctx.gv("jyotish.extra.lat"), ctx.gv("jyotish.extra.lon")
    if _num(lat) and _num(lon):
        return ({"lat": lat, "lon": lon, "tz": _zone_of(ctx.gv("jyotish.extra.birth_local"))},
                ["jyotish.extra.lat", "jyotish.extra.lon", "jyotish.extra.birth_local"])
    return None, []


def lead(ctx, jyotish_drawable, babylonian_drawable):
    """Rule 54: the reading that draws the sky. Of the readings that can be drawn (a Jyotish chart needs
    its Asc), the one with the higher fidelity (clarity.jyotish, clarity.babylonian), Jyotish on a tie."""
    if jyotish_drawable and babylonian_drawable:
        fj, fb = ctx.gv("clarity.jyotish") or 0.0, ctx.gv("clarity.babylonian") or 0.0
        tradition = "babylonian" if fb > fj else "jyotish"
        ctx.set("sky.tradition", tradition, rule=54, inputs=["clarity.jyotish", "clarity.babylonian"])
        return tradition
    tradition = "jyotish" if jyotish_drawable else ("babylonian" if babylonian_drawable else None)
    ctx.set("sky.tradition", tradition, rule=54, inputs=[])
    return tradition


def run(ctx):
    m = ctx.maps[NS]
    t = m["tables"]
    E.apply_defaults(ctx, NS)
    s = ctx.set
    sky = ctx.scene["sky"]
    sky.pop("graha", None)
    for k in ("sign_colour", "sign_variegation", "nakshatra_colour"):
        sky["band"][k] = None
    sky["frame"]["theta"] = None
    sky["frame"]["position"] = None
    pos = jy.positions(ctx)
    asof = jy.as_of(ctx)
    s("sky.asof", ctx.g.as_of, rule=42, inputs=[])
    obs, keys = observer(ctx)
    s("sky.observer", obs, rule=55, inputs=keys,
      basis="given by the caller (resolve(observer=...))" if getattr(ctx, "observer", None) else None)
    clar = ctx.param("clarity.form_resolution")
    if clar is None:
        clar = 0.15
    s("sky.stars.count", int(round(600 + 5400 * clar)), rule=41, inputs=["clarity.form_resolution"])
    bu = ctx.gv("jyotish.extra.birth_utc")
    s("sky.stars.seed", (zlib.crc32(str(bu).encode()) & 0x7fffffff) if bu else 0, rule=41,
      inputs=["jyotish.extra.birth_utc"] if bu else [])
    tradition = lead(ctx, jy.any_jyotish(ctx) and "Asc" in pos, bool(jy.positions(ctx, jy.BABYLONIAN)))
    if tradition == "babylonian":
        return babylonian(ctx)
    if tradition is None:
        n = t["neutral"]
        s("sky.mode", "neutral", rule=0, inputs=[])
        s("sky.light.key.colour", n["key_light_colour"], rule=0)
        s("sky.light.key.intensity", n["key_light_intensity"], rule=0)
        s("sky.light.key.dir", list(n["key_light_dir"]), rule=0)
        s("sky.light.rim.intensity", 0.0, rule=0)
        s("sky.light.accent.intensity", 0.0, rule=0)
        s("sky.saturn.veil", 0.0, rule=0)
        s("sky.band.hidden", True, rule=0)
        return
    asc, asck = pos["Asc"]
    s("sky.mode", "chart", rule=1, inputs=[asck])
    s("sky.frame.asc_lon", asc["lon"], rule=1, inputs=[asck])
    tilt = ctx.gv("jyotish.extra.frame.ecliptic_tilt_deg")
    if tilt is not None:
        s("sky.frame.culmination_alt", tilt, rule=3, inputs=["jyotish.extra.frame.ecliptic_tilt_deg"])
        s("sky.frame.asc_azimuth", ctx.gv("jyotish.extra.frame.asc_azimuth_deg", 90), rule=3,
          inputs=["jyotish.extra.frame.asc_azimuth_deg"])
        s("sky.frame.mirror_x", False, rule=3, inputs=[])
    elif ctx.gv("jyotish.extra.lat") is not None:
        lat = ctx.gv("jyotish.extra.lat")
        s("sky.frame.culmination_alt", clamp(90 - abs(lat), 20, 80), rule=2, inputs=["jyotish.extra.lat"])
        s("sky.frame.mirror_x", lat < 0, rule=2, inputs=["jyotish.extra.lat"])
    fr = jy.Frame(asc["lon"], ctx.param("sky.frame.culmination_alt"), ctx.param("sky.frame.mirror_x"))
    s("sky.frame.N", list(round(x, 6) for x in fr.N), rule=4, inputs=["sky.frame.culmination_alt"])
    s("sky.below_horizon_dim", 0.35, rule=5)

    def beta(point):
        b = ctx.gv("jyotish.extra.ecliptic_lat." + point)
        return b if isinstance(b, (int, float)) else 0.0

    # 6 day birth
    if "Sun" in pos:
        th = fr.theta(pos["Sun"][0]["lon"])
        day = 0 < th < 180
        s("sky.day_birth", day, rule=6, inputs=[pos["Sun"][1], asck])
        s("sky.background.horizon_colour", "#1a2238" if day else "#10131b", rule=6, inputs=[pos["Sun"][1]])
        s("sky.background.zenith_colour", "#0b1020" if day else "#06070b", rule=6, inputs=[pos["Sun"][1]])
    signs = t["signs"]
    by_name = {x["name"]: x for x in signs}
    sign_op = list(ctx.param("sky.band.sign_opacity") or [0.08] * 12)
    lagna = ctx.gv("jyotish.lagna")
    if lagna in by_name:
        col = by_name[lagna]["colour"]
        s("sky.horizon_glow.colour", col, rule=7, inputs=["jyotish.lagna"])
        s("sky.horizon_glow.intensity", 0.55, rule=7, inputs=["jyotish.lagna"])
        sign_op[by_name[lagna]["index"]] = 0.22
        s("sky.light.rim.colour", col, rule=7, inputs=["jyotish.lagna"])
        s("sky.light.rim.intensity", 0.45, rule=7, inputs=["jyotish.lagna"])
        if by_name[lagna].get("shimmer_hues"):
            s("sky.horizon_glow.shimmer_hues", list(by_name[lagna]["shimmer_hues"]), rule=8, inputs=["jyotish.lagna"])
            s("sky.horizon_glow.shimmer_hz", 0.02, rule=8, inputs=["jyotish.lagna"])
    ms = ctx.gv("jyotish.moon_sign")
    if ms in by_name:
        sign_op[by_name[ms]["index"]] = max(sign_op[by_name[ms]["index"]], 0.18) if ms == lagna else 0.18
    s("sky.band.sign_opacity", sign_op, rule=9, inputs=["jyotish.lagna", "jyotish.moon_sign"])
    s("sky.band.sign_colour", [x["colour"] for x in signs], rule=10, inputs=[])
    s("sky.band.sign_variegation", [x["variegation"] for x in signs], rule=10, inputs=[])
    naks = t["nakshatras"]
    s("sky.band.nakshatra_colour", [t["graha"][n["lord"]]["disc"] for n in naks], rule=11, inputs=[])
    nop = list(ctx.param("sky.band.nakshatra_opacity") or [0.04] * 27)
    counts = [0] * 27
    for n, (p, k) in pos.items():
        if n in ("Asc", "RahuTrue"):
            continue
        counts[int((p["lon"] % 360) // jy.NK)] += 1
    for i, c in enumerate(counts):
        if c:
            nop[i] = min(0.04 + 0.05 * c, 0.2)
    jn = ctx.gv("jyotish.janma_nakshatra")
    names = [n["name"] for n in naks]
    if jn in names:
        nop[names.index(jn)] = max(nop[names.index(jn)], 0.25)
    s("sky.band.nakshatra_opacity", nop, rule=13, inputs=["jyotish.janma_nakshatra"] + [k for _, k in pos.values()])
    s("sky.yogatara.brightness", 1.0, rule=14)
    ay = ctx.gv("jyotish.extra.ayanamsa_deg")
    if ay is not None:
        s("sky.equinox_marker.lon", round((360 - ay) % 360, 4), rule=15, inputs=["jyotish.extra.ayanamsa_deg"])

    # 16-23 grahas
    sun = pos.get("Sun", (None, None))[0]
    mc = ctx.gv("jyotish.extra.frame.mc_lon")
    for g in jy.GRAHAS:
        pt = jy.graha_point(g)
        if pt not in pos:
            continue
        p, k = pos[pt]
        tg = t["graha"][g]
        base = "sky.graha.%s." % g
        lon = p["lon"]
        s(base + "lon", lon, rule=16, inputs=[k])
        s(base + "theta", round(fr.theta(lon), 4), rule=16 if g not in ("Rahu", "Ketu") else 20, inputs=[k])
        b = beta(pt)
        s(base + "beta", b, rule=16, inputs=["jyotish.extra.ecliptic_lat." + pt] if b else [])
        s(base + "position", fr.position(lon, b), rule=4, inputs=[k])
        s(base + "disc_colour", tg["disc"], rule=16, inputs=[k])
        s(base + "glow_colour", tg["light"], rule=16, inputs=[k])
        s(base + "variegation", tg["variegation"], rule=16, inputs=[k])
        s(base + "size_deg", tg["size_deg"], rule=17, inputs=[k])
        retro = bool(p.get("retro"))
        if g in ("Rahu", "Ketu"):
            s(base + "node_style", "occulting_ring", rule=20, inputs=[k])
            s(base + "brightness", 0.5, rule=20, inputs=[k])
            s(base + "glow_radius_deg", 3.0, rule=20, inputs=[k])
            continue
        s(base + "node_style", "disc", rule=16, inputs=[k])
        strong = tg["dig_strength_theta"]
        sth = strong
        if mc is not None and g in ("Sun", "Mars"):
            sth = fr.theta(mc)
        elif mc is not None and g in ("Moon", "Venus"):
            sth = (fr.theta(mc) + 180) % 360
        br = 0.7 + 0.6 * (1 - jy.angdist(fr.theta(lon), sth) / 180.0)
        s(base + "brightness", round(br, 4), rule=18, inputs=[k, asck])
        s(base + "glow_radius_deg", round(tg["size_deg"] * (1.5 + 2.5 * (1 - jy.angdist(lon, tg["exaltation_lon"]) / 180.0)), 4),
          rule=19, inputs=[k])
        if retro:
            s(base + "retro_trail_deg", 6, rule=21, inputs=[k])
            br *= 1.15
            s(base + "brightness", round(br, 4), rule=21, inputs=[k])
        if sun and g != "Sun" and tg["combust_orb"] is not None:
            orb = tg["combust_orb_retro"] if retro else tg["combust_orb"]
            if jy.angdist(lon, sun["lon"]) < orb:
                br *= 0.4
                s(base + "combust", True, rule=22, inputs=[k, pos["Sun"][1]])
                s(base + "brightness", round(br, 4), rule=22, inputs=[k, pos["Sun"][1]])
                s(base + "glow_colour", _mix(tg["light"], t["graha"]["Sun"]["light"], 0.6), rule=22, inputs=[k])
            else:
                s(base + "combust", False, rule=22, inputs=[k, pos["Sun"][1]])
    if "Moon" in pos and "Sun" in pos:
        e = (pos["Moon"][0]["lon"] - pos["Sun"][0]["lon"]) % 360
        ill = (1 - math.cos(math.radians(e))) / 2
        s("sky.moon.illumination", round(ill, 4), rule=23, inputs=[pos["Moon"][1], pos["Sun"][1]])
        s("sky.moon.waxing", e < 180, rule=23, inputs=[pos["Moon"][1], pos["Sun"][1]])
        mb = ctx.param("sky.graha.Moon.brightness")
        s("sky.graha.Moon.brightness", round(mb * (0.5 + 0.5 * ill), 4), rule=23, inputs=[pos["Moon"][1]])

    # 24-32 lights and dasha halos
    def lord_dir(lord):
        pt = jy.graha_point(lord)
        if pt in pos:
            p = pos[pt][0]
            return fr.position(p["lon"], beta(pt)), pos[pt][1], 24
        return list(t["dik_vectors"][t["graha"][lord]["dik"]]), None, 25

    md = ctx.gv("jyotish.mahadasha")
    if md in t["graha"]:
        d, k, r = lord_dir(md)
        s("sky.light.key.dir", d, rule=r, inputs=["jyotish.mahadasha"] + ([k] if k else []))
        s("sky.light.key.colour", t["graha"][md]["light"], rule=24, inputs=["jyotish.mahadasha"])
        s("sky.light.key.intensity", t["graha"][md]["light_intensity"], rule=24, inputs=["jyotish.mahadasha"])
        s("sky.background.tint_amount", 0.08, rule=24, inputs=["jyotish.mahadasha"])
        if md == "Mars":
            s("sky.light.key.flicker", 0.15, rule=27, inputs=["jyotish.mahadasha"])
    if jn in names and "Moon" in pos:
        lord = naks[names.index(jn)]["lord"]
        s("sky.light.accent.dir", fr.position(pos["Moon"][0]["lon"], beta("Moon")), rule=26,
          inputs=["jyotish.janma_nakshatra", pos["Moon"][1]])
        s("sky.light.accent.colour", t["graha"][lord]["light"], rule=26, inputs=["jyotish.janma_nakshatra"])
        s("sky.light.accent.intensity", 0.30, rule=26, inputs=["jyotish.janma_nakshatra"])
    halos = {}
    for lvl, key, rule in (("md", "mahadasha", 24), ("ad", "antardasha", 28), ("pd", "pratyantardasha", 29)):
        lord = ctx.gv("jyotish." + key)
        if lord not in t["graha"]:
            continue
        h = dict(t["dasha_halos"][lvl])
        h["lord"] = lord
        h["colour"] = t["graha"][lord]["light"]
        h["dir"] = lord_dir(lord)[0]
        h["visible"] = True
        halos[lvl] = (h, rule, "jyotish." + key)
    order = ["md", "ad", "pd"]
    for i, lvl in enumerate(order):
        if lvl not in halos:
            continue
        for hi in order[:i]:
            if hi in halos and halos[hi][0]["visible"] and halos[hi][0]["lord"] == halos[lvl][0]["lord"]:
                halos[lvl][0]["visible"] = False
                halos[hi][0]["intensity"] = round(halos[hi][0]["intensity"] + 0.1, 4)
                break
    for lvl, (h, rule, key) in halos.items():
        s("sky.dasha.%s_halo" % lvl, h, rule=rule if h["visible"] else 30, inputs=[key])
    win = ctx.gv("jyotish.extra.current.pratyantardasha_window")
    if isinstance(win, list) and len(win) == 2 and asof:
        p = jy.progress({"start": win[0], "end": win[1]}, asof)
        s("sky.dasha.pd_blend", round(smoothstep(0.85, 1.0, p), 4), rule=31,
          inputs=["jyotish.extra.current.pratyantardasha_window"])
        pds = ctx.gv("jyotish.extra.pratyantardashas_in_current_ad") or []
        cur = jy.segment(pds, asof)
        if cur and cur in pds and pds.index(cur) + 1 < len(pds):
            s("sky.dasha.pd_next_lord", pds[pds.index(cur) + 1].get("lord"), rule=31,
              inputs=["jyotish.extra.pratyantardashas_in_current_ad"])
    ads = ctx.gv("jyotish.extra.antardashas_in_current_md")
    if isinstance(ads, list) and asof:
        cur = jy.segment(ads, asof)
        if cur:
            s("sky.dasha.ad_blend", round(smoothstep(0.95, 1.0, jy.progress(cur, asof)), 4), rule=32,
              inputs=["jyotish.extra.antardashas_in_current_md"])
            i = ads.index(cur)
            if i + 1 < len(ads):
                s("sky.dasha.ad_next_lord", ads[i + 1].get("lord"), rule=32,
                  inputs=["jyotish.extra.antardashas_in_current_md"])

    # 33-40 Saturn
    ph = ctx.gv("jyotish.sade_sati_phase")
    dh = ctx.gv("jyotish.dhaiya")
    mi = jy.SIGNS.index(ms) if ms in jy.SIGNS else None
    dark = [0.0] * 12
    veil = 0.0
    sk = ["jyotish.sade_sati_phase", "jyotish.moon_sign"]
    lv = t["sade_sati_levels"]
    if ph in ("rising (12th)", "peak (1st)", "setting (2nd)") and mi is not None:
        s("sky.saturn.arc", {"start_lon": 30 * ((mi - 1) % 12), "end_lon": 30 * ((mi + 2) % 12)}, rule=33, inputs=sk)
        s("sky.saturn.ghost.visible", True, rule=33, inputs=sk)
        L = lv[ph]
        veil = L["veil"]
        centre = {"rising (12th)": mi - 1, "peak (1st)": mi, "setting (2nd)": mi + 1}[ph]
        for j in (mi - 1, mi, mi + 1):
            dark[j % 12] = L["other_signs"]
        dark[centre % 12] = L["phase_sign_darkness"]
        rule = {"rising (12th)": 34, "peak (1st)": 35, "setting (2nd)": 36}[ph]
        if ph == "peak (1st)" and "Moon" in pos:
            s("sky.graha.Moon.brightness", round(ctx.param("sky.graha.Moon.brightness") * 0.6, 4), rule=35, inputs=sk)
    elif dh in ("dhaiya (4th)", "dhaiya (8th)") and mi is not None:
        veil = lv[dh]["veil"]
        dark[(mi + (3 if "4th" in dh else 7)) % 12] = lv[dh]["phase_sign_darkness"]
        s("sky.saturn.ghost.visible", True, rule=37, inputs=["jyotish.dhaiya"])
        rule = 37
        sk = ["jyotish.dhaiya", "jyotish.moon_sign"]
    else:
        rule = 38
        s("sky.saturn.ghost.visible", False, rule=38, inputs=["jyotish.sade_sati_phase", "jyotish.dhaiya"])
    s("sky.saturn.veil", veil, rule=rule, inputs=sk)
    s("sky.saturn.sign_darkness", dark, rule=rule, inputs=sk)
    segs = ctx.gv("jyotish.extra.saturn_transits")
    seg = jy.segment(segs, asof) if isinstance(segs, list) else None
    if seg and mi is not None:
        pp = jy.progress(seg, asof)
        s("sky.saturn.phase_progress", round(pp, 4), rule=40, inputs=["jyotish.extra.saturn_transits"])
        off = {"rising (12th)": -1, "peak (1st)": 0, "setting (2nd)": 1, "dhaiya (4th)": 3, "dhaiya (8th)": 7}.get(seg.get("phase"))
        if off is not None:
            s("sky.saturn.ghost.lon", round((30 * ((mi + off) % 12) + 30 * pp) % 360, 4), rule=40,
              inputs=["jyotish.extra.saturn_transits", "jyotish.moon_sign"])
    if ph == "setting (2nd)":
        s("sky.saturn.albedo_lift", round(lv[ph]["albedo_lift_max"] * ctx.param("sky.saturn.phase_progress", 0.0), 4),
          rule=36, inputs=sk + ["jyotish.extra.saturn_transits"])
    if veil > 0:
        s("sky.background.zenith_colour", _mix(ctx.param("sky.background.zenith_colour"), "#15151c", veil), rule=39,
          inputs=["sky.saturn.veil"])
        s("sky.background.horizon_colour", _mix(ctx.param("sky.background.horizon_colour"), "#15151c", veil), rule=39,
          inputs=["sky.saturn.veil"])
        s("sky.dasha.saturation", round(1 - 0.4 * veil, 4), rule=39, inputs=["sky.saturn.veil"])


def babylonian(ctx):
    """sky.mode = babylonian (skybox.md, "The Babylonian sky"; rules 43-53): the seven bodies of the
    Babylonian reading on a frame from babylonian.extra.frame, the band in the 12 Babylonian signs."""
    t = ctx.maps[NS]["tables"]
    s = ctx.set
    B = jy.BABYLONIAN
    X = "babylonian.extra."
    pos = jy.positions(ctx, B)
    n = t["neutral"]
    s("sky.mode", "babylonian", rule=43, inputs=[k for _, k in pos.values()])
    s("sky.light.key.colour", n["key_light_colour"], rule=43)
    s("sky.light.key.intensity", n["key_light_intensity"], rule=43)
    s("sky.light.key.dir", list(n["key_light_dir"]), rule=43)
    s("sky.light.rim.intensity", 0.0, rule=43)
    s("sky.light.accent.intensity", 0.0, rule=43)
    s("sky.saturn.veil", 0.0, rule=43)
    s("sky.band.nakshatra_opacity", [0.0] * 27, rule=43)
    ru = ctx.gv(X + "reading_utc")
    if ru:
        s("sky.stars.seed", zlib.crc32(str(ru).encode()) & 0x7fffffff, rule=43, inputs=[X + "reading_utc"])

    # 44-46 frame
    known = ctx.gv(X + "frame.frame_known")
    ramc, eps, lat = ctx.gv(X + "frame.ramc_deg"), ctx.gv(X + "frame.obliquity_deg", 23.4393), ctx.gv(X + "frame.lat")
    ay = ctx.gv(X + "zodiac.ayanamsa_deg", 0.0)
    fk = [X + "frame.frame_known", X + "frame.ramc_deg", X + "frame.obliquity_deg", X + "frame.lat",
          X + "zodiac.ayanamsa_deg"]
    sun = pos.get("Sun")
    if known in ("full", "place") and lat is not None and (ramc is not None or sun):
        rule = 44 if known == "full" else 45
        inputs = list(fk)
        if ramc is None:
            ramc = jy.right_ascension(sun[0]["lon"], eps, ay)
            inputs.append(sun[1])
        hf = jy.horizon_frame(ramc, eps, lat, ay)
        s("sky.frame.asc_lon", hf["asc_lon"], rule=rule, inputs=inputs)
        s("sky.frame.culmination_alt", hf["culmination_alt"], rule=rule, inputs=inputs)
        s("sky.frame.asc_azimuth", hf["asc_azimuth"], rule=rule, inputs=inputs)
        s("sky.frame.mirror_x", False, rule=rule, inputs=[])
        s("sky.frame.frame_known", known, rule=rule, inputs=[X + "frame.frame_known"])
        s("sky.frame.conventional", known != "full", rule=rule, inputs=[X + "frame.frame_known"])
        # place: the sky does not turn, so nothing is dimmed as below the noon horizon (Babylonian council)
        s("sky.below_horizon_dim", 0.35 if known == "full" else 1.0, rule=rule)
    else:
        lat0 = t["babylonian_frame"]["date_lat"]
        s("sky.frame.asc_lon", sun[0]["lon"] if sun else 0.0, rule=46, inputs=[sun[1]] if sun else [])
        s("sky.frame.culmination_alt", round(clamp(90 - lat0, 20, 80), 4), rule=46, inputs=[])
        s("sky.frame.mirror_x", False, rule=46, inputs=[])
        s("sky.frame.frame_known", "date", rule=46, inputs=[X + "frame.frame_known"])
        s("sky.frame.conventional", True, rule=46, inputs=[X + "frame.frame_known"])
        s("sky.below_horizon_dim", 1.0, rule=46)
    fr = jy.Frame(ctx.param("sky.frame.asc_lon"), ctx.param("sky.frame.culmination_alt"), False)
    s("sky.frame.N", list(round(x, 6) for x in fr.N), rule=4, inputs=["sky.frame.culmination_alt"])
    if ctx.param("sky.frame.frame_known") == "full" and sun:
        th = fr.theta(sun[0]["lon"])
        day = 0 < th < 180
        s("sky.day_birth", day, rule=53, inputs=[sun[1], X + "frame.ramc_deg"])
        s("sky.background.horizon_colour", "#1a2238" if day else "#10131b", rule=53, inputs=[sun[1]])
        s("sky.background.zenith_colour", "#0b1020" if day else "#06070b", rule=53, inputs=[sun[1]])

    # 50 band
    rows = t["babylonian_signs"]["rows"]
    op = [0.08] * 12
    msign = ctx.gv(X + "positions.Moon.signs") or ([ctx.gv("babylonian.moon_sign")] if ctx.gv("babylonian.moon_sign") else [])
    unc = bool(ctx.gv("babylonian.moon_sign_uncertain"))
    for m in msign:
        if m in B.signs:
            op[B.signs.index(m)] = 0.13 if unc else 0.18
    ss = ctx.gv("babylonian.sun_sign")
    if ss in B.signs:
        op[B.signs.index(ss)] = 0.22
    s("sky.band.sign_colour", [r["colour"] for r in rows], rule=50, inputs=[])
    s("sky.band.sign_variegation", [0.0] * 12, rule=50, inputs=[])
    s("sky.band.sign_opacity", op, rule=50, inputs=["babylonian.sun_sign", "babylonian.moon_sign",
                                                     "babylonian.moon_sign_uncertain", X + "positions.Moon.signs"])
    if ctx.gv(X + "zodiac.ayanamsa_deg") is not None:
        s("sky.equinox_marker.lon", round((360 - ay) % 360, 4), rule=52, inputs=[X + "zodiac.ayanamsa_deg"])

    # 47-49 bodies
    tb, tg = t["babylonian_bodies"], t["graha"]
    for g in B.bodies:
        if g not in pos:
            continue
        p, k = pos[g]
        base = "sky.graha.%s." % g
        lon = p["lon"]
        b = ctx.gv(X + "positions.%s.lat" % g)
        b = b if isinstance(b, (int, float)) else 0.0
        s(base + "lon", lon, rule=47, inputs=[k])
        s(base + "theta", round(fr.theta(lon), 4), rule=47, inputs=[k])
        s(base + "beta", b, rule=47, inputs=[X + "positions.%s.lat" % g] if b else [])
        s(base + "position", fr.position(lon, b), rule=47, inputs=[k])
        s(base + "disc_colour", tb[g]["disc"], rule=47, inputs=[k])
        s(base + "glow_colour", tb[g]["light"], rule=47, inputs=[k])
        s(base + "variegation", 0.0, rule=47, inputs=[k])
        s(base + "size_deg", tg[g]["size_deg"], rule=47, inputs=[k])
        s(base + "node_style", "disc", rule=47, inputs=[k])
        s(base + "god", tb[g]["god"], rule=47, inputs=[k])
        s(base + "name", tb[g]["writing"], rule=47, inputs=[k])
        s(base + "brightness", 1.0, rule=47, inputs=[k])
        s(base + "glow_radius_deg", round(2.5 * tg[g]["size_deg"], 4), rule=47, inputs=[k])
        vis = ctx.gv("babylonian.visibility." + g)
        if vis in ("visible", "invisible"):
            s(base + "visible", vis == "visible", rule=48, inputs=["babylonian.visibility." + g])
            if vis == "invisible":
                s(base + "brightness", 0.35, rule=48, inputs=["babylonian.visibility." + g])
                s(base + "glow_radius_deg", tg[g]["size_deg"], rule=48, inputs=["babylonian.visibility." + g])
        uk = X + "positions.%s.sign_uncertain" % g
        if ctx.gv(uk) or (g == "Moon" and unc):
            rng = ctx.gv(X + "positions.%s.lon_range" % g)
            ins = [uk, X + "positions.%s.lon_range" % g, X + "positions.%s.signs" % g]
            s(base + "uncertain", True, rule=49, inputs=ins)
            if isinstance(rng, list) and len(rng) == 2:
                s(base + "uncertain_arc", {"start_lon": rng[0], "end_lon": rng[1],
                                           "signs": list(ctx.gv(X + "positions.%s.signs" % g) or [])}, rule=49, inputs=ins)
                s(base + "uncertain_arc_deg", round((rng[1] - rng[0]) % 360, 4), rule=49, inputs=ins)
        else:
            s(base + "uncertain", False, rule=49, inputs=[uk] if ctx.gv(uk) is not None else [])

    # 51 Moon phase
    ill, wax = ctx.gv(X + "moon.illuminated"), ctx.gv(X + "moon.waxing")
    if ill is None and "Moon" in pos and sun:
        e = (pos["Moon"][0]["lon"] - sun[0]["lon"]) % 360
        ill, wax = (1 - math.cos(math.radians(e))) / 2, e < 180
    if ill is not None and "Moon" in pos:
        s("sky.moon.illumination", round(ill, 4), rule=51, inputs=[X + "moon.illuminated"])
        if wax is not None:
            s("sky.moon.waxing", bool(wax), rule=51, inputs=[X + "moon.waxing"])
        mb = ctx.param("sky.graha.Moon.brightness")
        s("sky.graha.Moon.brightness", round(mb * (0.5 + 0.5 * ill), 4), rule=51, inputs=[pos["Moon"][1]])
