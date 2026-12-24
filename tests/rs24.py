# layer: e2e
# RS24 (staging 24 Dec 23:46, Javier; a test): in the Home Screen app Radio holds the page behind it like the video player does (overflow:hidden), not with position:fixed. Chrome can't show the black strip; this checks the hold itself. Live follows the RS24 flag.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var RS24 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
class B:
    def __init__(s, b, app): s.b, s.app = b, app
    def new_page(s, **k):
        pg = s.b.new_page(**{**k, "viewport": {"width": 375, "height": 500}})
        if s.app: pg.add_init_script("Object.defineProperty(navigator,'standalone',{value:true})")
        return pg
M = "()=>({pos:getComputedStyle(document.body).position,ov:getComputedStyle(document.body).overflowY,y:scrollY,bar:Math.round(document.querySelector('#rfbar').getBoundingClientRect().bottom),st:document.querySelector('#rdf .rfscroll').scrollTop})"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, app, new in (("?staging", True, True), ("", True, LIVE), ("?staging", False, False)):
        nm = ("app " if app else "Safari/Mac ") + (q or "live") + ": "; pg, errs = K.go(B(b, app), q, seed=K.SEED, line0=True); x = pg.evaluate(M)
        rec(nm + ("the page behind is held the video player's way" if new else "as before (position:fixed)"), (x["pos"], x["ov"]) == (("static", "hidden") if new else ("fixed", "hidden")) and x["bar"] == 500, x)
        pg.evaluate("document.getElementById('rdf').hidden=true"); pg.wait_for_timeout(300)
        rec(nm + "Radio closed: Watching scrolls again", pg.evaluate("(()=>{scrollTo(0,60);return scrollY>0&&getComputedStyle(document.body).overflowY!=='hidden'})()")); y = pg.evaluate("scrollY")
        pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(900); pg.mouse.move(180, 250); pg.mouse.wheel(0, 500); pg.wait_for_timeout(400); z = pg.evaluate(M)
        rec(nm + "Radio scrolls, Watching behind it doesn't", z["st"] > 0 and (z["y"] == y if new else z["y"] in (0, y)), (y, z))
        pg.evaluate("document.getElementById('rdf').hidden=true"); pg.wait_for_timeout(300); rec(nm + "back on Watching: where I left it", pg.evaluate("scrollY") == y, (y, pg.evaluate("scrollY"))); rec(nm + "no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
