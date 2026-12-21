# layer: e2e
# V3-Fix3 (21 Dec, Javier): the Settings fold shows only on Watching, not on Next or Discover. Live follows the SF21 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "var SF21 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
VIS = "(()=>{var d=document.querySelector('#foot > details.set18');return !!d && !d.hidden && d.offsetParent!==null})()"
def tab(pg, n): pg.evaluate("(n)=>{var t=[...document.querySelectorAll('button')].filter(b=>b.textContent.trim().replace(/\\s+/g,' ').replace(/[\\d/ ]+$/,'')===n);(t[t.length-1]||{click(){}}).click()}", n); pg.wait_for_timeout(1200)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        nm = q or "live"; seen = {"Watching": pg.evaluate(VIS)}
        for t in ("Next", "Discover", "Watching"):
            tab(pg, t); seen[t + ("2" if t == "Watching" else "")] = pg.evaluate(VIS)
        if on: rec(nm + ": Settings on Watching only (also after coming back)", seen == {"Watching": True, "Next": False, "Discover": False, "Watching2": True}, seen)
        else: rec(nm + ": Settings on every page (flag off)", seen["Watching"] and seen["Next"], seen)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
