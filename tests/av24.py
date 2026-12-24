# layer: e2e
# AV24 (staging 24 Dec 13:35): in the Home Screen app on the iPhone the app stays upright when the phone is sideways; only iOS's player turns.
# Checked by turning the picture back and comparing it with the upright one. Safari unchanged. The real turn is only proven on his iPhone.
import io
from PIL import Image, ImageChops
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
LIVE = "var AV24 = true;" in open(ROOT + "/index.html", encoding="utf-8").read()
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
LAY = """()=>{var r=s=>{var e=[...document.querySelectorAll(s)].find(x=>x.offsetWidth);return e?[e.offsetWidth,e.offsetHeight]:null};return {card:r('#grid .nwcar .nowc'),im:r('#grid .nowc .im'),row:r('.p2list .p2r'),b:[document.body.clientWidth],cls:document.documentElement.classList.contains('av24'),vp:document.querySelector('meta[name=viewport]').content,y:Math.round(document.documentElement.classList.contains('av24')?document.body.scrollTop:scrollY)}}"""
INS = {0: {"top": 50, "bottom": 34, "left": 0, "right": 0}, 90: {"top": 0, "bottom": 21, "left": 50, "right": 50}}  # the iPhone's own margins (his recording 13:45)
def insets(cd, o):
    i = INS[0 if o == 0 else 90]; cd.send("Emulation.setSafeAreaInsetsOverride", {"insets": dict(i, topMax=i["top"], bottomMax=i["bottom"], leftMax=i["left"], rightMax=i["right"])})
def turn(pg, cd, o):
    w, h = (375, 812) if o == 0 else (812, 375); pg.evaluate("o=>{window.__or=o}", o)
    insets(cd, o); cd.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": True, "screenWidth": 375, "screenHeight": 812}); pg.evaluate("window.dispatchEvent(new Event('orientationchange'))"); pg.wait_for_timeout(900)
def shot(cd): import base64; return Image.open(io.BytesIO(base64.b64decode(cd.send("Page.captureScreenshot", {"format": "png"})["data"]))).convert("RGB")
def diff(a, b): d = ImageChops.difference(a.resize(b.size), b).convert("L"); return sum(i * n for i, n in enumerate(d.histogram())) / (b.size[0] * b.size[1])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, app in (("?staging", True), ("?staging", False), ("", True)):
        on = app and (bool(q) or LIVE); nm = (q or "live") + (" app" if app else " Safari")
        ctx = b.new_context(viewport={"width": 375, "height": 812}, screen={"width": 375, "height": 812}, is_mobile=True, has_touch=True, user_agent=UA); pg = ctx.new_page(); cd = ctx.new_cdp_session(pg); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
        pg.add_init_script("window.__or=0;Object.defineProperty(window,'orientation',{configurable:true,get:function(){return window.__or}});Object.defineProperty(navigator,'standalone',{get:function(){return %s}});" % ("true" if app else "false"))
        pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u}; HTMLMediaElement.prototype.canPlayType=function(t){return /mpegurl/.test(t)?'maybe':''}; Object.defineProperty(HTMLMediaElement.prototype,'src',{configurable:true,get:function(){return this.getAttribute('data-src')||''},set:function(u){this.setAttribute('data-src',u)}}); HTMLMediaElement.prototype.play=function(){window.__playSrc=this.getAttribute('data-src');return Promise.resolve()};Object.defineProperty(HTMLMediaElement.prototype,'webkitPresentationMode',{configurable:true,get:function(){return this.__m||'inline'}}); window.__setM=function(m){var v=document.querySelector('#plov video'); v.__m=m; v.dispatchEvent(new Event('webkitpresentationmodechanged'))}; HTMLMediaElement.prototype.webkitSetPresentationMode=function(m){if(window.__fsOK)window.__setM(m)}; HTMLMediaElement.prototype.webkitEnterFullscreen=function(){window.__efs=(window.__efs||0)+1; window.__setM('fullscreen')};" % json.dumps(json.dumps(S)))
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);" % json.dumps(json.dumps({"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": ["i:movie|3- Sci-fi:Tech/Ex Machina (2015).mp4"], "Other": []}})))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500); turn(pg, cd, 0); pg.evaluate("(()=>{var g=document.querySelector('#grid');var d=document.createElement('div');d.id='tall';d.style.cssText='height:900px';g.appendChild(d)})()"); pg.evaluate("scrollTo(0,140)"); pg.wait_for_timeout(300)
        a = pg.evaluate(LAY); A = shot(cd)
        for o in (90, -90):
            turn(pg, cd, o); s = pg.evaluate(LAY); T = shot(cd); T2 = T.rotate(-90 if o == 90 else 90, expand=True)
            if on: T2.save("/tmp/av_%d.png" % o); A.save("/tmp/av_0.png"); T.save("/tmp/av_raw_%d.png" % o)
            if on:
                rec(f"{nm}: A1 sideways {o}: same sizes as upright, same place in the list", s["cls"] and all(s[k] == a[k] for k in ("card", "im", "row")) and abs(s["y"] - a["y"]) <= 1, [a, s])
                rec(f"{nm}: A2 sideways {o}: turned back, the picture is the upright app", diff(T2, A) < 2.5, diff(T2, A))
            else: rec(f"{nm}: A1 sideways {o}: unchanged", not s["cls"] and s["vp"] == a["vp"], s)
            turn(pg, cd, 0); u = pg.evaluate(LAY); rec(f"{nm}: A3 upright again: everything as before", u["cls"] is False and u["vp"] == a["vp"] and all(u[k] == a[k] for k in ("card", "im", "row")) and (not on or abs(u["y"] - a["y"]) <= 1) and pg.evaluate("document.documentElement.style.transform+document.documentElement.style.width") == "", [a, u])
        if on:
            turn(pg, cd, 90); insets(cd, 0); cd.send("Emulation.setDeviceMetricsOverride", {"width": 375, "height": 812, "deviceScaleFactor": 1, "mobile": True, "screenWidth": 375, "screenHeight": 812}); pg.wait_for_timeout(500)
            M = shot(cd); M.save("/tmp/av_mid.png"); print("  mid", pg.evaluate("[innerWidth,innerHeight,visualViewport.scale]")); mid = pg.evaluate("document.documentElement.classList.contains('av24')"); W = lambda im: im.resize((375, 812)).crop((0, 330, 375, 812)); rec(f"{nm}: A8 the moment of turning back, window.orientation still says sideways: already put back, upright and full size", not mid and diff(W(M), W(A)) < 9, [mid, diff(W(M), W(A))]); turn(pg, cd, 0)
            pg.evaluate("window.__or=0"); insets(cd, 90); pg.evaluate("window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(200); turn(pg, cd, 90); T3 = shot(cd).rotate(-90, expand=True)
            rec(f"{nm}: A9 the iPhone gives the sideways margin too early: the bars stay at their upright height", diff(T3.resize((375, 812)).crop((0, 600, 375, 812)), A.resize((375, 812)).crop((0, 600, 375, 812))) < 2.5, diff(T3, A))
            pg.evaluate("document.body.scrollTop=200"); pg.wait_for_timeout(200)
            bar = pg.evaluate("(()=>{var t=[...document.querySelectorAll('*')].find(x=>getComputedStyle(x).position==='fixed'&&x.offsetWidth>300&&x.offsetHeight>40&&/Watching/.test(x.textContent)&&/Discover/.test(x.textContent));if(!t)return null;var r=t.getBoundingClientRect(),v=visualViewport;return {left:Math.round(r.left),right:Math.round(r.right),iw:innerWidth,top:Math.round(r.top),h:Math.round(r.height),ih:innerHeight,s:document.body.scrollTop}})()")
            rec(f"{nm}: A4 sideways the list scrolls and the tab bar stays at the phone's bottom edge", bool(bar) and bar["s"] > 100 and abs(bar["right"] - bar["iw"]) <= 2, bar)
            pg.locator("#grid .nwcar .nowc .go36").first.evaluate("e=>e.click()"); pg.wait_for_timeout(400); pg.evaluate("window.__setM('fullscreen')"); pg.wait_for_timeout(200); pg.evaluate("window.__setM('inline')")
            x = pg.evaluate("(()=>{var r=document.querySelector('#jfvpark video').getBoundingClientRect(),k=812/700;return [r.left*k,r.top*k,r.width*k,r.height*k].map(Math.round)})()"); w = round(375 * 16 / 9)
            rec(f"{nm}: A5 ✕ sideways: the picture keeps its place on the screen", all(abs(i - j) <= 2 for i, j in zip(x, [(812 - w) / 2, 0, w, 375])), x)
            pg.wait_for_timeout(1200); s = pg.evaluate(LAY); rec(f"{nm}: A6 then the upright app is there, still sideways", s["cls"] and s["card"][0] == a["card"][0] and not pg.evaluate("!!document.getElementById('xzcov')||!!document.getElementById('plov')"), s)
        rec(f"{nm}: A7 no page errors", not errs, errs); ctx.close()
    b.close()
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
