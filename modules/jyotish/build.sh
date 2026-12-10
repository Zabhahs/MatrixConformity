#!/usr/bin/env bash
# Builds the ephemeris driver from the Swiss Ephemeris sources in an AstroFAIT checkout.
# Usage: ./build.sh /path/to/astrofait
set -euo pipefail
ASTROFAIT="${1:?path to an AstroFAIT checkout}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD="$HERE/build"
mkdir -p "$BUILD"
cp "$ASTROFAIT"/swe*.cpp "$ASTROFAIT"/swe*.h "$BUILD"/
cp "$HERE/stub/astrolog.h" "$HERE/drv.cpp" "$BUILD"/
cd "$BUILD"
g++ -O -w -fpermissive -o drv drv.cpp swecl.cpp swedate.cpp swehouse.cpp swejpl.cpp \
  swemmoon.cpp swemplan.cpp sweph.cpp swephlib.cpp -lm -ldl
echo "built $BUILD/drv"
