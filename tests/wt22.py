# layer: e2e
# 22 Dec (Javier, mockup "Watching hero white text" v1.1 option 1): TOC Now watching card has a white title, dashes and count; outline and card stay yellow.
# Live follows the WT22 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
GH_ON = "var GH22 = true" in open(os.path.join(ROOT, "index.html")).read()
LIVE_ON = "var WT22 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
W, A = "rgb(242, 241, 238)", "rgb(245, 185, 66)"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        r = pg.evaluate("(()=>{var c=document.querySelector('#grid .nowc.istoc');if(!c)return null;var g=s=>c.querySelector(s);var pi=g('.pg i');return {t:getComputedStyle(g('b')).color,c:g('.cnt')?getComputedStyle(g('.cnt')).color:null,d:pi?getComputedStyle(pi).backgroundColor:null,sh:getComputedStyle(c).boxShadow,bg:getComputedStyle(c).backgroundColor}})()")
        nm = q or "live"; X = W if on else A
        rec(nm + ": TOC card title is " + ("white" if on else "yellow (flag off)"), bool(r) and r["t"] == X, r)
        rec(nm + ": count and done dashes " + ("white" if on else "yellow"), bool(r) and r["c"] in (None, X) and r["d"] in (None, X), r)
        rec(nm + ": yellow outline and card colour unchanged", bool(r) and "245, 185, 66" in r["sh"] and r["bg"] == "rgb(71, 64, 47)", r)
        g = GH_ON or bool(q)
        rec(nm + ": glow " + ("Big haze 44px 4px .4" if g else "18px .35 (flag off)"), bool(r) and (("44px 4px" in r["sh"] and "0.4)" in r["sh"]) if g else ("18px" in r["sh"])), r)
        if g:
            bg = lambda: pg.evaluate("(()=>{var h=document.querySelector('.nowlbl.nwtl');return h?getComputedStyle(h).backgroundColor+'|'+getComputedStyle(h).boxShadow:null})()")
            top = bg(); pos0 = pg.evaluate("document.querySelector('#grid .nowc.istoc').getBoundingClientRect().top")
            pg.mouse.wheel(0, 300); pg.wait_for_timeout(300); sc = bg(); pg.mouse.wheel(0, -600); pg.wait_for_timeout(300)
            pos1 = pg.evaluate("document.querySelector('#grid .nowc.istoc').getBoundingClientRect().top")
            rec(nm + ": bar clear at the top, solid once scrolled; card did not move", top == "rgba(0, 0, 0, 0)|none" and sc.startswith("rgb(11, 11, 12)|rgb(11, 11, 12)") and abs(pos0 - pos1) < 1, [top, sc, pos0, pos1])
        if q: pg.screenshot(path="/tmp/wt22.png", clip={"x": 0, "y": 0, "width": 390, "height": 700})
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
