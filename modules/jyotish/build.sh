#!/usr/bin/env bash
# Builds the ephemeris driver from the Swiss Ephemeris sources in AstroFAIT (modules/astrofait, kept and tuned in this repo).
# Usage: ./build.sh [/path/to/astrofait]   (default: the copy kept in this repo, modules/astrofait)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ASTROFAIT="${1:-$HERE/../../modules/astrofait}"
BUILD="$HERE/build"
mkdir -p "$BUILD"
cp "$ASTROFAIT"/swe*.cpp "$ASTROFAIT"/swe*.h "$BUILD"/
cp "$HERE/stub/astrolog.h" "$HERE/drv.cpp" "$BUILD"/
cd "$BUILD"
g++ -O -w -fpermissive -o drv drv.cpp swecl.cpp swedate.cpp swehouse.cpp swejpl.cpp \
  swemmoon.cpp swemplan.cpp sweph.cpp swephlib.cpp -lm -ldl
echo "built $BUILD/drv"
