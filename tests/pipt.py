# layer: e2e
# PIPT (staging 15 Dec, Javier's go, V4-Better1.1 spike): ?staging&pip plays inside the page on iPhone with our own PiP button and a
# line saying what iOS allows; the button asks iOS (webkit) or the browser for PiP. Plain ?staging and live: unchanged.
import http.server, socketserver, threading, os, time, json
from playwright.sync_api import sync_playwright
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
L = json.load(open(ROOT + "/library.json", encoding="utf-8")); base = "/home/javierrincon/files/Javi/"
fake = []; seen = set(); GSP = None
for i, v in enumerate(L["learn"]):
    if v.get("old") or v["key"] in seen: continue
    seen.add(v["key"]); rel = v["key"].split("|", 1)[1]
    fake.append({"Id": "t" + str(i), "Path": base + rel, "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 162 * 60 * 10**7})
MKV = "4- Action:Adventure/Conan The Barbarian (1982).mkv"
fake.append({"Id": "tmkv", "Path": base + "z- Other/1- Movies/" + MKV, "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 120 * 60 * 10**7})
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
LISTS = "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':[],Series:[],Movies:['i:movie|4- Action:Adventure/Conan The Barbarian (1982).mkv'],Other:[]}}));"
UA_IPH = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
def run(b, q, iph, ext="mp4", vcodec="h264", acodec="aac", fail_direct=False, pick="GSP", iosno=False):
    st = {"pos": int(7545 * 1e7), "calls": [], "srcs": []}
    items = fake
    H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
    def jf(r):
        u = r.request.url
        if "/Sessions/Playing" in u:
            bd = json.loads(r.request.post_data or "{}"); st["calls"].append((u.rsplit("/", 1)[-1], bd.get("PlayMethod"), bd.get("PositionTicks", 0) / 1e7))
            return r.fulfill(status=204, headers=H)
        if "/Items/t" in u:
            ms = {"Id": "ms", "Container": "mov,mp4,m4a,3gp,3g2,mj2" if ext != "mkv" else "mkv", "MediaStreams": [{"Type": "Video", "Codec": vcodec}, {"Type": "Audio", "Codec": acodec, "Index": 1}]}
            return r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({"Id": "x", "MediaSources": [ms], "UserData": {"PlaybackPositionTicks": st["pos"]}}))
        if "/Items" in u: return r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({"Items": items}))
        return  # streams: leave pending
    ctx = b.new_context(viewport={"width": 390, "height": 844}, **({"user_agent": UA_IPH} if iph else {}))
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf); pg.route("**/*hls*", lambda r: None)
    pg.add_init_script("window.__go=function(){};localStorage.setItem('ff-profile','javier');localStorage.setItem('jf_s',%s);localStorage.setItem('jf_dev','\"ml-test\"');" % json.dumps(json.dumps(S)) + LISTS +
        ("HTMLMediaElement.prototype.canPlayType=function(t){return /mpegurl|avc1|hvc1/.test(t)?'maybe':''};" if iph else "") +
        "HTMLMediaElement.prototype.play=function(){return Promise.resolve()};window.__srcs=[];var _s=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'src');Object.defineProperty(HTMLMediaElement.prototype,'src',{configurable:true,get:function(){return this.__src||''},set:function(x){this.__src=x;window.__srcs.push(x)}});" +
        "document.addEventListener('error',function(e){var t=e.target;if(t&&t.__src&&/m3u8/.test(t.__src)&&!e.__mine)e.stopImmediatePropagation()},true);window.__seeks=[];Object.defineProperty(HTMLMediaElement.prototype,'currentTime',{configurable:true,get:function(){return this.__t||0},set:function(x){this.__t=x;window.__seeks.push(x)}});")
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}&play" if q else f"http://127.0.0.1:{P}/index.html?play"); pg.wait_for_timeout(4500)
    pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text=pick).first.click(); pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{var v=document.querySelector('#plov video');if(v.onloadedmetadata)v.onloadedmetadata();})()"); pg.wait_for_timeout(300)
    out = {"srcs": pg.evaluate("window.__srcs.slice()"), "seeks": pg.evaluate("window.__seeks.slice()")}
    if fail_direct:
        pg.evaluate("(()=>{var v=document.querySelector('#plov video');v.__t=7600;var ev=new Event('error');ev.__mine=1;v.dispatchEvent(ev);})()"); pg.wait_for_timeout(1500)
        pg.evaluate("(()=>{var v=document.querySelector('#plov video');if(v&&v.onloadedmetadata)v.onloadedmetadata();})()"); pg.wait_for_timeout(300)
        out["after"] = pg.evaluate("[window.__srcs.slice(), window.__seeks.slice(), !!document.getElementById('plov'), !!document.querySelector('#plov video') && !!window.Hls]")
    out["pip"] = pg.evaluate("(()=>{var v=document.querySelector('#plov video'),b=document.querySelector('#plov .plpip'),m=document.querySelector('#plov .plpipm');return {btn:!!b,inl:!!(v&&v.hasAttribute('playsinline')),msg:m?m.textContent:''}})()")
    if out["pip"]["btn"]:
        pg.evaluate("(()=>{var v=document.querySelector('#plov video');window.__pipc=[];v.webkitSupportsPresentationMode=function(){return %s};v.webkitSetPresentationMode=function(x){window.__pipc.push('webkit:'+x)};v.requestPictureInPicture=function(){window.__pipc.push('web');return Promise.resolve()};document.querySelector('#plov .plpip').click();})()" % ('false' if iosno else 'true') if iph else "(()=>{var v=document.querySelector('#plov video');window.__pipc=[];v.requestPictureInPicture=function(){window.__pipc.push('web');return Promise.resolve()};document.querySelector('#plov .plpip').click();})()")
        pg.wait_for_timeout(1000); out["pipc"] = pg.evaluate("window.__pipc"); out["msg2"] = pg.evaluate("document.querySelector('#plov .plpipm').textContent"); out["open"] = pg.evaluate("!!document.getElementById('plov')")
    pg.wait_for_timeout(300); out["calls"] = st["calls"]; out["errs"] = errs; ctx.close(); return out
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    o = run(b, "?staging&pip", True)
    rec("PP1 [staging&pip, iPhone] PiP button shows, video plays inside the page", o["pip"]["btn"] and o["pip"]["inl"], o["pip"])
    rec("PP2 [staging&pip, iPhone] the line says Safari / browser or Home Screen app, and iOS PiP", ("Safari / browser" in o["pip"]["msg"] or "Home Screen app" in o["pip"]["msg"]) and "iOS PiP" in o["pip"]["msg"], o["pip"]["msg"])
    rec("PP3 [staging&pip, iPhone] tap asks iOS for picture-in-picture and reports it", o.get("pipc") == ["webkit:picture-in-picture"] and "asked iOS" in o.get("msg2", ""), (o.get("pipc"), o.get("msg2")))
    rec("PP4 [staging&pip, iPhone] the player stays open after the tap", o.get("open"), o)
    o2 = run(b, "?staging&pip", True, iosno=True)
    rec("PP10 [staging&pip, iPhone Home Screen: iOS PiP no] tap uses web PiP and reports it", o2.get("pipc") == ["web"] and "PiP on" in o2.get("msg2", ""), (o2.get("pipc"), o2.get("msg2")))
    rec("PP5 [staging&pip, iPhone] no page errors", not o["errs"], o["errs"])
    o = run(b, "?staging&pip", False)
    rec("PP6 [staging&pip, desktop] button asks the browser (web PiP) and reports it", o["pip"]["btn"] and o.get("pipc") == ["web"] and "PiP on" in o.get("msg2", ""), (o["pip"], o.get("pipc"), o.get("msg2")))
    o = run(b, "?staging", True)
    rec("PP7 [staging, iPhone] without &pip: no button, iOS's own full-screen player (no playsinline)", not o["pip"]["btn"] and not o["pip"]["inl"], o["pip"])
    o = run(b, "", True)
    rec("PP8 [live, iPhone] unchanged: no button, no playsinline", not o["pip"]["btn"] and not o["pip"]["inl"], o["pip"])
    rec("PP9 no page errors", not o["errs"], o["errs"])
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
