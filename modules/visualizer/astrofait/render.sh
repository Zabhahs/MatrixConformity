#!/usr/bin/env bash
# Build a headless Astrolog 7.80 (AstroFAIT) from the copy kept in this repo (modules/astrofait) and render the engine's
# documented example chart (1990-01-01 12:00 PST, 47.6 N 122.3 W, sidereal Lahiri, whole signs)
# as bitmaps, PostScript and a Daedalus wireframe; convert the bitmaps to PNG and the sphere
# wireframe to JSON. See docs/visualizer/astrofait-render.md.
#
#   ./render.sh [--babylonian] [<astrofait-dir>|-] <work-dir> [<out-dir>]    (- or empty: modules/astrofait)
#
# --babylonian renders the same birth in the Babylonian sidereal zodiac instead (Britton 2010 = Swiss
# Ephemeris mode 38, which Astrolog reaches as -s 0.124546, an offset on its Fagan/Bradley base;
# docs/research/babylonian-sky/armillary.md 2.1): the seven bodies, no nodes, no Asc/MC, and the Normal
# Stars drawn with -XU -YRU0. It writes sphere_bab.dw, sphere_bab.json (dw2json.py --tradition babylonian)
# and sphere_bab.ref.json (object and star positions only: the reference test_sphere.py checks sphere.py
# against; a copy is kept as samples_input/bab_full.astrolog_ref.json).
#
# The checkout is copied to <work-dir>/build and compiled there; nothing is written into it.
set -euo pipefail
BAB=0; if [ "${1:-}" = "--babylonian" ]; then BAB=1; shift; fi
HERE0=$(cd "$(dirname "$0")" && pwd); A1="${1:--}"; [ "$A1" = "-" ] && A1="$HERE0/../../astrofait"
SRC=$(cd "$A1" && pwd); WORK=$(mkdir -p "$2" && cd "$2" && pwd)
OUT=$(mkdir -p "${3:-$WORK/out}" && cd "${3:-$WORK/out}" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
B="$WORK/build"

if [ ! -x "$B/astrolog" ]; then
  rm -rf "$B"; mkdir -p "$B"; cp -r "$SRC"/. "$B"/
  # No X11: comment out the X11 define (astrolog.h:69) and link without -lX11 (Makefile LIBS).
  sed -i 's|^#define X11 |//#define X11 |' "$B/astrolog.h"
  make -C "$B" -j8 LIBS="-lm -ldl" > "$WORK/make.log" 2>&1
fi
cd "$B"   # Astrolog finds the .se1 ephemeris files in the current directory

if [ "$BAB" = 1 ]; then
  CHART="-qa 1 1 1990 12:00 8W 122.3W 47.6N -s 0.124546 -c 14"
  BODIES="-R0 Sun Moon Mercury Venus Mars Jupiter Saturn"
  # The Normal Stars found in sefstars.txt by Bayer id (theta Cnc is not in it; horoscopes.md 5.1).
  NORMAL="etPsc beAri alAri etTau alTau beTau zeTau etGem muGem gaGem alGem beGem etCnc gaCnc deCnc epLeo alLeo rhLeo thLeo beVir gaVir alVir al-2Lib beLib deSco be-1Sco alSco thOph beCap gaCap deCap"
  rb() { local f=$1; shift; ./astrolog $CHART $BODIES "$@" -Xo "$OUT/$f" > "$OUT/$f.log" 2>&1 \
         && echo "ok   $f  :: astrolog $CHART $BODIES $* -Xo $f" || echo "FAIL $f"; }
  rb sphere_bab.bmp -XX -X -Xbw -Xw 800 800                          # chart sphere, viewer inside
  rb sphere_bab.dw  -XU -YRU0 "${NORMAL// /;}" -XX -X3               # wireframe with the Normal Stars as dots
  python3 - "$OUT" <<'EOF2'
import os, sys
from PIL import Image
f = os.path.join(sys.argv[1], "sphere_bab.bmp"); Image.open(f).save(f[:-4] + ".png", optimize=True); print("png  sphere_bab.png")
EOF2
  python3 "$HERE/dw2json.py" "$OUT/sphere_bab.dw" "$OUT/sphere_bab.json" --tradition babylonian --lat 47.6 \
    --objects Sun Moon Mercury Venus Mars Jupiter Saturn --stars $NORMAL
  python3 - "$OUT/sphere_bab.json" "$OUT/sphere_bab.ref.json" "astrolog $CHART $BODIES -XU -YRU0 <Normal Stars> -XX -X3" <<'EOF2'
import json, sys
d = json.load(open(sys.argv[1]))
ref = {"_about": "Astrolog 7.80 (AstroFAIT) chart sphere wireframe of the 1990 example in the Babylonian sidereal zodiac, "
                 "converted by dw2json.py --tradition babylonian (render.sh --babylonian): " + sys.argv[3] +
                 ". Visualizer frame (+y up, east -z, south +x), true horizon, no yaw. Positions only.",
       "astrolog_radius": d["astrolog_radius"], "ecliptic": d["ecliptic"],
       "objects": [{k: o[k] for k in ("name", "pos", "lon", "lat")} for o in d["objects"]],
       "stars": [{k: s[k] for k in ("id", "pos", "lon", "lat")} for s in d["stars"]]}
json.dump(ref, open(sys.argv[2], "w"), indent=1); print("ref ", sys.argv[2])
EOF2
  exit 0
fi

CHART="-qa 1 1 1990 12:00 8W 122.3W 47.6N -s Lahiri -c 14"
GRAHAS="-R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South"
r() { local f=$1; shift; ./astrolog $CHART $GRAHAS "$@" -Xo "$OUT/$f" > "$OUT/$f.log" 2>&1 \
      && echo "ok   $f  :: astrolog $CHART $GRAHAS $* -Xo $f" || echo "FAIL $f"; }

r wheel.bmp              -X -Xbw -Xw 800 800                   # standard wheel (-v -X)
r wheel_south_indian.bmp -XJ -X -Xbw -Xw 600 600               # South Indian square chart
r sphere.bmp             -XX -X -Xbw -Xw 800 800               # chart sphere, viewer inside
r sphere_outside.bmp     -XX0 -X -Xbw -Xw 800 800              # chart sphere, viewer outside
r sphere_constel.bmp     -XX -XF -X -Xbw -Xw 800 800           # chart sphere with constellations
r horizon.bmp            -Z -X -Xbw -Xw 1000 500               # local horizon, facing south
r horizon_dome.bmp       -Z0 -X -Xbw -Xw 700 700               # local horizon, zenith-centred dome
r orbit.bmp              -S -X -Xs 300 -Xbw -Xw 700 700        # solar system orbits, 6 AU view
r telescope_moon.bmp     -XZ Moon -X -Xbw -Xw 500 500          # telescope chart on the Moon (phase)
r globe.bmp              -XG -X -Xbw -Xw 600 600               # 3D astro-graph globe
r skymap_stars.bmp       -XW -XF -XU -X -Xs 400 -Xbw -Xw 2048 1024  # rectangular sky map, constellations + stars (1440x720 max)
r sphere.eps             -XX -Xp                               # PostScript (vector)
r sphere.dw              -XX -X3                               # Daedalus 3D wireframe
# Wireframe with the lagna and MC markers as well, for the converter's alignment and check.
GRAHAS="$GRAHAS Ascendant Midheaven" r sphere_asc.dw -XX -X3

python3 - "$OUT" <<'EOF'
import glob, os, sys
from PIL import Image
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.bmp"))):
    Image.open(f).save(f[:-4] + ".png", optimize=True)
    print("png ", os.path.basename(f[:-4] + ".png"))
EOF

# Longitudes: the engine's documented example (docs/index/jyotish-and-tools.md A2), to the minute
# where the docs give only the sign position.
python3 "$HERE/dw2json.py" "$OUT/sphere_asc.dw" "$OUT/sphere.json" --lat 47.6 \
  --objects Sun Moon Mercury Venus Mars Jupiter Saturn Rahu Ketu Asc MC \
  --lon Sun=257.4334 Moon=314.0481 Mercury=271.8333 Venus=282.45 Mars=226.5 Jupiter=71.3667 \
        Saturn=261.9667 Rahu=294.6833 Ketu=114.6966 Asc=354.4883
