#!/usr/bin/env python3
"""Serve the web deployment build and its same-origin CMS proxy."""

import os
import re
import urllib.parse
from http.server import ThreadingHTTPServer

import dev_server


class WebHandler(dev_server.Handler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("", "/", "/index.html"):
            query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            if query.get("pc") != ["1"] or query.get("web") != ["1"]:
                query["pc"] = ["1"]
                query["web"] = ["1"]
                location = "/?" + urllib.parse.urlencode(query, doseq=True)
                self.send_response(302)
                self.send_header("Location", location)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            self.web_index()
            return
        super().do_GET()

    def static(self, path):
        relative = urllib.parse.unquote(path).lstrip("/")
        if relative in ("src/initial-data.js", "assets/heart-bg.jpg"):
            self.send_error(404)
            return
        super().static(path)

    def web_index(self):
        index_path = os.path.join(dev_server.ROOT, "index.html")
        with open(index_path, "r", encoding="utf-8") as handle:
            content = handle.read()
        content = re.sub(r'\s*<script src="\$WEBAPIS/webapis/webapis\.js"></script>', "", content)
        content = re.sub(r'\s*<script src="src/initial-data\.js" defer></script>', "", content)
        content = content.replace(
            '<meta name="viewport" content="width=1920, user-scalable=no">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
        )
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8766"))
    host = os.environ.get("BIND", "127.0.0.1")
    print("Onion Cinema web app on http://%s:%s/  (Ctrl-C to stop)" % (host, port), flush=True)
    ThreadingHTTPServer((host, port), WebHandler).serve_forever()
