"""Convert an Astrolog/AstroFAIT chart-sphere Daedalus wireframe (-XX -X3) into a JSON line set.

The wireframe is a list of 3D line segments with colour changes (xdevice.cpp WriteWire). This
script sorts them back into the parts WireChartSphere (xdevice.cpp:2291) draws, in its order:

  horizon (White), prime vertical (Gray), meridian and house wedges (DkGreen),
  ecliptic and sign wedges (DkBlue), sign labels, house labels, direction spokes and letters,
  then per object its glyph and an octahedron marker, then aspect lines, then the centre marker.

Output frame is the visualizer's (docs/visualizer/skybox.md section 3): +y up, east -z, south +x,
unit radius, rotated about +y so the Ascendant marker lies exactly at the east point (0, 0, -1)
behind the soul. Astrolog's own frame is x = r cos(alt) sin(270-azi), y = r cos(alt) cos(270-azi),
z = -r sin(alt) with azimuth 0 = north, 90 = east (xdevice.cpp:2239-2254, data.cpp:399), where the
callers pass negative alt for points above the horizon (the zenith label is drawn at alt -90,
xdevice.cpp:2512-2517), so +z is up.

Library: parse_text() / parse() and convert() are what sphere.py (the per-subject chart sphere the
server puts in scene.armillary) runs; this file is also the command-line converter.

Example (Astrolog built headless by build.sh, see docs/visualizer/astrofait-render.md):
  astrolog -qa 1 1 1990 12:00 8W 122.3W 47.6N -s Lahiri -c 14 \
      -R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South Ascendant Midheaven \
      -XX -X3 -Xo sphere.dw
  python3 dw2json.py sphere.dw sphere.json --objects Sun Moon Mercury Venus Mars Jupiter Saturn \
      Rahu Ketu Asc MC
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


def convert(segs, objects, lons=None, lat=None, digits=4, align=True, keep_glyphs=False):
    """Parsed wireframe segments (parse / parse_text) -> the sphere object (see the module docstring).

    objects: names of the drawn objects in Astrolog's object order; lons: {name: sidereal longitude}
    for the ecliptic fit and the longitude check; lat: birth latitude, for the celestial pole;
    align: turn the sphere so the Asc marker lies due east. Raises ValueError on a wireframe that is
    not a chart sphere with these objects."""
    names = list(objects)
    lons = dict(lons or {})
    # Sphere radius: the horizon is drawn first, at alt 0.
    white = sorted(norm(s[1]) for s in segs[:300] if s[0] == "White")
    if len(white) < 151:
        raise ValueError("no horizon circle at the start of the wireframe: not a chart sphere (-XX -X3)")
    zr = white[150]
    tol = max(4.0, 0.0015 * zr)  # integer rounding only; glyph strokes near the poles come close

    def on_sphere(p):
        return abs(norm(p) - zr) < tol

    parts = {k: [] for k in SPHERE_PART.values()}
    parts["spokes"] = []
    parts["aspects"] = []
    glyph_runs = []   # (phase, colour, [segments])
    markers = []      # (centre, r, colour)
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
    # Fit only from points that lie on the ecliptic by definition (latitude 0): Asc, Sun, nodes.
    on_ecl = [kl for kl in known if names[kl[0]].lower() in ("asc", "ascendant", "lagna", "sun", "rahu", "ketu", "node")]
    if len(on_ecl) >= 2:
        known_fit = on_ecl
    else:
        known_fit = known
    ecl, lon_check = None, []
    if len(known_fit) >= 2:
        # pick the pair farthest apart in longitude (best conditioned)
        best = max(((i, j) for i in range(len(known_fit)) for j in range(i + 1, len(known_fit))),
                   key=lambda ij: abs(math.sin(math.radians(known_fit[ij[0]][1] - known_fit[ij[1]][1]))))
        (ia, la), (ib, lb) = known_fit[best[0]], known_fit[best[1]]
        U = to_frame(obj_markers[ia][0], yaw)
        W = to_frame(obj_markers[ib][0], yaw)
        dot = lambda u, v: sum(p * q for p, q in zip(u, v))
        cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        unit = lambda u: tuple(c / math.sqrt(dot(u, u)) for c in u)
        U = unit(U)
        P = unit(cross(U, W))
        if math.sin(math.radians(lb - la)) < 0:
            P = tuple(-c for c in P)
        V = cross(P, U)
        ca, sa = math.cos(math.radians(-la)), math.sin(math.radians(-la))
        X = tuple(ca * u + sa * v for u, v in zip(U, V))
        Y = cross(P, X)

        def lonlat(q):
            q = unit(q)
            return math.degrees(math.atan2(dot(q, Y), dot(q, X))) % 360, math.degrees(math.asin(max(-1, min(1, dot(q, P)))))
        ecl = {"pole": [round(c, 6) for c in P], "lon0": [round(c, 6) for c in X], "lon90": [round(c, 6) for c in Y],
               "fitted_from": [names[ia], names[ib]]}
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

    notes = []
    if len(sign_runs) == 24:
        for k, r in enumerate(sign_runs):
            labels.append({"kind": "sign", "text": SIGNS[k % 12], "index": k % 12,
                           "pos": radial(centroid(r)), "colour": PALETTE["DkBlue"]})
    else:
        notes.append(f"sign label runs: {len(sign_runs)} (expected 24); sign labels omitted")
    if len(house_runs) == 24:
        for k, r in enumerate(house_runs):
            labels.append({"kind": "house", "text": str(k % 12 + 1), "pos": radial(centroid(r)),
                           "colour": PALETTE["DkGreen"]})
    else:
        notes.append(f"house label runs: {len(house_runs)} (expected 24); house labels omitted")
    if len(dir_runs) == 6:
        for k, r in enumerate(dir_runs):
            labels.append({"kind": "direction", "text": DIRS[k], "pos": radial(centroid(r), 1.1),
                           "colour": PALETTE.get(r[1], r[1])})
    else:
        notes.append(f"direction label runs: {len(dir_runs)} (expected 6); direction labels omitted")

    objs = []
    for k, (p, r, c) in enumerate(obj_markers):
        objs.append({"name": names[k], "pos": list(to_frame(p, yaw)), "astrolog_colour": PALETTE.get(c, c),
                        "marker_radius": round(r / zr, 5)})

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
    if lat is not None:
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
             f"{len(out['vertices'])} vertices, {len(out['objects'])} objects, {len(out['labels'])} labels; "
             f"asc azimuth {out['asc_azimuth_deg']}, yaw {out['align_yaw_deg']}"]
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
    A = ap.parse_args(argv)
    lons = {}
    for item in A.lon:
        n, v = item.split("=")
        lons[n] = float(v)
    segs = parse(A.dw)
    try:
        out = convert(segs, A.objects, lons=lons, lat=A.lat, digits=A.digits, align=not A.no_align,
                      keep_glyphs=A.keep_glyphs)
    except ValueError as e:
        raise SystemExit(str(e))
    write(out, A.out)
    print("\n".join(summary(out, len(segs), A.dw)))


if __name__ == "__main__":
    main()
