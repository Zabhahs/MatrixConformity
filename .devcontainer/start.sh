#!/usr/bin/env bash
# Codespaces post-attach: start the whole app (server/run.sh) on port 8750 with the real Jyotish
# and Babylonian drivers, the full GeoNames database, the development login off and INFO logs in the data dir.
# Sign-in: owner access. MC_OWNER_PASS_HASH comes from your Codespaces secret; without it the server
# prints a one-time passphrase below on its first start. docs/ALPHA-QA.md
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
export MC_DATA_DIR="${MC_DATA_DIR:-$REPO/server/data}"
export MC_PORT="${MC_PORT:-8750}"
export MC_DEV_LOGIN=0
export MC_GEONAMES_DB="${MC_GEONAMES_DB:-$MC_DATA_DIR/geonames.sqlite}"
export MC_JYOTISH_DRV="${MC_JYOTISH_DRV:-$REPO/modules/jyotish/build/drv}"
export MC_JYOTISH_EPHE="${MC_JYOTISH_EPHE:-${ASTROFAIT_DIR:-$REPO/modules/astrofait}}"
export MC_BABYLONIAN_DRV="${MC_BABYLONIAN_DRV:-$REPO/modules/babylonian/build/drv_bab}"
export MC_BABYLONIAN_EPHE="${MC_BABYLONIAN_EPHE:-$MC_JYOTISH_EPHE}"
export MC_LOG_LEVEL="${MC_LOG_LEVEL:-INFO}"
export MC_LOG_FILE="${MC_LOG_FILE:-$MC_DATA_DIR/mc-log.jsonl}"
if [ -n "${CODESPACE_NAME:-}" ] && [ -n "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]; then
  export MC_PUBLIC_URL="${MC_PUBLIC_URL:-https://$CODESPACE_NAME-$MC_PORT.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
fi
if [ ! -x "$MC_JYOTISH_DRV" ] || [ ! -x "$MC_BABYLONIAN_DRV" ] || [ ! -s "$MC_GEONAMES_DB" ]; then
  echo "Setup has not finished: running .devcontainer/post-create.sh first."
  bash "$REPO/.devcontainer/post-create.sh"
fi
if python3 -c "import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1', int(sys.argv[1]))) == 0 else 1)" "$MC_PORT"; then
  echo "The app is already running on port $MC_PORT (Ports tab: 'MatrixConformity app')."
  exit 0
fi
# Default owner passphrase for the codespace: pikachupikachu (hash only), used when no secret is set
# and no passphrase hash has been stored yet.
if [ -z "${MC_OWNER_PASS_HASH:-}" ] && [ ! -s "$MC_DATA_DIR/owner_pass_hash" ]; then
  mkdir -p "$MC_DATA_DIR"
  ( umask 077; echo 'pbkdf2_sha256$600000$zfRjBgpoOficzvdWzB1XFg==$dcaJX+DD5UqfMF4cz/XxTDvsGaL2dsAv0HGb2pWbsrU=' > "$MC_DATA_DIR/owner_pass_hash" )
  echo "Owner sign-in: the default passphrase pikachupikachu."
fi
if [ -n "${MC_OWNER_PASS_HASH:-}" ]; then
  echo "Owner sign-in: your MC_OWNER_PASS_HASH Codespaces secret."
else
  echo "MC_OWNER_PASS_HASH is not set: the server prints a one-time passphrase on its first start"
  echo "(or reuses the one whose hash is in $MC_DATA_DIR/owner_pass_hash)."
fi
echo "Logs: $MC_LOG_FILE  ·  app: ${MC_PUBLIC_URL:-http://127.0.0.1:$MC_PORT}/"
exec bash "$REPO/server/run.sh"
