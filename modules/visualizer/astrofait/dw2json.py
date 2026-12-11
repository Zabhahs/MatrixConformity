"""Convert an Astrolog/AstroFAIT chart-sphere Daedalus wireframe (-XX -X3) into a JSON line set.

The wireframe is a list of 3D line segments with colour changes (xdevice.cpp WriteWire). This
script sorts them back into the parts WireChartSphere (xdevice.cpp:2291) draws, in its order:

  horizon (White), prime vertical (Gray), meridian and house wedges (DkGreen),
  ecliptic and sign wedges (DkBlue), sign labels, house labels, direction spokes and letters,
  extra stars (-XU, three-segment WireSpot dots), then per object its glyph and an octahedron marker,
  then aspect lines, then the centre marker.

The horizon, prime vertical, house wedges and direction letters are optional (a sphere drawn with
-YRZ 1 1 1 1 -XC or -YXe has none of them). The sphere radius is the median point length of the
first sphere part in the file; the ecliptic frame is fitted from the ecliptic circle itself
(WireChartSphere draws it first in DkBlue, in 1-degree steps from longitude 0 of the chart's zodiac,
xdevice.cpp:2436-2455), so no object longitudes are needed; --lon only checks the objects.

Output frame is the visualizer's (docs/visualizer/skybox.md section 3): +y up, east -z, south +x,
unit radius, rotated about +y so the Ascendant marker lies exactly at the east point (0, 0, -1)
behind the soul. Astrolog's own frame is x = r cos(alt) sin(270-azi), y = r cos(alt) cos(270-azi),
z = -r sin(alt) with azimuth 0 = north, 90 = east (xdevice.cpp:2239-2254, data.cpp:399), where the
callers pass negative alt for points above the horizon (the zenith label is drawn at alt -90,
xdevice.cpp:2512-2517), so +z is up.

Library: parse_text() / parse() and convert() are what chart_sphere.py (the per-subject chart sphere the
server puts in scene.armillary) runs; this file is also the command-line converter.

Example (Astrolog built headless by build.sh, see docs/visualizer/astrofait-render.md):
  astrolog -qa 1 1 1990 12:00 8W 122.3W 47.6N -s Lahiri -c 14 \
      -R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South Ascendant Midheaven \
      -XX -X3 -Xo sphere.dw
  python3 dw2json.py sphere.dw sphere.json --objects Sun Moon Mercury Venus Mars Jupiter Saturn \
      Rahu Ketu Asc MC

Babylonian (render.sh BAB=1: -s 0.124546, the seven bodies, the Normal Stars with -XU -YRU0):
  python3 dw2json.py sphere_bab.dw sphere_bab.json --tradition babylonian --lat 47.6 \
      --objects Sun Moon Mercury Venus Mars Jupiter Saturn --stars etPsc beAri ...
"""
import argparse, json, math

# Astrolog's 16 colours by name (data.cpp:563 szColor, xdata.cpp:154 rgbbmpDef); "Maize" is how
# WriteWire names Orange (xdevice.cpp:1565).
PALETTE = {"Black": "#000000", "Maroon": "#7f0000", "DkGreen": "#007f00", "Orange": "#7f7f00",
           "Maize": "#7f7f00", "DkBlue": "#00007f", "Purple": "#7f007f", "DkCyan": "#007f7f",
           "LtGray": "#bfbfbf", "Gray": "#7f7f7f", "Red": "#ff0000", "Green": "#00ff00",
           "Yellow": "#ffff00", "Blue": "#0000ff", "Magenta": "#ff00ff", "Cyan": "#00ffff",
           "White": "#ffffff"}
SPHERE_PART = {"White": "horizon", "Gray": "prime_vertical", "DkGreen": "meridian_houses",
               "DkBlue": "zodiac"}
SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrischika",
         "Dhanu", "Makara", "Kumbha", "Meena"]
# Babylonian sign names: the same table as sphere.py (modules/babylonian/data/signs.json, else its fallback)
try:
    try:
        from .sphere import sign_table as _sign_table  # imported as visualizer.astrofait.dw2json
    except ImportError:
        from sphere import sign_table as _sign_table   # run as a script from this folder
    _rows = _sign_table()[0]
except ImportError:
    _rows = [{"akk": a, "gloss": g} for a, g in zip(
        ["LÚ.ḪUN.GÁ", "MUL.MUL", "MAŠ.TAB.BA.GAL.GAL", "AL.LUL", "UR.GU.LA", "AB.SÍN", "ZI.BA.AN.NA", "GÍR.TAB",
         "PA.BIL.SAG", "SUḪUR.MÁŠ", "GU.LA", "KUN.MEŠ"],
        ["Hireling", "Stars", "Great Twins", "Crab", "Lion", "Furrow", "Scales", "Scorpion", "Pabilsag", "Goat-fish",
         "Great One", "Tails"])]
AKK_SIGNS = [r["akk"] for r in _rows]
AKK_GLOSS = [r["gloss"] for r in _rows]
DIRS = ["N", "E", "S", "W", "Zenith", "Nadir"]  # xdevice.cpp:2497-2518, rgszDir order


def parse_text(text):
    """Daedalus wireframe text -> [(colour, (x1, y1, z1), (x2, y2, z2))]."""
    segs, colour = [], "White"
    lines = text.split("\n")
    if not lines or lines[0].strip() != "DW#":
        raise ValueError("not a Daedalus wireframe")
    for ln in lines[2:]:
        p = ln.split()
        if not p:
            continue
        if p[0][0].isalpha():
            if p[0] == "Rgb":
                colour = "#%02x%02x%02x" % tuple(int(v) for v in p[1:4])
            elif p[0] == "GrayN":
                colour = "#%02x%02x%02x" % ((int(p[1]),) * 3)
            else:
                colour = p[0]
            continue
        v = [int(t) for t in p]
        if len(v) != 6:
            raise ValueError("wireframe line with %d numbers, expected 6" % len(v))
        segs.append((colour, tuple(v[:3]), tuple(v[3:])))
    if not segs:
        raise ValueError("empty wireframe")
    return segs


def parse(path):
    with open(path) as f:
        return parse_text(f.read())


def norm(p):
    return math.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2)


def is_spot(run, i):
    """WireSpot (xdevice.cpp:1616), the dot WireStar draws for an extra star: three unit-length segments
    along x, y and z through one centre, in one colour (GrayN brightness)."""
    if i + 3 > len(run):
        return None
    (c0, a0, b0), (c1, a1, b1), (c2, a2, b2) = run[i:i + 3]
    if not (c0 == c1 == c2):
        return None
    ctr = (a0[0] + 1, a0[1], a0[2])
    ok = (b0 == (ctr[0] + 1, ctr[1], ctr[2]) and a1 == (ctr[0], ctr[1] - 1, ctr[2]) and b1 == (ctr[0], ctr[1] + 1, ctr[2])
          and a2 == (ctr[0], ctr[1], ctr[2] - 1) and b2 == (ctr[0], ctr[1], ctr[2] + 1))
    return ctr if ok else None


def sphere_radius(segs):
    """Median point length of the first sphere part in the file (the horizon when it is drawn, else the
    prime vertical, the house wedges or the ecliptic): the start points of its first 300 segments."""
    i0 = next((i for i, s in enumerate(segs) if s[0] in SPHERE_PART), None)
    if i0 is None:
        raise ValueError("no sphere part (horizon, prime vertical, houses or ecliptic) in the wireframe: "
                         "not a chart sphere (-XX -X3)")
    c0 = segs[i0][0]
    lengths = sorted(norm(s[1]) for s in segs[i0:i0 + 300] if s[0] == c0)
    return lengths[len(lengths) // 2]


def ecliptic_chain(zod):
    """The ecliptic's 361 points (longitude 0, 1, ..., 360) from the DkBlue sphere segments in file order: the
    main line is the run of segments each starting where the previous one ended; ticks end on it but start off it."""
    if not zod:
        return None
    pts = [zod[0][1], zod[0][2]]
    for _, a, b in zod[1:]:
        if len(pts) == 361:
            break
        if a == pts[-1]:
            pts.append(b)
    return pts if len(pts) == 361 else None


def is_octahedron(run, i):
    """WireOctahedron (xdevice.cpp:1652) writes 12 segments: corner->(c, z-r), corner->(c, z+r), edge."""
    if i + 12 > len(run):
        return None
    s = run[i:i + 12]
    if len({c for c, _, _ in s}) != 1:
        return None
    a = s[0][2]
    b = s[1][2]
    if not (a[0] == b[0] and a[1] == b[1] and a[2] < b[2]):
        return None
    for k in range(4):
        if s[3 * k][2] != a or s[3 * k + 1][2] != b:
            return None
    r = (b[2] - a[2]) // 2
    return (a[0], a[1], a[2] + r), r


def convert(segs, objects, lons=None, lat=None, digits=4, align=True, keep_glyphs=False, tradition=None,
            stars=(), ayanamsa=None, obliquity=None):
    """Parsed wireframe segments (parse / parse_text) -> the sphere object (see the module docstring).

    objects: names of the drawn objects in Astrolog's object order; lons: {name: sidereal longitude}
    for the longitude check (and the ecliptic fit when the ecliptic circle is not drawn); lat: birth
    latitude, for the celestial pole; align: turn the sphere so the Asc marker lies due east;
    tradition: "jyotish" or "babylonian" (sign names; babylonian never aligns and writes tradition,
    frame_known and the object longitudes); stars: Bayer ids of extra stars drawn with -XU -YRU0;
    ayanamsa with obliquity: the celestial pole from the ecliptic instead of from lat. Raises
    ValueError on a wireframe that is not a chart sphere with these objects."""
    names = list(objects)
    lons = dict(lons or {})
    bab = tradition == "babylonian"
    if bab:
        align = False

    zr = sphere_radius(segs)
    tol = max(4.0, 0.0015 * zr)  # integer rounding only; glyph strokes near the poles come close

    def on_sphere(p):
        return abs(norm(p) - zr) < tol

    parts = {k: [] for k in SPHERE_PART.values()}
    parts["spokes"] = []
    parts["aspects"] = []
    glyph_runs = []   # (phase, colour, [segments])
    markers = []      # (centre, r, colour)
    spots = []        # (centre, colour) of extra stars
    phase = "sphere"
    i = 0
    while i < len(segs):
        c, a, b = segs[i]
        if phase in ("sphere",) and on_sphere(a) and on_sphere(b) and c in SPHERE_PART:
            parts[SPHERE_PART[c]].append((c, a, b))
            i += 1
            continue
        if (a == (0, 0, 0) and on_sphere(b)) or (b == (0, 0, 0) and on_sphere(a)):
            parts["spokes"].append((c, a, b))
            phase = "dirs"
            i += 1
            continue
        spot = is_spot(segs, i)
        if spot and not markers:
            spots.append((spot, c))
            phase = "stars"
            i += 3
            continue
        octa = is_octahedron(segs, i)
        if octa:
            markers.append((octa[0], octa[1], segs[i][0]))
            phase = "objects"
            i += 12
            continue
        centres = {m[0] for m in markers}
        if phase == "objects" and a in centres and b in centres:
            parts["aspects"].append((c, a, b))
            i += 1
            continue
        # Glyph stroke: same z (gi.zDefault) for both ends. Start a new run on colour or z change,
        # or on a jump of more than a glyph size from the run so far.
        if glyph_runs and glyph_runs[-1][1] == c and glyph_runs[-1][2][-1][1][2] == a[2]:
            last = glyph_runs[-1][2]
            cx = sum(s[1][0] for s in last) / len(last)
            cy = sum(s[1][1] for s in last) / len(last)
            if abs(a[0] - cx) + abs(a[1] - cy) < 0.06 * zr:
                last.append((c, a, b))
                i += 1
                continue
        if phase == "sphere":
            phase = "labels"
        glyph_runs.append((phase, c, [(c, a, b)]))
        i += 1

    # The last marker is the centre point (xdevice.cpp:2606).
    centre = markers.pop() if markers and markers[-1][0] == (0, 0, 0) else None
    obj_markers = markers
    if len(obj_markers) != len(names):
        raise ValueError(f"found {len(obj_markers)} object markers, objects names {len(names)}")

    # Align: turn about the vertical so the Asc marker sits due east.
    def to_frame(p, yaw=0.0):
        # Astrolog (x, y, z) -> visualizer (x=south, y=up, z=west), unit radius.
        x, y, z = p[0] / zr, p[2] / zr, p[1] / zr
        cy, sy = math.cos(yaw), math.sin(yaw)
        d = digits
        return (round(cy * x + sy * z, d), round(y, d), round(-sy * x + cy * z, d))

    yaw = 0.0
    asc_i = next((k for k, n in enumerate(names) if n.lower() in ("asc", "ascendant", "lagna")), None)
    asc_azimuth = None
    if asc_i is not None:
        ax, _, az = to_frame(obj_markers[asc_i][0])
        # azimuth in the visualizer frame, 0 = north (-x), 90 = east (-z)
        asc_azimuth = math.degrees(math.atan2(-az, -ax)) % 360
        if align:
            # rotate so (ax, az) maps to (0, -|.|): yaw = angle from current to east
            cur = math.atan2(az, ax)
            yaw = cur - math.atan2(-1.0, 0.0)

    colours = {}

    def cidx(c):
        hexc = PALETTE.get(c, c)
        if hexc not in colours:
            colours[hexc] = len(colours)
        return colours[hexc]

    vert_index, vertices = {}, []

    def vid(p):
        q = to_frame(p, yaw)
        if q not in vert_index:
            vert_index[q] = len(vertices)
            vertices.append(list(q))
        return vert_index[q]

    # Ecliptic frame from two objects of known sidereal longitude: point(lon, beta) =
    # cos(beta) (cos(lon) X + sin(lon) Y) + sin(beta) P.
    known = [(names.index(n), lons[n]) for n in names if n in lons]
    dot = lambda u, v: sum(p * q for p, q in zip(u, v))
    cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    unit = lambda u: tuple(c / math.sqrt(dot(u, u)) for c in u)
    ecl, lon_check, X, Y, P = None, [], None, None, None
    chain = ecliptic_chain(parts["zodiac"])
    if chain:
        # The ecliptic circle itself: pole from the cross products of points 90 deg apart, longitude 0 as the mean of
        # every point turned back by its longitude about the pole (the wireframe's integer rounding averages out).
        E = [unit(to_frame(p, yaw)) for p in chain[:360]]
        acc = [0.0, 0.0, 0.0]
        for k in range(360):
            acc = [s + t for s, t in zip(acc, cross(E[k], E[(k + 90) % 360]))]
        P = unit(acc)
        acc = [0.0, 0.0, 0.0]
        for k, q in enumerate(E):
            ca, sa = math.cos(math.radians(-k)), math.sin(math.radians(-k))
            pq, dq = cross(P, q), dot(P, q)
            v = [q[j] * ca + pq[j] * sa + P[j] * dq * (1 - ca) for j in range(3)]
            acc = [s + t - P[j] * dot(v, P) for j, (s, t) in enumerate(zip(acc, v))]
        X = unit(acc)
        Y = cross(P, X)
        ecl = {"pole": [round(c, 6) for c in P], "lon0": [round(c, 6) for c in X], "lon90": [round(c, 6) for c in Y],
               "fitted_from": "zodiac circle"}
    # Without the ecliptic circle: fit from objects that lie on the ecliptic by definition (Asc, Sun, nodes).
    on_ecl = [kl for kl in known if names[kl[0]].lower() in ("asc", "ascendant", "lagna", "sun", "rahu", "ketu", "node")]
    if len(on_ecl) >= 2:
        known_fit = on_ecl
    else:
        known_fit = known
    if ecl is None and len(known_fit) >= 2:
        # pick the pair farthest apart in longitude (best conditioned)
        best = max(((i, j) for i in range(len(known_fit)) for j in range(i + 1, len(known_fit))),
                   key=lambda ij: abs(math.sin(math.radians(known_fit[ij[0]][1] - known_fit[ij[1]][1]))))
        (ia, la), (ib, lb) = known_fit[best[0]], known_fit[best[1]]
        U = to_frame(obj_markers[ia][0], yaw)
        W = to_frame(obj_markers[ib][0], yaw)
        U = unit(U)
        P = unit(cross(U, W))
        if math.sin(math.radians(lb - la)) < 0:
            P = tuple(-c for c in P)
        V = cross(P, U)
        ca, sa = math.cos(math.radians(-la)), math.sin(math.radians(-la))
        X = tuple(ca * u + sa * v for u, v in zip(U, V))
        Y = cross(P, X)
        ecl = {"pole": [round(c, 6) for c in P], "lon0": [round(c, 6) for c in X], "lon90": [round(c, 6) for c in Y],
               "fitted_from": [names[ia], names[ib]]}
        notes_fit = "ecliptic circle not found; ecliptic fitted from objects"
    else:
        notes_fit = None

    def lonlat(q):
        q = unit(q)
        return math.degrees(math.atan2(dot(q, Y), dot(q, X))) % 360, math.degrees(math.asin(max(-1, min(1, dot(q, P)))))
    if ecl:
        for k, n in enumerate(names):
            if n in lons:
                lo, be = lonlat(to_frame(obj_markers[k][0], yaw))
                err = (lo - lons[n] + 180) % 360 - 180
                lon_check.append({"name": n, "given": round(lons[n], 6), "from_wireframe": round(lo, 3), "error_deg": round(err, 3),
                                  "beta_deg": round(be, 3)})

    groups = []
    for name in ["horizon", "prime_vertical", "meridian_houses", "zodiac", "spokes", "aspects"]:
        segl = parts[name]
        if not segl:
            continue
        g = {"name": name, "segments": [[vid(a), vid(b), cidx(c)] for c, a, b in segl]}
        if name == "zodiac" and ecl:
            # per segment: sign index 0-11 of its midpoint, or -1 for the sign-boundary wedges off the band
            tags = []
            for c, a, b in segl:
                m = tuple((p + q) / 2 for p, q in zip(to_frame(a, yaw), to_frame(b, yaw)))
                lo, be = lonlat(m)
                tags.append(int(lo // 30) if abs(be) < 2.5 else -1)
            g["sign"] = tags
        groups.append(g)

    # Labels from the glyph runs, by drawing order.
    labels = []
    sign_runs = [r for r in glyph_runs if r[0] == "labels" and r[1] == "DkBlue"]
    house_runs = [r for r in glyph_runs if r[0] == "labels" and r[1] == "DkGreen"]
    # The first object's glyph is drawn before its marker, so it is still in the "dirs" phase.
    dir_runs = [r for r in glyph_runs if r[0] == "dirs"][:6]
    obj_runs = [r for r in glyph_runs if r[0] == "objects"]

    def centroid(run):
        pts = [s[1] for s in run[2]] + [s[2] for s in run[2]]
        return tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))

    def radial(p, rr=1.06):
        q = to_frame(p, yaw)
        n = math.sqrt(sum(v * v for v in q)) or 1.0
        return [round(v / n * rr, 4) for v in q]

    notes = [notes_fit] if notes_fit else []
    if len(sign_runs) == 24:
        for k, r in enumerate(sign_runs):
            lab = {"kind": "sign", "text": (AKK_SIGNS if bab else SIGNS)[k % 12], "index": k % 12,
                   "pos": radial(centroid(r)), "colour": PALETTE["DkBlue"]}
            if bab:
                lab["gloss"] = AKK_GLOSS[k % 12]
            labels.append(lab)
    else:
        notes.append(f"sign label runs: {len(sign_runs)} (expected 24); sign labels omitted")
    # House labels, direction letters (and the horizon, spokes, prime vertical) are optional: a sphere drawn without a
    # horizon (-YRZ 1 1 1 1 -XC, -YXe) has none, and that is not worth a note.
    if len(house_runs) == 24:
        for k, r in enumerate(house_runs):
            labels.append({"kind": "house", "text": str(k % 12 + 1), "pos": radial(centroid(r)),
                           "colour": PALETTE["DkGreen"]})
    elif house_runs:
        notes.append(f"house label runs: {len(house_runs)} (expected 24); house labels omitted")
    if len(dir_runs) == 6:
        for k, r in enumerate(dir_runs):
            labels.append({"kind": "direction", "text": DIRS[k], "pos": radial(centroid(r), 1.1),
                           "colour": PALETTE.get(r[1], r[1])})
    elif dir_runs or parts["spokes"]:
        notes.append(f"direction label runs: {len(dir_runs)} (expected 6); direction labels omitted")

    objs = []
    for k, (p, r, c) in enumerate(obj_markers):
        objs.append({"name": names[k], "pos": list(to_frame(p, yaw)), "astrolog_colour": PALETTE.get(c, c),
                     "marker_radius": round(r / zr, 5)})
        if bab and ecl:
            lo, be = lonlat(to_frame(p, yaw))
            objs[-1].update({"lon": round(lo, 4), "lat": round(be, 4), "sign": int(lo // 30) % 12})

    # Extra stars: Astrolog draws them by sequential number (SwissComputeStar, calc.cpp:2854), and the Swiss
    # Ephemeris numbers its stars in the order of the sorted search keys, ",<Bayer id>" compared with strcmp
    # (sweph.cpp:6395); so the dots come in byte order of their Bayer ids.
    star_ids = sorted(stars or (), key=lambda s: s.replace(" ", "").encode())
    stars = []
    if spots:
        if star_ids and len(star_ids) != len(spots):
            notes.append(f"star dots: {len(spots)}, stars names {len(star_ids)}; stars left unnamed")
        named = len(star_ids) == len(spots)
        for k, (p, c) in enumerate(spots):
            hexc = PALETTE.get(c, c)
            st = {"id": star_ids[k] if named else None, "pos": list(to_frame(p, yaw)),
                  "brightness": int(hexc[1:3], 16) if hexc.startswith("#") else None}
            if ecl:
                lo, be = lonlat(to_frame(p, yaw))
                st.update({"lon": round(lo, 4), "lat": round(be, 4)})
            stars.append(st)

    out = {
        "source": "Astrolog 7.80 (AstroFAIT) chart sphere, -XX -X3 Daedalus wireframe",
        "frame": "visualizer: +y up, east -z, south +x, west +z; unit sphere; horizon is y = 0",
        "astrolog_radius": round(zr, 2),
        "asc_azimuth_deg": None if asc_azimuth is None else round(asc_azimuth, 3),
        "align_yaw_deg": round(math.degrees(yaw), 3),
        "colours": [None] * len(colours),
        "vertices": vertices,
        "groups": groups,
        "objects": objs,
        "ecliptic": ecl,
        "longitude_check": lon_check,
        "celestial_pole": None,
        "labels": labels,
        "notes": notes,
    }
    for hexc, k in colours.items():
        out["colours"][k] = hexc
    if bab or stars:
        out["tradition"] = tradition or "jyotish"
        out["frame_known"] = "full" if parts["horizon"] else "date"
        out["stars"] = stars
    if ayanamsa is not None and obliquity is not None and ecl:
        # north celestial pole at sidereal longitude 90 - ayanamsa, latitude 90 - obliquity
        lo, be = math.radians(90 - ayanamsa), math.radians(90 - obliquity)
        out["celestial_pole"] = [round(math.cos(be) * (math.cos(lo) * x + math.sin(lo) * y) + math.sin(be) * p, 6)
                                 for x, y, p in zip(X, Y, P)]
    elif lat is not None:
        # north celestial pole: north point (-x) raised by the latitude, then the same yaw
        la = math.radians(lat)
        x, y, z = -math.cos(la), math.sin(la), 0.0
        cy, sy = math.cos(yaw), math.sin(yaw)
        out["celestial_pole"] = [round(cy * x + sy * z, 6), round(y, 6), round(-sy * x + cy * z, 6)]
    if keep_glyphs:
        out["glyph_strokes"] = [{"phase": r[0], "colour": PALETTE.get(r[1], r[1]),
                                 "segments": [[vid(a), vid(b)] for _, a, b in r[2]]} for r in glyph_runs]
    return out


def summary(out, nsegs_in=None, name="wireframe"):
    """The converter's report: counts, the Asc alignment and the longitude check, as lines."""
    nseg = sum(len(g["segments"]) for g in out["groups"])
    lines = [f"{name}: {'' if nsegs_in is None else str(nsegs_in) + ' segments in, '}{nseg} sphere/aspect segments, "
             f"{len(out['vertices'])} vertices, {len(out['objects'])} objects, {len(out.get('stars') or [])} stars, "
             f"{len(out['labels'])} labels; asc azimuth {out['asc_azimuth_deg']}, yaw {out['align_yaw_deg']}"]
    lines += ["note: " + n for n in out["notes"]]
    for c in out["longitude_check"]:
        lines.append(f"  {c['name']:8s} lon given {c['given']:9.4f}  from wireframe {c['from_wireframe']:9.3f}  "
                     f"error {c['error_deg']:+.3f}  beta {c['beta_deg']:+.2f}")
    return lines


def write(out, path):
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dw")
    ap.add_argument("out")
    ap.add_argument("--objects", nargs="+", required=True,
                    help="names of the drawn objects in Astrolog's object order")
    ap.add_argument("--no-align", action="store_true", help="keep Astrolog's azimuth, do not turn the Asc to east")
    ap.add_argument("--keep-glyphs", action="store_true", help="also write the stroke glyphs (horizontal-plane vector text)")
    ap.add_argument("--lon", nargs="*", default=[], metavar="NAME=DEG",
                    help="sidereal longitudes of drawn objects (e.g. from the Jyotish engine JSON); with two or more "
                         "the ecliptic frame is fitted, every object is checked, and zodiac segments get a sign index")
    ap.add_argument("--lat", type=float, default=None, help="birth latitude, for the celestial pole vector")
    ap.add_argument("--digits", type=int, default=4, help="decimals kept in coordinates")
    ap.add_argument("--tradition", choices=["jyotish", "babylonian"], default=None,
                    help="sign names (Sanskrit or Akkadian); babylonian never turns the sphere to an Asc and writes "
                         "tradition, frame_known and the object longitudes")
    ap.add_argument("--stars", nargs="*", default=[], metavar="ID",
                    help="Bayer ids of the extra stars drawn with -XU -YRU0 (as in sefstars.txt, e.g. alTau al-2Lib), "
                         "any order: they are named in the order Astrolog draws them")
    ap.add_argument("--ayanamsa", type=float, default=None, help="with --obliquity: the celestial pole from the ecliptic "
                                                                 "(needed for -YXe frames) instead of from --lat")
    ap.add_argument("--obliquity", type=float, default=None)
    A = ap.parse_args(argv)
    lons = {}
    for item in A.lon:
        n, v = item.split("=")
        lons[n] = float(v)
    try:
        segs = parse(A.dw)
        out = convert(segs, A.objects, lons=lons, lat=A.lat, digits=A.digits, align=not A.no_align,
                      keep_glyphs=A.keep_glyphs, tradition=A.tradition, stars=A.stars, ayanamsa=A.ayanamsa,
                      obliquity=A.obliquity)
    except ValueError as e:
        raise SystemExit(str(e))
    write(out, A.out)
    print("\n".join(summary(out, len(segs), A.dw)))


if __name__ == "__main__":
    main()
