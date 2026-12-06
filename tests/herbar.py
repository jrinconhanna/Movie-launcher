# layer: e2e
# V4.5 (7 Dec, Javier's go): the red bar and minutes left come from each person's own Jellyfin user. The same Friends
# episode is 30% watched on her Jellyfin user and 70% on mine: her bar shows 30%, mine 70%, never the other's.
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
EP = "/home/x/files/Javi/z- Other/2- TV Series/Friends/Friends (1994) - 01x01 - Pilot.mp4"
PCT = {"U-J": 70, "U-C": 30}
LISTS = {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Friends"], "Movies": [], "Other": []}}
def init(who):
    pre = "" if who == "javier" else who + ":"; uid = "U-J" if who == "javier" else "U-C"
    S = {"srv": "https://jf.test", "token": "tok-" + uid, "uid": uid, "name": who}
    return ("localStorage.setItem('ff-profile','%s');localStorage.setItem('%sproto2', %s);localStorage.setItem('%sjf_s', %s);localStorage.setItem('%sjf_dev', '\"ml-test\"');"
            % (who, pre, json.dumps(json.dumps(LISTS)), pre, json.dumps(json.dumps(S)), pre))
BAR = "(()=>{var c=[...document.querySelectorAll('.nowc,.p2r')].find(x=>/Friends/.test(x.textContent));var b=c&&c.querySelector('.jfbar b');return b?Math.round(parseFloat(b.style.width)):null})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("chrissi", "javier"):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); asked = []
            def jf(r):
                uid = r.request.url.split("/Users/")[1].split("/")[0] if "/Users/" in r.request.url else ""; asked.append(uid)
                items = [{"Id": "ep11", "Path": EP, "RunTimeTicks": 22 * 60 * 10**7, "UserData": {"PlayedPercentage": PCT.get(uid, 0), "Played": False}}]
                r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": items}))
            pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
            pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4000)
            w = pg.evaluate(BAR); want = 30 if who == "chrissi" else 70
            rec(f"B [{lab}] {who}: Friends red bar shows {want}% (from {'her' if who == 'chrissi' else 'my'} own Jellyfin user)", w == want, [w, asked])
            rec(f"B [{lab}] {who}: only {'her' if who == 'chrissi' else 'my'} Jellyfin user was asked", asked and all(u == ("U-C" if who == "chrissi" else "U-J") for u in asked if u), asked)
            rec(f"B [{lab}] {who}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
