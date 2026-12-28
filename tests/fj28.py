# layer: e2e
# 28 Dec (Javier's go 19:13): a redraw of Radio home (back in the app, +10 s) leaves a row swiped to Founders exactly where it was.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var FJ28 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"businesswars": {"now": ["businesswars-0"], "back": [], "at": 5}, "lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}, "rogan": {"now": ["rogan-0"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}
WATCH = """()=>{window.FJ=[];window.FJn=0;const old=document.querySelector('#rdf .rhrcar .rhpg');const t0=performance.now();(function f(){const g=document.querySelector('#rdf .rhrcar .rhpg');if(g){if(g!==old)FJn=1;const v=Math.round(g.children[1].getBoundingClientRect().left);if(FJ[FJ.length-1]!==v)FJ.push(v)}if(performance.now()-t0<1500)requestAnimationFrame(f)})()}"""
def watch(pg, act):
    pg.evaluate(WATCH); pg.wait_for_timeout(150); act(); pg.wait_for_timeout(1500); return pg.evaluate("()=>[FJ,FJn]")
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q in ["?staging"] + ([""] if ON else []):
        nm = (q or "live") + ": "; pg, errs = K.go(b, q, seed=SEED, top="businesswars"); pg.wait_for_timeout(700)
        pg.evaluate("()=>{document.querySelector('#rdf .rhrcar .rhpg').scrollLeft=9999}"); pg.wait_for_timeout(500)
        rec(nm + "T1 the row has Lenny's look and is swiped to Founders", pg.evaluate("()=>{const g=document.querySelector('#rdf .rhrcar .rhpg');return g.children[0].classList.contains('lt24')&&Math.round(g.children[1].getBoundingClientRect().left)===14}"))
        r = watch(pg, lambda: pg.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))")); rec(nm + "T2 back in the app: redrawn, never moves", r == [[14], 1], r)
        pg.locator("#rdf .rhplay").first.click(); pg.wait_for_timeout(900)
        r = watch(pg, lambda: pg.locator("#rfbar [aria-label='Forward 10 seconds']").click()); rec(nm + "T3 +10 seconds: redrawn, never moves", r == [[14], 1], r)
        rec(nm + "T4 no page errors", not errs, errs); pg.close()
    b.close()
print("%d/%d" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
