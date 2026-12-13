# layer: e2e
# V3.7.2 (4 Dec): the app is called FamiFlix and uses the heart-under-a-roof icon.
# 11 Dec: icon is now the big heart (flat, near-black heart, play cut out in the tile colour).
# 13 Dec: tile colour is Warm sun #FFD23F.
import os, time
from playwright.sync_api import sync_playwright
import http.server, socketserver, threading
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(1500)
    rec("B1 the Home Screen name is FamiFlix", pg.evaluate("document.querySelector('meta[name=apple-mobile-web-app-title]').content") == "FamiFlix")
    rec("B2 the tab title is FamiFlix", pg.title() == "FamiFlix", pg.title())
    rec("B3 the page points at apple-touch-icon.png?v=5", pg.evaluate("document.querySelector('link[rel=apple-touch-icon]').getAttribute('href')") == "apple-touch-icon.png?v=5")
    rec("B4 no page errors", not errs, errs); b.close()
im = Image.open(ROOT + "/apple-touch-icon.png").convert("RGB"); w, h = im.size
rec("B5 the icon file is 180 x 180", (w, h) == (180, 180), (w, h))
r, g, bl = im.getpixel((8, 170)); rec("B6 the icon's tile is Warm sun #FFD23F", r > 240 and 195 < g < 225 and 45 < bl < 85, (r, g, bl))
cr, cg, cb = im.getpixel((62, 122)); rec("B7 the big heart is near-black (left lobe)", cr < 70 and cg < 70 and cb < 70, (cr, cg, cb))
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
