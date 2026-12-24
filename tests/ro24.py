# layer: e2e
# RO24 (staging 24 Dec 13:29): turning the iPhone measures the top cards' pictures again, so the picture never covers the label or the title.
# Safari's stale height can't be shown in Chrome: this checks that the turn is noticed, the card is right afterwards and the swipe keeps its place.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
import sys
import sys
LIVE = "var RO24 = true;" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
SER = {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": ["i:movie|3- Sci-fi:Tech/Ex Machina (2015).mp4"], "Other": []}
TEC = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}
M = """()=>{var s=document.querySelector('#grid .nwcar'),g=s.querySelector('.p2pg'),K=[...g.children],l=document.querySelector('#grid .p2list'),r=e=>e.getBoundingClientRect(),rw=l.querySelector('.p2r'),e=document.elementFromPoint(r(rw).left+150,r(rw).top+8);
return {lay:[s.offsetHeight,g.offsetHeight,g.scrollWidth,g.scrollHeight,l.offsetTop,document.documentElement.scrollHeight].join(),x:Math.round(g.scrollLeft),h:K.map(k=>k.offsetHeight),w:K.map(k=>k.offsetWidth),left:K.map(k=>Math.round(r(k).left)),gap:Math.round(r(l).top-r(K[0]).top),pad:K.map(k=>Math.round(r(k).bottom-Math.max(...[...k.querySelectorAll('.go36,.tdsc')].map(z=>r(z).bottom)))),pw:document.documentElement.scrollWidth,ms:g.style.getPropertyValue('--ms'),hit:!!(e&&e.closest('.p2r'))}}"""
P = "([f])=>{var g=document.querySelector('#grid .nwcar .p2pg'),K=g.children;g.style.scrollSnapType='none';g.scrollLeft=(K[1].offsetLeft-K[0].offsetLeft)*f;if(f===0||f===1)g.style.scrollSnapType=''}"
OPEN = "i=>document.querySelectorAll('#grid .nwcar .nowc')[i].querySelector('.dtap').click()"
def finger(pg, a, z):
    cd = pg.context.new_cdp_session(pg); L = []; y = pg.evaluate("document.querySelector('#grid .nwcar .nowc').getBoundingClientRect().top+90")
    cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a, "y": y}]})
    for i in range(1, 13): cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a + (z - a) * i / 12, "y": y}]}); pg.wait_for_timeout(16); L.append(pg.evaluate(M)["lay"])
    cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    for i in range(8): pg.wait_for_timeout(100); L.append(pg.evaluate(M)["lay"])
    return set(L), pg.evaluate(M)
def go(b, q, lists, w=375):
    pg = b.new_page(viewport={"width": w, "height": 812}, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P0}/") else r.abort())
    pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps({"lists": lists})))
    pg.goto(f"http://127.0.0.1:{P0}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
P0 = srv.server_address[1]
N = """()=>{var g=document.querySelector('#grid .nwcar .p2pg');return {x:Math.round(g.scrollLeft),n:window.__ro24||0,cards:[...g.children].map(c=>{var r=s=>c.querySelector(s).getBoundingClientRect();return {im:Math.round(r('.im').bottom),label:Math.round(r('.bd small').top),h:c.offsetHeight,st:c.querySelector('.im').style.display}})}}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"; pg, errs = go(b, q, SER); pg.evaluate(P, [1]); pg.wait_for_timeout(500); a = pg.evaluate(N)
        pg.set_viewport_size({"width": 812, "height": 375}); pg.wait_for_timeout(700); pg.set_viewport_size({"width": 375, "height": 812}); pg.wait_for_timeout(900); z = pg.evaluate(N)
        rec(nm + ": T1 the turn is noticed" + ("" if on else " (flag off: not)"), (z["n"] >= 2) == on, z)
        rec(nm + ": T2 upright again: the picture ends above the label, the cards are as before", all(c["im"] < c["label"] and c["st"] == "" for c in z["cards"]) and [c["h"] for c in z["cards"]] == [c["h"] for c in a["cards"]], [a, z])
        pg.evaluate("(()=>{var d=document.createElement('div');d.style.height='1500px';document.body.appendChild(d);scrollTo(0,260)})()"); pg.wait_for_timeout(300); pg.set_viewport_size({"width": 393, "height": 812}); pg.wait_for_timeout(900); sy = pg.evaluate("scrollY"); rec(nm + ": T6 measuring again doesn't move the list", abs(sy - 260) <= 12, sy); pg.set_viewport_size({"width": 375, "height": 812}); pg.wait_for_timeout(900); pg.evaluate("scrollTo(0,0)")
        n = pg.evaluate(N)["n"]; pg.set_viewport_size({"width": 375, "height": 700}); pg.wait_for_timeout(500); rec(nm + ": T3 only the height changes (Safari's bar): nothing is done", pg.evaluate(N)["n"] == n)
        pg.evaluate(P, [1]); pg.wait_for_timeout(300); x = pg.evaluate(N)["x"]; pg.evaluate("window.innerWidth"); rec(nm + ": T4 the swipe still reaches the second card", x > 300, x); rec(nm + ": T5 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
