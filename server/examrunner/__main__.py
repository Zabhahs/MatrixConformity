"""python -m examrunner [serve]     run the API and the UI (run from server/; settings from the environment,
                                  docs/modules/server.md)
python -m examrunner owner-hash  read a passphrase and print the MC_OWNER_PASS_HASH value for it"""
import getpass
import os
import sys

import mclog

from .app import App, serve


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


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "owner-hash":
        return owner_hash()
    if argv and argv[0] not in ("serve",):
        print(__doc__)
        return 2
    mclog.configure(level="INFO")  # MC_LOG_LEVEL, when set, wins
    from .geo import GeoError
    try:
        app = App()
    except GeoError as e:
        print("examrunner: %s" % e, file=sys.stderr)
        return 2
    srv = serve(app)
    mclog.emit("server.start", mclog.INFO, address="http://%s:%d" % srv.server_address[:2],
               ui=app.cfg.serve_static, owner_access=bool(app.cfg.owner_pass_hash),
               providers=sorted(app.cfg.providers), dev_login=app.cfg.dev_login,
               data_dir=app.cfg.data_dir or os.getcwd())
    print("examrunner listening on http://%s:%d%s" % (srv.server_address[:2] + ("/" if app.cfg.serve_static else "",)),
          file=sys.stderr)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


sys.exit(main())
