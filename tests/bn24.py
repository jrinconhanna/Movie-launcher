# layer: e2e
# BN24 (staging 24 Dec 15:15, Javier's go 15:09): finish bonus on Watching. The last video of a Tech playlist, played to the end, pays 10% of the
# playlist's length in ⚡, once, in this week; a blue piece at the end of the earned bar. Ticking it pays nothing. Live follows the BN24 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var BN24 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one balance; the box shows both halves of a Tech bonus
G = [v for v in json.load(open(ROOT + "/library.json", encoding="utf-8"))["learn"] if v.get("trail") == ["TOC", "GSP Series"] and not v.get("old")]
G.sort(key=lambda v: v["n"]); ids = [v["id"] for v in G]; N = len(G); TOTAL = 1278 * 60
fake = [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(TOTAL / N * 1e7)} for i, v in enumerate(G)]
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url
    b = {"Items": fake} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "ms1", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
BOX = """()=>{var o=document.getElementById('ptpop');if(o)o.remove();window.__pt.pop();var p=document.querySelector('#ptpop .ptp'),e=p.querySelector('.wbe'),i=e.querySelectorAll('.wbt i'),q=i[1]&&i[0].getBoundingClientRect(),z=i[1]&&i[1].getBoundingClientRect(),r={n:e.querySelector('em').textContent,k:i.length,c:i[1]&&getComputedStyle(i[1]).backgroundColor,gap:z?Math.abs(z.left-q.right):null,share:z?z.width/(z.width+q.width):null,over:p.scrollWidth>p.clientWidth+1,rows:[...p.querySelectorAll('.ptr em')].map(x=>x.textContent)};return r}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, done, pin=None):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ptlog": json.dumps({"sp:TOC/GSP Series": {"c": {"b": 20260101, "n": 1}}}), "ff-profile": "javier", "proto2": json.dumps(dict(L, pin={"f:TOC/GSP Series": pin}) if pin else L), "learndone": json.dumps(done), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(u){window.__went=u}" % json.dumps(kv))
        pg.clock.set_fixed_time("2027-03-02T12:00:00")  # long after the seeded speed-bonus clock
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        pg.evaluate("window.__pt.add('g', 7800)"); pg.wait_for_timeout(200); return pg, errs   # 130 min of Tech this week = 260 ⚡
    def play(pg, end=True):
        pg.evaluate("document.querySelector('.nowc .go36').click()"); pg.wait_for_timeout(900)
        ok = pg.evaluate("!!document.querySelector('#plov video')")
        pg.evaluate("(e)=>{var v=document.querySelector('#plov video');if(e)v.dispatchEvent(new Event('ended'));else document.querySelector('#plov .plx').click()}", end); pg.wait_for_timeout(900); return ok
    bal = lambda pg: pg.evaluate("window.__pt.bal()")
    SPD = "(()=>{var L=JSON.parse(localStorage.ptlog),t=0;Object.keys(L).forEach(k=>{if(k.indexOf('bn:')===0&&k.indexOf('^')>0)Object.values(L[k]).forEach(o=>{if(o.n%2)t+=o.b})});return t})()"
    fin = lambda pg: bal(pg) - pg.evaluate(SPD)  # 26 Dec: replays also earn the speed bonus (sb26.py); here only the finish bonus
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"
        pg, errs = start(q, ids[:-1]); a = bal(pg); x = pg.evaluate("(" + BOX + ")()"); pg.evaluate("document.getElementById('ptpop').remove()")
        rec(nm + ": before finishing: 260, one bar, no blue", a == 260 and x["n"] == "260" and x["k"] == 1, (a, x))
        ok = play(pg); c = bal(pg); x = pg.evaluate("(" + BOX + ")()")
        rec(nm + ": last GSP video played to the end pays " + ("128 ⚡" if on else "nothing yet"), ok and c == (388 if on else 260), (ok, c))
        if on:
            rec(nm + ": the box says 260 +128", x["n"] == "260 +%d" % (128 * (2 if q or OC else 1)), x)
            rec(nm + ": blue piece joined to the bar, in proportion", x["k"] == 2 and x["c"] == "rgb(124, 196, 255)" and x["gap"] < .6 and abs(x["share"] - (256 / 516 if q or OC else 128 / 388)) < .01, x)
            rec(nm + ": the minutes didn't change, nothing cut", x["rows"][0] == "130 min" and not x["over"], x); pg.screenshot(path="/tmp/bn24.png")
            pg.evaluate("document.getElementById('ptpop').remove()"); pg.locator("#endpop .epft button").click(); pg.wait_for_timeout(600); rec(nm + ": Undo takes the bonus off again", bal(pg) == 260, bal(pg))
            ok = play(pg); rec(nm + ": finishing it again pays again", ok and bal(pg) == 388, bal(pg))
            pg.reload(); pg.wait_for_timeout(3500); rec(nm + ": still there after a reload", bal(pg) == 388, bal(pg))
        else: rec(nm + ": the box is unchanged", x["n"] == "260" and x["k"] == 1, x)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    pg, errs = start("?staging", ids[:-1]); ok = play(pg, False); rec("closing the last video before the end pays nothing", ok and bal(pg) == 260, bal(pg)); pg.close()
    pg, errs = start("?staging", ids[:-2]); ok = play(pg); rec("one video still to go: nothing", ok and bal(pg) == 260, bal(pg)); pg.close()
    pg, errs = start("?staging", ids, ids[-1]); ok = play(pg); rec("a watched playlist: replaying only the last video pays no bonus", ok and fin(pg) == 260, fin(pg))
    def again(i):
        pg.evaluate("(i)=>{var s=JSON.parse(localStorage.proto2);s.pin={'f:TOC/GSP Series':i};localStorage.proto2=JSON.stringify(s)}", i); pg.reload(); pg.wait_for_timeout(2500); return play(pg)
    oks = [again(i) for i in ids[:-2]]; m = fin(pg); ok = again(ids[-2]); x = pg.evaluate("(" + BOX + ")()")
    rec("7 of 8 replayed: still no bonus", all(oks) and m == 260, (oks, m)); rec("all 8 replayed: +128 again", ok and fin(pg) == 388 and x["n"] == "260 +%d" % (2 * (128 + pg.evaluate(SPD))), (fin(pg), x))
    rec("replay: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
