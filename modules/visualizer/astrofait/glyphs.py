"""Astrolog's own sign and object glyphs as polylines (scene.armillary.glyphs).

Astrolog draws its glyphs with turtle strings (xdata.cpp): szDrawSign / szDrawSign2 for the twelve
signs and szDrawObjectDef / szDrawObjectDef2 for the objects. The "2" tables are the hi-res glyphs,
drawn at half the turtle scale (DrawSign and DrawObject, xgeneral.cpp); an empty "2" entry falls back
to the plain one. This module reads those tables from Astrolog's source and walks each string with
DrawTurtle's rules (xgeneral.cpp, DrawTurtle and NFromPch):

  U D L R E F G H   move up, down, left, right, up-right, down-right, down-left, up-left (y down)
  <n>               the move's length in turtle units; no digits is 1, "0" is 0 (a dot)
  B prefix          move without drawing
  N prefix          draw, then put the cursor back where the stroke began
                    (after B the cursor moves all the same: B is tested first)
  letters in either case (ChCap); any other command is an error (Astrolog prints "Bad draw turtle
  action character")

Each drawn stroke that starts where the last one ended extends the same polyline (an N stroke too);
after a blank move or an N stroke the next stroke starts a new polyline. A zero-length stroke that starts a polyline is kept as a dot: a polyline
of two equal points (the Sun's centre, "U0").

Units: Astrolog centres every glyph on the turtle's start point, in a cell 8 units high (16 in the
hi-res tables). Coordinates are divided by that cell height and y is flipped, so a glyph is height 1,
centred on (0, 0), +x right, +y up, and the glyphs keep Astrolog's sizes relative to each other
(Libra is flatter than Aries, as Astrolog draws it). Rounded to 4 decimals.

Sign colours are Astrolog's sign colour table: kSignA(s) = kObjA[cuspLo-1+s], which InitColors sets
to the element colour of the sign (kElemA, Fire Red, Earth Yellow, Air Green, Water Blue, or the
settings file's -YkC), in the default palette for black backgrounds (rgbbmpDef), as the chart renders
show them.

    python -m visualizer.astrofait.glyphs                      (from modules/) writes glyphs.json
    python -m visualizer.astrofait.glyphs --check              exit 1 if glyphs.json is out of date
    python -m visualizer.astrofait.glyphs --svg sheet.svg      a contact sheet of every glyph

docs/visualizer/astrofait-render.md, section 6.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DEFAULT_SRC = os.path.join(REPO, "modules", "astrofait")
GLYPHS_JSON = os.path.join(HERE, "glyphs.json")
UNITS = "turtle strokes normalised: glyph height 1, centred on (0,0), +x right, +y up"
DIGITS = 4
CELL = 8          # turtle units per glyph height at scale 1 (szDrawSign, szDrawObjectDef)
CELL_HIRES = 16   # the hi-res tables are drawn at half scale (szDrawSign2, szDrawObjectDef2)

# DrawTurtle's eight directions, in turtle units with y down (xgeneral.cpp).
DIRECTIONS = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0),
              "E": (1, -1), "F": (1, 1), "G": (-1, 1), "H": (-1, -1)}
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius",
         "Capricorn", "Aquarius", "Pisces"]
# The sphere's object names (sphere.NAMES, scene.armillary.objects[].name) -> Astrolog's object index
# (astrolog.h: oSun 1 .. oSat 7, oNod 16, oSou 17, oAsc = cuspLo, oMC = cuspLo + 9 with cuspLo 22).
OBJECTS = {"Sun": 1, "Moon": 2, "Mercury": 3, "Venus": 4, "Mars": 5, "Jupiter": 6, "Saturn": 7,
           "Rahu": 16, "Ketu": 17, "Asc": 22, "MC": 31}


class GlyphError(ValueError):
    """A turtle string or a table that cannot be read."""


# ---------------------------------------------------------------- reading Astrolog's source

def _strip_comments(text):
    return re.sub(r"/\*.*?\*/", " ", re.sub(r"//[^\n]*", " ", text), flags=re.S)


def c_string_table(text, name):
    """The entries of `CONST char *name[...] = { "..", ".." "..", .. };` in C source text, in order
    (adjacent literals concatenated, comments ignored)."""
    m = re.search(r"\b%s\s*\[[^\]]*\]\s*=\s*\{" % re.escape(name), text)
    if not m:
        raise GlyphError("table %s not found" % name)
    body = _strip_comments(text[m.end():])
    out, cur, i, n = [], None, 0, len(body)
    while i < n:
        ch = body[i]
        if ch == '"':
            j, buf = i + 1, []
            while j < n and body[j] != '"':
                if body[j] == "\\" and j + 1 < n:
                    j += 1
                buf.append(body[j])
                j += 1
            if j >= n:
                raise GlyphError("table %s: unterminated string" % name)
            cur = (cur or "") + "".join(buf)
            i = j + 1
        elif ch == ",":
            if cur is None:
                raise GlyphError("table %s: an entry that is not a string literal" % name)
            out.append(cur)
            cur = None
            i += 1
        elif ch == "}":
            if cur is not None:
                out.append(cur)
            return out
        elif ch.isspace():
            i += 1
        else:
            raise GlyphError("table %s: unexpected %r" % (name, ch))
    raise GlyphError("table %s: no closing brace" % name)


def _read(path):
    with open(path, encoding="latin-1") as f:
        return f.read()


# ---------------------------------------------------------------- DrawTurtle

def turtle(sz):
    """A turtle string -> polylines in turtle units (y down), with DrawTurtle's rules. Raises
    GlyphError on a command DrawTurtle does not know."""
    x = y = 0
    lines, cur = [], None
    i, n = 0, len(sz)
    while i < n:
        cmd = sz[i].upper()
        i += 1
        blank = cmd == "B"
        if blank:
            if i >= n:
                raise GlyphError("turtle string ends after B: %r" % sz)
            cmd = sz[i].upper()
            i += 1
        noupdate = cmd == "N"
        if noupdate:
            if i >= n:
                raise GlyphError("turtle string ends after N: %r" % sz)
            cmd = sz[i].upper()
            i += 1
        if cmd not in DIRECTIONS:
            raise GlyphError("bad draw turtle action character %r in %r" % (cmd, sz))
        dx, dy = DIRECTIONS[cmd]
        j = i  # NFromPch: the digits that follow; none is 1, "0" is 0
        while j < n and sz[j].isdigit():
            j += 1
        length = int(sz[i:j]) if j > i else 1
        i = j
        x0, y0 = x, y
        x, y = x + dx * length, y + dy * length
        if blank:
            cur = None
            continue
        if cur is not None and cur[-1] == (x0, y0):
            if (x, y) != (x0, y0):
                cur.append((x, y))
        else:
            cur = [(x0, y0), (x, y)]
            lines.append(cur)
        if noupdate:
            x, y = x0, y0
            cur = None
    return lines


def normalise(lines, cell, digits=DIGITS):
    """Turtle units (y down) -> glyph height 1, +y up, rounded."""
    def r(v):
        v = round(v / float(cell), digits)
        return 0.0 if v == 0 else v
    return [[[r(px), r(-py)] for px, py in ln] for ln in lines]


def glyph(lo, hi=""):
    """Polylines for a glyph from its plain and hi-res turtle strings: the hi-res one where present."""
    if hi:
        return normalise(turtle(hi), CELL_HIRES)
    if not lo or lo.upper().startswith("T"):
        raise GlyphError("no turtle glyph")
    return normalise(turtle(lo), CELL)


# ---------------------------------------------------------------- colours

def _colour_enum(header):
    """astrolog.h enum _colors -> {name without k: index}."""
    m = re.search(r"enum\s+_colors\s*\{(.*?)\}", header, re.S)
    if not m:
        raise GlyphError("enum _colors not found in astrolog.h")
    return {k: int(v) for k, v in re.findall(r"\bk(\w+)\s*=\s*(-?\d+)", m.group(1))}


def _kv_table(text, name):
    m = re.search(r"\b%s\s*\[[^\]]*\]\s*=\s*\{(.*?)\}" % re.escape(name), text, re.S)
    if not m:
        raise GlyphError("table %s not found" % name)
    return [int(v, 16) for v in re.findall(r"0x([0-9A-Fa-f]+)", m.group(1))]


def _kv_hex(kv):
    """Astrolog's KV (0x00BBGGRR, a Windows COLORREF) -> #rrggbb."""
    return "#%02x%02x%02x" % (kv & 0xFF, (kv >> 8) & 0xFF, (kv >> 16) & 0xFF)


def sign_colours(src=DEFAULT_SRC):
    """{"1": "#rrggbb", ..} for Aries..Pisces: kSignA(s), the element colour of the sign, from data.cpp's
    kElemA (or the settings file's -YkC), in the default palette rgbbmpDef."""
    enum = _colour_enum(_read(os.path.join(src, "astrolog.h")))
    names = {k.lower(): v for k, v in enum.items() if v >= 0}
    m = re.search(r"\bkElemA\s*\[[^\]]*\]\s*=\s*\{([^}]*)\}", _read(os.path.join(src, "data.cpp")))
    if not m:
        raise GlyphError("kElemA not found in data.cpp")
    elem = [names[t.strip()[1:].lower()] for t in m.group(1).split(",")]
    settings = os.path.join(src, "astrolog.as")
    if os.path.isfile(settings):
        for ln in _read(settings).splitlines():
            p = ln.split(";")[0].split()
            if len(p) == 5 and p[0] == "-YkC":
                # colour names as Astrolog parses them: any unambiguous prefix (NParseSz, pmColor)
                elem = [next(v for k, v in sorted(names.items(), key=lambda kv: kv[1]) if k.startswith(w.lower()))
                        for w in p[1:]]
    pal = _kv_table(_read(os.path.join(src, "xdata.cpp")), "rgbbmpDef")
    # InitColors: a cusp object's colour is kElemA[(ruler1[cusp] - 1) & 3], and ruler1 of cusp s is sign s
    return {str(s): _kv_hex(pal[elem[(s - 1) & 3]]) for s in range(1, 13)}


# ---------------------------------------------------------------- the glyph set

def build(src=DEFAULT_SRC):
    """The glyph object for scene.armillary.glyphs from Astrolog's source directory."""
    xdata = _read(os.path.join(src, "xdata.cpp"))
    s1, s2 = c_string_table(xdata, "szDrawSign"), c_string_table(xdata, "szDrawSign2")
    o1, o2 = c_string_table(xdata, "szDrawObjectDef"), c_string_table(xdata, "szDrawObjectDef2")
    if len(s1) < 13 or len(s2) < 13:
        raise GlyphError("sign tables shorter than 13 entries")
    signs = {str(s): glyph(s1[s], s2[s]) for s in range(1, 13)}  # Capricorn #1 (gs.nGlyphCap 1)
    objects = {}
    for name, k in OBJECTS.items():
        if k >= len(o1):
            raise GlyphError("object table has no entry %d" % k)
        objects[name] = glyph(o1[k], o2[k] if k < len(o2) else "")
    return {
        "source": "Astrolog 7.80 (AstroFAIT) turtle glyphs, modules/astrofait/xdata.cpp: szDrawSign2 (else szDrawSign), "
                  "szDrawObjectDef2 (else szDrawObjectDef); sign colours kSignA (element) in rgbbmpDef",
        "units": UNITS,
        "signs": signs,
        "objects": objects,
        "sign_colours": sign_colours(src),
    }


_CACHE = {}


def load(path=GLYPHS_JSON):
    """The committed glyphs.json (read once per process)."""
    if path not in _CACHE:
        with open(path, encoding="utf-8") as f:
            _CACHE[path] = json.load(f)
    return _CACHE[path]


def dumps(g):
    """glyphs.json text: one line per glyph, so a diff shows which glyph changed."""
    def block(d):
        return "{\n" + ",\n".join("    %s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":")))
                                  for k, v in d.items()) + "\n  }"
    return ("{\n  \"source\": %s,\n  \"units\": %s,\n  \"signs\": %s,\n  \"objects\": %s,\n  \"sign_colours\": %s\n}\n"
            % (json.dumps(g["source"]), json.dumps(g["units"]), block(g["signs"]), block(g["objects"]),
               json.dumps(g["sign_colours"], separators=(",", ":"))))


def svg(g, cell=72):
    """A contact sheet: the signs in their colours, then the objects."""
    rows = [("sign " + SIGNS[int(k) - 1], v, g["sign_colours"][k]) for k, v in g["signs"].items()]
    rows += [(k, v, "#e8b44a") for k, v in g["objects"].items()]
    cols = 6
    h = cell * ((len(rows) + cols - 1) // cols)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" style="background:#000">' % (cell * cols, h)]
    for i, (label, lines, colour) in enumerate(rows):
        cx, cy = cell * (i % cols) + cell / 2, cell * (i // cols) + cell / 2 - 6
        s = cell * 0.5
        for ln in lines:
            pts = " ".join("%.2f,%.2f" % (cx + x * s, cy - y * s) for x, y in ln)
            parts.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round" '
                         'stroke-linejoin="round"/>' % (pts, colour))
        parts.append('<text x="%.1f" y="%.1f" fill="#888" font-size="9" text-anchor="middle" font-family="sans-serif">'
                     '%s</text>' % (cx, cell * (i // cols + 1) - 4, label))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m visualizer.astrofait.glyphs",
                                 description="Astrolog's sign and object glyphs as polylines (glyphs.json).")
    ap.add_argument("--src", default=DEFAULT_SRC, help="Astrolog's source directory (default modules/astrofait)")
    ap.add_argument("-o", "--out", default=GLYPHS_JSON, help="write here (default glyphs.json beside this file; - for stdout)")
    ap.add_argument("--check", action="store_true", help="only compare with --out; exit 1 if it differs")
    ap.add_argument("--svg", default=None, metavar="FILE", help="also write a contact sheet of the glyphs")
    a = ap.parse_args(argv)
    try:
        g = build(a.src)
    except (GlyphError, OSError) as e:
        sys.stderr.write("glyphs: %s\n" % e)
        return 2
    text = dumps(g)
    if a.svg:
        with open(a.svg, "w", encoding="utf-8") as f:
            f.write(svg(g))
    if a.check:
        try:
            same = _read(a.out) == text
        except OSError:
            same = False
        sys.stderr.write("glyphs: %s %s\n" % (a.out, "is up to date" if same else "differs from Astrolog's tables"))
        return 0 if same else 1
    if a.out == "-":
        sys.stdout.write(text)
    else:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    npts = sum(len(ln) for d in (g["signs"], g["objects"]) for v in d.values() for ln in v)
    sys.stderr.write("glyphs: %d signs, %d objects, %d points -> %s\n" % (len(g["signs"]), len(g["objects"]), npts, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
