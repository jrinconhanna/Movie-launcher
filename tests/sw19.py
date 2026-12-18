# layer: e2e
# V7.1 (18 Dec, Javier's go): series and movies share one Watching slot; swipe between them, a half circle after the label like Radio.
# Staging only (SW19); live keeps separate rows.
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
MOV = "i:movie|0- Collections/Christmas/A Christmas Detour (2015).mp4"
LISTS = {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [MOV], "Other": []}
INIT = "localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2', %s);" % json.dumps(json.dumps({"lists": LISTS}))
Q1 = """(()=>{var L=document.querySelector('.p2list');return [...L.children].map(e=>({cls:e.className,k:[...e.querySelectorAll('.k')].map(x=>x.textContent),hc:[...e.querySelectorAll('.p2r')].map(x=>{var m=x.querySelector('.m');return (x.classList.contains('hcl')?'l':x.classList.contains('hcr')?'r':'-')+(m&&getComputedStyle(m,'::after').width==='8px'?'8':'')}),dots:e.querySelectorAll('.p2dots').length}))})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script(INIT); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        rows = pg.evaluate(Q1)
        sl = [r for r in rows if "sw19" in r["cls"]]
        if True:  # 18 Dec 15:38 SW19 live: live = staging
            rec("S1 staging: series and movie sit in one slot", len(sl) == 1 and sl[0]["k"] == ["Series", "Movies"], rows)
            rec("S2 staging: a half circle after each label, left then right, no dots", len(sl) == 1 and sl[0]["hc"] == ["l8", "r8"] and sl[0]["dots"] == 0, sl)
            rec("S3 staging: no separate Movies row", not any(r["k"] == ["Movies"] for r in rows if "sw19" not in r["cls"]), rows)
            g = pg.evaluate("(()=>{var pg=document.querySelector('.p2slot.sw19 .p2pg');pg.scrollLeft=pg.clientWidth;return [pg.scrollWidth>pg.clientWidth*1.9, getComputedStyle(pg).scrollSnapType]})()")
            hs = pg.evaluate("(()=>{var a=[...document.querySelectorAll('.p2list>.p2r:not(.p2empty)')].map(e=>Math.round(e.getBoundingClientRect().height)),s=document.querySelector('.p2slot.sw19');return [a,Math.round(s.getBoundingClientRect().height)]})()")
            rec("S8 staging: the slot is as tall as a normal row (no empty space under it)", hs[0] and abs(hs[1] - max(hs[0])) <= 4, hs)
            rec("S4 staging: the slot swipes sideways (two pages, snap)", g[0] and "x" in g[1], g)
            hc = pg.evaluate("(()=>{var h=document.querySelector('.p2slot.sw19 .p2r .m'),c=getComputedStyle(h,'::after');return [c.width,c.borderTopColor]})()")
            rec("S5 staging: half circle looks like Radio's (8px, #4a4a4f edge)", hc == ["8px", "rgb(74, 74, 79)"], hc)
        else:
            rec("S6 live unchanged: series and movie stay separate rows", not sl and any("Movies" in r["k"] for r in rows), rows)
        rec(f"S7 [{lab}] no page errors", not errs, errs); pg.close()
    # piece 2: series on the Now watching card -> the card swipes to the movie, half circle after the label, their rows hide
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script(INIT + "localStorage.setItem('lastplay', JSON.stringify({k:'i:t60625', at:Date.now(), w:1}));"); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        h = pg.evaluate("[document.querySelectorAll('.nwcar.sw19').length,[...document.querySelectorAll('.nwcar .nowc')].map(e=>(e.classList.contains('hcl')?'l':e.classList.contains('hcr')?'r':'-')+':'+((e.querySelector('.bd small')||{}).textContent||'').split(' ')[0]+':'+getComputedStyle(e.querySelector('.bd small'),'::after').width),document.querySelectorAll('.nwcar .p2dots').length,[...document.querySelectorAll('.p2list .m')].map(x=>x.textContent.split(' ')[0])]")
        if True:  # 18 Dec 15:38 SW19 live
            rec("H1 staging: series on the card swipes to the movie (one top slot, two cards)", h[0] == 1 and len(h[1]) == 2 and h[1][0].startswith("l:Series") and h[1][1].startswith("r:Movies"), h)
            rec("H2 staging: half circle after the card label (8px), no dots on the picture", all(x.endswith(":8px") for x in h[1]) and h[2] == 0, h)
            rec("H3 staging: series and movie rows hide below", not any(m in ("Series", "Movies") for m in h[3]), h)
        else:
            rec("H4 live unchanged: no swipe on the card, movie stays a row", h[0] == 0 and "Movies" in h[3], h)
        rec(f"H5 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
