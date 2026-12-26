# layer: e2e
# RS26 (staging 26 Dec, Javier's go 16:55, Podcasts Bugs 13): with an empty show in a swipe row, Radio home doesn't slide sideways; the row itself still swipes. Live follows the flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var RS26 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
Q = "(()=>{var s=document.querySelector('#rdf .rfscroll');s.scrollLeft=200;var x=s.scrollLeft;s.scrollLeft=0;return [s.scrollWidth,x]})()"
one = lambda k: {"now": [k + "-0"], "back": [], "at": 5}
SETS = {"All-In empty": {"sl": {k: one(k) for k in ("lenny", "businesswars", "rogan", "killtony")}}, "all empty": {}, "Kill Tony empty": {"sl": {k: one(k) for k in ("lenny", "businesswars", "allin", "rogan")}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        for nm, seed in SETS.items():
            pg, errs = K.go(b, q, empty=True, top="founders", seed=seed); w = pg.evaluate(Q)
            rec(f"R1 [{q or 'live'}] {nm}: " + ("the page doesn't slide sideways" if on else "unchanged until the go"), (w == [390, 0]) == on, w)
            sw = pg.evaluate("(()=>{var c=document.querySelector('#rdf .rhrcar .rhpg');c.scrollLeft=9999;return c.scrollLeft>100})()")
            rec(f"R2 [{q or 'live'}] {nm}: the row still swipes to its second show", sw)
            rec(f"R3 [{q or 'live'}] {nm}: no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
