# layer: e2e
"""17 Dec staging: phone Watching card + rows in the Radio tile format (mockup '1 Radio tile').
Checks: on a phone with ?staging, the card picture sits inside the box at 149x112 with progress and Play below it,
rows use an 89x67 picture inside the box; on desktop, and on the phone without ?staging, nothing changes.
Run: python3 tests/rt17.py"""
import http.server, os, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)[:300]))
M = """(function(){var c=document.querySelector('.nowc'),i=c&&c.querySelector('.im'),g=c&&c.querySelector('.pgr'),p=c&&c.querySelector('.go36'),r=document.querySelector('.p2list .p2r:not(.p2empty) .p2v');
 function b(e){if(!e)return null;var x=e.getBoundingClientRect();return [Math.round(x.left),Math.round(x.top),Math.round(x.width),Math.round(x.height),Math.round(x.bottom)]}
 return {im:b(i),pg:b(g),go:b(p),row:b(r),card:b(c)}})()"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME)
    def run(vp, q):
        pg = br.new_page(viewport=vp); pg.route("**/api.trakt.tv/**", lambda r: r.abort())
        pg.goto(f"http://127.0.0.1:{PORT}/index.html{q}"); pg.wait_for_timeout(1800)
        w = pg.query_selector('#whopick button')
        if w: w.click(); pg.wait_for_timeout(1200)
        m = pg.evaluate(M); pg.close(); return m
    s = run({"width": 390, "height": 844}, "?staging")
    rec("T1 phone staging: card picture is 149x112", s["im"] and s["im"][2:4] == [149, 112], s["im"])
    rec("T2 phone staging: picture sits inside the box (14px in from the card's left)", s["im"] and s["card"] and s["im"][0] - s["card"][0] == 14, (s["im"], s["card"]))
    rec("T3 phone staging: progress starts 14px under the picture", s["pg"] and s["pg"][1] - s["im"][4] == 14, (s["im"], s["pg"]))
    rec("T4 phone staging: Play is full width under the progress", s["go"] and s["go"][1] > s["pg"][1] and s["go"][2] >= s["card"][2] - 30, (s["go"], s["card"]))
    rec("T5 phone staging: row picture is 89x67", s["row"] and s["row"][2:4] == [89, 67], s["row"])
    l = run({"width": 390, "height": 844}, "")
    rec("T6 phone live: card unchanged (picture full width on top)", l["im"] and l["im"][2] > 300, l["im"])
    d = run({"width": 1280, "height": 900}, "?staging")
    rec("T7 desktop staging: card unchanged (big picture)", d["im"] and d["im"][2] > 300, d["im"])
    br.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
