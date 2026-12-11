"""Prototype (route (c) of docs/visualizer/astrofait-render.md): build the armillary sphere JSON
directly from engine positions (babdrv output), without Astrolog, in the Babylonian tradition.

  python3 babsphere.py pos.json out.json

frame_known: "full"  (date, time, place): true horizon frame, no lagna rotation;
             "place" (date and place, no time): horizon frame at a conventional local noon;
             "date"  (date only): ecliptic-up, Sun at the east point (-z), no horizon.
Output keeps the fields armillary.html already reads (vertices, groups, objects, ecliptic,
celestial_pole, labels) and adds tradition, frame_known, normal_stars, paths, moon_range.
"""
import json, math, sys

SIGNS = [("LU.HUN.GA", "Hired Man"), ("MUL", "Stars"), ("MASH.TAB.BA", "Twins"), ("ALLA", "Crab"),
         ("UR.GU.LA", "Lion"), ("AB.SIN", "Furrow"), ("ZI.BA.AN.NA", "Scales"), ("GIR.TAB", "Scorpion"),
         ("PA.BIL.SAG", "Pabilsag"), ("SUHUR.MASH", "Goat-fish"), ("GU", "Great One"), ("zib.me", "Tails")]
SIGNS_U = ["LÚ.ḪUN.GÁ", "MUL", "MAŠ.TAB.BA", "ALLA", "UR.GU.LA", "AB.SÍN", "ZI.BA.AN.NA", "GÍR.TAB",
           "PA.BIL.SAG", "SUḪUR.MÁŠ", "GU", "zib.me"]
GODS = {"Sun": "Šamaš", "Moon": "Sîn", "Mercury": "Nabû", "Venus": "Ištar", "Mars": "Nergal",
        "Jupiter": "Marduk", "Saturn": "Ninurta"}
NORMAL = {"etPsc": "Cord of the Fishes", "beAri": "Front of the Hired Man", "alAri": "Rear of the Hired Man",
          "etTau": "Bristle", "alTau": "Jaw of the Bull", "beTau": "Northern horn of the Bull",
          "zeTau": "Southern horn of the Bull", "etGem": "Front of the Twins' feet", "muGem": "Rear of the Twins' feet",
          "gaGem": "Twin star near the Shepherd", "alGem": "Front Twin", "beGem": "Rear Twin",
          "etCnc": "Front of the Crab, north", "thCnc": "Front of the Crab, south", "gaCnc": "Rear of the Crab, north",
          "deCnc": "Rear of the Crab, south", "epLeo": "Head of the Lion", "alLeo": "The King",
          "rhLeo": "Small star 4 cubits behind the King", "thLeo": "Rump of the Lion",
          "beVir": "Single star in front of the Furrow", "gaVir": "gamma Virginis", "alVir": "Bright star of the Furrow",
          "al-2Lib": "Southern part of the Scales", "beLib": "Northern part of the Scales",
          "deSco": "Middle of the Scorpion's head", "be-1Sco": "Upper part of the Scorpion's head",
          "alSco": "Breast of the Scorpion", "thOph": "theta Ophiuchi", "beCap": "Horn of the Goat-fish",
          "gaCap": "Front of the Goat-fish", "deCap": "Rear of the Goat-fish"}
PATH_DEC = 17.0  # approximate declination edge of the Path of Anu (MUL.APIN defines the paths by rising points)

r, d = math.radians, math.degrees
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
unit = lambda u: tuple(c / math.sqrt(dot(u, u)) for c in u)
rnd = lambda v: [round(c, 5) for c in v]


def horizon_vec(lon_s, beta, aya, eps, ramc, lat):
    """sidereal ecliptic (lon, beta) -> visualizer vector (x south, y up, z west) for the sky with this RAMC at lat."""
    lam, b, e, rm, p = r(lon_s + aya), r(beta), r(eps), r(ramc), r(lat)
    ra = math.atan2(math.sin(lam) * math.cos(e) - math.tan(b) * math.sin(e), math.cos(lam))
    dec = math.asin(math.sin(b) * math.cos(e) + math.cos(b) * math.sin(e) * math.sin(lam))
    h = rm - ra
    alt = math.asin(math.sin(p) * math.sin(dec) + math.cos(p) * math.cos(dec) * math.cos(h))
    az = math.atan2(-math.cos(dec) * math.sin(h), math.sin(dec) * math.cos(p) - math.cos(dec) * math.sin(p) * math.cos(h))
    return (-math.cos(alt) * math.cos(az), math.sin(alt), -math.cos(alt) * math.sin(az))


def main():
    P = json.load(open(sys.argv[1]))
    aya, eps, B = P["ayanamsa"], P["obliquity"], P["bodies"]
    exact = P["window"][0] == P["window"][1]
    frame_known = "full" if ("place" in P and exact) else ("place" if "place" in P else "date")
    if frame_known == "date":
        pole, X = (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)     # ecliptic north up; Sun's longitude at the east point
        Y = cross(pole, X)
        ls = r(B["Sun"]["lon"])
        lon0 = tuple(math.cos(-ls) * x + math.sin(-ls) * y for x, y in zip(X, Y))
        lon90 = cross(pole, lon0)
    else:
        pl = P["place"]
        hv = lambda lo, be: horizon_vec(lo, be, aya, eps, pl["ramc"], pl["lat"])
        lon0, lon90, pole = unit(hv(0, 0)), unit(hv(90, 0)), unit(hv(0, 90))
    ecl = lambda lon, beta: tuple(math.cos(r(beta)) * (math.cos(r(lon)) * a + math.sin(r(lon)) * b) + math.sin(r(beta)) * c
                                  for a, b, c in zip(lon0, lon90, pole))
    ncp = ecl(90 - aya, 90 - eps)                 # north celestial pole: tropical lon 90, lat 90 - eps
    E0 = ecl(-aya, 0)                             # vernal equinox
    E90 = cross(ncp, E0)
    equ = lambda ra, dec: tuple(math.cos(r(dec)) * (math.cos(r(ra)) * a + math.sin(r(ra)) * b) + math.sin(r(dec)) * c
                                for a, b, c in zip(E0, E90, ncp))

    verts, vindex, colours = [], {}, ["#ffffff"]
    def vid(p):
        q = tuple(round(c, 4) for c in p)
        if q not in vindex:
            vindex[q] = len(verts); verts.append(list(q))
        return vindex[q]
    groups = []
    # ecliptic with sign tags, 1-degree segments, 5/10-degree ticks, 12 boundary ticks across the band
    seg, tag = [], []
    for i in range(360):
        seg.append([vid(ecl(i, 0)), vid(ecl(i + 1, 0)), 0]); tag.append(i // 30)
        k = 3 if i % 10 == 0 else (2 if i % 5 == 0 else 1)
        if i % 30:
            seg.append([vid(ecl(i, -k / 2)), vid(ecl(i, k / 2)), 0]); tag.append(i // 30)
        else:
            seg.append([vid(ecl(i, -12)), vid(ecl(i, 12)), 0]); tag.append(-1)
    groups.append({"name": "zodiac", "segments": seg, "sign": tag})
    # celestial equator and the three Paths' boundaries (declination +-PATH_DEC)
    for name, dec in (("equator", 0.0), ("path_anu_enlil", PATH_DEC), ("path_anu_ea", -PATH_DEC)):
        groups.append({"name": name, "segments": [[vid(equ(a, dec)), vid(equ(a + 2, dec)), 0] for a in range(0, 360, 2)]})
    if frame_known != "date":
        hz = [[vid((math.cos(r(a)), 0, math.sin(r(a)))), vid((math.cos(r(a + 1)), 0, math.sin(r(a + 1)))), 0] for a in range(360)]
        groups.append({"name": "horizon", "segments": hz})
        groups.append({"name": "spokes", "segments": [[vid((0, 0, 0)), vid(p), 0] for p in ((-1, 0, 0), (0, 0, -1), (1, 0, 0), (0, 0, 1))]})

    objects = [{"name": n, "god": GODS[n], "lon": b["lon"], "lat": b["lat"], "pos": rnd(ecl(b["lon"], b["lat"])),
                "sign": int(b["lon"] // 30), "deg_in_sign": round(b["lon"] % 30, 2),
                "sign_uncertain": int(b["lon_lo"] // 30) != int(b["lon_hi"] // 30)} for n, b in B.items()]
    m = B["Moon"]; lo, hi = m["lon_lo"], m["lon_hi"]
    span = (hi - lo) % 360
    moon_range = None
    if span > 0.01:
        moon_range = {"lon_lo": lo, "lon_hi": hi, "signs": sorted({int(((lo + span * t / 20) % 360) // 30) for t in range(21)}),
                      "arc": [rnd(ecl((lo + span * t / 48) % 360, m["lat"])) for t in range(49)]}
    stars = []
    for s in P["stars"]:
        if s.get("missing"):
            stars.append({"id": s["id"], "gloss": NORMAL[s["id"]], "missing": True}); continue
        stars.append({"id": s["id"], "name": s["name"], "gloss": NORMAL[s["id"]], "lon": s["lon"], "lat": s["lat"],
                      "mag": s["mag"], "pos": rnd(ecl(s["lon"], s["lat"]))})
    labels = [{"kind": "sign", "text": SIGNS_U[k], "gloss": SIGNS[k][1], "index": k, "pos": rnd(ecl(k * 30 + 15, 10.5))} for k in range(12)]
    if frame_known != "date":
        for t, p in (("N", (-1.1, 0, 0)), ("E", (0, 0, -1.1)), ("S", (1.1, 0, 0)), ("W", (0, 0, 1.1)), ("Zenith", (0, 1.1, 0))):
            labels.append({"kind": "direction", "text": t, "pos": list(p)})
    out = {"source": "babsphere.py prototype from Swiss Ephemeris (AstroFAIT sources), mode %d %s" % (P["sid_mode"], P["sid_name"]),
           "frame": "visualizer: +y up, east -z, south +x, west +z; unit sphere" + ("; ecliptic north up, Sun at -z" if frame_known == "date" else "; horizon y = 0"),
           "tradition": "babylonian", "frame_known": frame_known, "sid_mode": P["sid_mode"], "ayanamsa_deg": round(aya, 4),
           "align_yaw_deg": 0.0, "colours": colours, "vertices": verts, "groups": groups, "objects": objects,
           "ecliptic": {"pole": rnd(pole), "lon0": rnd(lon0), "lon90": rnd(lon90), "fitted_from": "computed"},
           "celestial_pole": rnd(ncp) if frame_known != "date" else None, "celestial_pole_vec": rnd(ncp),
           "labels": labels, "normal_stars": stars, "moon_range": moon_range,
           "moon_illum": P["moon_illum"],
           "paths": {"enlil": [PATH_DEC, 90], "anu": [-PATH_DEC, PATH_DEC], "ea": [-90, -PATH_DEC], "approximate": True},
           "sign_names": [{"akk": SIGNS_U[k], "gloss": SIGNS[k][1]} for k in range(12)], "notes": []}
    if "place" in P:
        out["place"] = P["place"]
    json.dump(out, open(sys.argv[2], "w"), separators=(",", ":"), ensure_ascii=False)
    print(f"{sys.argv[2]}: frame_known={frame_known}, {len(verts)} vertices, {sum(len(g['segments']) for g in groups)} segments, "
          f"{len(objects)} bodies, {sum(1 for s in stars if not s.get('missing'))} normal stars, moon range {None if not moon_range else [round(lo,2), round(hi,2), moon_range['signs']]}")
    # check: longitudes read back from the basis
    for o in objects:
        q = o["pos"]; lo2 = d(math.atan2(dot(q, lon90), dot(q, lon0))) % 360
        assert abs((lo2 - o["lon"] + 180) % 360 - 180) < 0.01, (o["name"], lo2, o["lon"])
    if frame_known == "full":
        alt_sun = d(math.asin(objects[0]["pos"][1])); print(f"  Sun altitude {alt_sun:.2f} deg")


main()
