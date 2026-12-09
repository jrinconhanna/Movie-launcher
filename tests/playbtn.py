# layer: e2e
# V3-Fix staging 9 Dec (Javier): the Now watching Play button copies the Radio's: pill, 42px, 18px bold, drawn triangle,
# "left" after the time once started. Live since 9 Dec 13:1x.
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
L = {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
INIT = "localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2', %s);" % json.dumps(json.dumps(L))
BTN = "(()=>{var b=document.querySelector('.nowc .go36');if(!b)return null;var c=getComputedStyle(b),r=b.getBoundingClientRect();return {h:Math.round(r.height),rad:c.borderRadius,fs:c.fontSize,fw:c.fontWeight,svg:!!b.querySelector('svg'),txt:b.innerText}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script(INIT); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        c = pg.evaluate(BTN)
        if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
            rec("B1 [staging] Play button = Radio's: 42px pill, 18px bold, drawn triangle", c and c["h"] == 42 and c["rad"] == "999px" and c["fs"] == "18px" and c["fw"] == "700" and c["svg"], c)
            rec("B2 [staging] text is 'Play · time' (+ ' left' only once started)", c and re.fullmatch(r"Play(\s*·\s*\d+(h|m)( \d+m)?( left)?)?", c["txt"].strip()) is not None, c)
            pg.screenshot(path="/tmp/playbtn-staging.png", clip={"x": 0, "y": 0, "width": 390, "height": 620})
        else:
            rec("B3 [live] unchanged: 12px corners, 15px text, no drawn triangle", c and c["rad"] == "12px" and c["fs"] == "15px" and not c["svg"], c)
        rec(f"B4 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
