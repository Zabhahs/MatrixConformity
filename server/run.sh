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
mkdir -p "$MC_DATA_DIR"
if [ "${1:-}" = "--offline" ]; then
  export MC_GEONAMES_DB="${MC_GEONAMES_DB:-$MC_DATA_DIR/geonames-fixture.sqlite}"
  [ -f "$MC_GEONAMES_DB" ] || python3 -m examrunner.geonames_import build --src tests/fixtures/geonames --db "$MC_GEONAMES_DB"
fi
exec python3 -m examrunner serve
