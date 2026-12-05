# layer: e2e
# V-Fix1 (staging 4 Dec, Javier's mockup v1.51): Now watching has no triangle in front, so the label starts at the card's edge;
# when a series is on the Now watching card, the other Series slot sits next to it on top (swipe sideways, dots on the picture) and leaves the rows below.
import http.server, socketserver, threading, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
def lists(tech, ser, docs='[]'):
    return "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:%s,Playlists:[],'Docu-series':%s,Series:%s,Movies:[],Other:[]}}));" % (tech, docs, ser)
TWO = "['i:tv|Rick and Morty','i:tv|Star Trek TNG']"
ST = """(()=>{var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc'),car=document.querySelector('.nwcar'),pg=car&&car.querySelector('.p2pg');
var lb=l&&getComputedStyle(l,'::before').display,lr=l&&l.getBoundingClientRect(),cr=c&&c.getBoundingClientRect();
return {tri:lb, dx:lr&&cr?Math.round(lr.left-cr.left):null, cards:pg?[...pg.children].map(x=>x.innerText.split('\\n')[0]+' | '+(x.querySelector('small')||{}).textContent):[],
 dots:pg?[...pg.children].map(x=>[...x.querySelectorAll('.im .p2dots i')].map(i=>i.className==='on'?1:0).join('')):[],
 off:pg?[...pg.children].map(x=>x.classList.contains('off')):[], rows:[...document.querySelectorAll('.p2list .p2r .m')].map(m=>m.textContent),
 labelFirst:l?l.nextElementSibling===car||l.nextElementSibling===c:null, snap:pg?getComputedStyle(pg).scrollSnapType:''}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(tech, ser, q="?staging", docs='[]'):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script(lists(tech, ser, docs))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    pg, errs = go("[]", TWO); s = pg.evaluate(ST)
    rec("S1 no triangle in front of Now watching", s["tri"] == "none", s)
    rec("S2 the label starts at the card's left edge", s["dx"] is not None and abs(s["dx"]) <= 1, s)
    rec("S3 both series on top: Rick and Morty first (on), Star Trek next to it", len(s["cards"]) == 2 and "Rick and Morty" in s["cards"][0] and "Star Trek" in s["cards"][1], s)
    rec("S4 dots on each picture: first card 1st dot, second card 2nd dot", s["dots"] == ["10", "01"], s)
    rec("S5 only the card that's on has the outline", s["off"] == [False, True], s)
    rec("S6 Star Trek has left the rows below", not any("Star Trek" in m for m in s["rows"]), s["rows"])
    rec("S7 the label sits above the swipe area, which snaps sideways", s["labelFirst"] is True and "x" in s["snap"], s)
    pg.screenshot(path="/tmp/seriestop0.png", clip={"x": 0, "y": 0, "width": 390, "height": 560})
    pg.evaluate("document.querySelector('.nwcar .p2pg').scrollTo({left:9999})"); pg.wait_for_timeout(500)
    sx = pg.evaluate("(()=>{var g=document.querySelector('.nwcar .p2pg'),c=g.children[1].getBoundingClientRect(),G=g.getBoundingClientRect();return Math.round(c.left-G.left)})()")
    rec("S8 swiping shows the second card, lined up with the area", abs(sx - 2) <= 2, sx)
    pg.screenshot(path="/tmp/seriestop.png", clip={"x": 0, "y": 0, "width": 390, "height": 560})
    rec("S9 no page errors", not errs, errs); pg.close()
    pg, errs = go("['f:TOC/GSP Series']", TWO); s = pg.evaluate(ST)
    rec("S10 when TOC is on the card, nothing moves up: series keep their row", s["cards"] == [] and any("Star Trek" in m or "Rick" in m for m in s["rows"]), s)
    rec("S11 no page errors (TOC on)", not errs, errs); pg.close()
    pg, errs = go("[]", "['i:tv|Rick and Morty']"); s = pg.evaluate(ST)
    rec("S12 only one series: no swipe area", s["cards"] == [], s); pg.close()
    pg, errs = go("[]", TWO, ""); s = pg.evaluate(ST)
    rec("S13 live (V-Fix1 live 4 Dec): no triangle, both series on top", s["tri"] == "none" and len(s["cards"]) == 2, s); pg.close()
    DOCS = "['i:doc|1- Business/Company Man','i:doc|1- Business/G4 Icons']"
    pg, errs = go("[]", "[]", docs=DOCS); s = pg.evaluate(ST)
    rec("S14 a doc on the card brings the other doc up next to it (staging, 5 Dec)", len(s["cards"]) == 2 and all("Docs" in c for c in s["cards"]) and s["dots"] == ["10", "01"] and not any(m.startswith("Docs") and "Empty" not in m for m in s["rows"]), s)
    rec("S15 no page errors (docs)", not errs, errs); pg.close()
    pg, errs = go("[]", "[]", "", docs=DOCS); s = pg.evaluate(ST)
    rec("S16 live (5 Dec): a doc on the card brings the other doc up too", len(s["cards"]) == 2, s); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
