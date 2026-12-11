#!/usr/bin/env bash
# Codespaces post-create: everything the alpha test needs, once per codespace (idempotent; safe to rerun).
#   1. Python packages (server/requirements.txt)
#   2. the GeoNames place database (download.geonames.org, cities1000, about 165,000 places)
#   3. the Jyotish driver, compiled from the Swiss Ephemeris sources in AstroFAIT (Astrolog 7.80),
#      kept in this repository (modules/astrofait), with its .se1 ephemeris files beside it
#      and the Babylonian driver from the same sources (modules/babylonian/build.sh)
#   4. a headless Astrolog from the same sources, for each subject's chart sphere (the armillary)
# Paths can be overridden: MC_DATA_DIR (default server/data), ASTROFAIT_DIR (default modules/astrofait).
# docs/ALPHA-QA.md
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${MC_DATA_DIR:-$REPO/server/data}"
ASTROFAIT_DIR="${ASTROFAIT_DIR:-$REPO/modules/astrofait}"
PY="${PYTHON:-python3}"
step() { printf '\n== %s\n' "$*"; }

step "1/4 Python packages"
"$PY" -m pip install --disable-pip-version-check -q -r "$REPO/server/requirements.txt"

step "2/4 GeoNames place database -> $DATA/geonames.sqlite"
mkdir -p "$DATA"
if [ -s "$DATA/geonames.sqlite" ]; then
  echo "already built"
else
  (cd "$REPO/server" && "$PY" -m examrunner.geonames_import build --db "$DATA/geonames.sqlite")
fi

step "3/4 Jyotish and Babylonian drivers ($ASTROFAIT_DIR -> $REPO/modules/jyotish/build/drv, $REPO/modules/babylonian/build/drv_bab)"
if ! command -v g++ >/dev/null; then
  sudo apt-get update -q && sudo apt-get install -y -q g++
fi
ls "$ASTROFAIT_DIR"/sepl_18.se1 "$ASTROFAIT_DIR"/semo_18.se1 >/dev/null
bash "$REPO/modules/jyotish/build.sh" "$ASTROFAIT_DIR"
# smoke chart from the real ephemeris (the Moon must come from the .se1 files, not the Moshier fallback)
(cd "$REPO/modules/jyotish" && "$PY" jyotish.py --ephe "$ASTROFAIT_DIR" --drv build/drv --name smoke \
   --local "1990-01-01 12:00" --tz America/Los_Angeles --lat 47.6 --lon -122.3 --asof 2026-12-10 >/dev/null)
echo "Jyotish driver ok"
bash "$REPO/modules/babylonian/build.sh" "$ASTROFAIT_DIR"
# smoke run, date only (refuses a driver that fell back to the Moshier ephemeris)
(cd "$REPO/modules" && "$PY" -m babylonian chart --date 1990-01-01 --ephe "$ASTROFAIT_DIR" --name smoke >/dev/null)
echo "Babylonian driver ok"

step "4/4 headless Astrolog ($ASTROFAIT_DIR -> $REPO/modules/visualizer/astrofait/build/astrolog)"
command -v make >/dev/null || { sudo apt-get update -q && sudo apt-get install -y -q make; }
bash "$REPO/modules/visualizer/astrofait/build.sh" "$ASTROFAIT_DIR"
# smoke sphere: the engine's example chart, from the real ephemeris
(cd "$REPO/modules" && MC_ASTROLOG_EPHE="$ASTROFAIT_DIR" "$PY" -m visualizer.astrofait.chart_sphere \
   --astrolog "$REPO/modules/visualizer/astrofait/build/astrolog" --date 1990-01-01 --time 12:00 \
   --tz America/Los_Angeles --lat 47.6 --lon -122.3 >/dev/null)
echo "Astrolog ok"

printf '\nReady. The app starts in the terminal when you open the codespace (.devcontainer/start.sh).\n'
