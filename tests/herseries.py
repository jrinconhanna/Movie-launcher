# layer: e2e
# V4.4 (7 Dec, Javier: "I don't want problems here"): Chrissi's next episode of a series comes from HER Trakt, never mine.
# The hourly build writes MY progress into library.json (next_ep). Here my Friends is at S5 E3 and hers (her Trakt list on
# her phone) has S1 E1–E4 watched: her Watching must show S1 E5, and mine must still show S5 E3.
import http.server, socketserver, threading, os, time, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIB = json.load(open(ROOT + "/library.json", encoding="utf-8"))
fr = [x for x in LIB["items"] if x["key"] == "tv|Friends"][0]
fr["next_ep"] = {"s": 5, "e": 3, "name": "The One with the Kips", "rt": 22, "sn": 24, "sw": 2}; fr["progress"] = [100, 236]; fr["status"] = "progress"  # mine
BODY = json.dumps(LIB)
LISTS = {"lists": {"Tech": [], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Friends"], "Movies": [], "Other": []}}
HER_LIVE = {"se": {str(fr["tmdb"]): {"1": [1, 2, 3, 4]}}}
HER_S1 = {"se": {str(fr["tmdb"]): {"1": list(range(1, 25))}}}  # her season 1 done (24 episodes)
def init(who, her=None):
    her = HER_LIVE if her is None else her
    pre = "" if who == "javier" else who + ":"
    s = "localStorage.setItem('ff-profile','%s');localStorage.setItem('%sproto2', %s);" % (who, pre, json.dumps(json.dumps(LISTS)))
    if who != "javier" and her: s += "localStorage.setItem('%strakt-live', %s);" % (pre, json.dumps(json.dumps(her)))
    return s
CARD = "(()=>{var c=[...document.querySelectorAll('.nowc,.p2r')].find(x=>/Friends/.test(x.textContent));if(!c)return null;var m=/S(\\d+) E(\\d+)/.exec(c.innerText);return m?[+m[1],+m[2]]:c.innerText.slice(0,80)})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def look(who, q, her=None):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/library.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=BODY))
        pg.add_init_script(init(who, her)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        c = pg.evaluate(CARD); v = pg.evaluate("typeof V44!=='undefined'&&V44"); pg.close(); return c, errs, v
    c, e, _ = look("chrissi", "?staging")
    rec("H1 [staging] Chrissi: Friends shows HER next episode (S1 E5 from her Trakt), not mine (S5 E3)", c == [1, 5], c)
    rec("H3 [staging] no page errors (Chrissi)", not e, e)
    c, e, _ = look("chrissi", "?staging", her={})
    rec("H4 [staging] Chrissi with no Friends history: S1 E1, never mine", c == [1, 1], c)
    c, e, _ = look("chrissi", "?staging", her=HER_S1)
    rec("H5 [staging] Chrissi finished season 1: S2 E1", c == [2, 1], c)
    c, e, _ = look("javier", "?staging")
    rec("H2 [staging] me: Friends still shows my next episode (S5 E3)", c == [5, 3], c)
    rec("H6 [staging] no page errors (me)", not e, e)
    c, e, v = look("chrissi", "")
    rec("H7 [live] Chrissi: her own next episode (S1 E5), not mine (V4.4 live 7 Dec)", c == [1, 5], c)
    c, e, _ = look("javier", "")
    rec("H8 [live] me: unchanged (S5 E3)", c == [5, 3], c)
    rec("H9 [live] no page errors", not e, e)
    pg = b.new_page(viewport={"width": 390, "height": 844}); pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/library.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=BODY))
    pg.add_init_script(init("chrissi")); pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(3500)
    t = pg.evaluate("(()=>{var c=[...document.querySelectorAll('.nowc,.p2r')].find(x=>/Our Man In The Company/.test(x.textContent));return c?c.innerText:''})()"); pg.close()
    rec("H10 [live] Chrissi: a single doc (no episode list) keeps its title, never 'Episode 0 of 0'", t and "Episode 0 of 0" not in t, t[:120])
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
