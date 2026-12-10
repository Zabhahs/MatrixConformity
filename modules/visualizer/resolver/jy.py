"""Jyotish helpers shared by sky, metal, form, motion and familiar. Every value comes from the gather."""
import math
from datetime import date

SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrischika", "Dhanu", "Makara",
         "Kumbha", "Meena"]
GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
POINT = {"Rahu": "RahuMean", "Ketu": "KetuMean"}
NK = 360.0 / 27


def to_date(s):
    if s is None:
        return None
    if isinstance(s, date):
        return s
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def position(ctx, name):
    """jyotish.positions.<name> (profile block) or jyotish.extra.positions.<name> (engine extra)."""
    p = ctx.gv("jyotish.positions." + name)
    if isinstance(p, dict) and p.get("lon") is not None:
        return p, "jyotish.positions." + name
    lon = ctx.gv("jyotish.extra.positions.%s.lon" % name)
    if lon is None:
        return None, None
    out = {"lon": lon}
    for f in ("retro", "nakshatra", "pada", "sign_pos"):
        v = ctx.gv("jyotish.extra.positions.%s.%s" % (name, f))
        if v is not None:
            out[f] = v
    return out, "jyotish.extra.positions.%s.lon" % name


def positions(ctx):
    out = {}
    for n in ["Asc", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "RahuMean", "KetuMean",
              "RahuTrue"]:
        p, k = position(ctx, n)
        if p:
            out[n] = (p, k)
    return out


def graha_point(g):
    return POINT.get(g, g)


def sign_index(lon):
    return int((lon % 360) // 30)


def sign_of(lon):
    return SIGNS[sign_index(lon)]


def angdist(a, b):
    d = abs((a - b) % 360)
    return min(d, 360 - d)


def any_jyotish(ctx):
    return any(k.startswith("jyotish.") for k in ctx.g.keys)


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
