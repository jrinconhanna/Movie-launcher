# V3.5 piece 2 (2 Dec, staging): the end-of-video popup. Based on play.py
# layer: e2e
# (setup copied from play.py): ?staging&play opens the launcher's own player for linked titles; Infuse otherwise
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
import time
T0 = time.time(); posts = []
def tr(r):
    u = r.request.url
    if r.request.method == "POST": posts.append((u.split("api.trakt.tv")[-1], json.loads(r.request.post_data or "{}"))); r.fulfill(status=201, content_type="application/json", body="{}")
    elif "/sync/history/episodes" in u and any(x[0] == "/sync/history" for x in posts):
        sh = [x for x in posts if x[0] == "/sync/history"][-1][1]["shows"][0]; se = sh["seasons"][0]
        r.fulfill(status=200, content_type="application/json", body=json.dumps([{"id": 99, "watched_at": se["episodes"][0]["watched_at"], "show": {"ids": {"tmdb": sh["ids"]["tmdb"]}}, "episode": {"season": se["number"], "number": se["episodes"][0]["number"]}}]))
    else: r.fulfill(status=200, content_type="application/json", body="[]" if "/sync/" in u and "last_activities" not in u else "{}")
HLS = "window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e'};Hls.prototype.loadSource=function(u){};Hls.prototype.attachMedia=function(){};Hls.prototype.on=function(){};Hls.prototype.destroy=function(){};"
def jfl(r):  # only the current episode of each series on Jellyfin: it is the last one
    if "Recursive" in r.request.url: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": [x for x in fake if not x["Id"].startswith("f")]}))
    else: jf(r)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(last=False):
        pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", tr); pg.route("https://jf.test/**", jfl if last else jf); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body=HLS))
        pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'})); window.__go=function(u){window.__went=u};" % json.dumps(json.dumps(S)))
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500); posts.clear()
        pg.locator(".p2r:not(.p2empty)").filter(has_text="SERIES").first.click(); pg.wait_for_timeout(1200)
        pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(1000)
        return pg, errs
    pg, errs = start()
    t = pg.evaluate("(document.getElementById('endpop')||{}).innerText||''")
    rec("E1 a regular episode ends: the centre popup shows 'watched', episode stars only, Next up and Undo", "watched" in t and "This episode" in t and "Season" not in t and "Next up: S" in t and "Undo" in t, t)
    rec("E2 no 5-second message underneath", pg.evaluate("document.getElementById('toast').hidden"))
    pg.evaluate("window.__mut=0; new MutationObserver(function(m){m.forEach(function(x){if(!x.target.closest||!x.target.closest('#endpop'))window.__mut++;})}).observe(document.body,{childList:true,subtree:true})")
    pg.locator("#endpop .epst button").nth(7).click(); pg.wait_for_timeout(600)
    rec("E13 tapping a star doesn't redraw the page behind (no flicker)", pg.evaluate("window.__mut") == 0, pg.evaluate("window.__mut"))
    rp = [x for x in posts if x[0] == "/sync/ratings"]
    rec("E3 tapping the 8th star sends 8/10 for that episode to Trakt, and the popup stays open", rp and rp[-1][1]["shows"][0]["seasons"][0]["episodes"][0]["rating"] == 8 and pg.evaluate("!!document.getElementById('endpop')") and "8/10" in pg.inner_text("#endpop"), rp)
    pg.locator("#endpop .epst button").nth(5).click(); pg.wait_for_timeout(400)
    rec("E4 changing my mind (6) updates it, still open", "6/10" in pg.inner_text("#endpop") and pg.evaluate("!!document.getElementById('endpop')"))
    pg.wait_for_timeout(5500)
    rec("E5 it never closes by itself (still there after 5 s)", pg.evaluate("!!document.getElementById('endpop')"))
    pg.locator("#endpop .epx").click(); pg.wait_for_timeout(300)
    rec("E6 ✕ closes it", not pg.evaluate("!!document.getElementById('endpop')"))
    rec("E7 no page errors", not errs, errs); pg.close()
    pg, errs = start()
    pg.locator("#endpop .epst button").nth(8).click(); pg.wait_for_timeout(500); n0 = len(posts)
    pg.locator("#endpop .epft button").click(); pg.wait_for_timeout(3500)
    after = posts[n0:]
    rec("E8 Undo undoes everything: the rating is removed from Trakt and the play is removed", any(x[0] == "/sync/ratings/remove" for x in after) and any(x[0] == "/sync/history/remove" for x in after) and not pg.evaluate("!!document.getElementById('endpop')"), after)
    rec("E9 no page errors (Undo)", not errs, errs); pg.close()
    pg, errs = start(last=True)
    t = pg.evaluate("(document.getElementById('endpop')||{}).innerText||''")
    rec("E10 the last episode of a season ends: episode + season stars", "This episode" in t and "Season " in t, t)
    pg.locator("#endpop .epst").nth(1).locator("button").nth(6).click(); pg.wait_for_timeout(500)
    rp = [x for x in posts if x[0] == "/sync/ratings"]
    rec("E11 season stars send a season rating (7) to Trakt", rp and "rating" in rp[-1][1]["shows"][0]["seasons"][0] and rp[-1][1]["shows"][0]["seasons"][0]["rating"] == 7 and "episodes" not in rp[-1][1]["shows"][0]["seasons"][0], rp)
    rec("E12 no page errors (last of season)", not errs, errs); pg.close()
print(f"{sum(R)}/{len(R)} passed in {time.time() - T0:.0f} s")
