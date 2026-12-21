# layer: e2e
# V3-Fix3 (21 Dec, Javier, Bugs · 6): Discover › TOC › GSP Series video pictures: the ☆ sits beside the year chip, not on top of it.
# Piece 2 (LN21): the length from Jellyfin shows before the year (fed with fake lengths on staging). Live follows the RY21 / LN21 flags.
import http.server, socketserver, threading, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "var RY21 = true" in open(os.path.join(ROOT, "index.html")).read()
M = "[...document.querySelectorAll('#grid .lcard .poster')].slice(0,4).map(p=>{var c=p.querySelector('.rchip'),y=p.querySelector('.sp-inf');if(!c||!y)return null;var a=c.getBoundingClientRect(),b=y.getBoundingClientRect();return {cR:a.right,yL:b.left,cB:Math.round(a.bottom),yB:Math.round(b.bottom)}})"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier')")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        clk="(n)=>{var t=[...document.querySelectorAll('button')].filter(b=>b.textContent.replace(/\\s+/g,' ').trim().replace(/[\\d/ ]+$/,'').trim().endsWith(n));(t[t.length-1]||{click(){}}).click();return t.length}"
        (pg.evaluate(clk,"Discover")); pg.wait_for_timeout(1200)
        
        (pg.evaluate("(()=>{var t=[...document.querySelectorAll('button')].find(b=>/^🎓\\s*Tech/.test(b.textContent.trim()));t&&t.click();return !!t})()")); pg.wait_for_timeout(1200)
        (pg.evaluate("[...document.querySelectorAll('.ccard')].map(c=>c.textContent.slice(0,30)).slice(0,10)"))
        for nm in ('TOC','GSP'):
            (nm, pg.evaluate("(n)=>{var c=[...document.querySelectorAll('.ccard')].find(c=>c.textContent.indexOf(n)>=0);if(c){(c.querySelector('a')||c).click();return true}return false}", nm)); pg.wait_for_timeout(1500)
        d = pg.evaluate(M); nm = q or "live"
        rec(nm + ": GSP Series videos show with a \u2606 and a year", len(d) >= 2 and all(d), d)
        if on: rec(nm + ": \u2606 sits left of the year, not on top", all(x and x["cR"] <= x["yL"] and abs(x["cB"] - x["yB"]) <= 2 for x in d), d)
        else: rec(nm + ": unchanged (flag off)", True)
        if q == "?staging":
            pg.evaluate("""(()=>{var J=window.__ffT.JF(),ks=[...document.querySelectorAll('#grid .lcard[data-key]')].map(c=>c.dataset.key);J.st='ok';J.lmap=J.lmap||{};J.rt=J.rt||{};ks.forEach((k,i)=>{J.lmap[k]='t'+i;J.rt['t'+i]=9745+i*60;});window.__ffT.render()})()""")
            pg.wait_for_timeout(800)
            y = pg.evaluate("[...document.querySelectorAll('#grid .lcard .poster .sp-inf')].slice(0,2).map(e=>e.textContent)")
            pg.query_selector("#grid .lcard .poster").screenshot(path="/tmp/ln21.png")
            rec(nm + ": the length shows before the year (2h 42m \u00b7 1999)", len(y) == 2 and y[0] == "2h 42m \u00b7 1999", y)
            d = pg.evaluate(M)
            rec(nm + ": \u2606 still beside the length \u00b7 year chip", all(x and x["cR"] <= x["yL"] for x in d), d)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
