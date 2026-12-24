# layer: e2e
# 24 Dec 00:42 (Javier: match how Movies works and looks): Radio's top card. Nothing in the layout changes during a swipe (that is what made the iPhone
# snap back), each card keeps its size, the rows below follow the finger, Lenny's glow is on his card. Chrome can't show the iPhone bug: proven on his iPhone only.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var MS24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"lenny": {"now": ["lenny-1", "lenny-2", "lenny-0"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}
LONG = "()=>{document.querySelector('#rdf .rhhero[data-show=lenny] h1').textContent='First principles: What it takes to be a great product manager in the AI era and beyond, with a guest'}"
# layout = sizes and places without what is only moved on screen
M = """()=>{const s=document.querySelector('#rdf .rfscroll'),c=s.querySelector('.rhcar'),g=c.querySelector('.rhpg'),K=[...g.children],n=c.nextElementSibling,r=e=>e.getBoundingClientRect(),row=s.querySelector('.rhrcar');
return {layout:[c.offsetHeight,g.offsetHeight,g.scrollWidth,g.scrollHeight,n.offsetTop,row.offsetTop,s.scrollHeight].join(),x:Math.round(g.scrollLeft),h:K.map(e=>e.offsetHeight),gap:Math.round(r(n).top-r(K[0]).top),left:K.map(e=>Math.round(r(e).left)),w:K.map(e=>e.offsetWidth),pw:s.scrollWidth,glow:K.map(e=>getComputedStyle(e).boxShadow),layers:c.parentNode.querySelectorAll('.lt24g:not(.r)').length}}"""
P = "([f])=>{const g=document.querySelector('#rdf .rhcar .rhpg'),K=g.children;g.style.scrollSnapType='none';g.scrollLeft=(K[1].offsetLeft-K[0].offsetLeft)*f;if(f===0||f===1)g.style.scrollSnapType=''}"
def finger(pg, a, z, shot=None):
    cd = pg.context.new_cdp_session(pg); L = []
    y = pg.evaluate("()=>document.querySelector('#rdf .rhcar .rhhero').getBoundingClientRect().top+60")
    cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a, "y": y}]})
    for i in range(1, 13): cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a + (z - a) * i / 12, "y": y}]}); pg.wait_for_timeout(16); L.append(pg.evaluate(M)["layout"])
    if shot: pg.screenshot(path=shot)
    cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    for i in range(8): pg.wait_for_timeout(100); L.append(pg.evaluate(M)["layout"])
    return set(L), pg.evaluate(M)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q in ["?staging"] + ([""] if ON else []):  # live follows the MS24 flag
        pg, errs = K.go(b, q, seed=SEED, top="lenny"); pg.wait_for_timeout(600); pg.evaluate(LONG); pg.evaluate(P, [0.01]); pg.wait_for_timeout(200); pg.evaluate(P, [0]); pg.wait_for_timeout(500)
        a = pg.evaluate(M); pg.screenshot(path="/tmp/ms1.png"); g0 = a["gap"] - a["h"][0]
        rec((q or "live") + ": M1 cards of different heights (4 lines and 2 lines), 14px from both edges", a["h"][0] - a["h"][1] > 20 and a["left"][0] == 14 and a["w"] == [362, 362] and a["pw"] <= 390, a)
        rec((q or "live") + ": M2 Lenny's glow is on his card, no extra layer", "44px 4px" in a["glow"][0] and a["glow"][1] == "none" and a["layers"] == 0, a)
        L, l = finger(pg, 330, 60, "/tmp/ms2.png"); pg.screenshot(path="/tmp/ms3.png")
        rec((q or "live") + ": M3 a finger swipe reaches Founders", l["x"] == 410 and l["left"][1] == 14, l)
        rec((q or "live") + ": M4 nothing in the layout changes during the swipe", L == {a["layout"]}, [a["layout"], L])
        rec((q or "live") + ": M5 dynamic height: the rows sit right under the shorter card", abs(l["gap"] - l["h"][1] - g0) <= 1, [l, g0])
        L2, r = finger(pg, 60, 330)
        rec((q or "live") + ": M6 and back to Lenny, still nothing resized", r["x"] == 0 and L2 == {a["layout"]} and abs(r["gap"] - r["h"][0] - g0) <= 1, [r, L2])
        pg.evaluate(P, [0.5]); pg.wait_for_timeout(200); m = pg.evaluate(M)
        rec((q or "live") + ": M7 half way the rows are half way", abs(m["gap"] - (sum(m["h"]) / 2) - g0) <= 1, m); pg.evaluate(P, [1]); pg.wait_for_timeout(500)
        hit = pg.evaluate("()=>{const r=document.querySelector('#rdf .rhrcar .rhslot').getBoundingClientRect(),e=document.elementFromPoint(r.left+120,r.top+6);return !!e.closest('.rhslot')}")
        rec((q or "live") + ": M8 the row right under the card gets the taps", hit); rec((q or "live") + ": M9 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
