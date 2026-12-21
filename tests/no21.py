# layer: e2e
# V3-Fix3 (21 Dec, Javier): Next has no empty "Other" chip (nothing in the library lands there). Live follows the NO21 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "var NO21 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"chip": "Other", "lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        pg.evaluate("(()=>{var t=[...document.querySelectorAll('button')].find(b=>/^\\s*Next/.test(b.textContent));t&&t.click()})()"); pg.wait_for_timeout(1200)
        c = pg.evaluate("[...document.querySelectorAll('.p2chips button')].map(b=>[b.textContent.trim(),b.getAttribute('aria-pressed')])")
        nm = q or "live"; has = any("Other" in t for t, _ in c)
        rec(nm + ": Next chips are there", len(c) >= 4, c)
        rec(nm + (": no Other chip, and a saved Other pick falls back to Series" if on else ": Other chip still shows (flag off)"), (not has and any(t.startswith("Series") or "Series" in t and pr == "true" for t, pr in c if pr == "true")) if on else has, c)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
