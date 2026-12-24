# layer: e2e
# BE24 (staging 24 Dec 23:19, Javier's go): in the iPhone's Home Screen app Radio's player reaches the bottom of the screen. His iPhone: screen 375x812, but the page ends at 762.
# Chrome can't show the strip itself; this checks that the page gets the screen's height there, and only there. Live follows the BE24 flag.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var BE24 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
class B:
    def __init__(s, b, w, h, sw, sh, app): s.b, s.o, s.app = b, dict(viewport={"width": w, "height": h}, screen={"width": sw, "height": sh}), app
    def new_page(s, **k):
        pg = s.b.new_page(**{**k, **s.o})
        if s.app: pg.add_init_script("Object.defineProperty(navigator,'standalone',{value:true});Object.defineProperty(screen,'width',{value:375});Object.defineProperty(screen,'height',{value:812})")  # an iPhone's screen size stays the same when it is turned
        return pg
M = "()=>{var q=s=>{var e=document.querySelector(s);if(!e||!e.offsetHeight)return null;var r=e.getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom)]};return {pg:q('#rdf'),bar:q('#rfbar'),sc:q('#rdf .rfscroll'),sh:screen.height,ih:innerHeight}}"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(q, w, h, sw, sh, app): return K.go(B(b, w, h, sw, sh, app), q, seed=K.SEED, line0=True)
    pg, errs = go("?staging", 375, 762, 375, 812, True); x = pg.evaluate(M)
    rec("app: page and player end at the bottom of the screen (812), not at 762", x["pg"] == [0, 812] and x["bar"][1] == 812, x)
    rec("the list gets the extra room, no gap above the player", x["sc"][1] == x["bar"][0], x)
    pg.evaluate("document.querySelector('#rdf .rhcover').click()"); pg.wait_for_timeout(500); y = pg.evaluate(M); rec("a show's own page too", y["pg"] == [0, 812] and y["bar"][1] == 812, y)
    pg.set_viewport_size({"width": 812, "height": 375}); pg.wait_for_timeout(300); y = pg.evaluate(M); rec("sideways: as before", y["pg"] == [0, 375], y)
    pg.set_viewport_size({"width": 375, "height": 762}); pg.wait_for_timeout(300); y = pg.evaluate(M); rec("back upright: at the bottom again", y["pg"] == [0, 812], y)
    pg.evaluate("document.getElementById('rdf').hidden=true"); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(800); y = pg.evaluate(M); rec("closed and opened again: at the bottom", y["pg"] == [0, 812] and not errs, (y, errs)); pg.close()
    pg, errs = go("?staging", 375, 812, 375, 812, True); y = pg.evaluate(M); rec("app when the iPhone gives the full height: the same, nothing off screen", y["pg"] == [0, 812], y); pg.close()
    pg, errs = go("?staging", 375, 662, 375, 812, False); y = pg.evaluate(M); rec("Safari: unchanged", y["pg"] == [0, 662], y); pg.close()
    pg, errs = go("", 375, 762, 375, 812, True); y = pg.evaluate(M); rec("[live] " + ("the same" if LIVE else "unchanged until the go"), y["pg"] == ([0, 812] if LIVE else [0, 762]) and not errs, (y, errs)); pg.close(); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
