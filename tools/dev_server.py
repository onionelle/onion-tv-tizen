#!/usr/bin/env python3
"""Serve the app pages for a desktop preview.

The TV relay is tools/cms_relay.py. This preview uses the same proxy code
so a browser on this port can read CMS hosts that omit CORS headers.
Do not run it on port 8765 while the relay is running.
"""

import os
import urllib.parse
from http.server import ThreadingHTTPServer

import cms_relay

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".xml": "application/xml",
}


class Handler(cms_relay.RelayHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/cms-proxy":
            self.proxy(parsed)
            return
        self.static(parsed.path)

    def static(self, path):
        relative = urllib.parse.unquote(path).lstrip("/")
        if not relative:
            relative = "index.html"
        candidate = os.path.realpath(os.path.join(ROOT, relative))
        if not candidate.startswith(ROOT + os.sep) and candidate != ROOT:
            self.send_error(403)
            return
        if not os.path.isfile(candidate):
            self.send_error(404)
            return
        with open(candidate, "rb") as handle:
            body = handle.read()
        ext = os.path.splitext(candidate)[1].lower()
        self.send_response(200)
        self.send_header("Content-Type", TYPES.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8766"))
    host = os.environ.get("BIND", "127.0.0.1")
    print("MyTV preview on http://%s:%s/  (Ctrl-C to stop)" % (host, port), flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
