# layer: e2e
# 23 Dec 23:48 (Javier's go): the Watching swipe rows (Tech <-> playlist, Series <-> movie) get Radio's whole swipe solution:
# height follows the finger, each card keeps its own size, cards run edge to edge while swiping. Live follows the HM23 flag.
# Chrome never showed the iPhone spring-back, so a pass here is layout only; the swipe is proven on Javier's iPhone.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ON = "var HM23 = true" in open(os.path.join(ROOT, "index.html")).read(); SHOW = "-v" in sys.argv
BASE = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Playlists/Hamel Husein (Evals)"], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}
G = """()=>{const r=x=>{const q=x.getBoundingClientRect();return [q.left,q.top,q.width,q.height].map(v=>Math.round(v*10)/10)};const s=document.querySelector('.p2list>.p2slot.sw19');if(!s)return null;const g=s.querySelector('.p2pg');
return {x:Math.round(g.scrollLeft),row:r(s),cards:[...g.children].map(r),ids:[...g.children].map(c=>c.dataset.id),next:s.nextElementSibling?r(s.nextElementSibling)[1]:null,pageW:document.documentElement.scrollWidth}}"""
def swipe(pg, to):  # Chrome's fake touch doesn't move this row (also not on live), so the row is moved by script: half way, then to the card
    J = "(f)=>{const g=document.querySelector('.p2list>.p2slot.sw19 .p2pg'),k=g.children[1].offsetLeft-g.children[0].offsetLeft;g.style.scrollSnapType='none';g.scrollLeft=k*f;if(f!==0.5)g.style.scrollSnapType=''}"
    pg.evaluate(J, 0.5); pg.wait_for_timeout(250); mid = pg.evaluate(G); pg.screenshot(path="/tmp/hm23_mid_%s.png" % NM[0])
    pg.evaluate(J, to); pg.wait_for_timeout(500); return mid, pg.evaluate(G)
NM = [""]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", ON)):
        nm = q or "live"; pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps({"lists": BASE})))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        xy = pg.evaluate("(()=>{const e=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v');if(!e)return null;const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        if xy: pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(500)
        a = pg.evaluate(G)
        if SHOW: print(nm, "rest", a); pg.screenshot(path="/tmp/hm23_%s.png" % (nm.strip("?")))
        rec(nm + ": swipe row found with two cards", a and len(a["cards"]) == 2, a)
        if a and len(a["cards"]) == 2:
            NM[0] = nm.strip('?'); m, l = swipe(pg, 1); m2, r = swipe(pg, 0)
            if SHOW: print(nm, "mid", m); print(nm, "left", l); print(nm, "right", r)
            rec(nm + ": swipes to the second card and back", l["x"] > 300 and r["x"] == 0, [l["x"], r["x"]])
            rec(nm + ": the page is not wider than the screen", l["pageW"] == 390, l["pageW"])
            if on:
                h = [c[3] for c in a["cards"]]
                rec(nm + ": row is as tall as the card showing, both sides", abs(a["row"][3] - h[0]) <= 1 and abs(l["row"][3] - h[1]) <= 1 and abs(r["row"][3] - h[0]) <= 1, [h, a["row"], l["row"], r["row"]])
                rec(nm + ": mid-swipe the height is between the two", min(h) - 1 <= m["row"][3] <= max(h) + 1, [h, m["row"]])
                rec(nm + ": cards line up with the page, 14px each side", a["cards"][0][0] == 14 and l["cards"][1][0] == 14 and a["cards"][0][2] == 362 and l["cards"][1][2] == 362, [a["cards"], l["cards"]])
                pg.evaluate("()=>{document.querySelector('.p2list>.p2slot.sw19 .p2r .t').insertAdjacentHTML('afterend','<div id=\"grow\" style=\"height:60px\"></div>')}"); pg.wait_for_timeout(300); gw = pg.evaluate(G)
                rec(nm + ": a card that opens grows the row, nothing is cut", abs(gw["row"][3] - gw["cards"][0][3]) <= 1 and gw["row"][3] > a["row"][3] + 40, gw)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
