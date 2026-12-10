"""python -m examrunner [serve]  (run from server/; settings from the environment, docs/modules/server.md)"""
import sys

from .app import App, serve


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] not in ("serve",):
        print(__doc__)
        return 2
    from .geo import GeoError
    try:
        app = App()
    except GeoError as e:
        print("examrunner: %s" % e, file=sys.stderr)
        return 2
    srv = serve(app)
    print("examrunner listening on http://%s:%d" % srv.server_address[:2], file=sys.stderr)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


sys.exit(main())
