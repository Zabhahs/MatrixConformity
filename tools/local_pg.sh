#!/usr/bin/env bash
# A throwaway PostgreSQL server for the PostgreSQL tests (EndToEndPostgres, test_durable, test_pg_*).
#
#   tools/local_pg.sh start [DIR] [--ssl]   initdb into DIR (default: a new temp folder), start on a free port
#                                           with the socket in DIR; prints UPROFILE_TEST_PG=... and the PID
#   tools/local_pg.sh stop DIR              stop the server started in DIR (pg_ctl stop, fast mode)
#
# --ssl turns on TLS with a self-signed certificate made in DIR, so a URL with sslmode=require can be tried
# (the role "tls" may connect only over TLS: hostssl in pg_hba.conf; postgres may use either).
# Needs the PostgreSQL server binaries (Debian/Ubuntu: apt-get install postgresql-16; or set PG_BIN).
# initdb and the server refuse to run as root. Run as root, the script starts them in a user namespace
# where they are uid 1000 (unshare, util-linux 2.38+), so DIR may sit under folders only root can open;
# without unshare it falls back to the postgres user, and DIR and its parents must then be reachable by it.
#
#   eval "$(tools/local_pg.sh start /tmp/pgtest | grep ^export)"
#   (cd server && python3 -m unittest tests.test_storage)
#   tools/local_pg.sh stop /tmp/pgtest
set -euo pipefail

PG_BIN="${PG_BIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
[ -x "$PG_BIN/initdb" ] || { echo "no PostgreSQL server binaries (set PG_BIN, or install postgresql-16)" >&2; exit 1; }

if [ "$(id -u)" != 0 ]; then
  as_pg() { "$@"; }
elif unshare --user --map-user=1000 --map-group=1000 true 2>/dev/null; then
  as_pg() { unshare --user --map-user=1000 --map-group=1000 "$@"; }
else
  as_pg() { runuser -u postgres -- "$@"; }
  NEED_CHOWN=1
fi

cmd="${1:-}"; shift || true
case "$cmd" in
  start)
    DIR=""; SSL=0
    for a in "$@"; do
      case "$a" in --ssl) SSL=1 ;; *) DIR="$a" ;; esac
    done
    [ -n "$DIR" ] || DIR="$(mktemp -d)"
    mkdir -p "$DIR"
    DIR="$(cd "$DIR" && pwd)"
    [ -n "${NEED_CHOWN:-}" ] && chown postgres "$DIR"
    PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')"
    if [ ! -f "$DIR/data/PG_VERSION" ]; then
      as_pg "$PG_BIN/initdb" -D "$DIR/data" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >"$DIR/initdb.log"
      if [ "$SSL" = 1 ]; then
        as_pg openssl req -new -x509 -days 30 -nodes -subj "/CN=localhost" \
          -keyout "$DIR/data/server.key" -out "$DIR/data/server.crt" 2>/dev/null
        chmod 600 "$DIR/data/server.key"
        printf "ssl = on\nssl_cert_file = 'server.crt'\nssl_key_file = 'server.key'\n" >>"$DIR/data/postgresql.conf"
        # the role "tls" only over TLS; everything else as initdb set it (trust, local and host)
        { echo "hostssl all tls 127.0.0.1/32 trust"; echo "hostnossl all tls 127.0.0.1/32 reject";
          cat "$DIR/data/pg_hba.conf"; } >"$DIR/hba.tmp"
        cat "$DIR/hba.tmp" >"$DIR/data/pg_hba.conf"; rm -f "$DIR/hba.tmp"
      fi
    fi
    as_pg "$PG_BIN/pg_ctl" -D "$DIR/data" -l "$DIR/server.log" -w \
      -o "-p $PORT -k $DIR -c listen_addresses=127.0.0.1" start >/dev/null
    if [ "$SSL" = 1 ]; then
      as_pg "$PG_BIN/psql" -h "$DIR" -p "$PORT" -U postgres -d postgres -qc \
        "DO \$\$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='tls') THEN CREATE ROLE tls LOGIN CREATEDB; END IF; END\$\$;" >/dev/null
    fi
    PID="$(head -1 "$DIR/data/postmaster.pid")"
    echo "export UPROFILE_TEST_PG=postgresql://postgres@127.0.0.1:$PORT/postgres"
    [ "$SSL" = 1 ] && echo "export UPROFILE_TEST_PG_TLS=postgresql://tls@127.0.0.1:$PORT/postgres?sslmode=require"
    echo "# server PID $PID, data in $DIR/data, log $DIR/server.log; stop: tools/local_pg.sh stop $DIR"
    ;;
  stop)
    DIR="${1:?usage: tools/local_pg.sh stop DIR}"
    as_pg "$PG_BIN/pg_ctl" -D "$DIR/data" -m fast -w stop
    ;;
  *)
    sed -n '2,17p' "$0"; exit 2 ;;
esac
