#!/usr/bin/env python3
"""A local stand-in for the Vercel layout (docs/DEPLOY.md): the static site and the /api route of vercel.json.

    python3 tools/vercel_standin.py --api-origin http://127.0.0.1:8750 [--port 8080] [--site DIR]

It builds the site with tools/build_site.sh (into a temporary folder unless --site names one that is
already built), reads the "routes" of vercel.json and applies them in order to every request, as
Vercel does:
  - a route with "status" and no "dest" answers with that status and its headers (the / redirect);
  - a route with "headers" and "continue": true adds those headers to the response and goes on;
  - a route with "dest" rewrites: ${NAME} is taken from the environment for each name in its "env"
    list (MC_API_ORIGIN, which --api-origin sets when it is not already set), $1.. from the match.
    An absolute destination is proxied: method, body, query string and headers go to the origin,
    X-Forwarded-For and X-Real-IP are set to the client's address (Vercel overwrites them), Host is
    the origin's, redirects are passed back to the browser, not followed;
  - {"handle": "filesystem"} serves a file of the site when one matches the path.
Nothing here talks to Vercel. Stop it with Ctrl-C (or by its PID).
"""
import argparse
import http.client
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers",
       "transfer-encoding", "upgrade", "host", "content-length"}
TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".html": "text/html",
         ".json": "application/json", ".glsl": "text/plain", ".woff2": "font/woff2", ".svg": "image/svg+xml"}


def load_routes(path=os.path.join(REPO, "vercel.json")):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["routes"]


def build_site(out):
    subprocess.run(["bash", os.path.join(REPO, "tools", "build_site.sh"), out], check=True,
                   stdout=subprocess.DEVNULL)
    return out


def _subst(text, m, env_names):
    for name in env_names or ():
        text = text.replace("${%s}" % name, os.environ.get(name, "")).replace("$%s" % name, os.environ.get(name, ""))
    return re.sub(r"\$(\d+)", lambda g: m.group(int(g.group(1))) or "", text)


def make_handler(site, routes, log):
    class Handler(BaseHTTPRequestHandler):
        server_version = "vercel-standin/1"
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            if log:
                sys.stderr.write("standin %s\n" % (fmt % args))

        def _send(self, status, headers, body=b""):
            self.send_response(status)
            for k, v in headers:
                self.send_header(k, v)
            if not any(k.lower() == "content-length" for k, _ in headers):
                self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD" and body:
                self.wfile.write(body)

        def _file(self, path, extra):
            rel = urllib.parse.unquote(path).lstrip("/")
            full = os.path.realpath(os.path.join(site, rel))
            if os.path.isdir(full):
                full = os.path.join(full, "index.html")
            if not (full == os.path.realpath(site) or full.startswith(os.path.realpath(site) + os.sep)):
                return False
            if not os.path.isfile(full):
                return False
            ext = os.path.splitext(full)[1].lower()
            ctype = TYPES.get(ext) or mimetypes.guess_type(full)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype == "application/json":
                ctype += "; charset=utf-8"
            with open(full, "rb") as f:
                body = f.read()
            self._send(200, [("Content-Type", ctype), ("Cache-Control", "public, max-age=0, must-revalidate")] + extra,
                       body)
            return True

        def _proxy(self, dest, query, extra):
            u = urllib.parse.urlsplit(dest)
            target = (u.path or "/") + ("?" + "&".join(q for q in (u.query, query) if q) if (u.query or query) else "")
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n) if n else None
            headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP
                       and k.lower() not in ("x-forwarded-for", "x-real-ip")}
            headers["Host"] = u.netloc
            headers["X-Forwarded-For"] = headers["X-Real-IP"] = self.client_address[0]
            headers["X-Forwarded-Host"] = self.headers.get("Host", "")
            headers["X-Forwarded-Proto"] = "http"
            conn_cls = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
            conn = conn_cls(u.hostname, u.port, timeout=60)
            try:
                conn.request(self.command, target, body=body, headers=headers)
                r = conn.getresponse()
                data = r.read()
                out = [(k, v) for k, v in r.getheaders() if k.lower() not in HOP]
            except OSError as e:
                self._send(502, [("Content-Type", "text/plain")] + extra, ("origin unreachable: %s" % e).encode())
                return
            finally:
                conn.close()
            self._send(r.status, out + extra, data)

        def _go(self):
            u = urllib.parse.urlsplit(self.path)
            extra = []
            for route in routes:
                if route.get("handle") == "filesystem":
                    if self.command in ("GET", "HEAD") and self._file(u.path, extra):
                        return
                    continue
                if "methods" in route and self.command not in route["methods"]:
                    continue
                m = re.fullmatch(route["src"], u.path)
                if not m:
                    continue
                hdrs = [(k, _subst(v, m, route.get("env"))) for k, v in (route.get("headers") or {}).items()]
                if "dest" in route:
                    dest = _subst(route["dest"], m, route.get("env"))
                    if re.match(r"^https?://", dest):
                        return self._proxy(dest, u.query, extra + hdrs)
                    u = urllib.parse.urlsplit(dest + ("?" + u.query if u.query and "?" not in dest else ""))
                    extra += hdrs
                    continue
                if "status" in route:
                    return self._send(route["status"], extra + hdrs)
                extra += hdrs
                if not route.get("continue"):
                    break
            self._send(404, [("Content-Type", "text/plain; charset=utf-8")] + extra, b"not found")

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _go

    return Handler


def serve(site, port=0, host="127.0.0.1", routes=None, log=False):
    srv = ThreadingHTTPServer((host, port), make_handler(site, routes or load_routes(), log))
    srv.daemon_threads = True
    return srv


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--api-origin", help="the server's origin, e.g. http://127.0.0.1:8750 (sets MC_API_ORIGIN "
                                         "unless it is set)")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--site", help="an assembled site folder (default: build one into a temporary folder)")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    if a.api_origin and not os.environ.get("MC_API_ORIGIN"):
        os.environ["MC_API_ORIGIN"] = a.api_origin.rstrip("/")
    if not os.environ.get("MC_API_ORIGIN"):
        ap.error("set MC_API_ORIGIN or pass --api-origin")
    tmp = None
    site = a.site
    if not site:
        tmp = tempfile.mkdtemp(prefix="mc-site-")
        site = build_site(os.path.join(tmp, "_site"))
    srv = serve(site, a.port, a.host, log=not a.quiet)
    print("standin listening on http://%s:%d (site %s, /api/* -> %s)" % (a.host, srv.server_address[1], site,
                                                                         os.environ["MC_API_ORIGIN"]), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
