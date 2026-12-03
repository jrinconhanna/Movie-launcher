# (after a talk ends, headless Chrome stops delivering mouse input to the page, so those taps use JS clicks, like jflink.py)
# layer: e2e
# V3.5 piece 4: ratings for my own videos, courses and playlists (snapshot field R) + failed save / Try again
import http.server, socketserver, threading, json, os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
L = json.load(open(ROOT + "/library.json", encoding="utf-8"))
learn = L["learn"]; base = "/home/javierrincon/files/Javi/"; fake = []; seen = set()
for i, v in enumerate(learn):
    if v.get("old") or v["key"] in seen: continue
    seen.add(v["key"]); fake.append({"Id": "t" + str(i), "Path": base + v["key"].split("|", 1)[1], "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 30 * 60 * 10**7})
gsp = [v for v in learn if v.get("trail", [])[:2] == ["TOC", "GSP Series"] and not v.get("old")]
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
LISTS = "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':[],Series:[],Movies:[],Other:[]}}));"
def page(b, extra="", q="?staging&play"):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.route("https://jf.test/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": fake})))
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev', '\"ml-test\"');" % json.dumps(json.dumps(S)) + LISTS + extra)
    pg.goto(f"http://127.0.0.1:{P}/index.html" + q); pg.wait_for_timeout(4000); return pg, errs
ROW = "[...document.querySelectorAll('.nowc, .p2r')].find(x=>/GSP/.test(x.textContent))"
def gsprow(pg): return pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text="GSP").first
def own(pg): return pg.evaluate("JSON.parse(localStorage.getItem('ownrate')||'{}')")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    # 1. end of a video -> popup, rate, Undo
    pg, errs = page(b)
    gsprow(pg).click(); pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(800)
    rows = pg.evaluate("[...document.querySelectorAll('#endpop .eprl span')].map(s=>s.textContent)")
    rec("O1 talk ends: centre popup with a 'This video' row (no 5-second message)", pg.locator("#endpop").count() == 1 and rows == ["This video"] and "watched" in pg.locator("#endpop .epok").inner_text(), rows)
    pg.evaluate("document.querySelectorAll('#endpop .epst')[0].querySelectorAll('button')[6].click()"); pg.wait_for_timeout(200)
    o = own(pg); k = "v:" + gsp[0]["id"]
    rec("O2 tap 7: saved as my own rating (v:<video id>)", o.get(k) == 7, o)
    rec("O3 it goes into the Trakt snapshot (field R)", pg.evaluate("(window.__snapshot().R||{})[%s]" % json.dumps(k)) == 7)
    rec("O4 popup stays open after the tap", pg.locator("#endpop").count() == 1)
    pg.evaluate("document.querySelector('#endpop .epft button').click()"); pg.wait_for_timeout(400)
    rec("O5 Undo removes the rating and the watched mark", k not in own(pg) and gsp[0]["id"] not in pg.evaluate("JSON.parse(localStorage.getItem('learndone')||'[]')"), own(pg))
    rec("O6 no page errors", not errs, errs); pg.close()
    # 2. last video of the folder -> folder row too
    ld = json.dumps([v["id"] for v in gsp[:-1]])
    pg, errs = page(b, "localStorage.setItem('learndone', %s);" % json.dumps(ld))
    gsprow(pg).click(); pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(800)
    rows = pg.evaluate("[...document.querySelectorAll('#endpop .eprl span')].map(s=>s.textContent)")
    rec("O7 last video: popup also rates the folder", len(rows) == 2 and rows[0] == "This video", rows)
    pg.evaluate("document.querySelectorAll('#endpop .epst')[1].querySelectorAll('button')[8].click()"); pg.wait_for_timeout(200)
    rec("O8 folder rating saved as f:TOC/GSP Series", own(pg).get("f:TOC/GSP Series") == 9, own(pg))
    pg.evaluate("document.querySelector('#endpop .epx').click()"); pg.wait_for_timeout(300)
    rec("O9 no page errors", not errs, errs); pg.close()
    # 3. chips: rated next video on Watching; folders in Discover
    nk = "v:" + gsp[0]["id"]
    pg, errs = page(b, "localStorage.setItem('ownrate', %s);" % json.dumps(json.dumps({nk: 6, "f:TOC/GSP Series": 8})))
    ch = pg.evaluate("(()=>{var e=%s;var c=e&&e.querySelector('.rchip');return c?c.textContent:''})()" % ROW)
    rec("O10 Watching: GSP row shows its next video's ★ 6", ch == "★ 6", ch)
    pg.locator("button:has-text('Discover')").first.click(); pg.wait_for_timeout(800)
    pg.locator("button:has-text('Tech')").first.click(); pg.wait_for_timeout(1200)
    n = pg.evaluate("document.querySelectorAll('main.grid .ccard .rchip').length"); nc = pg.evaluate("document.querySelectorAll('main.grid .ccard').length")
    rec("O11 Discover › Tech: every folder has a chip (faint ☆ when not rated)", nc > 0 and n == nc, (n, nc))
    pg.locator("main.grid .ccard .rchip").first.click(); pg.wait_for_timeout(300)
    rec("O12 tapping a folder chip opens the rating popup", pg.locator("#endpop").count() == 1 and "rating" in pg.locator("#endpop .epok").inner_text().lower())
    pg.locator("#endpop .epx").click()
    # 4. snapshot from another device brings ratings in
    pg.evaluate("window.__applyRemote('x\\n'+JSON.stringify({v:1,o:[],w:[],p:[],b:[],r:[],R:{'v:zz':4}}))"); pg.wait_for_timeout(200)
    rec("O13 ratings from the Trakt snapshot (other device) load", own(pg).get("v:zz") == 4, own(pg))
    rec("O14 no page errors", not errs, errs); pg.close()
    # 5. failed save -> message + Try again
    calls = {"n": 0}
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    def tr(r):
        if "/sync/ratings" in r.request.url:
            calls["n"] += 1; r.fulfill(status=500 if calls["n"] == 1 else 201, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="{}")
        else: r.abort()
    pg.route("**/api.trakt.tv/**", tr)
    pg.add_init_script("localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'}));")
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(3000)
    pg.locator("button:has-text('Discover')").first.click(); pg.wait_for_timeout(800)
    pg.locator("button:has-text('Movies')").first.click(); pg.wait_for_timeout(1200)
    pg.locator("main.grid .card .rchip").first.click(); pg.wait_for_timeout(300)
    pg.locator("#endpop .epst button").nth(4).click(); pg.wait_for_timeout(800)
    er = pg.locator("#endpop .eperr")
    rec("O15 Trakt fails: popup says 'Couldn't save your rating · Try again'", er.is_visible() and "Couldn’t save your rating" in er.inner_text() and "Try again" in er.inner_text(), er.inner_text() if er.count() else "")
    rec("O16 the rating stays on the device", "5/10" in pg.locator("#endpop .eprl b").first.inner_text())
    er.locator("button").click(); pg.wait_for_timeout(800)
    rec("O17 Try again works: message goes away", not er.is_visible() and calls["n"] == 2, calls)
    rec("O18 no page errors", not errs, errs); pg.close()
    # 6. live: no own chips
    pg, errs = page(b, "localStorage.setItem('ownrate', %s);" % json.dumps(json.dumps({nk: 6})), q="")
    rec("O19 live (V3.5 live): GSP row shows ★ 6 too", pg.evaluate("(()=>{var e=%s;var c=e&&e.querySelector('.rchip');return c?c.textContent:''})()" % ROW) == "★ 6"); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed in {int(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
