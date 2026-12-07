# layer: e2e
# V4.5 (7 Dec, Javier's go): Undo after an episode ends removes the play from HER Trakt, never mine. Both Trakt keys sit on
# the same device (mine "tJ", hers "tC"); on her profile every Trakt call, the play and its Undo, must use hers only.
import http.server, socketserver, threading, json, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
base = "/home/x/files/Javi/z- Other/2- TV Series/Friends/"
FAKE = [{"Id": "e11", "Path": base + "Friends (1994) - 01x01 - Pilot.mp4"}, {"Id": "e12", "Path": base + "Friends (1994) - 01x02 - Sonogram.mp4"}]
HLS = "window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e'};Hls.prototype.loadSource=function(u){};Hls.prototype.attachMedia=function(){};Hls.prototype.on=function(){};Hls.prototype.destroy=function(){};"
LISTS = {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Friends"], "Movies": [], "Other": []}}
def jf(r):
    u = r.request.url
    if "Recursive" in u: body = {"Items": FAKE}
    elif "/Items/" in u: body = {"Id": u.rsplit("/", 1)[-1], "MediaSources": [{"Id": "ms1", "MediaStreams": [{"Type": "Audio", "Index": 1}]}], "UserData": {"PlaybackPositionTicks": 0}}
    else: body = {}
    r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps(body))
def run(b, who, q):
    calls = []; posts = []
    def tr(r):
        u = r.request.url; auth = (r.request.headers.get("authorization") or ""); calls.append((r.request.method, u.split("api.trakt.tv")[-1], auth))
        if r.request.method == "POST":
            posts.append((u.split("api.trakt.tv")[-1], auth, json.loads(r.request.post_data or "{}"))); r.fulfill(status=201, content_type="application/json", body="{}")
        elif "/sync/history/episodes" in u and any(x[0] == "/sync/history" for x in posts):
            sh = [x for x in posts if x[0] == "/sync/history"][-1][2]["shows"][0]; se = sh["seasons"][0]
            r.fulfill(status=200, content_type="application/json", body=json.dumps([{"id": 99, "watched_at": se["episodes"][0]["watched_at"], "show": {"ids": {"tmdb": sh["ids"]["tmdb"]}}, "episode": {"season": se["number"], "number": se["episodes"][0]["number"]}}]))
        else: r.fulfill(status=200, content_type="application/json", body="[]" if "/sync/" in u and "last_activities" not in u else "{}")
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", tr); pg.route("https://jf.test/**", jf); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body=HLS))
    pre = "" if who == "javier" else who + ":"; uid = "U-J" if who == "javier" else "U-C"
    S = {"srv": "https://jf.test", "token": "tok-" + uid, "uid": uid, "name": who}
    init = ("window.__go=function(u){window.__went=u};localStorage.setItem('ff-profile','%s');" % who
            + "localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'tJ',refresh_token:'rJ',created_at:Math.floor(Date.now()/1000),expires_in:7776000}));"            # my key, always on this device
            + "localStorage.setItem('chrissi:trakt-test-token', JSON.stringify({access_token:'tC',refresh_token:'rC',created_at:Math.floor(Date.now()/1000),expires_in:7776000}));"    # hers
            + "localStorage.setItem('%sproto2', %s);" % (pre, json.dumps(json.dumps(LISTS)))
            + "localStorage.setItem('%sjf_s', %s);localStorage.setItem('%sjf_dev','\"ml-test\"');" % (pre, json.dumps(json.dumps(S)), pre))
    pg.add_init_script(init); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500)
    (pg.locator(".p2r:not(.p2empty)").filter(has_text="Friends").first if pg.locator(".p2r:not(.p2empty)").filter(has_text="Friends").count() else pg.locator(".nowc").get_by_text("Play").first).click(); pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(1500)
    played = [x for x in posts if x[0] == "/sync/history"]
    u = pg.locator("#endpop button", has_text="Undo"); had = u.count() > 0
    if had: u.first.click(); pg.wait_for_timeout(3500)
    removed = [x for x in posts if x[0] == "/sync/history/remove"]
    pg.close(); return played, removed, calls, errs, had
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging&play", "staging"), ("?play", "live")):
        for who, key, other in (("chrissi", "Bearer tC", "Bearer tJ"), ("javier", "Bearer tJ", "Bearer tC")):
            played, removed, calls, errs, had = run(b, who, q)
            rec(f"U1 [{lab}] {who}: the finished episode goes to {'her' if who == 'chrissi' else 'my'} Trakt", played and all(x[1] == key for x in played), [x[:2] for x in played])
            rec(f"U2 [{lab}] {who}: Undo removes it from {'her' if who == 'chrissi' else 'my'} Trakt", had and removed and all(x[1] == key for x in removed), [had, [x[:2] for x in removed]])
            rec(f"U3 [{lab}] {who}: not one Trakt call with {'my' if who == 'chrissi' else 'her'} key", not any(c[2] == other for c in calls), [c for c in calls if c[2] == other][:3])
            rec(f"U4 [{lab}] {who}: no page errors", not errs, errs)
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
