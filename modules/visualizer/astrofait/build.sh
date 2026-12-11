#!/usr/bin/env bash
# Builds a headless Astrolog 7.80 (AstroFAIT) from the copy kept in this repo (modules/astrofait): the
# binary the server runs for each subject's chart sphere (chart_sphere.py, scene.armillary) and render.sh uses.
# Usage: ./build.sh [<astrofait-dir>|-] [<out-dir>]
#   <astrofait-dir>  default (or -): modules/astrofait
#   <out-dir>        default: modules/visualizer/astrofait/build; the binary is <out-dir>/astrolog
# The sources are copied to <out-dir>/src and compiled there; nothing is written into the checkout.
# No X11: the X11 define (astrolog.h:69) is commented out and the program links without -lX11.
# docs/visualizer/astrofait-render.md, section 1.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="${1:--}"; [ "$SRC" = "-" ] && SRC="$HERE/../../astrofait"
SRC="$(cd "$SRC" && pwd)"
OUT="$(mkdir -p "${2:-$HERE/build}" && cd "${2:-$HERE/build}" && pwd)"
B="$OUT/src"
rm -rf "$B"; mkdir -p "$B"
cp "$SRC"/*.cpp "$SRC"/*.h "$SRC"/Makefile "$B"/
sed -i 's|^#define X11 |//#define X11 |' "$B/astrolog.h"
grep -q '^//#define X11 ' "$B/astrolog.h" || { echo "astrolog.h: the X11 define was not found" >&2; exit 1; }
make -C "$B" -j"$(nproc 2>/dev/null || echo 2)" LIBS="-lm -ldl" > "$OUT/make.log" 2>&1 \
  || { tail -20 "$OUT/make.log" >&2; echo "Astrolog build failed: $OUT/make.log" >&2; exit 1; }
cp "$B/astrolog" "$OUT/astrolog.new" && mv -f "$OUT/astrolog.new" "$OUT/astrolog"
rm -rf "$B"
echo "built $OUT/astrolog"
