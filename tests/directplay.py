# layer: e2e
# V3-Fix2 (staging 5 Dec): on the iPhone an .mp4 movie plays as the original file (like Infuse), not the HLS stream: iOS drew a white line
# at the top of the picture with the stream. ?staging&plmode=hls keeps the stream; series keep the stream; live keeps the stream until the go.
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
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
AP = [x["key"] for x in lib if x.get("title") == "Apollo 13"][0]
LISTS = "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:[],Playlists:[],'Docu-series':[],Series:['i:tv|Friends'],Movies:['i:%s'],Other:[]}}));" % AP
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(q, row):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, user_agent=UA); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
        pg.add_init_script(LISTS + "localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u}; HTMLMediaElement.prototype.canPlayType=function(t){return /mpegurl/.test(t)?'maybe':''}; Object.defineProperty(HTMLMediaElement.prototype,'src',{configurable:true,get:function(){return this.getAttribute('data-src')||''},set:function(u){this.setAttribute('data-src',u)}}); HTMLMediaElement.prototype.play=function(){window.__playSrc=this.getAttribute('data-src');return Promise.resolve()};Object.defineProperty(HTMLMediaElement.prototype,'webkitPresentationMode',{configurable:true,get:function(){return this.__m||'inline'}}); window.__setM=function(m){var v=document.querySelector('#plov video'); v.__m=m; v.dispatchEvent(new Event('webkitpresentationmodechanged'))}; HTMLMediaElement.prototype.webkitSetPresentationMode=function(m){if(window.__fsOK)window.__setM(m)}; HTMLMediaElement.prototype.webkitEnterFullscreen=function(){window.__efs=(window.__efs||0)+1; window.__setM('fullscreen')};" % json.dumps(json.dumps(S)))
        pg.goto(f"http://127.0.0.1:{P}/index.html" + q); pg.wait_for_timeout(4000)
        pg.locator(".nowc, .p2r:not(.p2empty)").filter(has_text=row).first.click(); pg.wait_for_timeout(400)
        s = pg.evaluate("window.__playSrc || ''"); ctx.close(); return s, errs
    s, e = go("?staging", "Apollo 13")
    rec("D1 [iPhone] an .mp4 movie plays as the original file (stream.mp4?static=true, with the key)", "/stream.mp4?static=true" in s and "api_key=tok" in s and "m3u8" not in s, s[:140])
    rec("D2 no page errors", not e, e)
    s, e = go("?staging&plmode=hls", "Apollo 13")
    rec("D3 [iPhone] ?staging&plmode=hls keeps the old stream (to compare)", "master.m3u8" in s, s[:120])
    s, e = go("?staging", "Friends")
    rec("D4 [iPhone] a series episode keeps the stream", "master.m3u8" in s, s[:120])
    s, e = go("", "Apollo 13")
    rec("D5 [iPhone] live keeps the stream until the go", "master.m3u8" in s, s[:120])
    b.close()
print("%d of %d passed" % (sum(R), len(R)))
