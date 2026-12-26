# layer: e2e
# SG27 (staging 27 Dec, Javier's go 00:11): the slot of the video or episode I've started is striped like the Library's chapter in progress,
# on Radio's cards and on Watching; played stays full, not started stays grey. Live follows the SG27 flag.
import radiofounders_kit as K
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var SG27 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
G = [v for v in json.load(open(ROOT + "/library.json", encoding="utf-8"))["learn"] if v.get("trail") == ["TOC", "GSP Series"] and not v.get("old")]
G.sort(key=lambda v: v["n"]); ids = [v["id"] for v in G]; N = len(G); TOTAL = 1278 * 60
PART = set()
mk = lambda: [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(TOTAL / N * 1e7), "UserData": {"PlayedPercentage": 40} if i in PART else {}} for i, v in enumerate(G)]
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url
    b = {"Items": mk()} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "ms1", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
F, F2 = K.STAR[0][0], K.STAR[1][0]
SEED = {"lists": {"now": [F, F2], "back": [], "at": 5}, "p": {F: {"t": 1500, "at": 5}, "businesswars-0": {"t": 1000, "at": 5}, "lenny-0": {"t": 3, "at": 5}, "killtony-1": {"t": 900, "at": 5}}, "played": {"killtony-0": {"on": True, "at": 6}},
        "sl": {k: {"now": [k + "-0", k + "-1"], "back": [], "at": 9} for k in ("lenny", "businesswars", "killtony")}}
RJ = """()=>{const o={};document.querySelectorAll('#rdf .rhhero,#rdf .rhslot').forEach(c=>{const v=c.querySelector('.rhcover'),id=c.dataset.show||(v&&v.dataset.show),q=c.querySelector('.rhcount,.rhplc');if(!q)return;const L=[...q.previousElementSibling.children];o[id]={c:q.textContent,s:L.map(d=>{const g=d.querySelector('.sg27');return g&&!g.hidden?1:0}),fit:L.every(d=>{const g=d.querySelector('.sg27:not([hidden])');if(!g)return true;const a=g.getBoundingClientRect(),b=d.getBoundingClientRect();return Math.abs(a.width-b.width)<.6&&Math.abs(a.height-b.height)<.6&&a.height>1}),bg:(c.querySelector('.sg27:not([hidden])')&&getComputedStyle(c.querySelector('.sg27:not([hidden])')).backgroundImage)||''}});return o}"""
WJ = """()=>{const o=[];document.querySelectorAll('.nowc[data-id],.p2list .p2r[data-id]').forEach(c=>{const b=c.querySelector('.pgr .pg,.p2cp .cb');if(!b||!b.getBoundingClientRect().width)return;const g=b.querySelector('.sg27'),r=b.getBoundingClientRect(),z=g&&g.getBoundingClientRect();o.push({id:c.dataset.id,red:!!c.querySelector('.jfbar'),h:r.height,g:g&&{l:(z.left-r.left)/r.width,w:z.width/r.width,h:z.height,bg:getComputedStyle(g).backgroundImage}})});return o}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def watch(q, done, part):
        PART.clear(); PART.update(part); pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ff-profile": "javier", "proto2": json.dumps(L), "learndone": json.dumps(done), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        pg.add_init_script("var k=%s;for(var i in k)localStorage.setItem(i,k[i])" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500); return pg, errs
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "
        pg, errs = K.go(b, q, seed=SEED, top="businesswars", line0=True); pg.wait_for_timeout(600); a = pg.evaluate(RJ)
        if on:
            rec(nm + "Radio, started: Business Wars 0/2 and Founders 0/2 have their first slot striped", a["businesswars"]["s"] == [1, 0] and a["founders"]["s"] == [1, 0], a)
            rec(nm + "Radio: Kill Tony 1/2 has its second slot striped, the first stays full", a["killtony"]["c"] == "1/2" and a["killtony"]["s"] == [0, 1], a)
            rec(nm + "Radio: Lenny, 3 s in, isn't striped", a["lenny"]["s"] == [0, 0], a); rec(nm + "Radio: the stripes fill the slot, 3px on, 3px off", all(x["fit"] for x in a.values()) and "0px, rgb(242, 242, 240) 3px" in a["businesswars"]["bg"].replace("rgb(242, 242, 240) 0px", "0px"), a["businesswars"])
            pg.screenshot(path="/tmp/sg27_r.png"); pg.close()
            pg, e2 = K.go(b, q, seed=dict(SEED, p={}), top="lenny", line0=True); a0 = pg.evaluate(RJ)["lenny"]["s"]; pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(2000); pg.evaluate("document.getElementById('radioAudio').currentTime=20"); pg.wait_for_timeout(1500); a1 = pg.evaluate(RJ)["lenny"]; pg.screenshot(path="/tmp/sg27_l.png")
            rec(nm + "Radio: Lenny gets its stripes while it plays", a0 == [0, 0] and a1["s"] == [1, 0] and "242, 241, 238" in a1["bg"], (a0, a1)); errs += e2
        else: rec(nm + "Radio unchanged", not any(any(x["s"]) for x in a.values()), a)
        pg.close()
        pg, e3 = watch(q, ids[:2], {2}); a = [x for x in pg.evaluate(WJ) if x["id"].startswith("f:")]; x = a[0]; pg.screenshot(path="/tmp/sg27_w%s.png" % ("" if q else "_live"))
        if on: rec(nm + "Watching: GSP 2/8, third video started: third slot striped, same height", x["red"] and x["g"] and abs(x["g"]["l"] - 2 / 8) < .01 and abs(x["g"]["w"] - 1 / 8) < .012 and x["g"]["h"] == x["h"] and "242, 241, 238" in x["g"]["bg"], a)
        else: rec(nm + "Watching unchanged", x["red"] and not x["g"], a)
        pg.close(); pg, e4 = watch(q, ids[:2], set()); a = pg.evaluate(WJ); rec(nm + "Watching: not started, no stripes", a and not any(x["g"] for x in a), a); pg.close()
        rec(nm + "no page errors", not (errs + e3 + e4), errs + e3 + e4)
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
