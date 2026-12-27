"""python -m examrunner [serve]     run the API and the UI (run from server/; settings from the environment,
                                  docs/modules/server.md)
python -m examrunner owner-hash  read a passphrase and print the MC_OWNER_PASS_HASH value for it
python -m examrunner remind [--dry-run]
                                  send the reminders that are due now (run it every few minutes, at most
                                  hourly apart); --dry-run only prints who would be reminded
python -m examrunner backup [--dest DIR]
                                  online copy of both SQLite stores (SQLite backup API) into DIR
                                  (default: <data dir>/backups/<UTC time>/), with a manifest and checksums
python -m examrunner restore DIR put a backup back in place of both stores (stop the server first)
python -m examrunner export-bundle -o DIR     both stores as a lossless JSONL bundle (docs/modules/profile.md)
python -m examrunner import-bundle DIR        load a bundle into empty stores (MC_DB / MC_PROFILE_DB may be
                                              postgresql:// URLs)
python -m examrunner query [--runner] ...     read-only SQL or named questions over the views
                                              (python -m examrunner query --help)

The stores are MC_DB and MC_PROFILE_DB (or MC_DATA_DIR/examrunner.sqlite and profile.sqlite)."""
import argparse
import getpass
import hashlib
import json
import os
import sys

import mclog

from .app import App, serve
from .config import Config


def owner_hash():
    from .owner import make_hash
    if sys.stdin.isatty():
        p = getpass.getpass("Owner passphrase: ")
        if p != getpass.getpass("Again: "):
            print("examrunner: the two entries differ", file=sys.stderr)
            return 2
    else:
        p = sys.stdin.readline().rstrip("\n")
    if len(p) < 12:
        print("examrunner: use a passphrase of 12 characters or more", file=sys.stderr)
        return 2
    print(make_hash(p))
    return 0


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


STORE_FILES = (("runner", "db_path", "examrunner.sqlite"), ("profile", "profile_db_path", "profile.sqlite"))


def backup(argv):
    from uprofile import adapter
    ap = argparse.ArgumentParser(prog="examrunner backup")
    ap.add_argument("--dest", help="directory to write (default <data dir>/backups/<UTC time>)")
    a = ap.parse_args(argv)
    cfg = Config.from_env()
    dest = a.dest or os.path.join(cfg.data_dir or os.getcwd(), "backups", adapter.now_iso().replace(":", ""))
    os.makedirs(dest, exist_ok=True)
    manifest = {"format": "matrixconformity-backup", "version": 1, "created_at": adapter.now_iso(), "files": {}}
    for store, attr, name in STORE_FILES:
        src = getattr(cfg, attr)
        if adapter.dialect_of(src) != "sqlite":
            print("examrunner backup: %s is PostgreSQL; use export-bundle or pg_dump" % store, file=sys.stderr)
            return 2
        if not os.path.exists(adapter.sqlite_path(src)):
            print("examrunner backup: %s store %s does not exist yet; skipped" % (store, src), file=sys.stderr)
            continue
        out = os.path.join(dest, name)
        adapter.backup_sqlite(adapter.sqlite_path(src), out)
        manifest["files"][name] = {"store": store, "source": os.path.abspath(src), "sha256": _sha256(out),
                                   "bytes": os.path.getsize(out)}
        print("%s -> %s" % (src, out))
    with open(os.path.join(dest, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print("backup written to %s (GeoNames is reference data and is rebuilt, not backed up)" % dest)
    return 0


def restore(argv):
    from uprofile import adapter
    ap = argparse.ArgumentParser(prog="examrunner restore")
    ap.add_argument("dir", help="a directory written by examrunner backup")
    a = ap.parse_args(argv)
    cfg = Config.from_env()
    with open(os.path.join(a.dir, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    for name, info in manifest["files"].items():
        if _sha256(os.path.join(a.dir, name)) != info["sha256"]:
            print("examrunner restore: %s does not match its checksum; nothing restored" % name, file=sys.stderr)
            return 1
    for store, attr, name in STORE_FILES:
        if name not in manifest["files"]:
            continue
        target = adapter.sqlite_path(getattr(cfg, attr))
        adapter.restore_sqlite(os.path.join(a.dir, name), target)
        print("%s -> %s" % (os.path.join(a.dir, name), target))
    return 0


def bundle_cmd(cmd, argv):
    from uprofile import bundle
    ap = argparse.ArgumentParser(prog="examrunner " + cmd)
    if cmd == "export-bundle":
        ap.add_argument("-o", "--out", required=True)
    else:
        ap.add_argument("bundle")
    a = ap.parse_args(argv)
    cfg = Config.from_env()
    try:
        if cmd == "export-bundle":
            m = bundle.export_bundle(a.out, cfg.profile_db_path, cfg.db_path)
            for store, s in m["stores"].items():
                print("%s: %d rows" % (store, sum(t["rows"] for t in s["tables"].values())))
            print("bundle written to %s" % a.out)
        else:
            for store, counts in bundle.import_bundle(a.bundle, cfg.profile_db_path, cfg.db_path).items():
                print("%s: %d rows" % (store, sum(counts.values())))
    except bundle.BundleError as e:
        print("examrunner %s: %s" % (cmd, e), file=sys.stderr)
        return 1
    return 0


def remind_cmd(argv):
    import datetime as dt
    from . import push
    from .db import DB
    ap = argparse.ArgumentParser(prog="examrunner remind")
    ap.add_argument("--dry-run", action="store_true", help="print who would be reminded; send and write nothing")
    a = ap.parse_args(argv)
    cfg = Config.from_env()
    db = DB(cfg.db_path)
    try:
        if a.dry_run:
            due = push.due(db, dt.datetime.now(dt.timezone.utc))
            for account, day in due:
                print("%s  %s %s %s" % (account["subject_uid"], day, account["at_time"], push.zone_of(account)))
            print("%d due" % len(due))
        else:
            send_with = push.sender(cfg)
            done = push.remind(db, send_with)
            print("%d reminded, %d messages %s" % (len(done), sum(len(s) for _, s in done),
                                                   "sent" if send_with.delivers else "recorded, none sent"))
    finally:
        db.close()
    return 0


def query_cmd(argv):
    from uprofile import adapter, db, query
    from .db import open_db
    ap = argparse.ArgumentParser(prog="examrunner query", description=query.__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runner", action="store_true", help="query the runner's store (v_answer, v_exam_session) "
                                                          "instead of the profile store")
    query.add_arguments(ap)
    a = ap.parse_args(argv)
    cfg = Config.from_env()
    target = cfg.db_path if a.runner else cfg.profile_db_path
    (open_db(target) if a.runner else db.open_store(target)).close()  # migrate first
    conn = adapter.connect(target, readonly=True)
    try:
        return query.main(conn, a, sys.stdout)
    except Exception as e:
        print("examrunner query: %s" % e, file=sys.stderr)
        return 1
    finally:
        conn.close()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "serve"
    if cmd == "owner-hash":
        return owner_hash()
    if cmd == "remind":
        return remind_cmd(argv[1:])
    if cmd == "backup":
        return backup(argv[1:])
    if cmd == "restore":
        return restore(argv[1:])
    if cmd in ("export-bundle", "import-bundle"):
        return bundle_cmd(cmd, argv[1:])
    if cmd == "query":
        return query_cmd(argv[1:])
    if cmd != "serve":
        print(__doc__)
        return 2
    mclog.configure(level="INFO")  # MC_LOG_LEVEL, when set, wins
    from .geo import GeoError
    from . import owner
    cfg = Config.from_env()
    generated = False
    if not cfg.owner_pass_hash and not cfg.dev_login:
        # no passphrase hash configured and no development login: make a one-time passphrase
        cfg.owner_pass_hash, generated = owner.bootstrap(cfg.data_dir or os.getcwd())
    try:
        app = App(cfg)
    except GeoError as e:
        print("examrunner: %s" % e, file=sys.stderr)
        return 2
    srv = serve(app)
    mclog.emit("server.start", mclog.INFO, address="http://%s:%d" % srv.server_address[:2],
               ui=app.cfg.serve_static, owner_access=bool(app.cfg.owner_pass_hash),
               owner_hash_source="environment" if os.environ.get("MC_OWNER_PASS_HASH") else
               ("generated" if generated else ("data dir" if app.cfg.owner_pass_hash else None)),
               providers=sorted(app.cfg.providers), dev_login=app.cfg.dev_login, guest_login=app.cfg.guest_login,
               data_dir=app.cfg.data_dir or os.getcwd())
    print("examrunner listening on http://%s:%d%s" % (srv.server_address[:2] + ("/" if app.cfg.serve_static else "",)),
          file=sys.stderr)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


sys.exit(main())
