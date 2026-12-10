#!/usr/bin/env bash
# Build a headless Astrolog 7.80 (AstroFAIT) from the copy kept in this repo (modules/astrofait) with
# build.sh and render the engine's documented example chart (1990-01-01 12:00 PST, 47.6 N 122.3 W,
# sidereal Lahiri, whole signs) as bitmaps, PostScript and a Daedalus wireframe; convert the bitmaps
# to PNG, and compute the chart sphere JSON with sphere.py (the code the server runs for each
# subject's scene.armillary). See docs/visualizer/astrofait-render.md.
#
#   ./render.sh [<astrofait-dir>|-] <work-dir> [<out-dir>]    (- or empty: modules/astrofait)
#
# The sources are compiled under <work-dir>/build; nothing is written into the checkout.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); A1="${1:--}"; [ "$A1" = "-" ] && A1="$HERE/../../astrofait"
SRC=$(cd "$A1" && pwd); WORK=$(mkdir -p "$2" && cd "$2" && pwd)
OUT=$(mkdir -p "${3:-$WORK/out}" && cd "${3:-$WORK/out}" && pwd)
B="$WORK/build"

[ -x "$B/astrolog" ] || bash "$HERE/build.sh" "$SRC" "$B"
cd "$SRC"   # Astrolog finds the .se1 ephemeris files (and astrolog.as) in the current directory
AST="$B/astrolog"

CHART="-qa 1 1 1990 12:00 8W 122.3W 47.6N -s Lahiri -c 14"
GRAHAS="-R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South"
r() { local f=$1; shift; "$AST" $CHART $GRAHAS "$@" -Xo "$OUT/$f" > "$OUT/$f.log" 2>&1 \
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

# The chart sphere as JSON, exactly as the server computes it for a subject (sphere.py: the same chart
# in UTC, Astrolog's own longitudes for the ecliptic fit and the check; dw2json.convert()).
PYTHONPATH="$HERE/../..${PYTHONPATH:+:$PYTHONPATH}" MC_ASTROLOG_EPHE="$SRC" python3 -m visualizer.astrofait.sphere \
  --astrolog "$AST" --date 1990-01-01 --time 12:00 --tz America/Los_Angeles --lat 47.6 --lon -122.3 \
  -o "$OUT/sphere.json"
