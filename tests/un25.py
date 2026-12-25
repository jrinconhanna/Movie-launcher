# layer: e2e
# Movies Bugs 16 (staging 25 Dec, Javier's go): a message with Undo sits just above the player bar, so Undo can be tapped (it sat behind the bar). Phone upright and sideways, and Mac; also in Radio. Live follows the UN25 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var UN25 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
F = "f:Steve Jobs/1996-1999 (Apple Comeback)"; T = "f:TOC/GSP Series"; LS = {"Tech": [T], "Playlists": [F], "Docu-series": [], "Series": [], "Movies": [], "Other": []}
SEE = "()=>{const t=document.getElementById('toast'),u=t.querySelector('.undo'),r=t.getBoundingClientRect(),x=u&&u.getBoundingClientRect(),n=document.getElementById('nowbot').getBoundingClientRect();return {shown:!t.hidden,gap:Math.round(n.top-r.bottom),tap:!!u&&document.elementFromPoint(x.x+x.width/2,x.y+x.height/2)===u}}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        for lab, w, h in (("iPhone", 375, 812), ("iPhone sideways", 812, 375), ("Mac", 1200, 800)):
            ph = w < 900; c = b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort())
            pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s)}" % json.dumps(json.dumps({"lists": LS}))); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
            n0 = pg.evaluate("JSON.parse(localStorage.learndone||'[]').length"); pg.locator(".nowc").first.evaluate("w=>{var r=w.getBoundingClientRect();w.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+60,clientY:r.top+30}))}"); pg.wait_for_timeout(200)
            pg.evaluate("[...document.querySelectorAll('#p2menu button')].find(x=>/Watched this/.test(x.textContent)).click()"); pg.wait_for_timeout(300); x = pg.evaluate(SEE)
            if not on: rec(f"live {lab}: unchanged until the go, Undo behind the bar", x["shown"] and not x["tap"], x); c.close(); continue
            pg.screenshot(path=f"/tmp/un_{w}.png"); n1 = pg.evaluate("JSON.parse(localStorage.learndone).length"); tapped = False
            try: (pg.locator("#toast .undo").tap if ph else pg.locator("#toast .undo").click)(timeout=1500); tapped = True
            except Exception as e: errs.append(str(e)[:120])
            pg.wait_for_timeout(300); n2 = pg.evaluate("JSON.parse(localStorage.learndone).length")
            rec(f"{q or 'live'} {lab}: just above the bar, a real tap on Undo takes the tick off", x["shown"] and 4 <= x["gap"] <= 30 and tapped and (n1, n2) == (n0 + 1, n0) and not errs, (x, n0, n1, n2, errs)); c.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
