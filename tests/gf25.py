# layer: e2e
# GF25 (staging 25 Dec, Javier's go 00:43): a gift after the count of a playlist that pays the finish bonus, on the top card and in the row;
# a tap shows the bonus above it, never plays the video, and the next tap only closes it. Live follows the GF25 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OC = "var OC28 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SB = "var SB26 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()  # 26 Dec: with the speed bonus the popup says "for all"; the clock here is long past, so only that line shows (sb26.py tests the rest)
LIVE = "var GF25 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
G = [v for v in json.load(open(ROOT + "/library.json", encoding="utf-8"))["learn"] if v.get("trail") == ["TOC", "GSP Series"] and not v.get("old")]
G.sort(key=lambda v: v["n"]); ids = [v["id"] for v in G]; N = len(G); TOTAL = 1278 * 60
fake = [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(TOTAL / N * 1e7)} for i, v in enumerate(G)]
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url
    b = {"Items": fake} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "ms1", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
DOC = "i:doc|1- Business/(-) Singles/Before Macintosh The Apple Lisa (2024).mp4"
ROW = {"lists": dict(L["lists"], **{"Docu-series": [DOC], "Series": ["i:tv|Rick and Morty"]})}
Z = """(s)=>{const w=[...document.querySelectorAll(s)].find(x=>x.getBoundingClientRect().width),g=w&&w.querySelector('.gf25');if(!w)return null;const q=e=>{const r=e.getBoundingClientRect();return {l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width}};const n=w.querySelector('.cnt')||w.querySelector('span:not(.cb)');
return {txt:w.textContent,g:g&&q(g),c:q(n),bar:q(w.querySelector('.pg,.cb')).w,box:q(w.closest('.nowc,.p2r')),h:w.closest('.nowc,.p2r').getBoundingClientRect().height,f:g&&getComputedStyle(g).filter+getComputedStyle(g).opacity}}"""
POP = """()=>{const o=document.getElementById('gfpop');if(!o)return null;const r=o.getBoundingClientRect();return {t:o.textContent,b:r.bottom,l:r.left,r:r.right}}"""
CARD, ROWS = ".nowc[data-id='f:TOC/GSP Series'] .pgr", ".p2list .p2r[data-id='f:TOC/GSP Series'] .p2cp"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, done, prof="javier", top=True):
        pg = b.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ptlog": json.dumps({"sp:TOC/GSP Series": {"c": {"b": 20260101, "n": 1}}}), "ff-profile": prof, "proto2": json.dumps(L if top else ROW), "learndone": json.dumps(done), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(u){window.__went=u}" % json.dumps(kv))
        pg.clock.set_fixed_time("2027-03-02T12:00:00")  # long after the seeded speed-bonus clock
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        pg.evaluate("window.__pt.add('g', 7800)"); pg.wait_for_timeout(200); return pg, errs   # 130 min of Tech this week = 260 ⚡
    def tap(pg, s): pg.evaluate("(s)=>[...document.querySelectorAll(s+' .gf25')].find(x=>x.getBoundingClientRect().width).click()", s); pg.wait_for_timeout(200)
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"
        for where, s in (("card", CARD), ("row", ROWS)):
            pg, errs = start(q, ids[:2], top=where == "card")
            if where == "row":
                xy = pg.evaluate("(d)=>{const e=[...document.querySelectorAll('.p2r')].find(x=>x.dataset.id===d),v=e&&e.querySelector('.p2v');if(!v)return null;const r=v.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}", DOC)
                if xy: pg.mouse.click(*xy); pg.wait_for_timeout(900); pg.evaluate("()=>{const x=document.querySelector('#plov .plx');if(x)x.click()}"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(700)
            z = pg.evaluate(Z, s); n = nm + " " + where
            if not on: rec(n + ": no gift yet", z and not z["g"], z); pg.close(); continue
            rec(n + ": gift right after 2/8, inside the card, full colour", z and z["g"] and "2/8" in z["txt"] and 0 <= z["g"]["l"] - z["c"]["r"] <= 8 and z["g"]["r"] <= z["box"]["r"] - 8 and z["f"] == "none1", z)
            if z and z["g"]:
                h0 = pg.evaluate("(s)=>{const w=[...document.querySelectorAll(s)].find(x=>x.getBoundingClientRect().width),g=w.querySelector('.gf25'),c=w.closest('.nowc,.p2r');g.style.display='none';const h=c.getBoundingClientRect().height,b=w.querySelector('.pg,.cb').getBoundingClientRect().width;g.style.display='';return [h,b]}", s)
                rec(n + ": card height unchanged", abs(h0[0] - z["h"]) < .6, (h0, z["h"]))
                rec(n + (": the row's bar keeps its length" if where == "row" else ": the bar is at most 10% shorter"), z["bar"] >= h0[1] * (.995 if where == "row" else .9), (h0[1], z["bar"]))
                tap(pg, s); o = pg.evaluate(POP); pg.screenshot(path="/tmp/gf25_%s.png" % where)
                rec(n + ": tap shows +128 above the gift, video not started", o and o["t"] == ("+256 \u26a1" if q or OC else "+128 \u26a1") + (" for all" if q or SB else "") and o["b"] <= z["g"]["t"] and o["l"] > 0 and o["r"] < 375 and not pg.evaluate("!!document.querySelector('#plov')"), (o, z["g"]))
                go = pg.locator(".nowc .go36").first; go.click(); pg.wait_for_timeout(500)
                rec(n + ": the next tap only closes it, even on Play", pg.evaluate(POP) is None and not pg.evaluate("!!document.querySelector('#plov')"))
                go.click(); pg.wait_for_timeout(900); rec(n + ": then Play plays", pg.evaluate("!!document.querySelector('#plov')||!!window.__went"), pg.evaluate("window.__went||null"))  # in the row case the top card is a film the fake Jellyfin lacks, so Play goes to Infuse
            rec(n + ": no page errors", not errs, errs); pg.close()
    for d, want in ((ids[:0], True), (ids[:-1], True), (ids, False)):
        pg, errs = start("?staging", d); z = pg.evaluate(Z, CARD); rec("staging: %d of 8 watched: %s" % (len(d), "gift" if want else "no gift"), bool(z and z["g"]) == want, z); pg.close()
    pg, errs = start("?staging", ids[:2], top=False); k = pg.evaluate("[...document.querySelectorAll('.gf25')].map(x=>x.closest('[data-id]').dataset.id)"); rec("staging: no gift on series or movies", k and all(x.startswith("f:") for x in k), k); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
