# layer: e2e
# OC28 (staging 28 Dec, Javier's go 19:35, One currency piece 1): ⚡ is the one balance on Watching and Radio; each week box shows its own side; no rate changes. Clock: Thu 31 Dec.
import sys, os, time, datetime, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
D, W = "2026-12-30", "2026-12-23"; F, V = "\U0001F525", "\u26a1"
LOG = {"mac": {D: {"g": 3600, "f": 1200}, W: {"g": 7200}}, "bn:TOC/GSP Series": {D: {"b": 128, "n": 1}}, "bn:Playlists/Coaching": {D: {"b": 6, "n": 1}}, "bn:radio/lenny*": {D: {"b": 14, "n": 1}}}
SEED = {"pts": {"phone": {D: {"g": 3600, "fo": 1800, "gf": 1200, "f": 600, "tv": 3600}, W: {"g": 3600, "tv": 7200}}}, "move": {"a": {"k": "m", "day": D, "n": 5, "at": 1}, "b": {"k": "r", "day": D, "n": 5, "at": 1}}}
class B:
    def __init__(s, b, log): s.b, s.log = b, log
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.install(time=datetime.datetime(2026, 12, 31, 12, 0)); pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('ptlog',%s)}" % json.dumps(json.dumps(s.log))); return pg
BOX = """(id)=>{const p=document.querySelector(id+' .ptp'),e=p.querySelector('.wbe'),r=p.getBoundingClientRect(),u=e.querySelector('u'),i=[...e.querySelectorAll('.wbt i')];return {e:e.querySelector('span').textContent,n:e.querySelector('em').textContent,rows:[...p.querySelectorAll('.ptr')].map(x=>x.querySelector('span').textContent+' '+x.querySelector('em').textContent),u:u?parseFloat(u.style.left):null,w:i.map(x=>parseFloat(x.style.width)).reduce((a,b)=>a+b,0),fits:r.left>=11&&r.right<=innerWidth-11&&![...p.querySelectorAll('span,em')].some(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).display!=='inline')}}"""
CHIP = "(document.querySelector('.nowlbl.nwtl')||{getAttribute:()=>null}).getAttribute('data-pt')"; RC = "document.querySelector('#rdf .rhfire').textContent.trim()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = K.go(B(b, LOG), q, seed=SEED, line0=True); c, r = pg.evaluate(CHIP), pg.evaluate(RC)
        if not on: rec(nm + "two balances, as before: ⚡ 239 and 🔥 297", (c, r) == (V + " 239", F + " 297"), (c, r)); rec(nm + "no page errors", not errs, errs); pg.close(); continue
        rec(nm + "O1 the same number on Watching and Radio, 239 + 297 = 536", c == r == V + " 536", (c, r))
        pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300); x = pg.evaluate(BOX, "#rhweek"); pg.screenshot(path="/tmp/oc_r.png"); t = pg.evaluate("document.querySelector('#rdf').innerText+document.querySelector('#rhweek').innerText")
        rec(nm + "O2 Radio's box: only what I heard, Lenny 30 x 2 + Founders 30 + Business Wars 20 x half = 100, and Lenny's 14", x["e"] == V + " earned" and x["n"] == "100 +14" and x["rows"] == ["Tech 60 min", "Tech-Chill 20 min", "Chill 10 min", "Reading +10 " + V], x)
        rec(nm + "O3 no fire left on Radio home", F not in t, t)
        pg.evaluate("document.querySelector('#rhweek .ptx').click();window.__pt.pop()"); pg.wait_for_timeout(300); y = pg.evaluate(BOX, "#ptpop"); pg.evaluate("document.querySelector('#rdf').hidden=true"); pg.screenshot(path="/tmp/oc_w.png")
        rec(nm + "O4 Movies' box: only what I watched, Tech at 3 a minute = 180, GSP pays 256 and Coaching 6", y["e"] == V + " earned" and y["n"] == "180 +262" and y["rows"] == ["Tech 60 min", "Tech-Chill 0 min", "Chill 20 min", "Reading +10 " + V], y)
        rec(nm + "O5 last week: Movies 360 (120 min of Tech x 3), Radio 120", abs(y["w"] / y["u"] - 442 / 360) < .01 and abs(x["w"] / x["u"] - 114 / 120) < .01, (y, x))
        rec(nm + "O6 both boxes inside the screen, nothing cut", x["fits"] and y["fits"], (x, y))
        o = pg.evaluate("window.__pt.one()"); rec(nm + "O7 what both boxes earned, plus Reading, minus the fun = the balance", o["mov"] + o["rad"] + 10 - 20 - 10 == o["bal"] == o["m"] + o["r"], o)
        K.ST["s"] = K.RS.merge(K.ST["s"], {"pts": {"web": {"2026-12-31": {"g": 600}}}}); pg.evaluate("document.querySelector('#rdf').hidden=false;document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1200); c, r = pg.evaluate(CHIP), pg.evaluate(RC)
        rec(nm + "O8 10 min of Lenny on another device: both numbers follow, 556", c == r == V + " 556", (c, r)); rec(nm + "O9 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
