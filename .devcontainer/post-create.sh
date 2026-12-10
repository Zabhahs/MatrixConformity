#!/usr/bin/env bash
# Codespaces post-create: everything the alpha test needs, once per codespace (idempotent; safe to rerun).
#   1. Python packages (server/requirements.txt)
#   2. the GeoNames place database (download.geonames.org, cities1000, about 165,000 places)
#   3. the Jyotish driver, compiled from the Swiss Ephemeris sources in AstroFAIT (Astrolog 7.80),
#      fetched from its public upstream, with AstroFAIT's .se1 ephemeris files beside it
# Paths can be overridden: MC_DATA_DIR (default server/data), ASTROFAIT_DIR (default ~/astrofait).
# docs/ALPHA-QA.md
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${MC_DATA_DIR:-$REPO/server/data}"
ASTROFAIT_DIR="${ASTROFAIT_DIR:-$HOME/astrofait}"
ASTROFAIT_URL="${ASTROFAIT_URL:-https://github.com/zabhahs/astrofait.git}"
ASTROFAIT_COMMIT="${ASTROFAIT_COMMIT:-b28a3ab9fbac34fd68c851e61da79cf430d92f58}"
PY="${PYTHON:-python3}"
step() { printf '\n== %s\n' "$*"; }

step "1/3 Python packages"
"$PY" -m pip install --disable-pip-version-check -q -r "$REPO/server/requirements.txt"

step "2/3 GeoNames place database -> $DATA/geonames.sqlite"
mkdir -p "$DATA"
if [ -s "$DATA/geonames.sqlite" ]; then
  echo "already built"
else
  (cd "$REPO/server" && "$PY" -m examrunner.geonames_import build --db "$DATA/geonames.sqlite")
fi

step "3/3 Jyotish driver (AstroFAIT $ASTROFAIT_COMMIT -> $REPO/modules/jyotish/build/drv)"
if ! command -v g++ >/dev/null; then
  sudo apt-get update -q && sudo apt-get install -y -q g++
fi
if [ ! -d "$ASTROFAIT_DIR/.git" ]; then
  git init -q "$ASTROFAIT_DIR"
  git -C "$ASTROFAIT_DIR" remote add origin "$ASTROFAIT_URL"
fi
if [ "$(git -C "$ASTROFAIT_DIR" rev-parse HEAD 2>/dev/null || true)" != "$ASTROFAIT_COMMIT" ]; then
  git -C "$ASTROFAIT_DIR" fetch -q --depth 1 origin "$ASTROFAIT_COMMIT"
  git -C "$ASTROFAIT_DIR" checkout -q --detach FETCH_HEAD
fi
ls "$ASTROFAIT_DIR"/sepl_18.se1 "$ASTROFAIT_DIR"/semo_18.se1 >/dev/null
bash "$REPO/modules/jyotish/build.sh" "$ASTROFAIT_DIR"
# smoke chart from the real ephemeris (the Moon must come from the .se1 files, not the Moshier fallback)
(cd "$REPO/modules/jyotish" && "$PY" jyotish.py --ephe "$ASTROFAIT_DIR" --drv build/drv --name smoke \
   --local "1990-01-01 12:00" --tz America/Los_Angeles --lat 47.6 --lon -122.3 --asof 2026-12-10 >/dev/null)
echo "Jyotish driver ok"

printf '\nReady. The app starts in the terminal when you open the codespace (.devcontainer/start.sh).\n'
