# layer: e2e
# Golden screenshots (7 Dec, Javier's go): one saved picture of each person's Watching screen (Javier, Chrissi) on staging
# and live. Each run takes a new picture and compares it with the saved one, so a change meant for one person can't
# quietly change the other's screen. Same fixed data every run: lists below, no Trakt, no Jellyfin, no network pictures.
# A picture that should change on purpose: delete its file in tests/golden/ and run once to save the new one.
import http.server, socketserver, threading, os, time, json, io
import libpin  # 26 Dec: a few series pinned, so the test does not change with what Javier watches
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.path.join(ROOT, "tests", "golden"); os.makedirs(G, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LISTS = {"javier": {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}},
         "chrissi": {"lists": {"Tech": [], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Friends"], "Movies": [], "Other": []}}}
def init(who):
    key = "proto2" if who == "javier" else who + ":proto2"
    return "localStorage.setItem('ff-profile','%s');localStorage.setItem('%s', %s);" % (who, key, json.dumps(json.dumps(LISTS[who])))
STILL = "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important} footer,.vrl,#toast{visibility:hidden!important}"
def shot(b, who, q):
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
    libpin.pin(pg); pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
    pg.add_style_tag(content=STILL); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    png = pg.screenshot(); pg.close(); return Image.open(io.BytesIO(png)).convert("RGB"), errs
def diff(a, b):
    if a.size != b.size: return 1.0
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
    return d.histogram()[255] / (a.size[0] * a.size[1])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for who in ("javier", "chrissi"):
        for q, lab in (("?staging", "staging"), ("", "live")):
            img, errs = shot(b, who, q); f = os.path.join(G, f"watching-{who}-{lab}.png")
            if not os.path.exists(f):
                img.save(f); rec(f"G [{lab}] {who}: Watching golden saved for the first time ({os.path.basename(f)})", True)
            else:
                d = diff(img, Image.open(f).convert("RGB"))
                if d > 0.005: img.save(f.replace(".png", "-now.png"))
                rec(f"G [{lab}] {who}: Watching looks the same as the golden ({d*100:.2f}% of pixels differ, allowed 0.5%)", d <= 0.005, f"see {os.path.basename(f).replace('.png','-now.png')}")
            rec(f"G [{lab}] {who}: no page errors", not errs, errs)
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
