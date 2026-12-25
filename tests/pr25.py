# layer: e2e
# PR25 (staging 25 Dec 12:54, Javier): from 25 Dec Tech videos earn 2 ⚡ a minute, Playlists and Steve Jobs 1, Business docs half, fun takes 1; the days before keep the old rates. Live follows the PR25 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var PR25 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(); LIB = json.load(open(ROOT + "/library.json", encoding="utf-8")); A = LIB["learn"]
one = lambda t: next(v for v in A if v.get("trail") and v["trail"][0] == t and not v.get("old"))
IT = {"Tech": {"kind": "learn", "v": one("Lean")}, "Alan Mulally": {"kind": "learn", "v": next(v for v in A if v.get("trail") == ["Playlists", "Alan Mulally"])}, "Steve Jobs": {"kind": "learn", "v": one("Steve Jobs")}, "Business doc": next(x for x in LIB["items"] if x.get("group") == "Docs" and x.get("category") == "Business"), "film": next(x for x in LIB["items"] if x.get("group") == "Movies")}
# plays 100 real-looking minutes of one thing through the launcher's own counter (its clock runs 1000 times faster)
RUN = """it=>{var n=window.__pt,b=n.bal(),v=new EventTarget(),t=0,w=0,o=performance.now;v.paused=false;v.seeking=false;Object.defineProperty(v,'currentTime',{get:()=>t});performance.now=()=>w;var stop=n.track(it,v);v.dispatchEvent(new Event('playing'));for(var i=0;i<6000;i++){t+=1;w+=1000;v.dispatchEvent(new Event('timeupdate'))}stop();performance.now=o;return n.bal()-b}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        for day, new in (("2026-12-29T12:00:00+01:00", on), ("2026-12-25T13:00:00+01:00", on), ("2026-12-24T12:00:00+01:00", False)):
            c = b.new_context(viewport={"width": 390, "height": 844}); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.clock.install(time=day)
            pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort()); pg.add_init_script("localStorage.setItem('ff-profile','javier')"); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.clock.run_for(3000); pg.wait_for_function("window.__pt")
            x = {k: pg.evaluate(RUN, v) for k, v in IT.items()}; want = {"Tech": 200, "Alan Mulally": 100 if new else 200, "Steve Jobs": 100 if new else 200, "Business doc": 50 if new else 100, "film": -100}
            rec(f"{q or 'live'} {day[:10]}, 100 min each: " + ", ".join("%s %+d" % z for z in want.items()), x == want and not errs, (x, errs)); c.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
