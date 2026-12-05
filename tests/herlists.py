# layer: integration
# V4.2 piece 4 (5 Dec): Chrissi's Watching and Next sync through a snapshot list in HER Trakt (the list belongs to whoever's token is signed in).
# Fake Trakt: on her profile every call carries her token, never mine; a change she makes is saved to a list on /users/me with her token.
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
NOW = int(time.time())
TOK = lambda a: json.dumps({"access_token": a, "refresh_token": "r" + a, "created_at": NOW, "expires_in": 7776000})
def init(who):
    pre = "" if who == "javier" else who + ":"
    return ("localStorage.setItem('ff-profile','%s');localStorage.setItem('trakt-token', %s);localStorage.setItem('chrissi:trakt-token', %s);"
            "localStorage.setItem('%sproto2', JSON.stringify({lists:{Tech:[],Playlists:[],'Docu-series':[],Series:['i:tv|Friends'],Movies:[],Other:[]}}));") % (
            who, json.dumps(TOK("HIS")), json.dumps(TOK("HER")), pre)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(who):
        calls = []; pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        def h(r):
            q = r.request; calls.append((q.method, q.url.split("api.trakt.tv")[1], q.headers.get("authorization", "")))
            body = "[]" if q.method == "GET" else json.dumps({"ids": {"trakt": 77, "slug": "ff"}, "name": "x"})
            r.fulfill(status=200 if q.method == "GET" else 201, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=body)
        pg.route("**/api.trakt.tv/**", h); pg.add_init_script(init(who))
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(4000)
        return pg, errs, calls
    pg, errs, calls = go("chrissi")
    auths = {c[2] for c in calls}
    rec("L1 her profile talks to Trakt", len(calls) > 0, calls[:3])
    rec("L2 every Trakt call on her profile uses her token, never mine", auths == {"Bearer HER"}, auths)
    saves = [c for c in calls if c[0] in ("POST", "PUT") and c[1].startswith("/users/me/lists")]
    rec("L3 her lists are saved to a list on her own Trakt (/users/me/lists, her token)", bool(saves) and all(c[2] == "Bearer HER" for c in saves), [c[:2] for c in calls][:12])
    rec("L4 no page errors (Chrissi)", not errs, errs); pg.close()
    pg, errs, calls = go("javier")
    auths = {c[2] for c in calls}
    rec("L5 my profile still uses my token only", auths == {"Bearer HIS"}, auths)
    rec("L6 no page errors (me)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
