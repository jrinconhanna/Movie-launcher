# layer: e2e
# V3-Fix3 (20 Dec, Javier, Triage Bugs · 2): in the Tech <-> playlist swipe the TOC card keeps its yellow border, also when the playlist was played last.
# Live follows the TY20 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "var TY20 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Playlists/Hamel Husein (Evals)"], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        for lp in ("v:t:1a6cdf0dcdfd", None):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
            init = "localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L))
            if lp: init += "localStorage.setItem('lastplay',%s);" % json.dumps(json.dumps({"k": lp, "at": int(time.time() * 1000), "w": 0}))
            pg.add_init_script(init); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
            sh = pg.evaluate("(()=>{var c=document.querySelector('#grid .nwcar .nowc.istoc');return c?getComputedStyle(c).boxShadow:null})()")
            nm = (q or "live") + (": playlist played last" if lp else ": TOC played last")
            amber = bool(sh) and "245, 185, 66" in sh
            rec(nm + ": TOC card has its yellow border" if (on or not lp) else nm + ": unchanged (flag off)", amber if (on or not lp) else True, sh)
            rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
