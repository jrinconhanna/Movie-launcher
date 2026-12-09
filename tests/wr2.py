# layer: e2e
# V3-Fix2 item 10 piece 2 (staging 9 Dec, Javier, mockup v1.13): label on top of the title in small caps, full label, 0.3px letter spacing, one line (… if long). Hero and rows, me and Chrissi. Live since 9 Dec 13:1x.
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
LISTS = {"javier": {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty", "i:tv|Friends"], "Movies": [], "Other": []}},
         "chrissi": {"lists": {"Tech": [], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Friends"], "Movies": [], "Other": []}}}
def init(who):
    key = "proto2" if who == "javier" else who + ":proto2"
    return "localStorage.setItem('ff-profile','%s');localStorage.setItem('%s', %s);" % (who, key, json.dumps(json.dumps(LISTS[who])))
CHK = """(()=>{var o=[];document.querySelectorAll('.p2list .p2r:not(.p2empty)').forEach(function(r){var m=r.querySelector('.m'),t=r.querySelector('.t');if(!m||!t)return;var c=getComputedStyle(m);o.push({above:m.getBoundingClientRect().bottom<=t.getBoundingClientRect().top+1,ls:c.letterSpacing,tt:c.textTransform,one:Math.round(m.getBoundingClientRect().height)<=16})});
 var n=document.querySelector('.nowc'),h=null;if(n){var s=n.querySelector('.bd>small'),b=n.querySelector('.bd>b');if(s&&b){var c=getComputedStyle(s);h={above:s.getBoundingClientRect().bottom<=b.getBoundingClientRect().top+1,ls:c.letterSpacing,tt:c.textTransform,one:Math.round(s.getBoundingClientRect().height)<=17}}}return {rows:o,hero:h}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("javier", "chrissi"):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
            pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
            c = pg.evaluate(CHK); allx = c["rows"] + ([c["hero"]] if c["hero"] else [])
            if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
                rec(f"L1 [{lab}] {who}: label sits above the title on every row and the hero", len(c["rows"]) > 0 and c["hero"] is not None and all(x["above"] for x in allx), c)
                rec(f"L2 [{lab}] {who}: small caps, 0.3px letter spacing, one line", all(x["ls"] == "0.3px" and x["tt"] == "uppercase" and x["one"] for x in allx), c)
            else:
                rec(f"L3 [{lab}] {who}: live unchanged (label under the title)", not any(x["above"] for x in allx), c)
            rec(f"L4 [{lab}] {who}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
