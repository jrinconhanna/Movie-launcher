# layer: e2e
# V3-Fix2 item 8 (staging 7 Dec, Javier): the Now watching picture shows minutes left next to the episode, like the rows
# (e.g. "23m  S6 E2"), for me and for Chrissi; the Play button keeps its time. Live unchanged until the go.
import http.server, socketserver, threading, os, time, json, re
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SHOW = {"javier": "tv|Rick and Morty", "chrissi": "tv|Friends"}
def init(who):
    pre = "" if who == "javier" else who + ":"
    L = {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:" + SHOW[who]], "Movies": [], "Other": []}}
    return "localStorage.setItem('ff-profile','%s');localStorage.setItem('%sproto2', %s);" % (who, pre, json.dumps(json.dumps(L)))
CARD = "(()=>{var c=document.querySelector('.nowc');if(!c)return null;var p=c.querySelector('.im .nbp');var pl=c.querySelector('.bd button, .bd .play, button');return {pic:p?[...p.children].map(x=>x.textContent):[],play:c.innerText}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("javier", "chrissi"):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
            pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
            c = pg.evaluate(CARD); pic = (c or {}).get("pic", [])
            has_t = any(re.fullmatch(r"\d+m|\d+h( \d+m)?", x) for x in pic); has_e = any(re.fullmatch(r"S\d+ E\d+", x) for x in pic)
            if lab == "staging":
                rec(f"T1 [{lab}] {who}: the picture shows minutes left next to the episode", has_t and has_e and re.fullmatch(r"\d+m|\d+h( \d+m)?", pic[0] or "") is not None, c)
            else:
                rec(f"T2 [{lab}] {who}: live (7 Dec, on Javier's go): minutes left next to the episode, like staging", has_t and has_e, c)
            rec(f"T3 [{lab}] {who}: the Play button keeps its time", c and re.search(r"Play\s*·\s*\d", c["play"]) is not None, c)
            rec(f"T4 [{lab}] {who}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
