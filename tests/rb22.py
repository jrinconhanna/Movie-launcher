# layer: e2e
# 22 Dec (Javier: "the corners below the hero on TOC look thinner"): the TOC row's outline is 2px (was 1.5px) so the curves have more body (23 Dec; a solid colour first made no visible difference).
# Same look on the straight sides. Live follows the RB22 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ON = "var RB22 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(400)
        bc = pg.evaluate("(()=>{var r=document.querySelector('.p2list>.p2r.top');return r?getComputedStyle(r).borderTopWidth+'|'+getComputedStyle(r).borderTopColor:null})()"); nm = q or "live"
        rec(nm + ": TOC row outline " + ("2px" if on else "1.5px (flag off)") + ", same 45% yellow", bc.endswith("|rgba(245, 185, 66, 0.45)") and (bc.startswith("2px") if on else not bc.startswith("2px")), bc)
        if q: pg.locator('.p2list>.p2r.top').screenshot(path="/tmp/rb22.png")
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
