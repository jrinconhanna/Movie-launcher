# layer: e2e
# XZ24 (staging 24 Dec 13:11, Triage Bugs · 13): in the Home Screen app on the iPhone, pressing ✕ keeps the video where it is on the screen, so it just quits (13:24), instead of
# zooming to its natural size in the top left corner. Safari unchanged. The iOS animation itself is only proven on his iPhone.
# 9 Dec: with one Watching slot per kind (V3-Fix2 item 11) the series may sit on the Now watching card, so series lookups include the card
import http.server, socketserver, threading, json, os, sys
STEP = sys.argv[1] if len(sys.argv) > 1 else ""  # 2 Dec: "chip" runs only the minutes-chip checks (micro change); 1 Dec: "4" runs only the step-4 tests (small fixes); no argument = the whole play file
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
lib = json.load(open(ROOT + "/library.json", encoding="utf-8"))["items"]
RT = {"movie": "z- Other/1- Movies/", "doc": "2- Docu-series/", "tv": "z- Other/2- TV Series/"}
base = "/home/javierrincon/files/Javi/"; fake = []
for i, it in enumerate(lib):
    pre, rel = it["key"].split("|", 1)
    if pre not in RT: continue
    if it["kind"] == "tv":
        ne = it.get("next_ep") or {"s": 1, "e": 1}
        fake.append({"Id": f"e{i}", "Path": base + RT[pre] + rel + f"/x - {ne['s']:02d}x{ne['e']:02d} - Ep.mkv"})
        fake.append({"Id": f"f{i}", "Path": base + RT[pre] + rel + f"/x - {ne['s']:02d}x{ne['e']+1:02d} - Ep.mkv"})
    else: fake.append({"Id": f"m{i}", "Path": base + RT[pre] + rel})
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
def jf(r):
    u = r.request.url
    if "/Items/" in u and "Recursive" not in u: body = {"Id": u.rsplit("/", 1)[-1], "MediaSources": [{"Id": "ms1", "MediaStreams": [{"Type": "Audio", "Index": 1}]}], "UserData": {"PlaybackPositionTicks": 0}}
    elif "Recursive" in u: body = {"Items": fake}
    else: body = {}
    r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps(body))
LIVE = "var XZ24 = true;" in open(ROOT + "/index.html", encoding="utf-8").read()
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
BOX = "(()=>{var v=document.querySelector('#jfvpark video');if(!v)return null;var r=v.getBoundingClientRect(),h=innerWidth*9/16,c={left:0,top:(innerHeight-h)/2,width:innerWidth,height:h};return {v:[r.left,r.top,r.width,r.height].map(Math.round),c:c&&[c.left,c.top,c.width,c.height].map(Math.round),css:v.style.cssText}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, app in (("?staging", True), ("?staging", False), ("", True)):
        on = app and (bool(q) or LIVE); nm = (q or "live") + (" app" if app else " Safari")
        ctx = b.new_context(viewport={"width": 390, "height": 844}, user_agent=UA); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
        pg.add_init_script("Object.defineProperty(navigator,'standalone',{get:function(){return %s}});" % ("true" if app else "false"))
        pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u}; HTMLMediaElement.prototype.canPlayType=function(t){return /mpegurl/.test(t)?'maybe':''}; Object.defineProperty(HTMLMediaElement.prototype,'src',{configurable:true,get:function(){return this.getAttribute('data-src')||''},set:function(u){this.setAttribute('data-src',u)}}); HTMLMediaElement.prototype.play=function(){window.__playSrc=this.getAttribute('data-src');return Promise.resolve()};Object.defineProperty(HTMLMediaElement.prototype,'webkitPresentationMode',{configurable:true,get:function(){return this.__m||'inline'}}); window.__setM=function(m){var v=document.querySelector('#plov video'); v.__m=m; v.dispatchEvent(new Event('webkitpresentationmodechanged'))}; HTMLMediaElement.prototype.webkitSetPresentationMode=function(m){if(window.__fsOK)window.__setM(m)}; HTMLMediaElement.prototype.webkitEnterFullscreen=function(){window.__efs=(window.__efs||0)+1; window.__setM('fullscreen')};" % json.dumps(json.dumps(S)))
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps({"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": ["i:movie|3- Sci-fi:Tech/Ex Machina (2015).mp4"], "Other": []}})))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500)
        go = pg.locator("#grid .nwcar .nowc .go36").first
        for k in (1, 2):
            go.click(); pg.wait_for_timeout(400)
            o = pg.evaluate("(()=>{var v=document.querySelector('#plov video'),m=document.querySelector('#plov .plmsg');return v&&{w:Math.round(v.getBoundingClientRect().width),h:Math.round(v.getBoundingClientRect().height),m:m?m.textContent:''}})()")
            rec(f"{nm}: X1 play {k} opens the player at full size", bool(o) and o["w"] == 390 and o["h"] == 844, o)
            rec(f"{nm}: X2 play {k} " + ("no Loading… on the pause button" if on else "Loading… as before"), bool(o) and (o["m"] == "") == on, o)
            pg.evaluate("window.__setM('fullscreen')"); pg.wait_for_timeout(200); pg.evaluate("window.__setM('inline')"); x = pg.evaluate(BOX); cv = pg.evaluate("(()=>{var c=document.getElementById('xzcov');if(!c)return null;var r=c.getBoundingClientRect(),e=document.elementFromPoint(200,300);return [r.width,r.height,getComputedStyle(c).backgroundColor,e===c]})()"); pg.wait_for_timeout(620); gone = pg.evaluate("!document.getElementById('xzcov')")
            rec(f"{nm}: X6 ✕ {k} " + ("black behind the picture until the player is closed, then the app" if on else "no black screen"), gone and (cv == [390, 844, "rgb(0, 0, 0)", True] if on else cv is None), [cv, gone])
            near = bool(x and x["c"]) and all(abs(i - j) <= 1 for i, j in zip(x["v"], x["c"]))
            rec(f"{nm}: X3 ✕ {k} " + ("the video stays where it is on the screen" if on else "unchanged"), near == on and bool(x) and (x["css"] != "") == on, x)
            pg.wait_for_timeout(1100); e = pg.evaluate("(()=>{var v=document.querySelector('#jfvpark video');return [v.style.cssText,!document.getElementById('plov')]})()"); rec(f"{nm}: X4 {k} afterwards nothing is left behind", e == ["", True], e)
        rec(f"{nm}: X5 no page errors", not errs, errs); ctx.close()
    b.close()
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
