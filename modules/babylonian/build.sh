#!/usr/bin/env bash
# Builds the Babylonian sky driver (drv_bab.cpp) from the Swiss Ephemeris sources in AstroFAIT
# (modules/astrofait), and puts beside it the star file it reads first: AstroFAIT's sefstars.txt
# with the theta Cancri record of data/stars_bab.txt appended. The Jyotish driver is not touched.
# Usage: ./build.sh [/path/to/astrofait]   (default: the copy kept in this repo, modules/astrofait)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ASTROFAIT="${1:-$HERE/../../modules/astrofait}"
BUILD="$HERE/build"
mkdir -p "$BUILD"
cp "$ASTROFAIT"/swe*.cpp "$ASTROFAIT"/swe*.h "$BUILD"/
cp "$HERE/../jyotish/stub/astrolog.h" "$HERE/drv_bab.cpp" "$BUILD"/
cat "$ASTROFAIT/sefstars.txt" "$HERE/data/stars_bab.txt" > "$BUILD/sefstars.txt"
SRC="swecl.cpp swedate.cpp swehel.cpp swehouse.cpp swejpl.cpp swemmoon.cpp swemplan.cpp sweph.cpp swephlib.cpp"
cd "$BUILD"
g++ -O -w -fpermissive -o drv_bab drv_bab.cpp $SRC -lm -ldl
echo "built $BUILD/drv_bab"
