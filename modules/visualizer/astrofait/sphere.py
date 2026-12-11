"""Armillary sphere JSON straight from engine output (route (c) of docs/visualizer/astrofait-render.md).

  python3 sphere.py engine.json out.json

The input is the JSON of either engine:
  - Babylonian (`tradition: "babylonian"`, contract in implementation_plan.md section 4.2):
    positions {Body: {lon, lat, sign, akkadian, sign_uncertain, signs, lon_range}}, zodiac.ayanamsa_deg,
    frame {frame_known, ramc_deg, obliquity_deg, lat, conventional}, normal_stars [{id, name, gloss, lon, lat, mag}];
  - Jyotish (no `tradition` field; modules/jyotish/jyotish.py --out): positions[*].lon, ecliptic_lat,
    frame {ramc_deg, mc_lon, obliquity_deg, asc_azimuth_deg, ...}, ayanamsa_deg, lat.

The output has the shape armillary.html reads (vertices, groups, objects[].pos, ecliptic {pole, lon0, lon90},
labels, colours, celestial_pole, align_yaw_deg), the same as dw2json.py writes from an Astrolog wireframe,
plus tradition, frame_known, sid_mode, ayanamsa_deg, objects[].{god, lon, lat, sign, sign_uncertain},
moon_range, normal_stars, paths, sign_names (Babylonian: with each sign's land, colour and label_colour, from
maps/skybox.json tables.babylonian_signs) and the equator.

Frame (docs/visualizer/skybox.md section 3): unit sphere, +y up, east -z, south +x, west +z.
  full   date, time and place: the true horizon frame from the RAMC, the latitude and the obliquity.
         Jyotish keeps the existing look: the sphere is turned about +y so the lagna is due east
         (align_yaw_deg, as dw2json.py does). Babylonian has no lagna: compass directions stay true.
  place  date and place, no time: the horizon frame at the conventional noon RAMC the engine gives
         (frame.conventional true); the page turns it, since the hour is not known.
  date   date only: ecliptic-up (ecliptic north pole = +y), the Sun's longitude at the east point
         (-z), no horizon. celestial_pole is given for the equator and the Paths; the page does not
         run the diurnal turn in this frame.

Standard library only.
"""
import json, math, os, re, sys

r, d = math.radians, math.degrees

# Babylonian signs, 0-11 from 0 deg of the Babylonian sidereal zodiac (implementation_plan.md 4.1).
# Read from the engine's modules/babylonian/data/signs.json (sign_table below): `akkadian`, and `translation`
# without a leading "The" or a parenthesis as the gloss. This copy is the fallback when that file is absent.
BAB_SIGNS = [("HiredMan", "LÚ.ḪUN.GÁ", "Hireling"), ("Stars", "MUL.MUL", "Stars"), ("Twins", "MAŠ.TAB.BA.GAL.GAL", "Great Twins"),
             ("Crab", "AL.LUL", "Crab"), ("Lion", "UR.GU.LA", "Lion"), ("Furrow", "AB.SÍN", "Furrow"),
             ("Scales", "ZI.BA.AN.NA", "Scales"), ("Scorpion", "GÍR.TAB", "Scorpion"),
             ("Pabilsag", "PA.BIL.SAG", "Pabilsag"), ("GoatFish", "SUḪUR.MÁŠ", "Goat-fish"),
             ("GreatOne", "GU.LA", "Great One"), ("Tails", "KUN.MEŠ", "Tails")]
# Sign colours by land (Babylonian council, docs/audit/babylonian-council/resolution.md 2.1): one table for the
# skybox and the armillary, maps/skybox.json tables.babylonian_signs (land, colour, label_colour), read by
# colour_table below. This copy (land: signs, skybox colour, armillary label tint) is the fallback.
BAB_LANDS = {"Akkad": (("HiredMan", "Lion", "Pabilsag"), "#d9a441", "#e2bb70"),
             "Elam": (("Stars", "Furrow", "GoatFish"), "#6a90d4", "#8facdf"),
             "Amurru": (("Twins", "Scales", "GreatOne"), "#e3d6b8", "#eae0ca"),
             "Subartu": (("Crab", "Scorpion", "Tails"), "#b9714f", "#ca947b")}
BAB_ORDER = ["Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars"]  # the horoscopes' order (4.1)
GODS = {"Moon": "Sîn", "Sun": "Šamaš", "Jupiter": "Marduk", "Venus": "Ištar", "Mercury": "Nabû",
        "Saturn": "Ninurta", "Mars": "Nergal"}
# How the horoscopes write each body (Rochberg 1998 p. 28, horoscopes.md section 4).
WRITING = {"Moon": "30", "Sun": "20", "Jupiter": "MUL.BABBAR", "Venus": "Dele-bat", "Mercury": "GU₄.UD",
           "Saturn": "GENNA", "Mars": "AN"}
PATH_DEC = 17.0  # the Path of Anu as a declination band +-17 deg: the scholarly approximation (plan section 5)

SIGNS = "Mesha Vrishabha Mithuna Karka Simha Kanya Tula Vrischika Dhanu Makara Kumbha Meena".split()
NAKS = ("Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha PurvaPhalguni "
        "UttaraPhalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula PurvaAshadha UttaraAshadha "
        "Shravana Dhanishta Shatabhisha PurvaBhadrapada UttaraBhadrapada Revati").split()
# engine name -> sphere name, in Astrolog's object order (the order of sphere.sample.json)
JY_OBJECTS = [("Sun", "Sun"), ("Moon", "Moon"), ("Mercury", "Mercury"), ("Venus", "Venus"), ("Mars", "Mars"),
              ("Jupiter", "Jupiter"), ("Saturn", "Saturn"), ("RahuMean", "Rahu"), ("KetuMean", "Ketu"), ("Asc", "Asc")]
SID_MODES = {"Lahiri": 1, "Fagan/Bradley": 0, "Raman": 3, "Krishnamurti": 5}

# Astrolog's palette entries (dw2json.py PALETTE) for the `a` key of the page
COLOURS = ["#ffffff", "#7f7f7f", "#007f00", "#00007f", "#7f007f", "#bfbfbf", "#ffff00", "#ff0000", "#0000ff", "#00ff00"]
C_WHITE, C_GRAY, C_DKGREEN, C_DKBLUE, C_PURPLE, C_LTGRAY, C_YELLOW, C_RED, C_BLUE, C_GREEN = range(10)

dot = lambda u, v: sum(a * b for a, b in zip(u, v))
cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
unit = lambda u: tuple(c / math.sqrt(dot(u, u)) for c in u)
rnd = lambda v, n=4: [round(c, n) + 0.0 for c in v]


def horizon_vec(lon, beta, ayanamsa, obliquity, ramc, lat):
    """Sidereal ecliptic (lon, beta) -> unit vector in the horizon frame (x south, y up, z west) of the sky
    with this RAMC seen from lat. The same conversion as modules/jyotish/jyotish.py horizon() (no refraction),
    mapped as x = -cos(alt) cos(az), y = sin(alt), z = -cos(alt) sin(az) (az 0 = north, 90 = east)."""
    lam, b, e, rm, p = r(lon + ayanamsa), r(beta), r(obliquity), r(ramc), r(lat)
    ra = math.atan2(math.sin(lam) * math.cos(e) - math.tan(b) * math.sin(e), math.cos(lam)) if abs(beta) < 90 else \
        math.atan2(-math.sin(e) * (1 if beta > 0 else -1), 0.0)
    dec = math.asin(max(-1.0, min(1.0, math.sin(b) * math.cos(e) + math.cos(b) * math.sin(e) * math.sin(lam))))
    h = rm - ra
    alt = math.asin(max(-1.0, min(1.0, math.sin(p) * math.sin(dec) + math.cos(p) * math.cos(dec) * math.cos(h))))
    az = math.atan2(-math.cos(dec) * math.sin(h), math.sin(dec) * math.cos(p) - math.cos(dec) * math.sin(p) * math.cos(h))
    return (-math.cos(alt) * math.cos(az), math.sin(alt), -math.cos(alt) * math.sin(az))


def yaw_about_y(v, yaw):
    """Turn about +y as dw2json.py does: (x, z) -> (cos x + sin z, -sin x + cos z)."""
    c, s = math.cos(yaw), math.sin(yaw)
    return (c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2])


class Sphere:
    """Vertex table, groups and the ecliptic basis; point(lon, beta) = cos b (cos l lon0 + sin l lon90) + sin b pole."""

    def __init__(self, lon0, lon90, pole, ayanamsa, obliquity):
        self.lon0, self.lon90, self.pole = unit(lon0), unit(lon90), unit(pole)
        self.verts, self.vindex, self.groups = [], {}, []
        self.ncp = self.ecl(90 - ayanamsa, 90 - obliquity)  # north celestial pole: tropical lon 90, lat 90 - eps
        self.eq0, self.eq90 = self.ecl(-ayanamsa, 0), self.ecl(90 - ayanamsa, 0)  # equator at RA 0 and RA 90

    def ecl(self, lon, beta):
        cb, sb, cl, sl = math.cos(r(beta)), math.sin(r(beta)), math.cos(r(lon)), math.sin(r(lon))
        return tuple(cb * (cl * a + sl * b) + sb * c for a, b, c in zip(self.lon0, self.lon90, self.pole))

    def equ(self, ra, dec):
        cd, sd, ca, sa = math.cos(r(dec)), math.sin(r(dec)), math.cos(r(ra)), math.sin(r(ra))
        return tuple(cd * (ca * a + sa * b) + sd * c for a, b, c in zip(self.eq0, self.eq90, self.ncp))

    def lonlat(self, q):
        q = unit(q)
        return d(math.atan2(dot(q, self.lon90), dot(q, self.lon0))) % 360, d(math.asin(max(-1, min(1, dot(q, self.pole)))))

    def vid(self, p):
        q = tuple(rnd(p))
        if q not in self.vindex:
            self.vindex[q] = len(self.verts)
            self.verts.append(list(q))
        return self.vindex[q]

    def seg(self, a, b, c):
        return [self.vid(a), self.vid(b), c]

    def group(self, name, segments, **extra):
        self.groups.append({"name": name, "segments": segments, **extra})


def circle(sph, f, colour, step=1, ticks=None):
    """A great or small circle f(t), t in degrees; ticks(t, k) gives the tick ends for Astrolog's 1/5/10-degree marks."""
    out = []
    for t in range(0, 360, step):
        out.append(sph.seg(f(t), f(t + step), colour))
        if ticks:
            k = 3 if t % 10 == 0 else (2 if t % 5 == 0 else 1)
            a, b = ticks(t, k)
            out.append(sph.seg(a, b, colour))
    return out


def horizon_parts(sph, xf, with_prime, houses):
    """Horizon (y = 0), spokes and, for Jyotish, the prime vertical and the meridian with house wedges.
    xf maps a true-horizon vector to the output frame (the Jyotish yaw)."""
    hz = lambda az, alt: xf((-math.cos(r(alt)) * math.cos(r(az)), math.sin(r(alt)), -math.cos(r(alt)) * math.sin(r(az))))
    sph.group("horizon", circle(sph, lambda t: hz(t, 0), C_WHITE, ticks=lambda t, k: (hz(t, -k / 2), hz(t, k / 2))))
    if with_prime:  # great circle through east, zenith, west: x = 0
        pv = lambda t, off=0.0: xf(unit((math.sin(r(off)), math.sin(r(t)), -math.cos(r(t)))))
        sph.group("prime_vertical", circle(sph, pv, C_GRAY, ticks=lambda t, k: (pv(t, -k / 2), pv(t, k / 2))))
    if houses is not None:  # meridian (z = 0) and whole-sign house wedges: half circles from north through the cusp to south
        md = lambda t, off=0.0: xf(unit((math.cos(r(t)), math.sin(r(t)), math.sin(r(off)))))
        segs = circle(sph, md, C_DKGREEN, ticks=lambda t, k: (md(t, -k / 2), md(t, k / 2)))
        n = xf((-1.0, 0.0, 0.0))
        for cusp in houses:  # cusp: true-frame vector of the ecliptic point
            u = unit((0.0, cusp[1], cusp[2]))
            pts = [xf((-math.cos(r(t)), math.sin(r(t)) * u[1], math.sin(r(t)) * u[2])) for t in range(0, 181)]
            segs += [sph.seg(a, b, C_DKGREEN) for a, b in zip(pts, pts[1:])]
        sph.group("meridian_houses", segs)
    sph.group("spokes", [sph.seg((0.0, 0.0, 0.0), hz(az, 0), c) for az, c in ((0, C_YELLOW), (90, C_RED), (180, C_BLUE), (270, C_GREEN))])
    return [{"kind": "direction", "text": t, "pos": rnd(tuple(1.1 * c for c in hz(az, alt)))}
            for t, az, alt in (("N", 0, 0), ("E", 90, 0), ("S", 180, 0), ("W", 270, 0), ("Zenith", 0, 90), ("Nadir", 0, -90))]


def zodiac(sph, wedges):
    """Ecliptic in 1-degree segments tagged with their sign, Astrolog's 1/5/10-degree ticks, and at each sign
    boundary either the full wedge pole to pole (Astrolog's look, Jyotish) or a +-12 deg tick (Babylonian)."""
    seg, tag = [], []
    for i in range(360):
        seg.append(sph.seg(sph.ecl(i, 0), sph.ecl(i + 1, 0), C_DKBLUE)); tag.append(i // 30)
        if i % 30:
            k = 3 if i % 10 == 0 else (2 if i % 5 == 0 else 1)
            seg.append(sph.seg(sph.ecl(i, -k / 2), sph.ecl(i, k / 2), C_DKBLUE)); tag.append(i // 30)
        elif wedges:
            for b in range(-90, 90):
                seg.append(sph.seg(sph.ecl(i, b), sph.ecl(i, b + 1), C_DKBLUE)); tag.append(i // 30 if -2 <= b < 2 else -1)
        else:
            seg.append(sph.seg(sph.ecl(i, -12), sph.ecl(i, 12), C_DKBLUE)); tag.append(-1)
    sph.group("zodiac", seg, sign=tag)


def sign_table():
    """Akkadian forms and glosses: modules/babylonian/data/signs.json when it is there and readable, else BAB_SIGNS."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "babylonian", "data", "signs.json")
    rows = [{"key": k, "akk": a, "gloss": g} for k, a, g in BAB_SIGNS]
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("signs", data) if isinstance(data, dict) else data
        if isinstance(items, dict):
            items = [dict(v, key=k) if isinstance(v, dict) else {"key": k} for k, v in items.items()]
        found = {}
        for it in items:
            key = it.get("key") or it.get("id")
            akk = it.get("akkadian") or it.get("akk") or it.get("logogram")
            gloss = it.get("gloss") or it.get("translation") or it.get("english")
            if key and isinstance(akk, str) and isinstance(gloss, str):
                gloss = re.sub(r"^The\s+", "", re.sub(r"\s*\(.*?\)", "", gloss)).strip()
                found[key] = (akk, gloss)
        if all(row["key"] in found for row in rows):
            return [{"key": row["key"], "akk": found[row["key"]][0], "gloss": found[row["key"]][1]} for row in rows], path
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return rows, None


def colour_table():
    """Per sign key: (land, colour, label_colour) from maps/skybox.json tables.babylonian_signs, else BAB_LANDS."""
    fallback = {k: (land, c, lc) for land, (keys, c, lc) in BAB_LANDS.items() for k in keys}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "maps", "skybox.json")
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)["tables"]["babylonian_signs"]["rows"]
        found = {r["key"]: (r["land"], r["colour"], r["label_colour"]) for r in rows}
        if all(k in found for k in fallback):
            return found
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return fallback


def sign_index(v):
    if isinstance(v, int):
        return v
    keys = [k for k, _, _ in BAB_SIGNS]
    return keys.index(v) if v in keys else None


def build(E):
    bab = E.get("tradition") == "babylonian"
    if bab:
        aya, sid_mode = E["zodiac"]["ayanamsa_deg"], E["zodiac"].get("sid_mode")
        fr = E["frame"]
        frame_known, eps = fr["frame_known"], fr["obliquity_deg"]
        P = E["positions"]
        bodies = [(n, n, P[n]["lon"], P[n].get("lat", 0.0)) for n in BAB_ORDER if n in P]
        ramc, lat = fr.get("ramc_deg"), fr.get("lat")
    else:
        aya, fr, frame_known = E["ayanamsa_deg"], E["frame"], "full"
        sid_mode = SID_MODES.get(E.get("ayanamsa"))
        eps, ramc, lat = fr["obliquity_deg"], fr["ramc_deg"], E["lat"]
        B = E.get("ecliptic_lat", {})
        bodies = [(src, dst, E["positions"][src]["lon"], B.get(src, 0.0)) for src, dst in JY_OBJECTS if src in E["positions"]]
        if fr.get("mc_lon") is not None:
            bodies.append(("MC", "MC", fr["mc_lon"], 0.0))
    if frame_known not in ("full", "place", "date"):
        raise SystemExit(f"frame_known {frame_known!r}: expected full, place or date")
    if frame_known != "date" and (ramc is None or lat is None):
        raise SystemExit(f"frame {frame_known} needs frame.ramc_deg and the latitude")

    yaw, notes = 0.0, []
    if frame_known == "date":
        sun = next(b for b in bodies if b[0] == "Sun")
        pole, X = (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)  # ecliptic north up; the Sun's longitude at the east point
        Y = cross(pole, X)
        ls = r(sun[2])
        lon0 = tuple(math.cos(ls) * x - math.sin(ls) * y for x, y in zip(X, Y))
        lon90 = cross(pole, lon0)
        xf = lambda v: v
    else:
        hv = lambda lo, be: horizon_vec(lo, be, aya, eps, ramc, lat)
        if not bab and "Asc" in E["positions"]:  # Jyotish: lagna due east, as dw2json.py does
            a = hv(E["positions"]["Asc"]["lon"], 0.0)
            yaw = math.atan2(a[2], a[0]) - math.atan2(-1.0, 0.0)
        xf = lambda v: yaw_about_y(v, yaw)
        lon0, lon90, pole = xf(hv(0, 0)), xf(hv(90, 0)), xf(hv(0, 90))
    sph = Sphere(lon0, lon90, pole, aya, eps)

    # groups: equator and the Paths (Babylonian), horizon furniture when a place is known, the zodiac
    labels = []
    if bab:
        sph.group("equator", circle(sph, lambda t: sph.equ(t, 0.0), C_PURPLE, step=2))
        sph.group("path_anu_enlil", circle(sph, lambda t: sph.equ(t, PATH_DEC), C_LTGRAY, step=2))
        sph.group("path_anu_ea", circle(sph, lambda t: sph.equ(t, -PATH_DEC), C_LTGRAY, step=2))
    if frame_known != "date":
        cusps = None if bab else [hv(k * 30, 0) for k in range(12)]
        labels += horizon_parts(sph, xf, with_prime=not bab, houses=cusps)
    zodiac(sph, wedges=not bab)

    # objects
    objects = []
    for src, name, lon, beta in bodies:
        o = {"name": name, "lon": round(lon, 5), "lat": round(beta, 5), "pos": rnd(sph.ecl(lon, beta)),
             "sign": int(lon // 30) % 12, "deg_in_sign": round(lon % 30, 4)}
        if bab:
            p = P[src]
            signs = [sign_index(s) for s in p.get("signs", [])] or [o["sign"]]
            o.update({"god": GODS[src], "writing": WRITING[src], "sign_key": BAB_SIGNS[o["sign"]][0],
                      "akkadian": p.get("akkadian"), "sign_uncertain": bool(p.get("sign_uncertain", False)),
                      "signs": signs, "retro": bool(p.get("retro", False))})
            if p.get("lon_range"):
                o["lon_range"] = [round(v, 5) for v in p["lon_range"]]
        else:
            o["sign_name"] = SIGNS[o["sign"]]
            o["sign_uncertain"] = False
            if name not in ("MC",):
                o["nakshatra"], o["pada"] = NAKS[int(lon // (360 / 27)) % 27], int((lon % (360 / 27)) // (360 / 108)) + 1
            if src in E["positions"]:
                o["retro"] = bool(E["positions"][src].get("retro", False))
        objects.append(o)

    # the Moon's range over the window the birth can lie in (null when the time, so the position, is known)
    moon_range = None
    if bab and P.get("Moon", {}).get("lon_range"):
        lo, hi = P["Moon"]["lon_range"]
        span = (hi - lo + 180) % 360 - 180  # signed (the Moon is never retrograde, but keep the direction)
        if span < 0:
            lo, hi, span = hi, lo, -span
        if span > 0.01:
            mb = P["Moon"].get("lat", 0.0)
            n = max(8, int(span / 0.5))
            signs = []
            for t in range(n + 1):
                k = int(((lo + span * t / n) % 360) // 30)
                if k not in signs:
                    signs.append(k)
            moon_range = {"lon_lo": round(lo, 5), "lon_hi": round(hi, 5), "span_deg": round(span, 4), "signs": signs,
                          "sign_uncertain": len(signs) > 1, "lat": round(mb, 5),
                          "arc": [rnd(sph.ecl((lo + span * t / n) % 360, mb)) for t in range(n + 1)]}

    normal_stars = []
    for s in E.get("normal_stars") or []:
        if s.get("lon") is None or s.get("lat") is None:
            normal_stars.append({"id": s.get("id"), "name": s.get("name"), "gloss": s.get("gloss"), "missing": True})
            continue
        normal_stars.append({"id": s.get("id"), "name": s.get("name"), "gloss": s.get("gloss"), "lon": round(s["lon"], 5),
                             "lat": round(s["lat"], 5), "mag": s.get("mag"), "sign": int(s["lon"] // 30) % 12,
                             "pos": rnd(sph.ecl(s["lon"], s["lat"]))})

    sign_names = sign_table()[0] if bab else [{"key": n, "akk": None, "gloss": n} for n in SIGNS]
    if bab:
        cols = colour_table()
        sign_names = [dict(row, land=cols[row["key"]][0], colour=cols[row["key"]][1], label_colour=cols[row["key"]][2])
                      for row in sign_names]
    for k in range(12):
        lab = {"kind": "sign", "text": sign_names[k]["akk"] if bab else SIGNS[k], "index": k,
               "pos": rnd(sph.ecl(k * 30 + 15, 10.5))}
        if bab:
            lab["gloss"] = sign_names[k]["gloss"]
        labels.append(lab)
    if bab:
        # Path labels just north of each Path, on the near side of the sphere (the camera looks east, -z)
        face = (0.0, 0.0, -1.0)
        ra_face = d(math.atan2(dot(face, sph.eq90), dot(face, sph.eq0)))
        for text, dec in (("Path of Enlil", PATH_DEC + 4), ("Path of Anu", 4.0), ("Path of Ea", -PATH_DEC + 4)):
            labels.append({"kind": "path", "text": text, "pos": rnd(sph.equ(ra_face + 150, dec))})

    out = {
        "source": "sphere.py (route (c)) from the %s engine JSON" % ("Babylonian" if bab else "Jyotish"),
        "frame": "visualizer: +y up, east -z, south +x, west +z; unit sphere; " + (
            "ecliptic north up, the Sun at the east point (-z), no horizon" if frame_known == "date" else
            "horizon is y = 0" + ("; lagna turned to the east point" if yaw else "")),
        "tradition": "babylonian" if bab else "jyotish",
        "frame_known": frame_known,
        "conventional": frame_known != "full",
        "sid_mode": sid_mode,
        "zodiac_name": E["zodiac"].get("name") if bab else "sidereal %s" % E.get("ayanamsa", ""),
        "ayanamsa_deg": round(aya, 6),
        "obliquity_deg": round(eps, 6),
        "align_yaw_deg": round(d(yaw), 3) + 0.0,
        "colours": COLOURS,
        "vertices": sph.verts,
        "groups": sph.groups,
        "objects": objects,
        "ecliptic": {"pole": rnd(sph.pole, 6), "lon0": rnd(sph.lon0, 6), "lon90": rnd(sph.lon90, 6), "fitted_from": "computed"},
        "celestial_pole": rnd(sph.ncp, 6),
        "labels": labels,
        "sign_names": sign_names,
        "notes": notes,
    }
    if frame_known != "date":
        sun = next((o for o in objects if o["name"] == "Sun"), None)
        out["sun_altitude_deg"] = round(d(math.asin(max(-1, min(1, sun["pos"][1])))), 3) if sun else None
        out["ramc_deg"], out["lat"] = ramc, lat
    if bab:
        b = E.get("birth") or {}
        out["chart"] = {"name": E.get("name"), "input_level": E.get("input_level"), "date": b.get("date"),
                        "time": b.get("time"), "tz": b.get("tz"), "lat": b.get("lat"), "lon": b.get("lon"),
                        "window": E.get("window")}
        out["moon_range"] = moon_range
        out["normal_stars"] = normal_stars
        out["paths"] = {"enlil": [PATH_DEC, 90.0], "anu": [-PATH_DEC, PATH_DEC], "ea": [-90.0, -PATH_DEC], "approximate": True,
                        "note": "declination bands; MUL.APIN defines the Paths by rising points on the horizon"}
    else:
        asc = E["positions"].get("Asc")
        out["chart"] = {"name": E.get("name"), "local": E.get("birth_local"), "utc": E.get("birth_utc"),
                        "lat": E.get("lat"), "lon": E.get("lon")}
        out["lagna"] = {"lon": asc["lon"], "name": SIGNS[int(asc["lon"] // 30)]} if asc else None
        out["asc_azimuth_deg"] = fr.get("asc_azimuth_deg")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    with open(argv[0], encoding="utf-8") as f:
        E = json.load(f)
    out = build(E)
    with open(argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
    nseg = sum(len(g["segments"]) for g in out["groups"])
    mr = out.get("moon_range")
    print(f"{argv[1]}: {out['tradition']}, frame {out['frame_known']}, {len(out['vertices'])} vertices, {nseg} segments, "
          f"{len(out['objects'])} objects, {sum(1 for s in out.get('normal_stars', []) if not s.get('missing'))} normal stars"
          + (f", moon range {mr['lon_lo']:.2f}..{mr['lon_hi']:.2f} signs {mr['signs']}" if mr else "")
          + (f", Sun altitude {out['sun_altitude_deg']:.2f}" if out.get("sun_altitude_deg") is not None else "")
          + (f", yaw {out['align_yaw_deg']}" if out["align_yaw_deg"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
