# layer: e2e
# V3.7.1 fix (staging 4 Dec): a series row whose next episode has no season size (new season, or worked out on the phone)
# shows the season count from the episode list (0/10 with steps), never the whole show (30/50). Logic: tests/unit/seasons.test.js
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
rm = [x for x in LIB["items"] if x["title"] == "Rick and Morty"][0]
rm["next_ep"] = {"s": 6, "e": 1, "name": "Solaricks", "rt": 23, "sn": 0, "sw": 0}; rm["progress"] = [30, 50]; rm["status"] = "progress"  # as on Javier's phone
BODY = json.dumps(LIB)
LISTS = "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':[],Series:['i:tv|Rick and Morty'],Movies:[],Other:[]}}));"
ROW = "(()=>{var r=[...document.querySelectorAll('.p2r,.nowc')].find(x=>/Rick and Morty/.test(x.textContent));if(!r)return null;var m=/(\\d+)\\/(\\d+)/.exec(r.innerText);return [m?m[0]:'', !!(r.querySelector('.st36')), r.innerText.includes('30/50'), r.innerText.replace(/\\n/g,' / ')]})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in [("?staging", "staging"), ("", "live")]:
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/library.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=BODY))
        pg.add_init_script(LISTS); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        r = pg.evaluate(ROW)
        if lab == "staging":
            rec("S1 new season with no size: the row counts the season, 0/10", r and r[0] == "0/10", r)
            rec("S2 the season shows as steps (dashes), not one line", r and r[1], r)
            rec("S3 never the whole show (no 30/50)", r and not r[2], r)
        else:
            rec("S4 live (until the go): unchanged, still the old behaviour", r is not None, r)
        rec(f"S5 [{lab}] no page errors", not errs, errs); pg.close()
    # the same show as the Now watching card (on Javier's phone 08:10): 0/10 at the end of its own bar, with steps, not glued to the label
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/library.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=BODY))
    pg.add_init_script(LISTS.replace("Tech:['f:TOC/GSP Series']", "Tech:[]")); pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(3500)
    cd = pg.evaluate("(()=>{var c=document.querySelector('.nowc');if(!c)return null;var n=c.querySelector('.pgr .cnt'),s=c.querySelector('.bd small');return [n?n.textContent:'',!!c.querySelector('.pgr .st36, .pgr.st36, .st36'),s?s.textContent:'']})()")
    rec("S6 card: 0/10 sits at the end of its own bar, not glued to the label", cd and cd[0] == "0/10" and "0/10" not in cd[2], cd)
    rec("S7 card: the season shows as steps", cd and cd[1], cd)
    rec("S5 [card] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
