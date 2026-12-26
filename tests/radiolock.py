# layer: e2e
# RL16 (staging 7 Dec, Javier: the scrollbar still moves on Radio home): while Radio is open the page behind (Watching) is frozen,
# so it can't scroll and its scrollbar doesn't move; closing Radio brings Watching back exactly where it was. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lab, q in (("staging", "?staging"), ("live", "")):
        pg, errs = K.go(b, q, seed=K.SEED, top="founders")
        pg.evaluate("document.getElementById('rdf').hidden=true"); pg.wait_for_timeout(300)
        pg.set_viewport_size({"width": 390, "height": 500}); pg.evaluate("window.scrollTo(0,300)"); pg.wait_for_timeout(300); y0 = pg.evaluate("scrollY")
        pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1200)
        pg.mouse.move(200, 400); pg.mouse.wheel(0, 600); pg.wait_for_timeout(400)
        st = pg.evaluate("({fixed:getComputedStyle(document.body).position,can:document.scrollingElement.scrollHeight>innerHeight+1,y:scrollY})")
        if lab == "staging":
            rec("L1 [staging] Radio open: the page behind is frozen (can't scroll, no scrollbar)", st["fixed"] == "fixed" and not st["can"], st)
            pg.evaluate("document.querySelector('#rdf .rhtv').click()"); pg.wait_for_timeout(400)
            y1 = pg.evaluate("scrollY")
            rec("L2 [staging] back to Watching: it is where I left it, and scrolls again", y0 >= 250 and y1 == y0 and pg.evaluate("getComputedStyle(document.body).position") != "fixed", [y0, y1])
            pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1000); pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(500); pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(500)
            pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=400"); pg.wait_for_timeout(200)
            rec("L3 [staging] Founders still scrolls inside Radio", pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop") > 100)
        else:
            rec("L4 [live] live freezes the page behind too (RL16 live 7 Dec 12:3x)", st["fixed"] == "fixed" and not st["can"], st)
        rec(f"L5 [{lab}] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
