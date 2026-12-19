#!/usr/bin/env python3
"""Forward public CMS requests for the TV.

Start it from the project directory and leave it running:

    python3 tools/cms_relay.py

Configure the TV with the LAN address of the computer running this process.
This process does not serve the app pages. Stop it with Ctrl-C.
"""

import ipaddress
import os
import socket
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_BYTES = 1500000
# 198.18.0.0/15 is the benchmarking range. Local fake-ip DNS (Clash, Surge)
# uses it, and Python marks it private. It is not an RFC1918 LAN.
FAKE_IP = ipaddress.ip_network("198.18.0.0/15")


def public_host(hostname):
    if not hostname:
        return False
    lowered = hostname.lower().rstrip(".")
    if lowered == "localhost" or lowered.endswith(".local"):
        return False
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip in FAKE_IP:
            continue
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return False
    return True


class RedirectCheck(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_host(urllib.parse.urlparse(newurl).hostname):
            raise urllib.error.HTTPError(newurl, 403, "blocked redirect", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class RelayHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/cms-proxy":
            self.proxy(parsed)
            return
        if parsed.path == "/":
            body = "MyTV relay\n".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def do_OPTIONS(self):
        if urllib.parse.urlparse(self.path).path != "/cms-proxy":
            self.send_error(404)
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Accept")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def proxy(self, parsed):
        target = (urllib.parse.parse_qs(parsed.query).get("url") or [""])[0]
        parts = urllib.parse.urlparse(target)
        if parts.scheme not in ("http", "https") or not public_host(parts.hostname):
            self.send_error(403)
            return
        request = urllib.request.Request(target, headers={"Accept": "application/json, text/plain;q=0.9, */*;q=0.8", "User-Agent": "MyTV"})
        opener = urllib.request.build_opener(RedirectCheck)
        try:
            response = opener.open(request, timeout=15)
        except Exception:
            self.send_error(502)
            return
        try:
            chunks = []
            total = 0
            while True:
                block = response.read(65536)
                if not block:
                    break
                total += len(block)
                if total > MAX_BYTES:
                    self.send_error(413)
                    return
                chunks.append(block)
            body = b"".join(chunks)
            content_type = response.headers.get("Content-Type", "application/json; charset=utf-8")
        except Exception:
            # The CMS host closed the socket before the chunked body finished.
            try:
                self.send_error(502)
            except Exception:
                pass
            return
        finally:
            try:
                response.close()
            except Exception:
                pass
        try:
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            return

    def log_message(self, fmt, *args):
        message = fmt % args
        if "cms-proxy" in self.path or "url=" in message:
            return
        super().log_message(fmt, *args)


def main():
    port = int(os.environ.get("PORT", "8765"))
    host = os.environ.get("BIND", "0.0.0.0")
    print("MyTV relay on http://%s:%s/  (Ctrl-C to stop)" % (host, port), flush=True)
    ThreadingHTTPServer((host, port), RelayHandler).serve_forever()


if __name__ == "__main__":
    main()
