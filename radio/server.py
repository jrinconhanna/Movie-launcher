#!/usr/bin/env python3
# Podcasts V1.1 spike (6 Dec): a tiny read-only server on Whatbox that hands FamiFlix the Founders list.
# Behind Whatbox's HTTPS proxy (Manage Links > custom app "radio"). Only GET /founders.json and /health.
# Only FamiFlix's own site may read it from a browser (CORS). No sign-in yet: the feed is public data;
# a sign-in comes in V1.3, when this starts keeping Now, Backlog and positions.
# Run: python3 server.py PORT
import gzip, os, sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = "https://jrinconhanna.github.io"


class H(BaseHTTPRequestHandler):
    server_version = "radio"
    sys_version = ""

    def _head(self, code, ctype, n, gz=False):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(n))
        self.send_header("Access-Control-Allow-Origin", ORIGIN)
        self.send_header("Vary", "Origin, Accept-Encoding")
        self.send_header("Cache-Control", "max-age=300")
        if gz:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/health":
            b = b"ok"
            self._head(200, "text/plain", len(b)); self.wfile.write(b); return
        if p == "/founders.json":
            try:
                b = open(os.path.join(HERE, "founders.json"), "rb").read()
            except OSError:
                b = b'{"error":"no list yet"}'
                self._head(503, "application/json", len(b)); self.wfile.write(b); return
            gz = "gzip" in (self.headers.get("Accept-Encoding") or "")
            if gz:
                b = gzip.compress(b)
            self._head(200, "application/json", len(b), gz); self.wfile.write(b); return
        b = b"not found"
        self._head(404, "text/plain", len(b)); self.wfile.write(b)

    def do_OPTIONS(self):
        self._head(204, "text/plain", 0)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("", int(sys.argv[1])), H).serve_forever()
