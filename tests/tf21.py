# layer: e2e
# V3-Fix3 (21 Dec, Javier, Bugs · 5): on the iPhone, Inspire › Atlas Games rested scrolled past its top bar.
# The bar is now pinned (fixed) with room kept under it, so it shows whatever the scroll. Inspiration mode unchanged. Live follows TF21.
import http.server, socketserver, threading, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "const TF21 = true" in open(os.path.join(ROOT, "inspiration.html")).read()
M = "(()=>{var t=document.querySelector('.top'),r=t.getBoundingClientRect(),i=document.querySelector('#games [data-g]'),ir=i?i.getBoundingClientRect():null;return {pos:getComputedStyle(t).position,top:Math.round(r.top),h:Math.round(r.height),first:ir?Math.round(ir.top):null,y:scrollY}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier')")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        pg.evaluate("(()=>{var t=[...document.querySelectorAll('button')].filter(b=>b.textContent.trim().replace(/[\\d/ ]+$/,'')==='Inspire');t[t.length-1].click()})()"); pg.wait_for_timeout(2500)
        fr = [f for f in pg.frames if "inspiration.html" in f.url][0]; nm = q or "live"
        rec(nm + ": Inspire frame knows staging" if on and q else nm + ": Inspire frame opens", ("staging" in fr.url) == bool(q), fr.url)
        fr.evaluate("(()=>{var t=[...document.querySelectorAll('button,a')].find(b=>/Atlas Games/.test(b.textContent));t&&t.click()})()"); pg.wait_for_timeout(1200)
        a = fr.evaluate(M)
        if on:
            rec(nm + ": Atlas Games bar is pinned at the top", a["pos"] == "fixed" and a["top"] == 0 and a["h"] > 30, a)
            rec(nm + ": the first game sits below the bar, not under it", a["first"] is not None and a["first"] >= a["h"], a)
            fr.evaluate("scrollTo(0, 60)"); pg.wait_for_timeout(300); c = fr.evaluate(M)
            rec(nm + ": resting scrolled a little (the iPhone case), the bar still shows", c["top"] == 0 and c["y"] > 0, c)
            fr.evaluate("scrollTo(0, 900)"); pg.wait_for_timeout(300); c = fr.evaluate(M)
            rec(nm + ": scrolled far, the bar still shows", c["top"] == 0, c)
            fr.evaluate("scrollTo(0, 0)"); fr.evaluate("(()=>{var t=[...document.querySelectorAll('button,a')].find(b=>/^\\s*\\S*\\s*Inspiration/.test(b.textContent));t&&t.click()})()"); pg.wait_for_timeout(1000)
            c = fr.evaluate("(()=>({pos:getComputedStyle(document.querySelector('.top')).position,pad:document.body.style.paddingTop}))()")
            rec(nm + ": Inspiration mode keeps its sticky bar (unchanged)", c["pos"] == "sticky" and c["pad"] in ("", "0px"), c)
        else:
            rec(nm + ": Atlas Games bar unchanged (flag off)", a["pos"] == "sticky", a)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
