# layer: e2e
# OC28 piece 2 (staging 28 Dec, Javier's ok 20:52): one lock for movies and Radio. At ⚡ −40 all fun locks on both, it opens at 0, and only with the latest minutes of both sides.
# Until the go staging keeps its lock on the device, so live's lock on Whatbox is never touched; the shared lock is rehearsed in lk26.py. Clock: Tue 29 Dec 12:00.
import sys, os, time, datetime, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
class M:  # opens Library the way he does (from mv27.py)
    @staticmethod
    def lib(pg):
        pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(150); x = pg.locator(".nowlbl .rdc").bounding_box()
        pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500)
HTML = open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); LIVE = "var OC28 = true" in HTML; R = []; T0 = time.time(); D = "2026-12-29"
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
MV = "i:movie|1- Making it/The Social Reckoning (2026).mp4"
LISTS = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": [], "Series": ["i:tv|Rick and Morty"], "Movies": [MV], "Other": []}}
class B:
    def __init__(s, b, log, extra="", flip=False): s.b, s.log, s.extra, s.flip = b, log, extra, flip
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.install(time=datetime.datetime(2026, 12, 29, 12, 0))
        pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('proto2',%s);localStorage.setItem('ptlog',%s);%s}" % (json.dumps(json.dumps(LISTS)), json.dumps(json.dumps({"mac": {D: s.log}})), s.extra))
        if s.flip: pg.route("**/index.html*", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=HTML.replace("var OC28 = false", "var OC28 = true")))
        return pg
ST = """(()=>{const h=document.documentElement.classList,g=s=>{const e=document.querySelector(s);return e?e.classList.contains('rllk'):null};return {bal:window.__pt.one().bal,w:h.contains('pl40'),r:h.contains('rl40'),movie:[...document.querySelectorAll('.p2list .p2r[data-id],.nowc[data-id]')].filter(e=>/Social Reckoning/.test(e.dataset.id)).some(e=>e.classList.contains('pllk')),tech:[...document.querySelectorAll('.p2r[data-id^="f:TOC"],.nowc[data-id^="f:TOC"]')].some(e=>e.classList.contains('pllk')),rogan:g('#rdf .rhslot[data-show=rogan]'),wars:!!document.querySelector('#rdf .rhslot[data-show=businesswars].rllk'),red:[getComputedStyle(document.querySelector('.nowlbl.nwtl'),'::after').color,getComputedStyle(document.querySelector('#rdf .rhfire')).color]}})()"""
RED = "rgb(255, 107, 94)"; T = "(()=>{const t=document.getElementById('toast');return t&&!t.hidden?t.textContent:''})()"
def allon(x): return x["w"] and x["r"] and x["movie"] and x["rogan"] and not x["tech"] and not x["wars"]
def alloff(x): return not (x["w"] or x["r"] or x["movie"] or x["rogan"])
def pts(**k): return {"pts": {"phone": {D: dict({"g": 0, "f": 0}, **k)}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def open_(q, log, seed, extra="", **k):
        pg, e = K.go(B(b, log, extra, **k), q, seed=seed, top="founders", fresh=True); pg.wait_for_timeout(500); return pg, e
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "
        pg, errs = open_(q, {"g": 0, "f": 1500}, pts(f=1200)); x = pg.evaluate(ST)
        if not on: rec(nm + "two locks as before: −25 and −20, both open", alloff(x), x); rec(nm + "no page errors", not errs, errs); pg.close(); continue
        rec(nm + "L1 movies −25 and Radio −20 make −45: all fun locks on both, TOC and Business Wars stay open", x["bal"] == -45 and allon(x), x); rec(nm + "L2 both ⚡ numbers turn red", x["red"] == [RED, RED], x["red"])
        pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]').click()"); pg.wait_for_timeout(300); a = pg.evaluate(T); rec(nm + "L3 a tap on Rogan says why, no fire", "Locked at \u26a1 \u221240: watch or listen to Tech" in a and "\U0001F525" not in a, a)
        rec(nm + "L4 live's lock on Whatbox is not touched until the go", LIVE or "lock" not in K.ST["s"], K.ST["s"].get("lock")); pg.reload(); pg.wait_for_timeout(2500); x = pg.evaluate(ST.replace("getComputedStyle(document.querySelector('#rdf .rhfire')).color", "''")) if pg.evaluate("!document.querySelector('#rdf .rhfire')") else pg.evaluate(ST); rec(nm + "L5 still locked after a restart", x["w"] and x["r"] and x["movie"], x)
        if pg.evaluate("!document.querySelector('#rdf')||document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1200)
        pg.evaluate("window.__pt.add('g', 600)"); pg.wait_for_timeout(300); x = pg.evaluate(ST); rec(nm + "L6 10 min of learning: −25, still locked", x["bal"] == -25 and allon(x), x)
        pg.evaluate("window.__pt.add('g', 780)"); pg.wait_for_timeout(300); x = pg.evaluate(ST); rec(nm + "L7 at 0 or more both open at once", x["bal"] >= 0 and alloff(x), x); rec(nm + "L8 no page errors", not errs, errs); pg.close()
        pg, errs = open_(q, {"g": 0, "f": 2700}, pts(g=1800)); x = pg.evaluate(ST); rec(nm + "L9 movies −45 but Lenny +60: nothing locks", x["bal"] == 15 and alloff(x), x)
        rec(nm + "L10 no page errors", not errs, errs); pg.close()
        pg, errs = open_(q, {"g": 0, "f": 1500}, pts(f=1200), "localStorage.setItem('trakt-token',JSON.stringify({access_token:'x',refresh_token:'y',created_at:1798000000,expires_in:9999999}));localStorage.setItem('oclock','1');"); pg.evaluate("window.__pt.add('g', 3600)"); pg.wait_for_timeout(300); x = pg.evaluate(ST)
        rec(nm + "L11 without the latest movie minutes (Trakt can't be reached) it stays locked, even above 0", x["bal"] > 0 and x["w"] and x["r"], x); pg.close()
        pg, errs = open_(q, {"g": 0, "f": 1500}, dict(pts(f=1200), books={"x": {"done": 5, "got": 0, "from": D, "at": 1}})); pg.evaluate("window.__pt.add('g', 960)"); pg.wait_for_timeout(200); x0 = pg.evaluate(ST)
        rec(nm + "L12 −13 after −45 is still locked", x0["bal"] == -13 and allon(x0), x0)
        M.lib(pg); pg.locator("#lbf .lbpt").click(); tap = lambda n: [pg.locator("#mvp [data-go=m]").click() for _ in range(n)]; tap(2); pg.wait_for_timeout(200); x1 = pg.evaluate(ST); tap(1); pg.wait_for_timeout(300); x2 = pg.evaluate(ST); t = pg.evaluate(T); pg.locator("#toast .undo").click(); pg.wait_for_timeout(400); x3 = pg.evaluate(ST)
        rec(nm + "L12b 15 reading points open both, and the message says so; 10 don't", x1["bal"] == -3 and x1["w"] and x1["r"] and x2["bal"] == 2 and alloff(x2) and "open again" in t, (x1, x2, t)); rec(nm + "L12c Undo locks both again", x3["bal"] == -13 and x3["w"] and x3["r"], x3); pg.close()
        # Rogan is playing when a movie elsewhere uses up the last points
        pg, errs = open_(q, {"g": 0, "f": 1200}, pts(f=1080)); pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan] .rhsp').click()"); pg.wait_for_timeout(1500); A = "(()=>{const a=document.getElementById('radioAudio');return a?[a.src.split('/').pop(),a.paused]:null})()"; a0 = pg.evaluate(A)
        pg.evaluate("window.__pt.add('f', 180)"); pg.wait_for_timeout(300); a1 = pg.evaluate(A); rec(nm + "L13 Rogan playing, movie minutes reach −40: Rogan pauses too, and says why", a0 and a0[0].startswith("rogan") and a0[1] is False and a1[1] is True and "Locked at" in pg.evaluate(T), (a0, a1, pg.evaluate(T))); rec(nm + "L14 no page errors", not errs, errs); pg.close()
        if not LIVE:
            pg, errs = open_(q, {"g": 0, "f": 0}, dict(pts(g=600), lock={"on": True, "at": 5})); x = pg.evaluate(ST); pg.wait_for_timeout(500); rec(nm + "L15 live locked on Whatbox, staging above 0: staging opens, live's lock stays as it was", alloff(x) and K.ST["s"]["lock"] == {"on": True, "at": 5}, (x, K.ST["s"].get("lock"))); pg.close()
    # rehearsal of the go live: the one lock is shared
    pg, errs = open_("", {"g": 0, "f": 1500}, pts(f=1200), flip=True); x = pg.evaluate(ST); pg.wait_for_timeout(500); L = K.ST["s"].get("lock"); rec("rehearsal: L16 the lock goes to Whatbox", allon(x) and L and L["on"], (x, L)); pg.evaluate("window.__pt.add('g', 1380)"); pg.wait_for_timeout(600); x = pg.evaluate(ST); L = K.ST["s"]["lock"]; rec("rehearsal: L17 and opens there at 0", alloff(x) and L["on"] is False, (x, L)); rec("rehearsal: L18 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
