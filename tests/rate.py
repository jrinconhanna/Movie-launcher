# V3.5 piece 1 (2 Dec, staging): my ratings 1–10 saved to Trakt (movie, series, season, episode); 0 clears; a failed save keeps the rating here
# layer: e2e
import http.server, socketserver, threading, json, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
T0 = time.time()
posts = []; FAIL = {"on": False}
SR = [{"rating": 9, "show": {"ids": {"tmdb": 60625}}}]
SSR = [{"rating": 8, "show": {"ids": {"tmdb": 60625}}, "season": {"number": 5}}]
def tr(r):
    u = r.request.url
    if r.request.method == "POST":
        posts.append((u.split("api.trakt.tv")[-1], json.loads(r.request.post_data or "{}")))
        r.fulfill(status=500 if FAIL["on"] else 201, content_type="application/json", body="{}")
    elif "last_activities" in u: r.fulfill(status=200, content_type="application/json", body=json.dumps({"shows": {"rated_at": "x"}, "seasons": {"rated_at": "y"}}))
    elif "/sync/ratings/shows" in u: r.fulfill(status=200, content_type="application/json", body=json.dumps(SR))
    elif "/sync/ratings/seasons" in u: r.fulfill(status=200, content_type="application/json", body=json.dumps(SSR))
    else: r.fulfill(status=200, content_type="application/json", body="[]" if "/sync/" in u else "{}")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def page(q, token=True):
        pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", tr)
        if token: pg.add_init_script("localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'}));")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    pg, errs = page("?staging")
    rec("R1 staging: show and season ratings are read from Trakt (Rick and Morty 9, season 5: 8)", pg.evaluate("[rtGet({type:'show',tmdb:60625}), rtGet({type:'season',tmdb:60625,s:5})]") == [9, 8], pg.evaluate("[rtGet({type:'show',tmdb:60625}), rtGet({type:'season',tmdb:60625,s:5})]"))
    posts.clear()
    res = pg.evaluate("""async () => [await rateSet({type:'movie',tmdb:11},7), await rateSet({type:'show',tmdb:60625},10), await rateSet({type:'season',tmdb:60625,s:5},6), await rateSet({type:'episode',tmdb:60625,s:5,e:8},9)]""")
    rec("R2 each rating says it was saved in Trakt", res == ["saved"] * 4, res)
    bodies = [x[1] for x in posts if x[0] == "/sync/ratings"]
    ok = len(bodies) == 4 and bodies[0] == {"movies": [{"ids": {"tmdb": 11}, "rating": 7}]} and bodies[1] == {"shows": [{"ids": {"tmdb": 60625}, "rating": 10}]} \
        and bodies[2] == {"shows": [{"ids": {"tmdb": 60625}, "seasons": [{"number": 5, "rating": 6}]}]} and bodies[3] == {"shows": [{"ids": {"tmdb": 60625}, "seasons": [{"number": 5, "episodes": [{"number": 8, "rating": 9}]}]}]}
    rec("R3 Trakt gets 1–10 for a movie, a series, a season and an episode, in its own format", ok, bodies)
    rec("R4 the launcher shows the new ratings straight away", pg.evaluate("[rtGet({type:'movie',tmdb:11}), rtGet({type:'show',tmdb:60625}), rtGet({type:'season',tmdb:60625,s:5}), rtGet({type:'episode',tmdb:60625,s:5,e:8})]") == [7, 10, 6, 9])
    posts.clear(); pg.evaluate("rateSet({type:'episode',tmdb:60625,s:5,e:8},0)"); pg.wait_for_timeout(500)
    rec("R5 clearing (0) removes it from Trakt (Undo uses this) and here", posts and posts[0][0] == "/sync/ratings/remove" and posts[0][1] == {"shows": [{"ids": {"tmdb": 60625}, "seasons": [{"number": 5, "episodes": [{"number": 8}]}]}]} and pg.evaluate("rtGet({type:'episode',tmdb:60625,s:5,e:8})") == 0, posts)
    FAIL["on"] = True
    r6 = pg.evaluate("rateSet({type:'movie',tmdb:12},8).then(()=> 'saved', e => 'failed ' + e.message)")
    rec("R6 when Trakt refuses, the save fails loudly and the rating stays here (never lost)", r6 == "failed 500" and pg.evaluate("rtGet({type:'movie',tmdb:12})") == 8, r6)
    FAIL["on"] = False
    pg.reload(); pg.wait_for_timeout(2500)
    rec("R7 ratings are kept after a reload", pg.evaluate("rtGet({type:'movie',tmdb:11})") == 7)
    rec("R8 no page errors (staging)", not errs, errs); pg.close()
    pg, errs = page("?staging", token=False)
    rec("R9 not connected to Trakt: the rating is kept on this device", pg.evaluate("rateSet({type:'movie',tmdb:13},5)") == "local" and pg.evaluate("rtGet({type:'movie',tmdb:13})") == 5)
    pg.close()
    pg, errs = page("")
    rec("R10 live: the test hook stays staging-only (ratings themselves are live since V3.5)", pg.evaluate("typeof window.rateSet") == "undefined")
    rec("R11 no page errors (live)", not errs, errs); pg.close()
print(f"{sum(R)}/{len(R)} passed in {time.time() - T0:.0f} s")
