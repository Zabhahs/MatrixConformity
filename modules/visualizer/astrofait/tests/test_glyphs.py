"""Tests for Astrolog's glyphs as polylines (glyphs.py, glyphs.json; docs/visualizer/astrofait-render.md).

Run from modules/:  python3 -m unittest discover -s visualizer/astrofait/tests -t .

The expectations below were traced by hand from the turtle strings in modules/astrofait/xdata.cpp with
DrawTurtle's rules (xgeneral.cpp), in turtle units with y down, then divided by the cell height (8, or 16
for the hi-res tables) with y flipped.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from visualizer.astrofait import chart_sphere, glyphs

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
XDATA = os.path.join(glyphs.DEFAULT_SRC, "xdata.cpp")


def norm(lines, cell):
    return [[[x / float(cell) or 0.0, -y / float(cell) or 0.0] for x, y in ln] for ln in lines]


class Turtle(unittest.TestCase):
    """DrawTurtle's rules on small strings."""

    def test_directions_and_lengths(self):
        self.assertEqual(glyphs.turtle("URDLEFGH"),
                         [[(0, 0), (0, -1), (1, -1), (1, 0), (0, 0), (1, -1), (2, 0), (1, 1), (0, 0)]])
        self.assertEqual(glyphs.turtle("R12D3"), [[(0, 0), (12, 0), (12, 3)]])

    def test_lowercase_is_the_same(self):
        self.assertEqual(glyphs.turtle("bd2nl3r"), glyphs.turtle("BD2NL3R"))

    def test_blank_moves_without_drawing(self):
        self.assertEqual(glyphs.turtle("R2BD2L2"), [[(0, 0), (2, 0)], [(2, 2), (0, 2)]])

    def test_noupdate_returns_the_cursor(self):
        # N draws and puts the cursor back: three strokes from the centre, then one on from it
        self.assertEqual(glyphs.turtle("ND4NL4R4"), [[(0, 0), (0, 4)], [(0, 0), (-4, 0)], [(0, 0), (4, 0)]])

    def test_noupdate_stroke_ends_the_polyline_it_extends(self):
        self.assertEqual(glyphs.turtle("RNDR"), [[(0, 0), (1, 0), (1, 1)], [(1, 0), (2, 0)]])

    def test_blank_wins_over_noupdate(self):
        # DrawTurtle tests B first: "BN" moves the cursor and the N is ignored
        self.assertEqual(glyphs.turtle("BNR3D"), [[(3, 0), (3, 1)]])

    def test_zero_length_is_a_dot(self):
        # NFromPch: no digits is 1, "0" is 0. A zero stroke that starts a polyline is a dot; inside one it adds nothing.
        self.assertEqual(glyphs.turtle("U0BR2"), [[(0, 0), (0, 0)]])
        self.assertEqual(glyphs.turtle("RU0R"), [[(0, 0), (1, 0), (2, 0)]])

    def test_bad_command(self):
        for bad in ("X", "RTR", "B", "N", "BN"):
            with self.assertRaises(glyphs.GlyphError, msg=bad):
                glyphs.turtle(bad)


class SourceTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = glyphs._read(XDATA)

    def test_table_reader(self):
        text = 'CONST char *szT[3] = {"", // none\n  "AB" "CD",  /* joined */ "E\\"F"};  // last\n'
        self.assertEqual(glyphs.c_string_table(text, "szT"), ["", "ABCD", 'E"F'])
        with self.assertRaises(glyphs.GlyphError):
            glyphs.c_string_table(text, "szMissing")

    def test_tables_have_their_sizes(self):
        self.assertEqual(len(glyphs.c_string_table(self.src, "szDrawSign")), 15)   # "", 12 signs, Capricorn #2, Ophiuchus
        self.assertEqual(len(glyphs.c_string_table(self.src, "szDrawSign2")), 15)
        o1 = glyphs.c_string_table(self.src, "szDrawObjectDef")
        self.assertEqual(len(o1), len(glyphs.c_string_table(self.src, "szDrawObjectDef2")))
        # Aquarius in szDrawSign3 is two adjacent literals
        self.assertTrue(glyphs.c_string_table(self.src, "szDrawSign3")[11].endswith("UHUHU2G2DGDGDG2"))

    def test_object_indices_are_the_named_entries(self):
        """Each sphere object reads the table entry its source comment names (xdata.cpp)."""
        o1 = glyphs.c_string_table(self.src, "szDrawObjectDef")
        want = {"Sun": "Sun", "Moon": "Moon", "Mercury": "Mercury", "Venus": "Venus", "Mars": "Mars",
                "Jupiter": "Jupiter", "Saturn": "Saturn", "Rahu": "North Node", "Ketu": "South Node",
                "Asc": "Ascendant", "MC": "Midheaven"}
        lines = self.src.split("\n")
        start = next(i for i, ln in enumerate(lines) if "szDrawObjectDef[objMaxG]" in ln)
        for name, comment in want.items():
            entry = '"%s",' % o1[glyphs.OBJECTS[name]]
            ln = next(ln for ln in lines[start:] if ln.strip().startswith(entry))
            self.assertEqual(ln.split("//")[1].strip(), comment, name)

    def test_every_sphere_object_has_a_glyph(self):
        self.assertEqual(list(glyphs.OBJECTS), chart_sphere.NAMES)


class HandTraced(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = glyphs.build()

    def test_libra(self):
        # szDrawSign Libra (no hi-res entry) "BGNL3HUER2FDGR3BD2L8": BG to (-1,1); NL3 back to (-1,1);
        # H U E R2 F D G R3 one stroke; BD2 to (4,3); L8 the base line
        want = norm([[(-1, 1), (-4, 1)],
                     [(-1, 1), (-2, 0), (-2, -1), (-1, -2), (1, -2), (2, -1), (2, 0), (1, 1), (4, 1)],
                     [(4, 3), (-4, 3)]], 8)
        self.assertEqual(self.g["signs"]["7"], want)

    def test_aries_hires(self):
        # szDrawSign2 Aries "BD8U7HU3HU2H2L2G2D2F2BR12E2U2H2L2G2D2GD3G": the left horn from the foot, then the right
        want = norm([[(0, 8), (0, 1), (-1, 0), (-1, -3), (-2, -4), (-2, -6), (-4, -8), (-6, -8), (-8, -6), (-8, -4), (-6, -2)],
                     [(6, -2), (8, -4), (8, -6), (6, -8), (4, -8), (2, -6), (2, -4), (1, -3), (1, 0), (0, 1)]], 16)
        self.assertEqual(self.g["signs"]["1"], want)

    def test_sun_hires_dot_and_circle(self):
        # szDrawObjectDef2 Sun "U0BU8L2GLG3DGD4FDF3RFR4ERE3UEU4HUH3LHL2": the centre dot, then a closed ring
        dot, ring = self.g["objects"]["Sun"]
        self.assertEqual(dot, [[0.0, 0.0], [0.0, 0.0]])
        self.assertEqual(ring[0], [0.0, 0.5])
        self.assertEqual(ring[1], [-0.125, 0.5])          # L2
        self.assertEqual(ring[-1], ring[0])               # it closes
        self.assertEqual(len(ring), 26)                   # 25 strokes
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        self.assertEqual((min(xs), max(xs), min(ys), max(ys)), (-0.5, 0.5, -0.5, 0.5))

    def test_mercury_plain_table(self):
        # szDrawObjectDef2 Mercury is empty: szDrawObjectDef "BD4UNL2NR2U2REU2HNEL2NHGD2FR" in the 8-unit cell
        # (an N stroke ends the polyline it extends: U then NL2 is one polyline, NR2 another)
        want = norm([[(0, 4), (0, 3), (-2, 3)], [(0, 3), (2, 3)], [(0, 3), (0, 1), (1, 1), (2, 0), (2, -2), (1, -3), (2, -4)],
                     [(1, -3), (-1, -3), (-2, -4)], [(-1, -3), (-2, -2), (-2, 0), (-1, 1), (0, 1)]], 8)
        self.assertEqual(self.g["objects"]["Mercury"], want)

    def test_sign_colours_are_the_elements(self):
        fire, earth, air, water = "#ff0000", "#ffff00", "#00ff00", "#0000ff"
        self.assertEqual(self.g["sign_colours"], {str(s): [fire, earth, air, water][(s - 1) % 4] for s in range(1, 13)})


class GlyphSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = glyphs.build()

    def test_contract_shape(self):
        self.assertEqual(self.g["units"], glyphs.UNITS)
        self.assertEqual(sorted(self.g["signs"], key=int), [str(s) for s in range(1, 13)])
        self.assertEqual(sorted(self.g["objects"]), sorted(chart_sphere.NAMES))
        for d in (self.g["signs"], self.g["objects"]):
            for name, lines in d.items():
                self.assertTrue(lines, name)
                for ln in lines:
                    self.assertGreaterEqual(len(ln), 2, name)
                    for x, y in ln:
                        self.assertEqual(round(x, 4), x)
                        self.assertLessEqual(abs(x), 0.5, name)   # Astrolog's glyphs stay in their cell
                        self.assertLessEqual(abs(y), 0.5, name)

    def test_height_one_centred(self):
        """Astrolog's glyphs fill their cell: most span y -0.5 .. 0.5 about the origin."""
        full = 0
        for lines in list(self.g["signs"].values()) + list(self.g["objects"].values()):
            ys = [p[1] for ln in lines for p in ln]
            if (min(ys), max(ys)) == (-0.5, 0.5):
                full += 1
        self.assertEqual(full, 21)  # all but Cancer and Libra

    def test_committed_file_is_current(self):
        with open(glyphs.GLYPHS_JSON, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text, glyphs.dumps(self.g), "glyphs.json is stale: run python -m visualizer.astrofait.glyphs")
        self.assertEqual(json.loads(text), self.g)
        self.assertEqual(glyphs.load(), self.g)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out, sheet = os.path.join(d, "g.json"), os.path.join(d, "g.svg")
            p = subprocess.run([sys.executable, "-m", "visualizer.astrofait.glyphs", "-o", out, "--svg", sheet],
                               cwd=MODULES, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(out, encoding="utf-8") as f:
                self.assertEqual(json.load(f), self.g)
            with open(sheet, encoding="utf-8") as f:
                self.assertIn("<polyline", f.read())
            ok = subprocess.run([sys.executable, "-m", "visualizer.astrofait.glyphs", "-o", out, "--check"], cwd=MODULES,
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            with open(out, "a") as f:
                f.write(" ")
            stale = subprocess.run([sys.executable, "-m", "visualizer.astrofait.glyphs", "-o", out, "--check"],
                                   cwd=MODULES, capture_output=True, text=True)
            self.assertEqual(stale.returncode, 1)


if __name__ == "__main__":
    unittest.main()
