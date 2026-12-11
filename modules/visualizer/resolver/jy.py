"""Chart helpers shared by sky, metal, form, motion and familiar. Every value comes from the gather.

A Tradition names a chart namespace: its key prefix, its sign table and its bodies. JYOTISH (the
default of every helper) has the 12 rashis, the 9 grahas, the nodes and the Asc; BABYLONIAN
(implementation_plan.md 4.1) has the 12 Babylonian signs and the 7 bodies, no nodes and no Asc.
"""
import math
from datetime import date

SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrischika", "Dhanu", "Makara",
         "Kumbha", "Meena"]
GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
POINT = {"Rahu": "RahuMean", "Ketu": "KetuMean"}
NK = 360.0 / 27
BAB_SIGNS = ["HiredMan", "Stars", "Twins", "Crab", "Lion", "Furrow", "Scales", "Scorpion", "Pabilsag", "GoatFish",
             "GreatOne", "Tails"]
BAB_BODIES = ["Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars"]


class Tradition:
    """A chart namespace: key prefix, sign names (index 0 at 0 deg), bodies, and the points read."""

    def __init__(self, ns, signs, bodies, points, point_map=None):
        self.ns = ns
        self.prefix = ns + "."
        self.signs = signs
        self.bodies = bodies
        self.points = points
        self.point_map = point_map or {}

    def key(self, rest):
        return self.prefix + rest


JYOTISH = Tradition("jyotish", SIGNS, GRAHAS,
                    ["Asc", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "RahuMean", "KetuMean",
                     "RahuTrue"], POINT)
BABYLONIAN = Tradition("babylonian", BAB_SIGNS, BAB_BODIES, BAB_BODIES)
TRADITIONS = (JYOTISH, BABYLONIAN)


def to_date(s):
    if s is None:
        return None
    if isinstance(s, date):
        return s
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def position(ctx, name, tr=JYOTISH):
    """<ns>.positions.<name>, the profile value read through the gather."""
    k = tr.key("positions." + name)
    p = ctx.gv(k)
    if isinstance(p, dict) and p.get("lon") is not None:
        return p, k
    return None, None


def positions(ctx, tr=JYOTISH):
    out = {}
    for n in tr.points:
        p, k = position(ctx, n, tr)
        if p:
            out[n] = (p, k)
    return out


def graha_point(g, tr=JYOTISH):
    return tr.point_map.get(g, g)


def sign_index(lon):
    return int((lon % 360) // 30)


def sign_of(lon, tr=JYOTISH):
    return tr.signs[sign_index(lon)]


def angdist(a, b):
    d = abs((a - b) % 360)
    return min(d, 360 - d)


def any_of(ctx, tr):
    return any(k.startswith(tr.prefix) for k in ctx.g.keys)


def any_jyotish(ctx):
    return any_of(ctx, JYOTISH)


def tradition(ctx):
    """The first chart tradition the gather holds: Jyotish when any jyotish.* key is gathered, else
    Babylonian when babylonian.* is, else None. Both can be gathered (they complement each other);
    the sky and the familiar choose between them by fidelity (sky.lead, familiar.json)."""
    for tr in TRADITIONS:
        if any_of(ctx, tr):
            return tr
    return None


def as_of(ctx):
    return to_date(ctx.g.as_of)


def segment(rows, d, start="start", end="end"):
    """The row of a list of {start, end} containing date d."""
    for r in rows or []:
        s, e = to_date(r.get(start)), to_date(r.get(end))
        if s and d and s <= d and (e is None or d < e):
            return r
    return None


def progress(row, d):
    s, e = to_date(row.get("start")), to_date(row.get("end"))
    if not (s and e and d) or e <= s:
        return 0.0
    return max(0.0, min(1.0, (d - s).days / float((e - s).days)))


class Frame:
    """The dome frame of skybox.md: theta(lon) and position(lon, beta)."""

    def __init__(self, asc_lon, alt_deg, mirror_x=False):
        self.asc = asc_lon
        a = math.radians(alt_deg)
        self.E = (0.0, 0.0, -1.0)
        self.C = ((-1 if mirror_x else 1) * math.cos(a), math.sin(a), 0.0)
        c, e = self.C, self.E
        n = (c[1] * e[2] - c[2] * e[1], c[2] * e[0] - c[0] * e[2], c[0] * e[1] - c[1] * e[0])
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        n = tuple(x / ln for x in n)
        if n[1] < 0:
            n = tuple(-x for x in n)
        self.N = n

    def theta(self, lon):
        return (self.asc - lon) % 360

    def position(self, lon, beta=0.0):
        th, b = math.radians(self.theta(lon)), math.radians(beta or 0.0)
        return [round(math.cos(b) * (math.cos(th) * self.E[i] + math.sin(th) * self.C[i]) + math.sin(b) * self.N[i], 4)
                for i in range(3)]


def horizon_frame(ramc, obliquity, lat, ayanamsa=0.0):
    """The horizon frame of a sky with this RAMC seen from lat (all degrees), in the frame of
    docs/visualizer/skybox.md section 3: the sidereal ecliptic longitude rising in the east (asc_lon),
    its compass azimuth, and the nonagesimal's altitude counted from the horizon point 90 deg
    clockwise of it over the zenith (0..180), as modules/jyotish/jyotish.py frame() computes it."""
    r, e, p = math.radians(ramc), math.radians(obliquity), math.radians(lat)
    asc_trop = math.degrees(math.atan2(math.cos(r), -(math.sin(r) * math.cos(e) + math.tan(p) * math.sin(e)))) % 360
    asc = (asc_trop - ayanamsa) % 360

    def hz(lon):
        lam = math.radians(lon + ayanamsa)
        ra = math.atan2(math.sin(lam) * math.cos(e), math.cos(lam))
        dec = math.asin(max(-1.0, min(1.0, math.sin(e) * math.sin(lam))))
        h = r - ra
        alt = math.asin(max(-1.0, min(1.0, math.sin(p) * math.sin(dec) + math.cos(p) * math.cos(dec) * math.cos(h))))
        az = math.atan2(-math.cos(dec) * math.sin(h), math.sin(dec) * math.cos(p) - math.cos(dec) * math.sin(p) * math.cos(h))
        return math.degrees(alt), math.degrees(az) % 360

    asc_az = hz(asc)[1]
    n_alt, n_az = hz((asc - 90) % 360)
    side = math.cos(math.radians(n_az - (asc_az + 90)))
    tilt = n_alt if side >= 0 else 180 - n_alt
    return {"asc_lon": round(asc, 4), "asc_azimuth": round(asc_az, 4), "culmination_alt": round(tilt, 4)}


def right_ascension(lon, obliquity, ayanamsa=0.0):
    """Right ascension (degrees) of the ecliptic point at sidereal longitude lon, latitude 0."""
    lam, e = math.radians(lon + ayanamsa), math.radians(obliquity)
    return math.degrees(math.atan2(math.sin(lam) * math.cos(e), math.cos(lam))) % 360
