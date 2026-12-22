# layer: e2e
# 22 Dec (Javier, iPhone IMG_2791 "Looks bad like a box"): in the Tech <-> playlist swipe row the TOC card's glow is not cut into a box,
# the card keeps its place and size, the playlist card doesn't peek, and swiping still lands on each card. Live follows the GH22 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ON = "var GH22 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Playlists/Hamel Husein (Evals)"], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
RECT = "(()=>{var c=document.querySelector('#grid .nwcar .nowc.istoc');if(!c)return null;var r=c.getBoundingClientRect(),o=document.querySelector('#grid .nwcar .nowc.hcr').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height,ox:o.left,vw:innerWidth}})()"
G = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ("", "?staging"):
        pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        G[q] = r = pg.evaluate(RECT); nm = q or "live"; on = bool(q) or ON
        rec(nm + ": TOC card in the swipe row", bool(r), r)
        if not r: pg.close(); continue
        rec(nm + ": page is not wider than the screen; playlist card " + ("fully off screen at rest" if on else "(flag off, old 2px sliver allowed)"), r["vw"] == 390 and (r["ox"] >= r["vw"] if on else True), r)
        # glow: pixel 20px above the card's top-left curve and 20px left of its middle
        shot = pg.screenshot(clip={"x": 0, "y": 0, "width": 390, "height": 844})
        from PIL import Image; import io; im = Image.open(io.BytesIO(shot)).convert("RGB")
        px = lambda x, y: im.getpixel((int(x), int(y)))
        side = px(r["x"] - 6, r["y"] + r["h"] / 2); below = px(r["x"] + r["w"] / 2, r["y"] + r["h"] + 14)
        warm = lambda c: c[0] - c[2] > 8
        edge = [px(r["x"] - 4, r["y"] + r["h"] + 25), px(r["x"] - 4, r["y"] + r["h"] + 29)]
        if on: rec(nm + ": glow fades out below, no straight edge at the bottom corners", sum(edge[0]) - sum(edge[1]) < 12, edge)
        rec(nm + ": glow " + ("shows past the card's side and bottom (no box)" if on else "flag off"), (warm(side) and warm(below)) if on else True, [side, below])
        hit = pg.evaluate("""(()=>{var c=document.querySelector('#grid .nwcar'),n=c.nextElementSibling;while(n&&n.getBoundingClientRect().height<20)n=n.nextElementSibling;var b=n.getBoundingClientRect(),e=document.elementFromPoint(b.left+40,b.top+4),h=document.elementFromPoint(370,document.querySelector('.nowlbl.nwtl').getBoundingClientRect().top+20);return [n.contains(e)||(n.className+' | '+(e&&e.className)+' | '+Math.round(b.top)+'x'+Math.round(b.height)),!c.contains(h)]})()""")
        rec(nm + ": taps on the row below and on the top bar still reach them", hit == [True, True], hit)
        if q: im.crop((0, 0, 390, 560)).save("/tmp/gh22.png")
        cdp = pg.context.new_cdp_session(pg); x0, y0 = int(r["x"] + r["w"] * 0.85), int(r["y"] + 120)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
        for k in range(1, 13): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 - k * 25, "y": y0}]}); pg.wait_for_timeout(16)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); pg.wait_for_timeout(1200)
        o = pg.evaluate("(()=>{var a=document.querySelector('#grid .nwcar .nowc.hcr').getBoundingClientRect(),b=document.querySelector('#grid .nwcar .nowc.istoc').getBoundingClientRect();return [a.left,a.width,b.right]})()")
        rec(nm + ": finger swipe on the card, the playlist card lands where the TOC card was" + (" and TOC is gone" if on else ""), abs(o[0] - r["x"]) < 1.5 and abs(o[1] - r["w"]) < 1.5 and (o[2] <= 0 or not on), o)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
a, s = G.get(""), G.get("?staging")
rec("staging card has the same place and size as live", bool(a and s) and all(abs(a[k] - s[k]) < 0.6 for k in ("x", "y", "w", "h")), [a, s])
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
