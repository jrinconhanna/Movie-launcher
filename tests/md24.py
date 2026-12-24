# layer: e2e
# MD24 (staging 24 Dec 12:57, Triage Bugs · 11): a movie's description on the Watching card opens below Play, like series and playlists.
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
LIVE = "var MD24 = true;" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
def lists(m, s): return {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"] if s else [], "Movies": ["i:movie|3- Sci-fi:Tech/Ex Machina (2015).mp4"] if m else [], "Other": []}}
M = """()=>{var c=[...document.querySelectorAll('#grid .nowc')].pop(),t=c.getBoundingClientRect(),y=s=>{var e=c.querySelector(s);return e?Math.round(e.getBoundingClientRect().top-t.top):null},d=c.querySelector('.tdsc');return {n:c.querySelector('.bd>b').textContent,title:y('.bd>b'),play:y('.go36'),desc:y('.tdsc'),in:d?Math.round(t.bottom-d.getBoundingClientRect().bottom):null}}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        for nm, L in (("movie", lists(1, 0)), ("series", lists(0, 1))):
            pg = b.new_page(viewport={"width": 375, "height": 812}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
            pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
            pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); a = pg.evaluate(M)
            pg.evaluate("[...document.querySelectorAll('#grid .nowc')].pop().querySelector('.dtap').click()"); pg.wait_for_timeout(1000); o = pg.evaluate(M)
            good = o["desc"] is not None and o["desc"] > o["play"] and o["play"] == a["play"] and o["in"] >= 8
            exp = on or nm == "series"; rec(f"{q or 'live'} {nm}: the text opens below Play and Play stays put" + ("" if exp else " (flag off: still above)"), good == exp, [a, o])
            rec(f"{q or 'live'} {nm}: no page errors", not errs, errs)
            if q and nm == "movie": pg.screenshot(path="/tmp/md.png")
            pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
