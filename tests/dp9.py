# layer: e2e
# DP9 (staging 9 Dec, Javier's go 23:18): MP4/MOV files the device plays (H.264, HEVC on Apple; AAC/MP3 audio) play straight from the
# file, so the time bar matches the picture; other files keep Jellyfin's stream; a direct play that fails falls back to the stream at
# the same spot. Measured 9 Dec on GSP: the stream's pieces are 8.3 s but labelled 6 s, so the picture ran ahead. Live: unchanged.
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
def run(b, q, iph, ext="mp4", vcodec="h264", acodec="aac", fail_direct=False, pick="GSP"):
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
    pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text=pick).first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{var v=document.querySelector('#plov video');if(v.onloadedmetadata)v.onloadedmetadata();})()"); pg.wait_for_timeout(300)
    out = {"srcs": pg.evaluate("window.__srcs.slice()"), "seeks": pg.evaluate("window.__seeks.slice()")}
    if fail_direct:
        pg.evaluate("(()=>{var v=document.querySelector('#plov video');v.__t=7600;var ev=new Event('error');ev.__mine=1;v.dispatchEvent(ev);})()"); pg.wait_for_timeout(1500)
        pg.evaluate("(()=>{var v=document.querySelector('#plov video');if(v&&v.onloadedmetadata)v.onloadedmetadata();})()"); pg.wait_for_timeout(300)
        out["after"] = pg.evaluate("[window.__srcs.slice(), window.__seeks.slice(), !!document.getElementById('plov'), !!document.querySelector('#plov video') && !!window.Hls]")
    pg.wait_for_timeout(300); out["calls"] = st["calls"]; out["errs"] = errs; ctx.close(); return out
def direct(o): return any("/stream?static=true" in x for x in o["srcs"])
def hlsu(o): return any("master.m3u8" in x for x in o["srcs"])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    o = run(b, "?staging", True)
    rec("D1 [staging] iPhone: a GSP MP4 plays straight from the file", direct(o) and not hlsu(o), o["srcs"])
    rec("D2 [staging] iPhone: resumes 2 s before the saved spot (2:05:43)", 7543 in o["seeks"], o["seeks"])
    rec("D3 [staging] iPhone: Jellyfin is told it's a direct play", any(c[1] == "DirectPlay" for c in o["calls"]), o["calls"])
    o = run(b, "?staging", True, ext="mkv", pick="Conan")
    rec("D4 [staging] iPhone: an MKV keeps Jellyfin's stream", hlsu(o) and not direct(o), o["srcs"])
    o = run(b, "?staging", True, fail_direct=True)
    rec("D5 [staging] iPhone: if the file won't play, it switches to the stream", hlsu({"srcs": o["after"][0]}), o["after"])
    rec("D6 [staging] iPhone: ...at the spot it had reached (7600 s)", any(abs(x - 7598) < 1 for x in o["after"][1]), o["after"])
    o = run(b, "?staging", False)
    rec("D7 [staging] Mac: an H.264/AAC MP4 plays straight from the file", direct(o), o["srcs"])
    rec("D8 [staging] Mac: resumes at 2:05:43", 7543 in o["seeks"], o["seeks"])
    o = run(b, "?staging", False, vcodec="hevc")
    rec("D9 [staging] Mac (Chrome): an HEVC MP4 it can't play keeps the stream", not direct(o), o["srcs"])
    o = run(b, "?staging", False, acodec="ac3")
    rec("D10 [staging] Mac: an MP4 with AC3 sound keeps the stream", not direct(o), o["srcs"])
    o = run(b, "?staging", False, fail_direct=True)
    rec("D11 [staging] Mac: a direct play that fails falls back to the stream instead of Infuse", o["after"][2] and not direct({"srcs": o["after"][0][-1:]}), o["after"])
    o = run(b, "", True)
    rec("D12 [live] live since 10 Dec: iPhone plays the MP4 straight from the file", direct(o), o["srcs"])
    o = run(b, "", False)
    rec("D13 [live] live since 10 Dec: Mac plays the MP4 straight from the file", direct(o), o["srcs"])
    rec("D14 no page errors", not o["errs"], o["errs"])
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
