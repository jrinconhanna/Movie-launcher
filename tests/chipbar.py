# layer: e2e
# 9 Dec fix (Javier's screen recording): on Next, switching chips (swipe / arrow keys) the chip bar was drawn at the wrong place for a
# moment, then jumped back (a twitch). Now it is in place in the same moment as the redraw; the only movement left is the smooth slide
# when the chip you land on is hidden. Live keeps the old behaviour until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
STEP = """()=>{var c=document.querySelector('.p2chips'),before=Math.round(c.scrollLeft);document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft',bubbles:true}));c=document.querySelector('.p2chips');return [before,Math.round(c.scrollLeft),c.querySelector('[aria-pressed=true]').textContent.replace(/\\d+/g,'').trim()]}"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg, errs = K.open_next(b, q, "javier", "Other"); out = []
        for i in range(5): r = pg.evaluate(STEP); pg.wait_for_timeout(600); out.append(r)
        jumps = [r for r in out if abs(r[1] - r[0]) > 1]
        if lab == "staging": rec("C1 [staging] Other → Tech: the chip bar is in place right at the redraw (no jump back)", not jumps, out)
        else: rec("C2 [live] old behaviour until the go (the bar is redrawn out of place first)", len(jumps) > 0, out)
        rec(f"C3 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
