# layer: e2e
# OH24 (staging 24 Dec 12:57, Triage Bugs · 10): Watching's top cards work like Radio's (MS24): each card its own height, also with the neighbour's
# description open; nothing in the layout changes during a swipe; the rows below follow the finger. Chrome can't show the iPhone swipe bug: proven on his iPhone only.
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
LIVE = "var OH24 = true;" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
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
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging"] + ([""] if LIVE else []):
        nm = q or "live"; pg, errs = go(b, q, SER); pg.evaluate(P, [0]); pg.wait_for_timeout(300); pg.evaluate(OPEN, 0); pg.wait_for_timeout(1000); a = pg.evaluate(M); g0 = a["gap"] - a["h"][0]; pg.screenshot(path="/tmp/oh1.png")
        rec(nm + ": O1 Rick's description open: Ex Machina keeps its own, shorter height, 14px under Play", a["h"][0] - a["h"][1] > 60 and abs(a["pad"][1] - 14) <= 2, a)
        L, m = finger(pg, 330, 50); pg.screenshot(path="/tmp/oh2.png")
        rec(nm + ": O2 a finger swipe reaches Ex Machina, edge to edge", m["left"][1] == 14 and m["w"] == [347, 347] and m["pw"] == 375, m)
        rec(nm + ": O3 nothing in the layout changes during the swipe", L == {a["lay"]}, [a["lay"], L])
        rec(nm + ": O4 the rows sit right under the shorter card and get the taps", abs(m["gap"] - m["h"][1] - g0) <= 1 and m["hit"], [m, g0])
        pg.evaluate(OPEN, 1); pg.wait_for_timeout(1000); o = pg.evaluate(M); pg.screenshot(path="/tmp/oh3.png"); rec(nm + ": O5 opening its description there: the card and the rows grow with it", o["h"][1] > m["h"][1] + 60 and abs(o["gap"] - o["h"][1] - g0) <= 1 and o["pad"][1] >= 12, o)
        pg.evaluate("document.querySelectorAll('#grid .nwcar .nowc')[1].querySelector('.tdsc').click()"); pg.wait_for_timeout(500); c = pg.evaluate(M); rec(nm + ": O6 closed again: back to its own height", c["h"][1] == m["h"][1] and abs(c["gap"] - c["h"][1] - g0) <= 1, c)
        L2, r = finger(pg, 50, 330); rec(nm + ": O7 and back to Rick, still nothing resized", r["x"] == 0 and len(L2) == 1 and abs(r["gap"] - r["h"][0] - g0) <= 1, [r, L2])
        pg.evaluate(P, [.5]); pg.wait_for_timeout(200); h = pg.evaluate(M); rec(nm + ": O8 half way the rows are half way", abs(h["gap"] - sum(h["h"]) / 2 - g0) <= 1, h); rec(nm + ": O9 no page errors", not errs, errs); pg.close()
        pg, errs = go(b, q, TEC); pg.evaluate("[...document.querySelectorAll('#grid .nwcar .nowc')].pop().querySelector('.bd>b').textContent='Apple Special Event (G3)'"); pg.evaluate(P, [1]); pg.wait_for_timeout(700); t = pg.evaluate(M); pg.screenshot(path="/tmp/oh4.png")
        rec(nm + ": O10 Steve Jobs next to GSP: its own height, no empty space under Play, the TOC glow stays", t["h"][0] > t["h"][1] and abs(t["pad"][1] - 14) <= 2 and abs(t["gap"] - t["h"][1] - g0) <= 1 and pg.evaluate("getComputedStyle(document.querySelector('#grid .nowc.istoc')).boxShadow").count("44px 4px") == 1, t); rec(nm + ": O11 no page errors", not errs, errs); pg.close()
        pg, errs = go(b, q, SER, 1200); d = pg.evaluate("()=>[document.querySelector('#grid .nwcar .p2pg').style.getPropertyValue('--ms'),document.querySelector('#grid .p2list').style.transform]"); rec(nm + ": O12 on the Mac nothing is moved", d[0] in ("", "0px") and d[1] == "" and not errs, [d, errs]); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
