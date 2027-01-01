# layer: e2e
# SG27 (staging 27 Dec, Javier 00:37, mockup Started slot v5 option 3, Tiny fitted): the slot of what I've started is little squares, 2px on 2px off, nothing grey behind,
# on Watching, Radio's cards and Library, never under 10px wide; played stays full, not started stays grey. Live follows the SG27 flag.
import radiofounders_kit as K
K.OLDBOOK = True  # Rules of Flow in Reading, see the kit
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
SOFT = "var SS27 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()  # SS27 (27 Dec 10:50): real 2px squares in 70% of the colour, first and last exactly at the slot's edges
SQ = """(sel)=>[...document.querySelectorAll(sel)].filter(e=>!e.hidden&&e.offsetWidth).map(e=>{const r=e.getBoundingClientRect(),d=e.parentNode.getBoundingClientRect(),B=[...e.children].map(x=>x.getBoundingClientRect()),L=B.filter(x=>Math.abs(x.top-r.top)<.3),g=L.slice(1).map((x,i)=>x.left-L[i].right);return {n:L.length,w:r.width,ok:L.length>2&&L.length<160&&L.length===Math.floor((r.width+2.01)/4)&&Math.abs(L[0].left-r.left)<.05&&Math.abs(L[L.length-1].right-r.right)<.05&&L.every(x=>Math.abs(x.width-2)<.05&&Math.abs(x.height-r.height)<.1)&&Math.min(...g)>=1.95&&Math.max(...g)<4.1&&B.every(x=>Math.abs(x.top-r.top)<.3||x.top>=r.bottom-.1),op:getComputedStyle(e).opacity,ov:getComputedStyle(e).overflow,c:getComputedStyle(e.firstChild).backgroundColor,par:e.classList.contains('sg27')?Math.abs(d.width-r.width)<.1:true}})"""
sq = lambda pg, sel, col: (lambda A: (len(A) > 0 and all(x["ok"] and x["par"] and x["op"] == "0.7" and x["ov"] == "hidden" for x in A) and any(col in x["c"] for x in A), A))(pg.evaluate(SQ, sel))
RJ = """()=>{const o={};document.querySelectorAll('#rdf .rhhero,#rdf .rhslot').forEach(c=>{const v=c.querySelector('.rhcover'),id=c.dataset.show||(v&&v.dataset.show),q=c.querySelector('.rhcount,.rhplc');if(!q)return;const L=[...q.previousElementSibling.children];o[id]={c:q.textContent,s:L.map(d=>{const g=d.querySelector('.sg27');return g&&!g.hidden?1:0}),fit:L.every(d=>{const g=d.querySelector('.sg27:not([hidden])');if(!g)return true;const a=g.getBoundingClientRect(),b=d.getBoundingClientRect();return (Math.abs(a.width-b.width-2)<.6||g.children.length>9&&Math.abs(a.width-b.width)<.1)&&b.width>=9.9&&getComputedStyle(d).backgroundColor==='rgba(0, 0, 0, 0)'&&Math.abs(a.height-b.height)<.6&&a.height>1}),bg:(c.querySelector('.sg27:not([hidden])')&&getComputedStyle(c.querySelector('.sg27:not([hidden])')).backgroundImage)||''}});return o}"""
WJ = """()=>{const o=[];document.querySelectorAll('.nowc[data-id],.p2list .p2r[data-id]').forEach(c=>{const b=c.querySelector('.pgr .pg,.p2cp .cb');if(!b||!b.getBoundingClientRect().width)return;const S=[...b.querySelectorAll('.sgl>s')].map(e=>+e.getBoundingClientRect().width.toFixed(1)),g=b.querySelector('.sgl>s.c'),r=b.getBoundingClientRect(),z=g&&g.getBoundingClientRect();o.push({id:c.dataset.id,red:!!c.querySelector('.jfbar'),h:r.height,g:g&&{l:(z.left-r.left)/r.width,w:z.width/r.width,h:z.height,S:S,d:b.querySelectorAll('.sgl>s.d').length,mask:getComputedStyle(b).webkitMaskImage,b0:getComputedStyle(b).backgroundColor,end:b.querySelector('.sgl').lastChild.getBoundingClientRect().right-r.right,bg:getComputedStyle(g.firstChild).backgroundImage}})});return o}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def watch(q, done, part):
        PART.clear(); PART.update(part); pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ff-profile": "javier", "proto2": json.dumps(L), "learndone": json.dumps(done), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        pg.add_init_script("var k=%s;for(var i in k)localStorage.setItem(i,k[i])" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500); return pg, errs
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; soft = bool(q) or SOFT
        pg, errs = K.go(b, q, seed=SEED, top="businesswars", line0=True); pg.wait_for_timeout(600); a = pg.evaluate(RJ)
        if on:
            rec(nm + "Radio, started: Business Wars 0/2 and Founders 0/2 have their first slot in squares", a["businesswars"]["s"] == [1, 0] and a["founders"]["s"] == [1, 0], a)
            rec(nm + "Radio: Kill Tony 1/2 has its second slot in squares, the first stays full", a["killtony"]["c"] == "1/2" and a["killtony"]["s"] == [0, 1], a)
            rec(nm + "Radio: Lenny, 3 s in, has none", a["lenny"]["s"] == [0, 0], a); s = sq(pg, "#rdf .sg27", "242, 242, 240") if soft else (True, 0); rec(nm + "Radio: the squares fill the slot to its edge, nothing grey behind" + (", whole and soft" if soft else ""), all(x["fit"] for x in a.values()) and s[0] and (soft or "rgb(242, 242, 240) 50%" in a["businesswars"]["bg"]), (a["businesswars"], s))
            pg.screenshot(path="/tmp/sg27_r.png"); pg.close()
            pg, e2 = K.go(b, q, seed=dict(SEED, p={}), top="lenny", line0=True); a0 = pg.evaluate(RJ)["lenny"]["s"]; pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(2000); pg.evaluate("document.getElementById('radioAudio').currentTime=20"); pg.wait_for_timeout(1500); a1 = pg.evaluate(RJ)["lenny"]; pg.screenshot(path="/tmp/sg27_l.png")
            rec(nm + "Radio: Lenny gets its squares while it plays", a0 == [0, 0] and a1["s"] == [1, 0] and (sq(pg, "#rdf .rhhero:not(.off) .sg27", "242, 241, 238")[0] if soft else "242, 241, 238" in a1["bg"]), (a0, a1)); errs += e2
        else: rec(nm + "Radio unchanged", not any(any(x["s"]) for x in a.values()), a)
        pg.close()
        pg, e3 = watch(q, ids[:2], {2}); a = [x for x in pg.evaluate(WJ) if x["id"].startswith("f:")]; x = a[0]; pg.screenshot(path="/tmp/sg27_w%s.png" % ("" if q else "_live"))
        if on: rec(nm + "Watching: GSP 2/8, third video started: third slot in squares, 2 full, nothing behind", x["red"] and x["g"] and abs(x["g"]["l"] - 2 / 8) < .01 and abs(x["g"]["w"] - 1 / 8) < .012 and x["g"]["h"] == x["h"] and len(x["g"]["S"]) == 8 and x["g"]["d"] == 2 and x["g"]["mask"] == "none" and x["g"]["b0"] == "rgba(0, 0, 0, 0)" and abs(x["g"]["end"]) < .6 and (sq(pg, ".nowc .sg27", "242, 241, 238")[0] if soft else "242, 241, 238" in x["g"]["bg"]), (a, sq(pg, ".nowc .sg27", "242") if soft else 0))
        if on and q:  # the test hook (__ffT) is staging only
            many = pg.evaluate("""()=>{const c=document.querySelector('.nowc[data-id^="f:"]'),b=c.querySelector('.pgr .pg'),n=b.parentNode.querySelector('.cnt');n.textContent='12/28';b.parentNode.style.width='220px';sgMarkT(c);const w=[...b.querySelectorAll('.sgl>s')].map(e=>e.getBoundingClientRect());return {n:w.length,c:w[12].width,o:w[0].width,end:w[27].right-b.getBoundingClientRect().right}}""".replace("sgMarkT(c)", "window.__ffT.sg(c)"))
            rec(nm + "Watching, 28 small slots: the started one keeps 10px, all fit", many["n"] == 28 and abs(many["c"] - 10) < .1 and 1 < many["o"] < 6 and abs(many["end"]) < .6 and sq(pg, ".nowc .pgr .sg27", "")[0], many)
        elif not on: rec(nm + "Watching unchanged", x["red"] and not x["g"], a)
        pg.close(); pg, e4 = watch(q, ids[:2], set()); a = pg.evaluate(WJ); rec(nm + "Watching: not started, none", a and not any(x["g"] for x in a), a); pg.close()
        pg, e5 = K.go(b, q, seed=SEED); pg.evaluate("document.getElementById('rdf').hidden=true"); x = pg.locator(".nowlbl .rdc").bounding_box(); pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500)
        l = pg.evaluate("(()=>{const L=[...document.querySelectorAll('#lbf .lbbar i')],w=L.map(e=>e.getBoundingClientRect().width);const a=document.querySelector('#lbf .lbbar i.a');return {n:L.length,w0:w[5],w1:w[7],bg:getComputedStyle(a).backgroundImage,af:getComputedStyle(a,'::after').backgroundImage,sw:document.documentElement.scrollWidth}})()"); pg.screenshot(path="/tmp/sg27_b%s.png" % ("" if q else "_live"))
        if q or "var BK27 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(): rec(nm + "Library: one slot per goal (BK27), the second in squares", l["n"] == 6 and l["bg"] == "none" and (sq(pg, "#lbf .lbbar i.a", "242, 241, 237")[0] if soft else "50%" in l["af"]) and l["sw"] <= 390, l)
        elif on: rec(nm + "Library: 27 chapters, the sixth is squares in 10px, the rest about 5", l["n"] == 27 and abs(l["w0"] - 10) < .1 and 4.5 < l["w1"] < 6.2 and l["bg"] == "none" and "50%" in l["af"] and l["sw"] <= 390, l)
        else: rec(nm + "Library unchanged", abs(l["w0"] - l["w1"]) < .1 and "repeating" in l["bg"], l)
        pg.close(); errs += e5
        rec(nm + "no page errors", not (errs + e3 + e4), errs + e3 + e4)
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
