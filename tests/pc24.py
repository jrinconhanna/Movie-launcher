# layer: e2e
# PC24 (staging 24 Dec 17:49, Javier's go): Next on the phone has Tech · Tech-Chill · Chill above the categories; swipe keeps its order and crosses parents. Mac unchanged; live follows the PC24 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var PC24 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
D = json.load(open(ROOT + "/library.json", encoding="utf-8")); tr = []
for v in D["learn"]:
    t = "f:" + "/".join(v.get("trail") or [])
    if len(t) > 2 and not v.get("old") and t not in tr: tr.append(t)
def g(n, k): return ["i:" + x["key"] for x in D["items"] if x.get("group") == n][:k]
LS = {"Tech": [t for t in tr if "laylist" not in t][:9], "Playlists": [t for t in tr if "laylist" in t][:9], "Docu-series": g("Docs", 9), "Series": g("Series", 9), "Movies": g("Movies", 9), "Other": []}
ST = """()=>{var vis=e=>e.offsetWidth>0,tx=e=>e.textContent.replace(/[^A-Za-z\\- ]/g,'').trim(),on=s=>{var e=[...document.querySelectorAll(s+' [aria-pressed=true]')].filter(vis)[0];return e?tx(e):null},r=s=>{var e=document.querySelector(s);if(!e||!vis(e))return null;var q=e.getBoundingClientRect();return [Math.round(q.top),Math.round(q.bottom),Math.round(q.left),Math.round(q.right)]};
return {p:on('.p2par'),c:on('.p2chips'),ps:[...document.querySelectorAll('.p2par button')].filter(vis).map(tx),cs:[...document.querySelectorAll('.p2chips button')].filter(vis).map(tx),par:r('.p2par'),ch:r('.p2chips'),li:r('.p2list'),bh:(document.querySelector('.p2par button')||{}).offsetHeight,n:document.querySelectorAll('.p2list .p2n').length,sw:document.documentElement.scrollWidth}}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, w=375, h=812, ls=LS, chip="Tech"):
        ph = w < 700; ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort())
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}" % json.dumps({"ff-profile": "javier", "proto2": json.dumps({"lists": ls, "chip": chip})}))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        pg.evaluate("[...document.querySelectorAll('button')].filter(x=>/^\\s*Next/.test(x.textContent.trim())&&x.offsetHeight).pop().click()"); pg.wait_for_timeout(500); return ctx, pg, errs
    def swipe(ctx, pg, d, y=500):
        c = ctx.new_cdp_session(pg); x = 190 - d // 2; f = lambda t, X: c.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": X, "y": y}]})
        f("touchStart", x); [f("touchMove", x + d * i / 5) for i in range(1, 6)]; f("touchEnd", 0); pg.wait_for_timeout(350); return pg.evaluate(ST)
    ORD = [("Tech", "Tech"), ("Tech", "Playlists"), ("Tech-Chill", "Docs"), ("Chill", "Series"), ("Chill", "Movies")]
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"; ctx, pg, errs = start(q); x = pg.evaluate(ST); got = [x]
        for _ in range(4): got.append(swipe(ctx, pg, -200))
        back = [swipe(ctx, pg, 200) for _ in range(4)]
        if not on:
            rec(nm + ": no parents, all chips in one row", x["ps"] == [] and x["cs"] == ["Tech", "Playlists", "Docs", "Series", "Movies"], x); rec(nm + ": swipe order as before", [s["c"] for s in got] == [c for _, c in ORD], got)
        else:
            rec(nm + ": three parents, and only Tech's categories below", x["ps"] == ["Tech", "Tech-Chill", "Chill"] and x["cs"] == ["Tech", "Playlists"], x)
            rec(nm + ": swiping left: Tech, Playlists, Docs, Series, Movies, the parent follows", [(s["p"], s["c"]) for s in got] == ORD, got); rec(nm + ": and all the way back", [(s["p"], s["c"]) for s in back] == ORD[:4][::-1], back)
            rec(nm + ": the list starts at the same height in every category", len({(s["par"][0], s["ch"][1], s["li"][0]) for s in got}) == 1, [(s["par"], s["ch"], s["li"]) for s in got])
            rec(nm + ": thin parents (26), rows touch, nothing wider than the screen", x["bh"] == 26 and x["par"][1] == x["ch"][0] and x["sw"] <= 375, x); pg.screenshot(path="/tmp/pc_1.png")
            pg.evaluate("[...document.querySelectorAll('.p2par button')][2].click()"); pg.wait_for_timeout(300); s = pg.evaluate(ST); rec(nm + ": tapping Chill opens Series", (s["p"], s["c"], s["cs"]) == ("Chill", "Series", ["Series", "Movies"]) and s["n"] == 9, s)
            pg.evaluate("[...document.querySelectorAll('.p2chips button')].pop().click()"); pg.wait_for_timeout(300); pg.evaluate("document.querySelectorAll('.p2par button')[2].click()"); s = pg.evaluate(ST); rec(nm + ": tapping the parent I'm in changes nothing", s["c"] == "Movies", s)
            pg.evaluate("scrollTo(0,400)"); pg.wait_for_timeout(300); s2 = pg.evaluate(ST); rec(nm + ": both rows stay on top while scrolling", s2["par"] == s["par"] and s2["ch"] == s["ch"] and s2["li"][0] < s["li"][0] - 200, (s, s2)); pg.screenshot(path="/tmp/pc_2.png")
            pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("[...document.querySelectorAll('button')].filter(x=>/^\\s*Next/.test(x.textContent.trim())&&x.offsetHeight).pop().click()"); pg.wait_for_timeout(400); rec(nm + ": reopens where I was", pg.evaluate(ST)["c"] == "Movies")
        rec(nm + ": no page errors", not errs, errs); ctx.close()
    ctx, pg, errs = start("?staging", 1200, 800); x = pg.evaluate(ST); rec("Mac: no parents, one row as today", x["ps"] == [] and x["cs"] == ["Tech", "Playlists", "Docs", "Series", "Movies"], x)
    pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300); rec("Mac: arrow keys as before", pg.evaluate(ST)["c"] == "Docs" and not errs, errs); ctx.close(); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
