#!/usr/bin/env python3
# Podcasts (6 Dec): a tiny server on Whatbox for FamiFlix's Radio, behind Whatbox's HTTPS proxy (custom app "radio").
#   GET /founders.json   the Founders episode list (public data, no sign-in)            V1.1
#   GET /shows/<id>.json one list per show (Lenny, Rogan, Kill Tony; public, no sign-in)  V2.1
#   GET /state           where I stopped and what I played (my Jellyfin key needed)     V1.2
#   PUT /state           save places and played marks; newest save per episode wins    V1.2
#   GET /health          "ok"
# Sign-in: the app sends the person's own Jellyfin key (X-Emby-Token); this server asks Jellyfin who it belongs to,
# so there is no new password and each person's places are kept apart. Only FamiFlix's site may call it (CORS).
# Run: python3 server.py PORT
import re, gzip, hashlib, json, os, sys, time, urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import state

ORIGIN = "https://jrinconhanna.github.io"
JELLYFIN = os.environ.get("RADIO_JELLYFIN", "https://jellyfin.comfypigeon.box.ca")
STATE_DIR = os.path.join(HERE, "state")
MAX_BODY = 512 * 1024
_who = {}  # hash of key -> (user id, checked at); a key is checked with Jellyfin at most every 10 minutes


def who_is(key):
    """Jellyfin user id for this key, or None if Jellyfin doesn't know it."""
    if not key:
        return None
    h = hashlib.sha256(key.encode()).hexdigest()
    hit = _who.get(h)
    if hit and time.time() - hit[1] < 600:
        return hit[0]
    uid = None
    # the same header the app uses (newer Jellyfin turns the old X-Emby-Token header off), then the old one
    for hd in ({"Authorization": 'MediaBrowser Client="FamiFlix Radio", Device="Whatbox", DeviceId="radio", Version="1", Token="%s"' % key.replace('"', '')},
              {"X-Emby-Token": key}):
        try:
            req = urllib.request.Request(JELLYFIN + "/Users/Me", headers=hd)
            uid = json.loads(urllib.request.urlopen(req, timeout=10).read()).get("Id")
        except Exception as e:
            print("jellyfin check:", list(hd)[0], getattr(e, "code", e), flush=True)
            uid = None
        if uid:
            break
    if uid:
        _who[h] = (uid, time.time())
    return uid


class H(BaseHTTPRequestHandler):
    server_version = "radio"
    sys_version = ""
    check = staticmethod(who_is)  # tests swap this for a fake Jellyfin
    state_dir = STATE_DIR

    def _head(self, code, ctype, n, gz=False, cache=True):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(n))
        self.send_header("Access-Control-Allow-Origin", ORIGIN)
        self.send_header("Access-Control-Allow-Methods", "GET, PUT, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Emby-Token")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Vary", "Origin, Accept-Encoding")
        self.send_header("Cache-Control", "max-age=300" if cache else "no-store")
        if gz:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()

    def _send(self, code, obj, cache=False):
        b = json.dumps(obj, separators=(",", ":")).encode()
        self._head(code, "application/json", len(b), cache=cache); self.wfile.write(b)

    def _user(self):
        uid = self.check(self.headers.get("X-Emby-Token") or "")
        if not uid:
            self._send(401, {"error": "not signed in"})
        return uid

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/health":
            b = b"ok"
            self._head(200, "text/plain", len(b)); self.wfile.write(b); return
        if p == "/founders.json":
            try:
                b = open(os.path.join(HERE, "founders.json"), "rb").read()
            except OSError:
                return self._send(503, {"error": "no list yet"})
            gz = "gzip" in (self.headers.get("Accept-Encoding") or "")
            if gz:
                b = gzip.compress(b)
            self._head(200, "application/json", len(b), gz); self.wfile.write(b); return
        m = re.fullmatch(r"/shows/([a-z0-9]{1,20})\.json", p)  # V2.1: one list per show (public data, no sign-in)
        if m:
            try:
                b = open(os.path.join(HERE, "shows", m.group(1) + ".json"), "rb").read()
            except OSError:
                return self._send(404, {"error": "no such show yet"})
            gz = "gzip" in (self.headers.get("Accept-Encoding") or "")
            if gz:
                b = gzip.compress(b)
            self._head(200, "application/json", len(b), gz); self.wfile.write(b); return
        if p == "/state":
            uid = self._user()
            if uid:
                self._send(200, state.load(self.state_dir, uid))
            return
        b = b"not found"
        self._head(404, "text/plain", len(b)); self.wfile.write(b)

    def do_PUT(self):
        if self.path.split("?")[0] != "/state":
            return self._send(404, {"error": "not found"})
        uid = self._user()
        if not uid:
            return
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return self._send(400, {"error": "bad size"})
        try:
            incoming = json.loads(self.rfile.read(n))
        except ValueError:
            return self._send(400, {"error": "bad json"})
        self._send(200, state.save(self.state_dir, uid, incoming))

    def do_OPTIONS(self):
        self._head(204, "text/plain", 0)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("", int(sys.argv[1])), H).serve_forever()
