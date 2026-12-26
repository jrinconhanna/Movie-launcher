# layer: e2e
# V3.7.3 hard stop (staging 9 Dec, Javier picked 2): a Fun video in the launcher's player stops when the balance reaches ⚡ −40
# (Fun minutes save every 30 s while playing); a Growth video keeps playing. Infuse can't be stopped from here. Live: unchanged until the go.
import http.server, socketserver, threading, os, time, json, datetime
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
base = "/home/javierrincon/files/Javi/"; MV = "1- Making it/The Social Reckoning (2026).mp4"
fake = [{"Id": "m1", "Path": base + "z- Other/1- Movies/" + MV, "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 100 * 60 * 10**7}]
for i, v in enumerate(L["learn"]):
    if v["key"].startswith("t:") or v.get("old"): continue
    fake.append({"Id": "t" + str(i), "Path": base + v["key"].split("|", 1)[1], "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 30 * 60 * 10**7})
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
TODAY = datetime.date.today().isoformat()
LISTS = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": ["i:movie|" + MV], "Other": []}}
FAKE = """(()=>{var v=document.querySelector('#plov video');v.onerror=null;window.__t=0;window.__p=false;window.__s=false;
Object.defineProperty(v,'currentTime',{configurable:true,get:()=>window.__t,set:()=>{}});
Object.defineProperty(v,'paused',{configurable:true,get:()=>window.__p});Object.defineProperty(v,'seeking',{configurable:true,get:()=>window.__s});
v.pause=function(){if(!window.__p){window.__p=true;v.dispatchEvent(new Event('pause'))}};
v.dispatchEvent(new Event('playing'));return true})()"""
def page(b, q, fun_secs):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); hang = []
    pg.route("**/*hls*", lambda r: hang.append(r))
    pg.route("https://jf.test/**", lambda r: hang.append(r) if "m3u8" in r.request.url else r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": fake})))
    pg.add_init_script("window.__go=function(){}; localStorage.setItem('ff-profile','javier'); localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev', '\"ml-test\"'); localStorage.setItem('proto2', %s); localStorage.setItem('ptlog', %s);" % (json.dumps(json.dumps(S)), json.dumps(json.dumps(LISTS)), json.dumps(json.dumps({"dX": {TODAY: {"f": fun_secs}}}))))
    pg.goto(f"http://127.0.0.1:{P}/index.html" + q); pg.wait_for_timeout(4500); return pg, errs, hang
def play(pg, secs, step=0.5):
    for _ in range(int(secs / step)):
        if not pg.evaluate("!!document.querySelector('#plov video')"): return
        pg.wait_for_timeout(60); pg.evaluate("window.__t+=%s;var v=document.querySelector('#plov video');if(v)v.dispatchEvent(new Event('timeupdate'))" % step)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging&play", "staging"), ("?play", "live")):
        pg, errs, hang = page(b, q, 39 * 60 + 50)  # ⚡ −39 (and 50 s): the next 30 s save of Fun reaches −40
        pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text="Social Reckoning").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(800)
        opened = pg.evaluate("!!document.querySelector('#plov video')")
        if opened: pg.evaluate(FAKE)
        play(pg, 90); pg.wait_for_timeout(400)
        still = pg.evaluate("!!document.getElementById('plov')"); t = pg.evaluate("(()=>{var t=document.getElementById('toast');return t&&!t.hidden?t.textContent:''})()"); bal = pg.evaluate("window.__pt.bal()")
        if lab == "staging":
            rec("S1 [staging] the movie opens in the player at ⚡ −39", opened)
            rec("S2 [staging] at ⚡ −40 the movie stops, the player closes and says why", opened and not still and "Locked at" in t, [still, t, bal])
            rec("S3 [staging] the lock is on afterwards and the movie row is grey + 🔒", pg.evaluate("document.documentElement.classList.contains('pl40')") and pg.locator(".pllk").filter(has_text="Social Reckoning").count() > 0, bal)
        else:
            rec("S4 [live] live since 10 Dec: at ⚡ −40 the movie stops and the player closes", opened and not still and "Locked at" in t, [still, t, bal])
        rec(f"S5 [{lab}] no page errors", not errs, errs); pg.close()
    # Growth keeps playing when locked
    pg, errs, hang = page(b, "?staging&play", 45 * 60)
    pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text="GSP").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(800); pg.evaluate(FAKE); play(pg, 40); pg.wait_for_timeout(300)
    rec("S6 [staging] while locked, a Tech talk keeps playing", pg.evaluate("!!document.getElementById('plov')"))
    rec("S7 [staging] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
