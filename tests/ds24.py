# layer: e2e
# DS24 (staging 24 Dec 12:54, Triage Bugs · 9): on Watching, opening the description only opens the text below Play; the label, title,
# dashes and Play keep their place, also on a card with a shorter title than its neighbour (Apple Special Event G3 next to GSP).
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var DS24 = true;" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
M = """()=>{var c=[...document.querySelectorAll('#grid .nwcar .nowc')].pop(),t=c.getBoundingClientRect(),y=s=>{var e=c.querySelector(s);return e?Math.round(e.getBoundingClientRect().top-t.top):null};return {h:Math.round(t.height),w:Math.round(t.width),pos:[y('.bd small'),y('.bd>b'),y('.pgr'),y('.go36')],desc:y('.tdsc'),hs:[...document.querySelectorAll('#grid .nwcar .nowc')].map(x=>Math.round(x.getBoundingClientRect().height))}}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome"); base = None
    for q, on in (("?staging", True), ("", LIVE)):
        pg = b.new_page(viewport={"width": 375, "height": 812}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); nm = q or "live"
        pg.evaluate("(()=>{var g=document.querySelector('#grid .nwcar .p2pg');g.scrollLeft=g.scrollWidth;[...document.querySelectorAll('#grid .nwcar .nowc')].pop().querySelector('.bd>b').textContent='Apple Special Event (G3)'})()"); pg.wait_for_timeout(700)
        a = pg.evaluate(M); pg.screenshot(path="/tmp/ds_%s_0.png" % (q[1:] or "live"))
        pg.evaluate("[...document.querySelectorAll('#grid .nwcar .nowc')].pop().querySelector('.dtap').click()"); pg.wait_for_timeout(900)
        o = pg.evaluate(M); pg.screenshot(path="/tmp/ds_%s_1.png" % (q[1:] or "live"))
        rec(nm + ": the two cards are equally tall, the text opens below Play", a["hs"][0] == a["hs"][1] and a["desc"] is None and o["desc"] and o["desc"] > o["pos"][3], [a, o])
        rec(nm + (": nothing above the text moves" if on else ": still moves (flag off)"), (a["pos"] == o["pos"]) == on, [a["pos"], o["pos"]])
        if q: base = a
        else: rec("the card is as tall and wide as on live", base["h"] == a["h"] and base["w"] == a["w"], [base, a])
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); import sys; sys.exit(0 if all(R) else 1)
