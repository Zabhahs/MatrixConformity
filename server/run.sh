#!/usr/bin/env bash
# The whole app, locally, in one command: ./server/run.sh   then open http://127.0.0.1:8750/
# API, UI (live mode) and the soul renderer from one process. Stores go to server/data/.
#   ./server/run.sh --offline   use the bundled ~100-place GeoNames fixture instead of downloading cities1000
# Any MC_* variable set in the environment wins (docs/modules/server.md, docs/modules/logging.md).
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import jwt, cryptography, jsonschema, timezonefinder, tzdata" 2>/dev/null \
  || python3 -m pip install -r requirements.txt
export MC_DATA_DIR="${MC_DATA_DIR:-$PWD/data}"
export MC_DEV_LOGIN="${MC_DEV_LOGIN:-1}"
export MC_GUEST_LOGIN="${MC_GUEST_LOGIN:-1}"
export MC_OWNER_PASS_HASH="${MC_OWNER_PASS_HASH:-$(cat owner_pass_hash.default)}"
mkdir -p "$MC_DATA_DIR"
if [ "${1:-}" = "--offline" ]; then
  export MC_GEONAMES_DB="${MC_GEONAMES_DB:-$MC_DATA_DIR/geonames-fixture.sqlite}"
  [ -f "$MC_GEONAMES_DB" ] || python3 -m examrunner.geonames_import build --src tests/fixtures/geonames --db "$MC_GEONAMES_DB"
fi
# Jyotish: build the driver from the copy kept in this repo (modules/astrofait) if it is missing.
REPO="$(cd .. && pwd)"
if [ ! -x "$REPO/modules/jyotish/build/drv" ] && command -v g++ >/dev/null; then
  bash "$REPO/modules/jyotish/build.sh" >/dev/null || echo "Jyotish driver build failed; charts are off" >&2
fi
if [ -x "$REPO/modules/jyotish/build/drv" ]; then
  export MC_JYOTISH_DRV="${MC_JYOTISH_DRV:-$REPO/modules/jyotish/build/drv}"
  export MC_JYOTISH_EPHE="${MC_JYOTISH_EPHE:-$REPO/modules/astrofait}"
fi
# Babylonian reading (births without a time or a place): its driver from the same sources.
if [ ! -x "$REPO/modules/babylonian/build/drv_bab" ] && command -v g++ >/dev/null; then
  bash "$REPO/modules/babylonian/build.sh" >/dev/null || echo "Babylonian driver build failed; date-only readings are off" >&2
fi
if [ -x "$REPO/modules/babylonian/build/drv_bab" ]; then
  export MC_BABYLONIAN_DRV="${MC_BABYLONIAN_DRV:-$REPO/modules/babylonian/build/drv_bab}"
  export MC_BABYLONIAN_EPHE="${MC_BABYLONIAN_EPHE:-${MC_JYOTISH_EPHE:-$REPO/modules/astrofait}}"
fi
exec python3 -m examrunner serve
