# Shared setup (was the top of tests/slots.py, retired 9 Dec when Watching went to one slot per kind): local server, rec(), SEED, LISTS.
# Other tests exec the top part of this file (up to the playwright block).
# Fast area test (30 Nov): Watching slots, one per kind; Docu and Series flip sideways to a 2nd slot (staging)
# layer: e2e
import http.server, socketserver, threading, os, time, json
from playwright.sync_api import sync_playwright
T0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LISTS = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"],
  "Docu-series": ["i:doc|5- Japan/Begin Japanology (2000)", "i:doc|2- Sports/2- Tennis/(--) Singles/Djokovic - The wolf in winter (2026).mp4"],
  "Series": ["i:tv|Murder She Wrote", "i:tv|Gold Rush", "i:tv|X-Files"], "Movies": [], "Other": []}
SEED = "l=>{const d=JSON.parse(localStorage.getItem('proto2')||'{}'); d.lists=l; localStorage.setItem('proto2', JSON.stringify(d)); localStorage.removeItem('lastplay');}"
def ids(pg, sel): return pg.evaluate("s=>[...document.querySelectorAll(s)].map(e=>e.dataset.id)", sel)
with sync_playwright() as _p: pass
