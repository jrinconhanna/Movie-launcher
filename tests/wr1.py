# layer: e2e
# V3-Fix2 item 10 piece 1 (staging 9 Dec, Javier, mockup v1.12): Watching rows in a dark box like Radio's rows, picture to
# the box's edge (38%, max 185px), every row the same height (104px), text at the top. Me and Chrissi. Live since 9 Dec 13:1x.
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
ROWS = """(()=>{return [...document.querySelectorAll('.p2list>.p2r,.p2list>.p2slot')].map(r=>{var c=getComputedStyle(r),b=r.getBoundingClientRect(),v=r.querySelector('.p2v'),vb=v?v.getBoundingClientRect():null;
 return {cls:r.className,h:Math.round(b.height),rad:c.borderRadius,bg:c.backgroundColor,edge:vb?Math.round(vb.left-b.left):null,vh:vb?Math.round(vb.height):null}})})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("javier", "chrissi"):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
            pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
            rows = pg.evaluate(ROWS)
            if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
                rec(f"W1 [{lab}] {who}: rows are 18px-corner boxes: 124px on live (v3); on staging they follow their text (100x67 pictures, RP18)", len(rows) > 0 and all((r["h"] == 124 if lab == "live" else r["h"] >= 90) and r["rad"] == "18px" for r in rows), rows)
                rec(f"W2 [{lab}] {who}: pictures sit 14px in from the box: 97px tall on live, 67px on staging (RP18)", all(r["edge"] is None or r["edge"] == 14 for r in rows) and all(r["vh"] is None or r["vh"] == (97 if lab == "live" else 67) for r in rows), rows)
                rec(f"W3 [{lab}] {who}: plain rows dark #141416 like Radio", all(r["bg"] == "rgb(20, 20, 22)" for r in rows if "top" not in r["cls"]), rows)
            else:
                rec(f"W4 [{lab}] {who}: live unchanged (no boxes)", all(r["rad"] != "18px" for r in rows), rows)
            rec(f"W5 [{lab}] {who}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
