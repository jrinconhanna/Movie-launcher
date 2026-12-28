# layer: e2e
# 22 Dec (Javier, Radio V1-F Plus 1): Tech videos (not Playlists) earn 1 🔥 a minute from 22 Dec, on top of ⚡. Live follows the TV22 flag.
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
ON = "var TV22 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500); nm = q or "live"
        r = pg.evaluate("(()=>{var F=window.FFLogic,s=F.rdPtsAdd(F.rdEmpty(),'x','2026-12-22','tv',600);return [F.rdFireWk(s,'2026-12-22'),F.ptTech({kind:'learn',v:{category:'TOC'}}),F.ptTech({kind:'learn',v:{category:'Playlists'}}),document.querySelector('script[src^=\"logic.js\"]').getAttribute('src')]})()")
        rec(nm + ": 10 min of Tech video = " + ("10 🔥" if on else "0 🔥 (flag off)"), r[0] == (10 if on else 0), r)
        rec(nm + ": TOC counts as Tech, Playlists don't", r[1] is True and r[2] is False, r)
        rec(nm + ": page loads the new logic.js", r[3] == "logic.js?v=" + json.load(open(ROOT + "/tests/logic_version.json"))["v"], r)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
