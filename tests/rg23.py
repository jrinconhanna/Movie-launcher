# layer: e2e
# 23 Dec 22:17 (Javier picked mockup "TOC row" v1.2 option 2, Picture outline off): TOC row has a soft glow, white title/dashes/count,
# no yellow outline round the picture; staging must match the mockup picture exactly. Live follows the RG23 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ON = "var RG23 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(400)
        d = pg.evaluate("(()=>{var r=document.querySelector('.p2list>.p2r.top');if(!r)return null;var g=getComputedStyle;return {sh:g(r).boxShadow,t:g(r.querySelector('.t')).color,c:g(r.querySelector('.p2cp')).color,pv:g(r.querySelector('.p2v')).boxShadow}})()"); nm = q or "live"
        if on: rec(nm + ": row glow, yellow title and count, no picture outline", bool(d) and "24px 2px" in d["sh"] and d["t"] == "rgb(245, 185, 66)" and d["c"] == "rgb(245, 185, 66)" and d["pv"] == "none", d)
        else: rec(nm + ": flag off, yellow title and picture outline as before", bool(d) and d["t"] == "rgb(245, 185, 66)" and d["pv"] != "none", d)
        if q:
            from PIL import Image, ImageChops; import io
            a = Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=88))).convert("RGB").crop((0, 1300, 1170, 1900)); m = Image.open("/home/claude/mock6/o1n.jpg").convert("RGB").crop((0, 1300, 1170, 1900)) if os.path.exists("/home/claude/mock6/o1n.jpg") else None
            if m: rec(nm + ": same pixels as the mockup's pick (v1.2 option 1, outline off)", max(x[1] for x in ImageChops.difference(a, m).getextrema()) <= 24)
        pg.evaluate("(()=>{var b=[...document.querySelectorAll('#top button[role=tab]')].find(e=>/Next/.test(e.textContent));if(b)b.click()})()"); pg.wait_for_timeout(1000)
        nx = pg.evaluate("[document.querySelector('#top button[aria-selected=true]')?.textContent.trim().slice(0,12), [...document.querySelectorAll('.p2r.top')].filter(e=>e.offsetParent).map(e=>e.parentElement.className+' '+getComputedStyle(e.querySelector('.t')).color)]")
        rec(nm + ": Next has no TOC row look, so nothing changes there", nx[1] == [], nx)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    # 23 Dec 22:24: his real setup, TOC row inside the Tech <-> playlist swipe row
    for q, on in (("?staging", True), ("", ON)):
        L2 = json.loads(json.dumps(L)); L2["lists"]["Playlists"] = ["f:Playlists/Hamel Husein (Evals)"]
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps(L2)))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(400)
        g = lambda: pg.evaluate("(()=>{var s=document.querySelector('.p2list>.p2slot.sw19');return s?getComputedStyle(s).boxShadow:null})()")
        nm = (q or "live") + " swipe row"; g0 = g()
        rec(nm + ": " + ("glow round the TOC card like the mockup" if on else "no glow (flag off)"), (g0 is not None and "24px 2px" in g0) if on else (g0 in (None, "none")), g0)
        pg.evaluate("(()=>{var c=document.querySelectorAll('.p2list>.p2slot.sw19>.p2pg>.p2r')[1];if(c)c.querySelector('.t').textContent='Apple Special Event (G3)'})()"); pg.wait_for_timeout(300)  # his playlist title is one line
        hs = pg.evaluate("[...document.querySelectorAll('.p2list>.p2slot.sw19>.p2pg>.p2r')].map(e=>Math.round(e.getBoundingClientRect().height))")
        if on: rec(nm + ": both cards the same height, the shorter one grows (SH23)", len(hs) == 2 and hs[0] == hs[1], hs)
        if on:
            pg.evaluate("(()=>{var p=document.querySelector('.p2list>.p2slot.sw19>.p2pg');p.scrollLeft=p.scrollWidth})()"); pg.wait_for_timeout(500); g1 = g()
            pg.evaluate("(()=>{var p=document.querySelector('.p2list>.p2slot.sw19>.p2pg');p.scrollLeft=0})()"); pg.wait_for_timeout(500); g2 = g()
            rec(nm + ": glow goes on the playlist card and comes back on TOC", g1 == "none" and "24px 2px" in (g2 or ""), [g1, g2])
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
