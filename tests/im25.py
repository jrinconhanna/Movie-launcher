# layer: e2e
# IM25 (staging 25 Dec 17:05, Javier's go): in the iPhone Home Screen app the Inspire menu (Inspiration, Atlas Games) starts below the clock, not behind it (17 Dec regression).
# Chrome has no safe area, so the page is served with the iPhone's own 50px / 34px. The Mac's wide window stays as it is. Live follows the IM25 flag.
import http.server, socketserver, threading, os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SRC = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(); LIVE = "var IM25 = true" in SRC
IP = SRC.replace("env(safe-area-inset-top)", "50px").replace("env(safe-area-inset-bottom)", "34px")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        for lab, w, h in (("iPhone", 375, 812), ("Mac", 1200, 800)):
            ph = w < 700; c = b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph, device_scale_factor=2 if ph else 1); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            def rt(r):
                u = r.request.url
                if f":{P}/" not in u: return r.abort()
                if ph and "/index.html" in u: return r.fulfill(status=200, content_type="text/html", body=IP)
                r.continue_()
            pg.route("**/*", rt); pg.add_init_script("localStorage.setItem('ff-profile','javier')"); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
            for mode in ("Atlas Games", "Inspiration"):
                pg.evaluate("()=>[...document.querySelectorAll('#top button')].find(b=>/Inspire/.test(b.textContent)).click()"); pg.wait_for_timeout(2000); f = [x for x in pg.frames if "inspiration.html" in x.url][0]
                f.evaluate("t=>[...document.querySelectorAll('#mode button')].find(b=>b.textContent.includes(t)).click()", mode); pg.wait_for_timeout(500); out = []
                for y in (0, 60, 700):
                    f.evaluate("y=>scrollTo(0,y)", y); pg.wait_for_timeout(200); t = pg.evaluate("()=>document.querySelector('iframe[title=Inspiration]').getBoundingClientRect().top"); m = f.evaluate("()=>{const r=document.querySelector('.top').getBoundingClientRect();return [r.top,r.bottom]}"); out.append([round(t + m[0]), round(t + m[1])])
                top = pg.evaluate("()=>{const r=document.querySelector('#top').getBoundingClientRect();return [r.top,r.bottom]}")
                if ph and on: rec(f"{q or 'live'} iPhone, {mode}: the menu sits right below the clock, at rest and scrolled", all(o[0] == 50 and o[1] > 90 for o in out), out)
                elif ph: rec(f"live iPhone, {mode}: unchanged until the go, behind the clock", all(o[0] == 0 for o in out), out)
                else: rec(f"{q or 'live'} Mac, {mode}: right under the top menu, as before", all(abs(o[0] - top[1]) <= 1 for o in out), (out, top))
                if mode == "Atlas Games" and ph and on: f.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(200); pg.screenshot(path="/tmp/im25.png")
            rec(f"{q or 'live'} {lab}: no page errors", not errs, errs); c.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
