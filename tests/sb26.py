# layer: e2e
# SB26 (staging 26 Dec, Javier's go 23:28, Speed bonus mockup v1.2): a Tech video finished on time pays 30% of its minutes in ⚡ (3 days per hour from when
# the one before ended); the gift shows "+42 ⚡ by 2 Jan" over "+128 ⚡ for all". Live follows the SB26 flag. Setup shared with bn24.py.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var SB26 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
import re
def half(g, q): return g and [re.sub(r"\+(\d+)", lambda m: "+%g" % (int(m[1]) / 2), g[0])] + list(g[1:]) if q or OC else g  # one balance: the gift shows both halves of a Tech bonus
G = [v for v in json.load(open(ROOT + "/library.json", encoding="utf-8"))["learn"] if v.get("trail") == ["TOC", "GSP Series"] and not v.get("old")]
G.sort(key=lambda v: v["n"]); ids = [v["id"] for v in G]; N = len(G); TOTAL = 1278 * 60
fake = [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int((139 * 60 if i == N - 1 else (TOTAL - 139 * 60) / (N - 1)) * 1e7)} for i, v in enumerate(G)]
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url
    b = {"Items": fake} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "ms1", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": [], "Movies": [], "Other": []}}
BOX = """()=>{var o=document.getElementById('ptpop');if(o)o.remove();window.__pt.pop();var p=document.querySelector('#ptpop .ptp'),e=p.querySelector('.wbe'),i=e.querySelectorAll('.wbt i'),q=i[1]&&i[0].getBoundingClientRect(),z=i[1]&&i[1].getBoundingClientRect(),r={n:e.querySelector('em').textContent,k:i.length,c:i[1]&&getComputedStyle(i[1]).backgroundColor,gap:z?Math.abs(z.left-q.right):null,share:z?z.width/(z.width+q.width):null,over:p.scrollWidth>p.clientWidth+1,rows:[...p.querySelectorAll('.ptr em')].map(x=>x.textContent)};return r}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, done, log=None, lists=None, day=None):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ff-profile": "javier", "proto2": json.dumps(lists or L), "ptlog": json.dumps(log or {}), "learndone": json.dumps(done), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(u){window.__went=u}" % json.dumps(kv))
        if day: pg.clock.set_fixed_time(day + "T12:00:00")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500)
        pg.evaluate("window.__pt.add('g', 7800)"); pg.wait_for_timeout(200); return pg, errs   # 130 min of Tech this week = 260 ⚡
    def play(pg, end=True):
        pg.evaluate("document.querySelector('.nowc .go36').click()"); pg.wait_for_timeout(900)
        ok = pg.evaluate("!!document.querySelector('#plov video')")
        pg.evaluate("(e)=>{var v=document.querySelector('#plov video');if(e)v.dispatchEvent(new Event('ended'));else document.querySelector('#plov .plx').click()}", end); pg.wait_for_timeout(900); return ok
    bal = lambda pg: pg.evaluate("window.__pt.bal()")
    GIFT = "()=>{const g=[...document.querySelectorAll('.nowc .gf25')].find(x=>x.getBoundingClientRect().width);if(!g)return null;g.click();const o=document.getElementById('gfpop'),r=o.getBoundingClientRect(),c=getComputedStyle(o),t=o.innerText.trim(),z=[t,r.right<=innerWidth&&r.left>=0,r.bottom<=g.getBoundingClientRect().top+1,c.padding,c.lineHeight,c.fontSize];g.click();return z}"
    CK = lambda pg: pg.evaluate("(()=>{var x=JSON.parse(localStorage.ptlog)['sp:TOC/GSP Series'];return x&&x.c.b})()")
    clock = lambda d: {"sp:TOC/GSP Series": {"c": {"b": d, "n": 1}}}
    import datetime as D
    def f(d): return "%d %s" % (d.day, d.strftime("%b"))
    T = D.date(2027, 1, 12)  # a Tuesday; the page's clock is set to it
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"; hf = bool(q) or "var RD27 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(); by, dd = ("20", "8") if hf else ("21", "9")  # RD27 (27 Dec): up to half a day rounds down
        pg, errs = start(q, ids[:-1], day=str(T)); g = half(pg.evaluate(GIFT), q)
        if not on:
            rec(nm + ": the gift is unchanged", g and g[0] == "+128 \u26a1", g); ok = play(pg); rec(nm + ": only the finish bonus pays", ok and bal(pg) == 388 and CK(pg) is None, bal(pg)); rec(nm + ": no page errors", not errs, errs); pg.close(); continue
        due = T + D.timedelta(days=7)
        rec(nm + ": GSP 7/8, begun before: the clock starts today, 7 days", g and g[0] == "+42 \u26a1 by %s\n+128 \u26a1 for all" % f(due) and CK(pg) == 20270112, (g, CK(pg)))
        rec(nm + ": the popup is as in the mockup, on the screen and above the gift", g and g[1] and g[2] and g[3:] == ["11px 14px", "24px", "16px"], g)
        pg.evaluate("[...document.querySelectorAll('.nowc .gf25')].find(x=>x.getBoundingClientRect().width).click()"); pg.screenshot(path="/tmp/sb26.png"); pg.evaluate("document.querySelector('.nowc .gf25').click()")
        ok = play(pg); rec(nm + ": finished on time: +42 and +128", ok and bal(pg) == 260 + 42 + 128, bal(pg)); rec(nm + ": Radio counts it like the finish bonus", pg.evaluate("window.__pt.fire()") == 170, pg.evaluate("window.__pt.fire()"))
        pg.locator("#endpop .epft button").click(); pg.wait_for_timeout(600); rec(nm + ": Undo takes both off, same date again", bal(pg) == 260 and CK(pg) == 20270112 and (half(pg.evaluate(GIFT), q) or [0])[0] == g[0], (bal(pg), CK(pg), pg.evaluate(GIFT)))
        ok = play(pg); pg.reload(); pg.wait_for_timeout(3000); rec(nm + ": finished again: once, and still there after a reload", ok and bal(pg) == 430, bal(pg)); rec(nm + ": no page errors", not errs, errs); pg.close()
        pg, errs = start(q, ids[:-1], log=clock(20270105), day=str(T)); g = half(pg.evaluate(GIFT), q); rec(nm + ": on the last day it still says by today", g and g[0].startswith("+42 \u26a1 by 12 Jan"), g); ok = play(pg); rec(nm + ": and still pays", ok and bal(pg) == 430, bal(pg)); pg.close()
        pg, errs = start(q, ids[:-1], log=clock(20270104), day=str(T)); g = half(pg.evaluate(GIFT), q); rec(nm + ": date passed: only +128 for all", g and g[0] == "+128 \u26a1 for all", g); ok = play(pg); rec(nm + ": late pays only the finish bonus", ok and bal(pg) == 388, bal(pg)); pg.close()
        pg, errs = start(q, [], day=str(T)); g = half(pg.evaluate(GIFT), q); rec(nm + ": new playlist: the days, no clock yet", g and g[0] == "+49 \u26a1 in %s days\n+128 \u26a1 for all" % dd and CK(pg) is None, (g, CK(pg)))
        play(pg, False); g = half(pg.evaluate(GIFT), q); rec(nm + ": the first play starts the clock", CK(pg) == 20270112 and g and g[0].startswith("+49 \u26a1 by %s Jan" % by), (g, CK(pg)))
        ok = play(pg); g = pg.evaluate("()=>{const x=document.querySelector('#endpop .epft button:last-child');return 1}"); rec(nm + ": video 1 of 8 on time pays +49 alone", ok and bal(pg) == 309, bal(pg)); rec(nm + ": new playlist: no page errors", not errs, errs); pg.close()
        LP = {"lists": L["lists"], "pin": {"f:TOC/GSP Series": ids[-1]}}
        pg, errs = start(q, ids, log=clock(20261101), lists=LP, day=str(T)); ok = play(pg); rec(nm + ": a finished playlist played again: the replay pays +42", ok and bal(pg) == 302, bal(pg))
        pg.evaluate("(i)=>{var s=JSON.parse(localStorage.proto2);s.pin={'f:TOC/GSP Series':i};localStorage.proto2=JSON.stringify(s)}", ids[-1]); pg.reload(); pg.wait_for_timeout(2500); ok = play(pg); rec(nm + ": and once more, the same day", ok and bal(pg) == 344, bal(pg)); rec(nm + ": replay: no page errors", not errs, errs); pg.close()
        pg, errs = start(q, ids[:-1], log=clock(20261210), day="2026-12-28"); g = half(pg.evaluate(GIFT), q); rec(nm + ": a clock from before the go live counts from 27 Dec", g and g[0].startswith("+42 \u26a1 by 3 Jan"), g); pg.close()
        SJ = {"lists": dict(L["lists"], Tech=[], Playlists=["f:Steve Jobs/1996-1999 (Apple Comeback)"])}
        pg, errs = start(q, [], lists=SJ, day=str(T)); rec(nm + ": Steve Jobs has no clock", "sp:" not in pg.evaluate("localStorage.ptlog")); rec(nm + ": Steve Jobs: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
